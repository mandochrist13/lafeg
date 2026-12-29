"""milieu_flou.py : même service que milieu.milieu (image sautée recomposée à partir de ses deux voisines), avec un second calcul pour les bords FLOUS (faible profondeur de champ).
Dans un bord flou, la passe Position tire au sort, pixel par pixel, l'objet proche ou le fond : la reprojection y sème des points. Ici, dans ces zones, le bord entier suit l'objet le plus proche (c'est lui qui fait le flou), avec un déplacement lissé ; partout ailleurs on garde le calcul d'origine.
   E = milieu(Ea, cam_a, Eb, cam_b, cam_t, t=.5)"""
import numpy as np, cv2
import milieu as _m; from milieu import net as _net, _pos, _pile
from reproj import motion, grid, warp
def _ell(r): r = max(1, int(round(r))); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
def desordre(z):
    """0..1 : part des pixels qui ne ressemblent pas à leur voisinage (profondeur tirée au sort) ; presque nulle sur un bord net"""
    s = z.shape[1] / 1600.; q = np.minimum(np.log(np.maximum(z, 1e-3)), np.log(500.)).astype(np.float32); d = (np.abs(q - cv2.medianBlur(q, 5)) > .004).astype(np.float32); k = max(5, int(round(13 * s)) | 1); return cv2.blur(d, (k, k)), q, s
def _souple(E, cam, ct, h, w, gx, gy, it):
    P, ciel = _pos(E, cam); X, N = _pile(E); mx, my, z = motion(P, cam, ct, h, w); m = np.stack([mx, my], -1).astype(np.float32); f, q, s = desordre(z)
    proche = np.exp(-((q - cv2.erode(q, _ell(11 * s))) / .06) ** 2).astype(np.float32); u = np.clip(cv2.dilate(f, _ell(7 * s)) / .06, 0, 1); c = (1 - u) + u * proche + 1e-4; G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); L = G(m * c[..., None], 9 * s + .8) / np.maximum(G(c, 9 * s + .8), 1e-6)[..., None]; g = G(c, 3 * s + .6); M = G(m * c[..., None], 3 * s + .6) / np.maximum(g, 1e-6)[..., None]; k = np.clip(g * 4, 0, 1)[..., None]; m = M * k + L * (1 - k)
    r = lambda a, x, y: cv2.remap(a, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); x, y = gx - m[..., 0], gy - m[..., 1]
    for _ in range(it): v = r(m, x, y); x, y = gx - v[..., 0], gy - v[..., 1]
    o = ((x > -.5) & (y > -.5) & (x < w - .5) & (y < h - .5)).astype(np.float32) + 1e-3; im = np.concatenate([(lambda a: a[..., None] if a.ndim == 2 else a)(warp(X[..., i:i + 3], x, y)) for i in range(0, X.shape[-1], 3)], -1); return im, r(f, x, y), o, N
def _bords(E, Ea, ca, Eb, cb, ct, t):
    """bande du bord que montre une seule des deux voisines : on la ramène à la lumière du mélange. Sans cela, quand la lumière bascule entre les deux (f12b : le jour tombe), un liseré clair ou sombre de quelques pixels court le long du cadre."""
    h, w = Ea["rgb"].shape[:2]; gx, gy = grid(h, w); P = _pos(E, ct)[0]; R = []
    for q, c in ((Ea["rgb"], ca), (Eb["rgb"], cb)): mx, my, _ = motion(P, ct, c, h, w); x, y = (gx + mx).astype(np.float32), (gy + my).astype(np.float32); R.append((warp(q.astype(np.float32), x, y), (x > 0) & (y > 0) & (x < w - 1) & (y < h - 1)))
    (A, ia), (Z, iz) = R; deux = cv2.erode((ia & iz).astype(np.uint8), _ell(2)).astype(np.float32)[..., None]; G = lambda q: cv2.GaussianBlur(q, (0, 0), w / 80.); mel = G((A * (1 - t) + Z * t) * deux); o = E["rgb"]
    for X, seul in ((A, ia & ~iz), (Z, iz & ~ia)):
        if not seul.any(): continue
        r = np.clip((mel + 1e-6) / (G(X * deux) + 1e-6), .01, 100.); k = seul & (G(deux.repeat(3, 2))[..., 0] > 1e-3)
        if not k.any() or np.abs(np.log(np.maximum(r[k].mean(-1), 1e-6))).max() < .04: continue
        m = cv2.blur(cv2.dilate(k.astype(np.float32), _ell(5)), (5, 5))[..., None]; o = o * (1 - m) + X * r * m
    E["rgb"] = np.maximum(o, 0).astype(np.float32); return E
def milieu(Ea, ca, Eb, cb, ct, t=.5, it=8, seuil=(.035, .10), detail=False):
    if _m.BANDE and not detail: from milieu_bande import mixte; return mixte(Ea, ca, Eb, cb, ct, t, **(_m.BANDE if isinstance(_m.BANDE, dict) else {}))      # silhouettes un peu floues devant un décor rayé : voir tools/milieu_bande.py
    E = _milieu(Ea, ca, Eb, cb, ct, t, it, seuil, detail); return E if detail or not _m.LUMIERE else _bords(E, Ea, ca, Eb, cb, ct, t)      # la reprise du bord ne sert qu'aux plans dont la lumière change (milieu.LUMIERE = True dans leur finition) ; ailleurs elle peut se tromper sur un objet qui entre (f15 : trous du dossier blanchis)
def _milieu(Ea, ca, Eb, cb, ct, t, it, seuil, detail, E0=None):
    E = dict(E0) if E0 is not None else _net(Ea, ca, Eb, cb, ct, t, it); h, w = E["rgb"].shape[:2]; gx, gy = grid(h, w); s = w / 1600.
    if not detail and max((desordre(motion(_pos(q, c)[0], c, ct, h, w)[2])[0] > seuil[0]).mean() for q, c in ((Ea, ca), (Eb, cb))) < .003: return E      # aucun bord flou : rien à reprendre
    a, fa, oa, N = _souple(Ea, ca, ct, h, w, gx, gy, it); b, fb, ob, _ = _souple(Eb, cb, ct, h, w, gx, gy, it); wa, wb = oa * (1 - t), ob * t; S = (a * wa[..., None] + b * wb[..., None]) / (wa + wb)[..., None]
    f = cv2.GaussianBlur(cv2.dilate(np.maximum(fa, fb), _ell(7 * s)), (0, 0), 3 * s + .5); k = np.clip((f - seuil[0]) / (seuil[1] - seuil[0]), 0, 1)[..., None]; i = 0
    for q, n in N: u = S[..., i:i + n]; v = E[q] if E[q].ndim == 3 else E[q][..., None]; o = (v * (1 - k) + u * k).astype(np.float32); o = np.maximum(o, 0) if q in ("rgb", "alpha") else o; E[q] = o[..., 0] if n == 1 else o; i += n
    if detail: E["k"] = k[..., 0]
    return E
