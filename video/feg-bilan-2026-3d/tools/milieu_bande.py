"""milieu_bande.py : images sautées, variante pour les plans où une silhouette un peu floue passe devant un décor net et rayé (lattes, montants, feuillage). milieu_flou étire alors le décor avec la silhouette : les lattes ondulent autour des têtes, trois images sur quatre.
Ici : calcul net partout, puis, dans une bande étroite collée au bord de l'objet proche, l'image des deux voisines déplacée D'UN BLOC avec cet objet (rien n'est étiré) ; les zones largement floues (premier plan) gardent le calcul de milieu_flou.
Se met en marche plan par plan : import milieu as _mil; _mil.BANDE = True   dans la finition du plan."""
import numpy as np, cv2
from milieu import net, _pos, _pile
from reproj import motion, project, grid, warp
def _ell(r): r = max(1, int(round(r))); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
def _proche(m, z, r, marge=3):
    """de proche en proche, chaque pixel prend le déplacement de l'objet le plus proche de la caméra dans un rayon de r pixels ; prolongé de « marge » pixels pour que la limite de la bande ne mélange pas deux déplacements. Rend aussi la distance (0 : rien de plus proche autour)"""
    h, w = z.shape; best = z.copy(); out = m.copy(); d = np.zeros(z.shape, np.uint8)
    for i in range(1, r + marge + 1):
        b0, o0 = best, out; best, out = best.copy(), out.copy()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if i % 2 else ()):
            T = np.float32([[1, 0, dx], [0, 1, dy]]); q = cv2.warpAffine(b0, T, (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); k = q < best * .985
            if i > r: k &= (d == 0) | (d == i)
            if not k.any(): continue
            v = cv2.warpAffine(o0, T, (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); best[k] = q[k]; out[k] = v[k]; d[k & (d == 0)] = i
    return out, d
def bande(E, Eu, cu, Ev, cv_, ct, t, r=4, px=.6, doux=1.0):
    """E : calcul net (milieu.net) ; rend une copie dont les bords suivent d'un bloc l'objet proche"""
    E = dict(E); h, w = E["rgb"].shape[:2]; gx, gy = grid(h, w); P, _ = _pos(E, ct); z = project(P, ct, h, w)[2].astype(np.float32)
    a, b = motion(P, ct, cu, h, w), motion(P, ct, cv_, h, w); m = np.stack([a[0], a[1], b[0], b[1]], -1).astype(np.float32); n, di = _proche(m, z, r)
    D = np.maximum(np.hypot(m[..., 0] - n[..., 0], m[..., 1] - n[..., 1]), np.hypot(m[..., 2] - n[..., 2], m[..., 3] - n[..., 3])); d = ((D > px) & (di > 0) & (di <= r)).astype(np.uint8); d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, _ell(2)); d = d | (cv2.dilate(d, _ell(3)) & (di == 0).astype(np.uint8)); k = cv2.GaussianBlur(cv2.dilate(d, _ell(1)).astype(np.float32), (0, 0), doux)
    def vu(Es, cs, dx, dy, zs): Q, _ = _pos(Es, cs); zq = project(Q, cs, h, w)[2].astype(np.float32); return np.abs(cv2.remap(zq, (gx + dx).astype(np.float32), (gy + dy).astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE) - zs) < .02 * np.abs(zs)
    seul = cv2.dilate((vu(Eu, cu, m[..., 0], m[..., 1], a[2]) ^ vu(Ev, cv_, m[..., 2], m[..., 3], b[2])).astype(np.uint8), _ell(2)) > 0      # points isolés là où une seule voisine montre le fond : médiane, sur ces seuls pixels
    n = cv2.blur(n, (3, 3)); X, N = _pile(Eu); Y, _ = _pile(Ev); V = lambda S, x, y: np.concatenate([(lambda q: q[..., None] if q.ndim == 2 else q)(warp(S[..., i:i + 3], x.astype(np.float32), y.astype(np.float32))) for i in range(0, S.shape[-1], 3)], -1)
    xu, yu, xv, yv = gx + n[..., 0], gy + n[..., 1], gx + n[..., 2], gy + n[..., 3]; o = lambda x, y: ((x > -.5) & (y > -.5) & (x < w - .5) & (y < h - .5)).astype(np.float32) + 1e-3; wu, wv = o(xu, yu) * (1 - t), o(xv, yv) * t; S = (V(X, xu, yu) * wu[..., None] + V(Y, xv, yv) * wv[..., None]) / (wu + wv)[..., None]; i = 0
    for q, nn in N: u = S[..., i:i + nn]; v = E[q] if E[q].ndim == 3 else E[q][..., None]; e = (v * (1 - k[..., None]) + u * k[..., None]).astype(np.float32); e = np.maximum(e, 0) if q in ("rgb", "alpha") else e; E[q] = e[..., 0] if nn == 1 else e; i += nn
    c = np.ascontiguousarray(E["rgb"]); md = cv2.medianBlur(c, 5); lum = lambda q: np.log(q.mean(-1) + .01); trou = seul & (k < .9) & (np.abs(lum(c) - lum(md)) > .25); E["rgb"] = np.where(trou[..., None], md, c); return E
def mixte(Eu, cu, Ev, cv_, ct, t, r=4, px=.6, doux=1.0, bas=.38, haut=.52, pres=0., rayon=30):
    """pres > 0 : la bande ne sert qu'autour des silhouettes proches (distance < pres x le 5e centile de l'image), sur « rayon » pixels ; ailleurs (feuillage, micros, objets fins) c'est l'ancien calcul, plus lisse"""
    import milieu_flou as MF
    B = net(Eu, cu, Ev, cv_, ct, t); h, w = B["rgb"].shape[:2]; z = project(_pos(B, ct)[0], ct, h, w)[2].astype(np.float32); f = MF.desordre(z)[0]; g = cv2.GaussianBlur(cv2.dilate(np.clip((f - bas) / (haut - bas), 0, 1).astype(np.float32), _ell(4)), (0, 0), 2.5); C = bande(B, Eu, cu, Ev, cv_, ct, t, r, px, doux)
    if pres:
        v = z[(z > .05) & (z < 1e3)]; n = (z < pres * np.quantile(v, .05)) & (z > .05); n = cv2.morphologyEx(n.astype(np.uint8), cv2.MORPH_OPEN, _ell(3)); loin = cv2.distanceTransform(1 - n, cv2.DIST_L2, 5); dans = cv2.distanceTransform(n, cv2.DIST_L2, 5); zone = np.clip((rayon - loin) / 8, 0, 1) * np.clip((9 - dans) / 4, 0, 1); g = np.maximum(g, 1 - zone).astype(np.float32)
    if g.max() < .01: return C
    A = MF._milieu(Eu, cu, Ev, cv_, ct, t, 8, (.035, .10), False, B)
    for q in ("rgb", "alpha", "normal", "diffuse color"):
        if C.get(q) is not None: k = g[..., None] if C[q].ndim == 3 else g; C[q] = (C[q] * (1 - k) + A[q] * k).astype(np.float32)
    return C
