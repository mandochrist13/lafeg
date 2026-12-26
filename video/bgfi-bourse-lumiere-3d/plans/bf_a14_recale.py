"""Recalage exact de couches calculées à quelques instants (« clés ») vers n'importe quel instant : même méthode que tools/reproj.py (middle), mais les cartes ne sont calculées qu'une fois pour toutes les couches,
et l'objet peut bouger : on lui passe sa pose (matrice 4x4 objet → monde) à la clé et à l'instant voulu.
    I = cle(couches, alpha, pos, cam, pose)                     # pose : None = décor fixe
    R = entre(I, J, u, cam_t, pose_t, h, w)                     # u : 0 = clé I, 1 = clé J ; R = {"L": {nom: rgb}, "alpha", "P" (dans le repère de l'objet)}"""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import reproj as R
f4 = np.float32
def _dans(cam, pose):
    """la caméra vue depuis l'objet"""
    return cam if pose is None else dict(cam, matrix=(np.linalg.inv(np.asarray(pose, float)) @ np.asarray(cam["matrix"], float)).tolist())
def _vers(P, pose): return P if pose is None else (P @ np.asarray(pose, f4)[:3, :3].T + np.asarray(pose, f4)[:3, 3])
def _depuis(P, pose): return P if pose is None else ((P - np.asarray(pose, f4)[:3, 3]) @ np.asarray(pose, f4)[:3, :3])
def lisser(L, alpha, n=5):
    """avec peu d'échantillons, la couverture des pixels de bord est bruitée (pointillés sur un ciel clair) : on la moyenne LE LONG du contour, jamais en travers ; couleurs et couverture ensemble"""
    b = cv2.GaussianBlur(alpha, (0, 0), 1.0); gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0), cv2.Sobel(b, cv2.CV_32F, 0, 1); q = lambda a: cv2.GaussianBlur(a, (0, 0), 2.2); xx, yy, xy = q(gx * gx), q(gy * gy), q(gx * gy); th = .5 * np.arctan2(2 * xy, xx - yy); tx, ty = -np.sin(th), np.cos(th); coh = np.sqrt((xx - yy) ** 2 + 4 * xy * xy) / (xx + yy + 1e-7)
    bord = cv2.dilate(((alpha > .01) & (alpha < .99)).astype(f4), np.ones((3, 3), np.uint8)); k = (np.clip((coh - .80) / .15, 0, 1) * bord).astype(f4)
    if k.max() <= 0: return L, alpha
    h, w = alpha.shape; X, Y = R.grid(h, w); m = np.dstack([alpha] + [L[c] for c in L]).astype(f4); acc, pw = 0, 0
    for s in range(-n, n + 1): p = float(np.exp(-(s / (.55 * n)) ** 2)); acc = acc + p * np.dstack([cv2.remap(m[..., i:i + 4], (X + s * tx).astype(f4), (Y + s * ty).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(h, w, -1) for i in range(0, m.shape[2], 4)]); pw += p
    m = m + (acc / pw - m) * k[..., None]; return {c: m[..., 1 + 3 * i:4 + 3 * i].copy() for i, c in enumerate(L)}, m[..., 0].copy()
def cle(L, alpha, pos, cam, pose=None, plus=None):
    """L : {nom: (h, w, 3)} ; plus : autres images à recaler sans dépassement (normales, couleur mate)"""
    h, w = alpha.shape; P, miss = R.fill_pos({"rgb": np.empty((h, w, 3), f4), "alpha": alpha, "pos": _depuis(pos, None) if pose is None else np.where((np.abs(pos).sum(-1) > 1e-4)[..., None], _depuis(pos / np.maximum(alpha, 1e-3)[..., None], pose) * np.maximum(alpha, 1e-3)[..., None], 0)}, _dans(cam, pose)); L, alpha = lisser(L, alpha); return dict(L=L, alpha=alpha, P=P.astype(f4), cam=_dans(cam, pose), plus=plus or {})
def _cartes(S, cam_t, h, w, it=6):
    """où lire la clé S (qui peut être plus large que l'image voulue) pour chaque pixel de l'image (h, w)"""
    H, W = S["alpha"].shape; gx, gy = R.grid(h, w); ox, oy = gx + f4((W - w) / 2), gy + f4((H - h) / 2); pose_ = (lambda v: v) if (H, W) == (h, w) else (lambda v: cv2.remap(v, ox, oy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)); Q = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)); x0, y0, _ = R.project(S["P"], S["cam"], H, W); x1, y1, z = R.project(S["P"], cam_t, h, w); mx, my = x1 - x0, y1 - y0; m = np.stack([mx, my, z], -1).astype(f4); q = np.stack([z, np.roll(z, -1, 0), np.roll(z, -1, 1), np.roll(z, (-1, -1), (0, 1))]); saut = (q.max(0) - q.min(0)) > .012 * q.min(0); B = None
    def extreme(near):
        e = (cv2.erode if near else cv2.dilate)(z, Q); out = m[..., :2].copy(); best = np.full(z.shape, 1e9, f4)
        for dy in range(-4, 5, 2):
            for dx in range(-4, 5, 2):
                if dx * dx + dy * dy > 20: continue
                k_ = cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); d = np.abs(k_[..., 2] - e); k = d < best; best[k] = d[k]; out[k] = k_[..., :2][k]
        return out
    for v0 in (m[..., :2], extreme(True), extreme(False)):
        v0 = pose_(np.ascontiguousarray(v0)); x, y = gx - v0[..., 0], gy - v0[..., 1]
        for _ in range(it): v = R.warp(m, x, y, False); x, y = gx - v[..., 0], gy - v[..., 1]
        v = R.warp(m, x, y, False); r = np.hypot(x + v[..., 0] - gx, y + v[..., 1] - gy); zz = v[..., 2]; cc = saut[np.clip(np.floor(y), 0, H - 1).astype(int), np.clip(np.floor(x), 0, W - 1).astype(int)]
        if B is None: B = [x.astype(f4), y.astype(f4), zz.copy(), r, cc]; continue
        ok_n, ok_b = (r < .4) & ~cc, (B[3] < .4) & ~B[4]; k = np.where(ok_n & ok_b, zz < B[2] * .995, np.where(ok_n != ok_b, ok_n, r < B[3]))
        for a, b in zip(B, (x, y, zz, r, cc)): a[k] = b[k]
    x, y, z, r, c = B; return x, y, z, np.exp(-(r / R.SIG_R) ** 2) * ((x > -.5) & (y > -.5) & (x < W - .5) & (y < H - .5)), c
def _prend(S, x, y):
    D = {n: R.warp(q, x, y) for n, q in S["L"].items()}; D["__a"] = R.warp(S["alpha"], x, y); D.update({"+" + n: cv2.remap(q, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for n, q in S["plus"].items()}); D["__p"] = cv2.remap(S["P"], x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); return D
def _boucher(q, c):
    g = lambda a: cv2.GaussianBlur(a, (0, 0), 1.1); c = c if q.ndim == 2 else c[..., None]; f = g(q * c); n = g(c.astype(f4)); f = f / np.maximum(n if q.ndim == 2 else n.reshape(q.shape[0], q.shape[1], 1), 1e-3); return q * c + f * (1 - c)
def entre(I, J, u, cam_t, pose_t, h, w):
    ct = _dans(cam_t, pose_t)
    if J is None or J is I or u <= 1e-4: xa, ya, za, ka, ca = _cartes(I, ct, h, w); A = _prend(I, xa, ya); c = np.clip(ka * 2 - .1, 0, 1).astype(f4); D = A
    elif u >= 1 - 1e-4: return entre(J, None, 0, cam_t, pose_t, h, w)
    else:
        xa, ya, za, ka, ca = _cartes(I, ct, h, w); xb, yb, zb, kb, cb = _cartes(J, ct, h, w); A, B = _prend(I, xa, ya), _prend(J, xb, yb); near = np.clip((zb - za) / np.maximum(.03 * np.minimum(za, zb), 1e-4), -1, 1) * np.minimum(1, 4 * np.minimum(ka, kb)); near = np.where(ca != cb, 0, near)
        wa = (ka * np.where(ca & ~cb, .02, 1) + 1e-3) * (1 - u) * (1 + .95 * near); wb = (kb * np.where(cb & ~ca, .02, 1) + 1e-3) * u * (1 - .95 * near); wa = (wa / (wa + wb)).astype(f4); D = {n: (q * (wa if q.ndim == 2 else wa[..., None]) + B[n] * (1 - (wa if q.ndim == 2 else wa[..., None]))) if n != "__p" else np.where((wa >= .5)[..., None], q, B[n]) for n, q in A.items()}; c = np.clip(np.maximum(ka, kb) * 2 - .1, 0, 1).astype(f4)
    if (c < .5).any(): D = {n: q if n == "__p" else _boucher(q, c) for n, q in D.items()}
    return {"L": {n: D[n] for n in I["L"]}, "alpha": np.clip(D["__a"], 0, 1), "P": D["__p"], "plus": {n: D["+" + n] for n in I["plus"]}}
