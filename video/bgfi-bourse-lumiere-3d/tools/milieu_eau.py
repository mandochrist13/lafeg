"""milieu_eau.py : image sautée d'un rendu où l'on voit de l'eau (plan z = 0) avec des lumières qui s'y reflètent. Même usage que milieu.py.

Un reflet n'est pas collé à la surface : il suit la lampe. milieu.py, lui, déplace la couleur de l'eau avec la surface ; quand la caméra se déplace, une traînée verticale devient donc une diagonale (une par voisine).
Ici, l'eau de chaque voisine est séparée en trois couches, couleur = surface x miroir + traînées :
  - la surface (vagues) : elle suit l'eau, comme dans milieu.py ;
  - le miroir (colonnes sombres sous les silos, les arbres) et les traînées (tout ce qui est plus vif que le ciel reflété) : ils suivent un rideau vertical dressé sur la rive, prolongé sous l'eau.
Les morceaux d'eau que ni l'une ni l'autre des voisines n'a vus sont pris par le rideau, et leur position est recalculée exactement (rayon et plan).

   E = milieu_eau(Ea, cam_a, Eb, cam_b, cam_t, t=.5, seuil=(.0048, .008))      seuil : rouge linéaire où l'on passe du ciel reflété à une lampe"""
import numpy as np, cv2
from finish import cam_rays
from milieu import milieu
f4 = np.float32
pas = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def eau_de(E, tol=.02):
    P = E["pos"]; return (np.asarray(E["alpha"]) > .5) & (np.abs(P).sum(-1) > 1e-6) & (np.abs(P[..., 2]) < tol)


def projette(P, cam, h, w):
    M = np.asarray(cam["matrix"], float); v = (P - M[:3, 3]) @ M[:3, :3]; z = np.maximum(-v[..., 2], 1e-4); sx, sy = cam.get("shift", (0, 0)); kp = cam["fx"] * w
    return (v[..., 0] / z * kp + (.5 - sx) * w - .5).astype(f4), (h / 2 - (v[..., 1] / z * kp - sy * w) - .5).astype(f4)


def _flou(B, m, sx, sy): n = cv2.GaussianBlur(m.astype(f4), (0, 0), sigmaX=sx, sigmaY=sy); return cv2.GaussianBlur(B * m[..., None], (0, 0), sigmaX=sx, sigmaY=sy) / np.maximum(n, 1e-3)[..., None]


def separe(E, m, seuil):
    """eau d'une image calculée : (surface aplanie, miroir, traînées), avec couleur = surface x miroir + traînées. Miroir : ce que la rive sombre fait au reflet du ciel (silos, arbres), en colonnes ; il suit la rive, pas l'eau."""
    im = E["rgb"].astype(f4); h = im.shape[0]; k = pas(im[..., 0], *seuil).astype(f4) * m; calme = m & (im[..., 0] < seuil[0]); n = calme.sum(1); bon = np.where(n > 40)[0]; fond = np.zeros((h, 1, 3), f4)
    if not len(bon): return im, np.ones_like(im), np.zeros_like(im)
    for y in bon: fond[y, 0] = np.median(im[y][calme[y]], axis=0)
    for c in range(3): fond[:, 0, c] = np.interp(np.arange(h), bon, fond[bon, 0, c])
    fond = np.stack([cv2.GaussianBlur(fond[:, 0, c:c + 1], (1, 9), sigmaX=.1, sigmaY=2.0) for c in range(3)], -1).reshape(h, 1, 3); W = np.maximum(im - fond, 0) * k[..., None]; S = im - W; M = _flou(S / np.maximum(fond, 1e-6), m, 1.3, 16.0); M = np.where(m[..., None], np.clip(M, .15, 5), 1).astype(f4); return S / M, M, W


def rivage(E, m, cam, loin=6000.0):
    """distance horizontale (m) de la rive au-dessus de chaque colonne d'eau"""
    h, w = m.shape; o = np.asarray(cam["matrix"], float)[:3, 3]; P = E["pos"]; q = np.where(np.abs(P).sum(-1) < 1e-6, loin, np.hypot(P[..., 0] - o[0], P[..., 1] - o[1])); haut = np.argmax(m, 0); a = m.any(0); D = np.full(w, loin, f4)
    for x in np.where(a)[0]: D[x] = min(loin, q[max(haut[x] - 2, 0), x])
    i = np.where(a)[0]
    if len(i): D = np.interp(np.arange(w), i, D[i]).astype(f4)
    p = np.pad(D, 15, "edge"); return np.median(np.lib.stride_tricks.sliding_window_view(p, 31), -1).astype(f4)


def _haut(E, y): return {k: (v[:y] if isinstance(v, np.ndarray) and v.ndim >= 2 else v) for k, v in E.items()}
def _cam(cam, h, w, y): sx, sy = cam.get("shift", (0, 0)); return dict(cam, shift=(sx, sy + (h - y) / (2 * w)))


def milieu_eau(Ea, ca, Eb, cb, ct, t=.5, seuil=(.0048, .008), loin=6000.0):
    ma, mb = eau_de(Ea), eau_de(Eb); h, w = ma.shape
    if max(ma.mean(), mb.mean()) < .003: return milieu(Ea, ca, Eb, cb, ct, t)
    Ba, Ma, Wa = separe(Ea, ma, seuil); Bb, Mb, Wb = separe(Eb, mb, seuil); Ea, Eb = dict(Ea, rgb=np.where(ma[..., None], Ba * Ma, Ea["rgb"]).astype(f4)), dict(Eb, rgb=np.where(mb[..., None], Bb * Mb, Eb["rgb"]).astype(f4))
    # milieu.py ne sert qu'à la terre et aux objets : inutile de lui donner les rangées où il n'y a que de l'eau
    li = np.where(~(ma & mb).all(1))[0]; y1 = min(h, int(li.max()) + 25) if len(li) else 0; y1 = max(y1, 40); K = lambda c: _cam(c, h, w, y1); e = milieu(_haut(Ea, y1), K(ca), _haut(Eb, y1), K(cb), K(ct), t); E = {}
    for k, v in e.items(): z = np.zeros((h,) + v.shape[1:], f4); z[:y1] = v; E[k] = z
    r, o = cam_rays(ct, h, w); o = np.asarray(o, float); P = E["pos"]; m = (np.abs(P).sum(-1) > 1e-6) & (np.abs(P[..., 2]) < .05)                # sans l'opacité, que milieu met à zéro là où aucune voisine n'a vu
    if not m.any(): return E
    gx, gy = np.meshgrid(np.arange(w, dtype=f4), np.arange(h, dtype=f4)); x, y = projette(P, ct, h, w); juste = (np.abs(P).sum(-1) > 1e-6) & (np.hypot(x - gx, y - gy) < 3); m &= juste                # position rendue par milieu, contrôlée : elle doit retomber sur son pixel
    D = rivage(E, m, ct, loin); rh = np.hypot(r[..., 0], r[..., 1]) + 1e-6; bas = r[..., 2] < -1e-5; q = np.where(bas, -o[2] / np.minimum(r[..., 2], -1e-5), 1e9); Pw = (o + r * q[..., None]).astype(f4); haut = np.where(m.any(0), np.argmax(m, 0), h)
    haut = np.interp(np.arange(w), np.where(haut < h)[0], haut[haut < h]); eau = m | (bas & (gy >= haut[None]) & ~(juste & ~m) & (q * rh < D[None] + 2)); dedans = lambda x, y, e: np.clip(np.minimum(np.minimum(x + .5, w - .5 - x), np.minimum(y + .5, h - .5 - y)) / e, 0, 1).astype(f4)
    pr = lambda q_, x, y: cv2.remap(q_, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); cu = lambda q_, x, y: np.maximum(cv2.remap(q_, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0); plein = lambda B, m_: np.where(m_[..., None], B, _flou(B, m_, 6, 6)).astype(f4); Fa, Fb, Ma, Mb = plein(Ba, ma), plein(Bb, mb), plein(Ma, ma), plein(Mb, mb)
    # la surface : place exacte du même point d'eau dans chaque voisine (rayon et plan), si elle l'a vu
    xa, ya = projette(Pw, ca, h, w); xb, yb = projette(Pw, cb, h, w); va = dedans(xa, ya, 24.) * pr(ma.astype(f4), xa, ya) ** 2; vb = dedans(xb, yb, 24.) * pr(mb.astype(f4), xb, yb) ** 2; pa, pb = va * f4(1 - t), vb * f4(t)
    S = (cu(Fa, xa, ya) * pa[..., None] + cu(Fb, xb, yb) * pb[..., None]) / np.maximum(pa + pb, 1e-4)[..., None]; vu = np.clip((pa + pb) / min(t, 1 - t), 0, 1)[..., None]
    # le rideau : même colonne, à la distance de la rive
    Pc = (o + r * (D[None] / rh)[..., None]).astype(f4); X, Y = projette(Pc, ca, h, w); U, V = projette(Pc, cb, h, w); ka, kb = dedans(X, Y, 3.) * (1 - t) + 1e-4, dedans(U, V, 3.) * t + 1e-4
    mel = lambda p, q_: ((p * ka[..., None] + q_ * kb[..., None]) / (ka + kb)[..., None]).astype(f4); C = mel(pr(Fa, X, Y), pr(Fb, U, V)); M = mel(pr(Ma, X, Y), pr(Mb, U, V)); W = mel(pr(Wa, X, Y), pr(Wb, U, V)); e = eau[..., None]
    E["rgb"] = np.where(e, (S * vu + C * (1 - vu)) * M + W, E["rgb"]).astype(f4); E["pos"] = np.where(e, Pw * np.array((1, 1, 0), f4) + np.array((0, 0, 1e-5), f4), P).astype(f4); E["alpha"] = np.where(eau, 1, E["alpha"]).astype(f4)
    if E.get("normal") is not None: E["normal"] = np.where(e & ~m[..., None], np.array((0, 0, 1), f4), E["normal"]).astype(f4)
    if E.get("diffuse color") is not None: E["diffuse color"] = np.where(e, 0, E["diffuse color"]).astype(f4)
    return E
