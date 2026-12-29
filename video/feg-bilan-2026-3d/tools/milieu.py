"""milieu.py : image sautée d'un rendu, recalculée à partir de ses deux voisines (toutes les couches : couleur, normales, couleur propre, position). Même méthode que reproj.middle, pour n couches à la fois.
   E = milieu(Ea, cam_a, Eb, cam_b, cam_t, t=.5)      Ea, Eb : dictionnaires de finish.read_exr (ou de suivi.relit)"""
import numpy as np, cv2
from finish import cam_rays
from reproj import motion, warp, grid, SIG_R
LOIN = 60000.0
LUMIERE = False           # posé à True par la finition d'un plan dont la lumière change d'une image à l'autre (f12b : trois jours passent) : le bord d'un objet, que montre une seule voisine, est ramené à la lumière du mélange
BANDE = False             # posé à True par la finition d'un plan où une silhouette un peu floue passe devant des lattes ou des montants nets (f03, f17, f19) : tools/milieu_bande.py
POIDS = None              # fonction (wa, wb, t) -> (wa, wb), posée par la finition d'un plan : zones où l'on mélange les deux voisines au lieu de choisir la plus proche
def _pos(E, cam):
    P = E["pos"]; h, w = P.shape[:2]; ciel = np.abs(P).sum(-1) < 1e-6
    if ciel.any(): d, o = cam_rays(cam, h, w); d = d / np.linalg.norm(d, axis=-1, keepdims=True); P = np.where(ciel[..., None], o + d * LOIN, P)
    return P.astype(np.float32), ciel
def _pile(E):
    L, N = [E["rgb"]], [("rgb", 3)]; L.append(np.asarray(E["alpha"], np.float32)[..., None]); N.append(("alpha", 1))
    for k in ("normal", "diffuse color"):
        if E.get(k) is not None: L.append(E[k]); N.append((k, 3))
    return np.concatenate(L, -1).astype(np.float32), N
def _voir(X, x, y): return np.concatenate([(lambda q: q[..., None] if q.ndim == 2 else q)(warp(X[..., i:i + 3], x, y)) for i in range(0, X.shape[-1], 3)], -1)
def net(Ea, ca, Eb, cb, ct, t=.5, it=8):
    h, w = Ea["pos"].shape[:2]; gx, gy = grid(h, w); K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    def extreme(m, near):
        z = m[..., 2]; e = (cv2.erode if near else cv2.dilate)(z, K); out = m[..., :2].copy(); best = np.full(z.shape, 1e9, np.float32)
        for dy in range(-4, 5, 2):
            for dx in range(-4, 5, 2):
                if dx * dx + dy * dy > 20: continue
                q = cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); d = np.abs(q[..., 2] - e); k = d < best; best[k] = d[k]; out[k] = q[..., :2][k]
        return out
    def fetch(E, cam):
        P, ciel = _pos(E, cam); X, N = _pile(E); mx, my, z = motion(P, cam, ct, h, w); m = np.stack([mx, my, z], -1).astype(np.float32); bx = by = bz = br = bc = None
        q = np.stack([z, np.roll(z, -1, 0), np.roll(z, -1, 1), np.roll(z, (-1, -1), (0, 1))]); saut = (q.max(0) - q.min(0)) > .012 * q.min(0)
        for v0 in (m[..., :2], extreme(m, True), extreme(m, False)):
            x, y = gx - v0[..., 0], gy - v0[..., 1]
            for _ in range(it): v = warp(m, x, y, False); x, y = gx - v[..., 0], gy - v[..., 1]
            v = warp(m, x, y, False); r = np.hypot(x + v[..., 0] - gx, y + v[..., 1] - gy); zz = v[..., 2]; cc = saut[np.clip(np.floor(y), 0, h - 1).astype(int), np.clip(np.floor(x), 0, w - 1).astype(int)]
            if br is None: bx, by, bz, br, bc = x.astype(np.float32), y.astype(np.float32), zz, r, cc; continue
            ok_n, ok_b = (r < .4) & ~cc, (br < .4) & ~bc; k = np.where(ok_n & ok_b, zz < bz * .995, np.where(ok_n != ok_b, ok_n, r < br)); bx[k], by[k], bz[k], br[k], bc[k] = x[k], y[k], zz[k], r[k], cc[k]
        x, y = bx, by; ok = np.exp(-(br / SIG_R) ** 2) * ((x > -.5) & (y > -.5) & (x < w - .5) & (y < h - .5)); nn = lambda q: cv2.remap(q, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        dehors = np.maximum.reduce([-x, x - (w - 1), -y, y - (h - 1), np.zeros_like(x)]); return _voir(X, x, y), nn(P), nn(ciel.astype(np.uint8)) > 0, bz, ok, bc, N, dehors
    a, Pa, ca_, za, ka, sa, N, da = fetch(Ea, ca); b, Pb, cb_, zb, kb, sb, _, db = fetch(Eb, cb)
    near = np.clip((zb - za) / np.maximum(.03 * np.minimum(za, zb), 1e-4), -1, 1) * np.minimum(1, 4 * np.minimum(ka, kb)); near = np.where(sa != sb, 0, near)
    wa = (ka * np.where(sa & ~sb, .02, 1) + 1e-3) * (1 - t) * (1 + .95 * near); wb = (kb * np.where(sb & ~sa, .02, 1) + 1e-3) * t * (1 - .95 * near); wa, wb = (wa, wb) if POIDS is None else POIDS(wa, wb, t); X = (a * wa[..., None] + b * wb[..., None]) / (wa + wb)[..., None]
    if LUMIERE:
        fa = wa / (wa + wb); d = np.clip(np.where(fa > 1 - t, (fa - (1 - t)) / t, (1 - t - fa) / (1 - t)), 0, 1)[..., None].astype(np.float32); deux = cv2.erode(((ka > .5) & (kb > .5) & (d[..., 0] < .3)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)[..., None]
        G = lambda q: cv2.GaussianBlur(q.astype(np.float32), (0, 0), w / 130.); A3, B3 = a[..., :3], b[..., :3]; mel = G((A3 * (1 - t) + B3 * t) * deux) + 1e-6; ra, rb = (np.clip(mel / (G(q * deux) + 1e-6), .01, 100.) for q in (A3, B3)); ra, rb = (np.where(G(deux.repeat(3, 2)) > 1e-3, r, 1) for r in (ra, rb))
        X[..., :3] = X[..., :3] * (1 - d) + d * (A3 * ra * wa[..., None] + B3 * rb * wb[..., None]) / (wa + wb)[..., None]
    c = np.clip(np.maximum(ka, kb) * 2 - .1, 0, 1).astype(np.float32)
    if (c < .5).any():
        G = lambda q: np.concatenate([(lambda u: u[..., None] if u.ndim == 2 else u)(cv2.GaussianBlur(q[..., i:i + 3], (0, 0), 1.1)) for i in range(0, q.shape[-1], 3)], -1) if q.ndim == 3 else cv2.GaussianBlur(q, (0, 0), 1.1); g = G(c); f = G(X.astype(np.float32) * c[..., None]) / np.maximum(g, 1e-3)[..., None]
        vide = np.clip(1 - g / .05, 0, 1)[..., None]; f = f * (1 - vide) + np.where((da <= db)[..., None], a, b) * vide                  # coin que ni l'une ni l'autre voisine ne montre : on prolonge le bord de la plus proche (avant : noir)
        X = X * c[..., None] + f * (1 - c[..., None])
    qui = wa >= wb; P = np.where(qui[..., None], Pa, Pb); ciel = np.where(qui, ca_, cb_); E = {"pos": np.where(ciel[..., None], 0, P).astype(np.float32)}; i = 0
    for k, n in N: E[k] = X[..., i:i + n].astype(np.float32); E[k] = E[k][..., 0] if n == 1 else E[k]; i += n
    return E
def milieu(*a, **k):
    """calcul d'origine (net) + reprise des bords flous : voir milieu_flou.py"""
    from milieu_flou import milieu as f
    return f(*a, **k)
