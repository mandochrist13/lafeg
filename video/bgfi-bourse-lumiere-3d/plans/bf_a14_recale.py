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
def trait(im, alpha, n=3):
    """après recalage, un bord entre deux objets du décor (bureau clair sur vide noir) est choisi pixel par pixel et fait des marches : on le lisse LE LONG du trait, là seulement où il est net et contrasté, et loin des bords de la couverture"""
    pas = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1)); l = np.log(im.mean(-1) + f4(.004)); b = cv2.GaussianBlur(l, (0, 0), .9); gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0), cv2.Sobel(b, cv2.CV_32F, 0, 1); q = lambda a: cv2.GaussianBlur(a, (0, 0), 1.8); xx, yy, xy = q(gx * gx), q(gy * gy), q(gx * gy); u3 = np.ones((3, 3), np.uint8)
    coh = np.sqrt((xx - yy) ** 2 + 4 * xy * xy) / (xx + yy + 1e-7); k = (pas(cv2.dilate(l, u3) - cv2.erode(l, u3), .7, 1.5) * pas(coh, .80, .93) * (cv2.erode(alpha, u3) > .98)).astype(f4); k = cv2.GaussianBlur(k, (0, 0), .7)
    if k.max() <= .01: return im
    th = .5 * np.arctan2(2 * xy, xx - yy); tx, ty = -np.sin(th), np.cos(th); X, Y = R.grid(*alpha.shape); acc, pw = 0, 0
    for i in range(-n, n + 1): p = float(np.exp(-(i / (.75 * n)) ** 2)); acc = acc + f4(p) * cv2.remap(im, (X + i * tx).astype(f4), (Y + i * ty).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); pw += p
    return im + (acc / f4(pw) - im) * k[..., None]
def _marge(x, y, S):
    """1 dans la clé, 0 sur son bord : là où une clé s'arrête, l'autre prend le relais en fondu (3 % de la largeur), sinon une couture se voit sur les reflets"""
    H, W = S["alpha"].shape; q = np.clip(np.minimum(np.minimum(x, y), np.minimum(W - 1 - x, H - 1 - y)) / (.03 * W), 0, 1); return q * q * (3 - 2 * q) + 1e-3
def cle(L, alpha, pos, cam, pose=None, plus=None):
    """L : {nom: (h, w, 3)} ; plus : autres images à recaler sans dépassement (normales, couleur mate)"""
    h, w = alpha.shape; P, miss = R.fill_pos({"rgb": np.empty((h, w, 3), f4), "alpha": alpha, "pos": _depuis(pos, None) if pose is None else np.where((np.abs(pos).sum(-1) > 1e-4)[..., None], _depuis(pos / np.maximum(alpha, 1e-3)[..., None], pose) * np.maximum(alpha, 1e-3)[..., None], 0)}, _dans(cam, pose)); L, alpha = lisser(L, alpha); return dict(L=L, alpha=alpha, P=P.astype(f4), cam=_dans(cam, pose), plus=plus or {})
def _cartes(S, cam_t, h, w, it=6):
    """où lire la clé S (qui peut être plus large que l'image voulue) pour chaque pixel de l'image (h, w)"""
    H, W = S["alpha"].shape; gx, gy = R.grid(h, w); ox, oy = gx + f4((W - w) / 2), gy + f4((H - h) / 2); pose_ = (lambda v: v) if (H, W) == (h, w) else (lambda v: cv2.remap(v, ox, oy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)); Q = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)); x0, y0, _ = R.project(S["P"], S["cam"], H, W); x1, y1, z = R.project(S["P"], cam_t, h, w); mx, my = x1 - x0, y1 - y0; m = np.stack([mx, my, z], -1).astype(f4); q = np.stack([z, np.roll(z, -1, 0), np.roll(z, -1, 1), np.roll(z, (-1, -1), (0, 1))]); saut = (q.max(0) - q.min(0)) > .012 * q.min(0); B = None
    e_, d_ = cv2.erode(z, Q), cv2.dilate(z, Q); I_ = np.flatnonzero((d_ - e_) > .006 * e_); iy, ix = np.divmod(I_, W); fm = m.reshape(-1, 3)      # seulement près des bords d'objets : ailleurs le premier départ converge déjà
    def extreme(near):
        e = (e_ if near else d_).ravel()[I_]; out = m[..., :2].copy(); s_ = out.reshape(-1, 2); b = s_[I_]; best = np.full(len(I_), 1e9, f4)
        for dy in range(-4, 5, 2):
            for dx in range(-4, 5, 2):
                if dx * dx + dy * dy > 20: continue
                v = fm[np.clip(iy - dy, 0, H - 1) * W + np.clip(ix - dx, 0, W - 1)]; d = np.abs(v[:, 2] - e); k = d < best; best[k] = d[k]; b[k] = v[k, :2]
        s_[I_] = b; return out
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
def _voisin(c):
    """pour chaque pixel, le pixel valable (couverture >= .5) le plus proche"""
    v = (c >= .5).astype(np.uint8); _, la = cv2.distanceTransformWithLabels(1 - v, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); n = np.flatnonzero(v); t = np.zeros(int(la.max()) + 1, np.int64); t[la.ravel()[n]] = n; return t[la]
def _boucher(q, c, pp=None):
    """petits trous : moyenne des voisins valables ; pp (décor fixe) : plus loin que la portée de cette moyenne, le voisin valable le plus proche, pour ne jamais laisser voir au travers"""
    g = lambda a: cv2.GaussianBlur(a, (0, 0), 1.1); k = c if q.ndim == 2 else c[..., None]; f = g(q * k); n = g(c.astype(f4)); f = f / np.maximum(n if q.ndim == 2 else n[..., None], 1e-3)
    if pp is not None: m = n < .05; f[m] = q.reshape((-1,) + q.shape[2:])[pp[m]]
    return q * k + f * (1 - k)
def entre(I, J, u, cam_t, pose_t, h, w):
    ct = _dans(cam_t, pose_t)
    if J is None or J is I or u <= 1e-4: xa, ya, za, ka, ca = _cartes(I, ct, h, w); A = _prend(I, xa, ya); c = np.clip(ka * 2 - .1, 0, 1).astype(f4); D = A
    elif u >= 1 - 1e-4: return entre(J, None, 0, cam_t, pose_t, h, w)
    else:
        xa, ya, za, ka, ca = _cartes(I, ct, h, w); xb, yb, zb, kb, cb = _cartes(J, ct, h, w); A, B = _prend(I, xa, ya), _prend(J, xb, yb); near = np.clip((zb - za) / np.maximum(.03 * np.minimum(za, zb), 1e-4), -1, 1) * np.minimum(1, 4 * np.minimum(ka, kb)); near = np.where(ca != cb, 0, near)
        wa = (ka * np.where(ca & ~cb, .02, 1) * _marge(xa, ya, I) + 1e-4) * (1 - u) * (1 + .95 * near); wb = (kb * np.where(cb & ~ca, .02, 1) * _marge(xb, yb, J) + 1e-4) * u * (1 - .95 * near); wa = (wa / (wa + wb)).astype(f4)
        # une surface cachée dans une clé (l'appui de la fenêtre derrière le bras) y laisse un vide ; l'autre clé, elle, l'a vue : là où les deux ne sont pas d'accord sur plus de deux pixels, la clé pleine l'emporte
        q = ((np.abs(A["__a"] - B["__a"]) > .5) & (np.minimum(ka, kb) > .6)).astype(np.uint8)      # et seulement si les deux clés voient ce point (pas hors de leur cadre)
        if q.any(): q = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((5, 5), np.uint8)).astype(f4), (0, 0), .7); wa = wa * (1 - q) + q * (A["__a"] > B["__a"]).astype(f4)
        D = {n: (q * (wa if q.ndim == 2 else wa[..., None]) + B[n] * (1 - (wa if q.ndim == 2 else wa[..., None]))) if n != "__p" else np.where((wa >= .5)[..., None], q, B[n]) for n, q in A.items()}; c = np.clip(np.maximum(ka, kb) * 2 - .1, 0, 1).astype(f4)
    if (c < .5).any(): pp = _voisin(c) if pose_t is None and (c >= .5).any() else None; D = {n: q if n == "__p" else _boucher(q, c, pp) for n, q in D.items()}
    return {"L": {n: D[n] for n in I["L"]}, "alpha": np.clip(D["__a"], 0, 1), "P": D["__p"], "plus": {n: D["+" + n] for n in I["plus"]}}
