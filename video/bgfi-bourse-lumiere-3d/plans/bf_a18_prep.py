"""Préparation du plan bf_a18 (une fois) : venv/bin/python plans/bf_a18_prep.py [plage] [foret] → lib/bf_a18/
  plage : plage_c.png (albédo) et plage_h.png (hauteur, 16 bits) : sable CC0 recousu sans répétition (aerial_sand, aerial_beach_01 et 02, Rob Tuytel, Poly Haven), laisse de mer, pas des deux promeneurs
  foret : foret.npz, une table par sorte de plante : x, y, z, échelle, échelle en hauteur, angle, n° de modèle"""
import os, sys, math
import numpy as np, cv2
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import bf_a18_commun as K
from scipy.ndimage import gaussian_filter
f4 = np.float32; D = K.DON; TEX = K.RACINE + "/lib/texture/"; os.makedirs(D, exist_ok=True); X0, X1, VB, VH, M, H_MAX = K.Y0_P, K.Y1_P, K.VB, K.VH, K.M_P, K.H_MAX
W, H = int(round((X1 - X0) / M)), int(round((VH - VB) / M))
def bruit(L, g, w=W, h=H, m=M): s = max(1, int(L / m / 6)); r = np.random.default_rng(g).normal(size=(h // s + 3, w // s + 3)).astype(f4); r = gaussian_filter(r, L / m / s * .42); r = cv2.resize(r, (w + 3 * s, h + 3 * s), interpolation=cv2.INTER_CUBIC)[:h, :w]; return (r - r.mean()) / r.std()
def pas_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lire(aid, cle, L): f = next(x for x in sorted(os.listdir(TEX + aid)) if cle in x); im = cv2.imread(TEX + aid + "/" + f, cv2.IMREAD_UNCHANGED).astype(f4); im = im if im.ndim == 2 else im[..., :3].mean(-1); im = im / (65535 if im.max() > 256 else 255); n = int(round(L / M)); return cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)
def recoudre(cartes, g, k=5, maille=7.0):
    """grandes plaques prises au hasard dans la photo, fondues le long de contours irréguliers : aucune répétition visible"""
    r = np.random.default_rng(g); n = cartes[0].shape[0]; P = np.stack([bruit(maille, 100 * g + i) for i in range(k)]); P = np.exp((P - P.max(0)) * 7); P /= P.sum(0); out = [np.zeros((H, W), f4) for _ in cartes]; yy, xx = np.mgrid[0:H, 0:W]
    for i in range(k):
        a, b, fx, fy, tr = r.integers(0, n), r.integers(0, n), r.random() < .5, r.random() < .5, r.random() < .5; u, v = (xx + a) % n, (yy + b) % n; u = n - 1 - u if fx else u; v = n - 1 - v if fy else v; u, v = (v, u) if tr else (u, v)
        for o, c in zip(out, cartes): o += P[i] * c[v, u]
    return out
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-7) ** (1 / 2.4) - .055)
def tamp(C, x, v, l, w, a, co):
    i, j = (x - X0) / M - .5, (v - VB) / M - .5; R = l / 2 / M + 1.5; i0, i1, j0, j1 = int(max(0, i - R)), int(min(W, i + R + 2)), int(max(0, j - R)), int(min(H, j + R + 2))
    if i1 <= i0 or j1 <= j0: return
    yy, xx = np.mgrid[j0:j1, i0:i1]; dx, dy = (xx - i) * M, (yy - j) * M; s, t = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); d = np.sqrt((s / (l / 2)) ** 2 + (t / (w / 2)) ** 2); k = np.clip((1 - d) * (w / 2) / M + .5, 0, 1).astype(f4)
    if C.ndim == 2: C[j0:j1, i0:i1] = np.maximum(C[j0:j1, i0:i1], k * co)
    else: q = C[j0:j1, i0:i1]; q[..., :3] = q[..., :3] * (1 - k[..., None]) + k[..., None] * np.asarray(co, f4); q[..., 3] = q[..., 3] * (1 - k) + k
def plage():
    x = X0 + (np.arange(W) + .5) * M; v = (VB + (np.arange(H) + .5) * M)[:, None] * np.ones((1, W)); n1, n4, n16, n45 = bruit(1.1, 1), bruit(4.2, 2), bruit(16, 3), bruit(45, 4)
    sec_l, sec_h = recoudre([lire("aerial_sand", "_diff_", 15.0), lire("aerial_sand", "_disp_", 15.0)], 1); rid_l, rid_h = recoudre([lire("aerial_beach_01", "_diff_", 30.0), lire("aerial_beach_01", "_disp_", 30.0)], 2, 4, 12.0); hum_l, hum_h = recoudre([lire("aerial_beach_02", "_diff_", 20.0), lire("aerial_beach_02", "_disp_", 20.0)], 3)
    norm = lambda a: a / gaussian_filter(a, 60); sec_l, rid_l, hum_l = norm(sec_l), norm(rid_l), norm(hum_l); sec_h, rid_h, hum_h = (a - gaussian_filter(a, 80) for a in (sec_h, rid_h, hum_h))
    foule = np.clip(pas_(v, 6.5, 10) * (.62 + .38 * n4) + .15 * n1, 0, 1); lum = sec_l ** .9 * foule + rid_l ** 1.5 * (1 - foule); hau = sec_h * .21 * foule + rid_h * .075 * (1 - foule); lim = 3.7 + .55 * n16 + .28 * n4 + .10 * n1; moui = pas_(lim - v, -.35, .55); lum = lum * (1 - moui) + hum_l ** .8 * moui; hau = hau * (1 - moui) + hum_h * .040 * moui
    A, A2, Hm = np.array((.530, .425, .285), f4), np.array((.485, .392, .270), f4), np.array((.300, .232, .148), f4); q = np.clip(.5 + .30 * n16 + .25 * n4, 0, 1)[..., None]; c = (A * (1 - q) + A2 * q) * (1 + .050 * n45 + .035 * n4)[..., None]; c = c * (1 - moui[..., None]) + Hm * (1 + .05 * n4)[..., None] * moui[..., None]
    for i in range(5): t = 3.7 + .6 * bruit(14, 40 + i) + .25 * bruit(3, 50 + i) - .55 * i; l = np.exp(-((v - t) / .05) ** 2) * pas_(bruit(6, 60 + i), -.2, .7); c = c * (1 - .30 * l[..., None]); hau = hau + .010 * l
    c = c * np.clip(lum, .5, 1.45)[..., None]; li = pas_(v + 1.0 * n4 + .5 * n1, K.PLAGE - .9, K.PLAGE + .9); hum = np.array((.060, .046, .026), f4) * (1 + .35 * bruit(.25, 9))[..., None]; herbe = np.array((.045, .085, .022), f4) * (1 + .30 * bruit(.2, 10))[..., None]; e = pas_(bruit(3.0, 11), -.3, .5)[..., None]; c = c * (1 - li[..., None]) + (hum * (1 - e) + herbe * e) * li[..., None]
    couche = np.zeros((H, W, 4), f4)
    def semer(n, centre, larg, amas, L, coul, g):
        q = np.random.default_rng(g); am = bruit(5.0, g + 1)[H // 2]; am2 = bruit(1.3, g + 2)[H // 2]; k = 0
        while k < n:
            i = q.integers(0, W, 4 * n); p = q.random(4 * n) < np.clip(.5 + amas * (am[i] * .7 + am2[i] * .5), 0, 1); i = i[p]
            for a in i[:n - k]: vv = centre[a] + q.normal(0, larg) * (1 + .5 * (q.random() < .2)); l = np.exp(q.uniform(math.log(L[0]), math.log(L[1]))); w = max(.018, l * q.uniform(.10, .45)); tamp(couche, X0 + (a + .5) * M, vv, l, w, q.random() * np.pi, np.array(coul[q.integers(len(coul))]) * q.uniform(.7, 1.25))
            k += len(i[:n - k])
    lm = (3.7 + .55 * n16 + .28 * n4)[H // 3]; semer(5600, lm + .45, .22, .55, (.06, .42), [(.050, .036, .018), (.085, .058, .026), (.035, .032, .016), (.16, .12, .07)], 70); semer(1500, lm + 2.6, .30, .75, (.05, .45), [(.10, .075, .045), (.24, .20, .15), (.06, .045, .025)], 74); semer(2600, np.full(W, K.PLAGE - .5), 1.3, .2, (.08, .22), [(.17, .095, .035), (.24, .15, .05), (.075, .055, .025), (.09, .11, .03)], 78)
    a = couche[..., 3:].clip(0, 1); c = c * (1 - a) + couche[..., :3] / np.maximum(couche[..., 3:], 1e-3) * a; hau = hau + .02 * a[..., 0]; emp = np.zeros((H, W), f4)
    def marche(P, g, creux=1.0, pas=.70, taille=.30):
        q = np.random.default_rng(g); P = np.array(P, float); t = np.linspace(0, len(P) - 1, 400); C = np.stack([gaussian_filter(np.interp(t, np.arange(len(P)), P[:, i]), 14, mode="nearest") for i in (0, 1)], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; k = 0; d = .2
        while d < s[-1]: p = np.array([np.interp(d, s, C[:, i]) for i in (0, 1)]); p2 = np.array([np.interp(min(d + .3, s[-1]), s, C[:, i]) for i in (0, 1)]); a = np.arctan2(*(p2 - p)[::-1]); co = (-1) ** k * .13 + q.normal(0, .025); tamp(emp, p[0] - np.sin(a) * co, p[1] + np.cos(a) * co, taille, taille * .43, a + (-1) ** k * .10, creux * q.uniform(.75, 1.1)); d += pas * q.uniform(.90, 1.12); k += 1
    ve = lambda x, y: float(K.vers_terre(x, y)); (xa, ya, *_), (xb, yb, *_) = K.GENS                                     # d'où ils viennent : du sentier, au nord, le long du sable sec
    marche([(ya + 34, 10.5), (ya + 27, 8.6), (ya + 17, 7.2), (ya + 8, 6.3), (ya + .3, ve(xa, ya) + .3)], 1); marche([(yb + 33, 11.2), (yb + 26, 9.4), (yb + 16, 7.9), (yb + 7, 6.9), (yb + .2, ve(xb, yb) + .3)], 2, .9, .48, .22); marche([(120, 7.4), (80, 6.6), (50, 7.6), (24, 6.0)], 5, .7); marche([(-150, 6.0), (-112, 6.8), (-90, 6.2), (-66, 7.3)], 6, .6)
    e1 = gaussian_filter(emp, .7); pist = np.clip(gaussian_filter(emp, 7) * 3.2, 0, 1); hau = hau - .055 * np.clip(e1, 0, 1) + .022 * np.clip(gaussian_filter(emp, 2.6) - e1 * .6, 0, 1); c = c * (1 - .45 * np.clip(e1, 0, 1) - .10 * pist * (1 + .5 * n1))[..., None]; hau = hau + .042 * n4 * pas_(v, 3, 7) + .055 * n16 * pas_(v, 4, 9); h16 = np.clip((hau + .16) / H_MAX, 0, 1); print("hauteur", hau.min(), hau.max(), "albédo sable sec", c[int(14 / M):int(17 / M)].reshape(-1, 3).mean(0))
    cv2.imwrite(D + "/plage_c.png", (srgb(c)[::-1, :, ::-1] * 255 + .5).astype(np.uint8)); cv2.imwrite(D + "/plage_h.png", (gaussian_filter(h16, .5)[::-1] * 65535).astype(np.uint16))
# ------------------------------------------------------------------ forêt
class Grille:
    """places déjà prises : recherche rapide des voisins"""
    def __init__(s, c=9.0): s.c, s.d, s.P = c, {}, []
    def libre(s, x, y, r, h, serre):
        i, j = int(x // s.c), int(y // s.c)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for x2, y2, r2, h2 in s.d.get((i + a, j + b), ()):
                    if (x - x2) ** 2 + (y - y2) ** 2 < ((r + r2) * (serre if abs(h - h2) < 4.2 else serre * .60)) ** 2: return False
        return True
    def pose(s, x, y, r, h): s.d.setdefault((int(x // s.c), int(y // s.c)), []).append((x, y, r, h)); s.P.append((x, y, r, h))
PENTE_OMBRE = math.tan(K.EL) - .021
def h_max(x, y): return 1.3 + PENTE_OMBRE * np.clip(x - K.lisiere(y), 0, None)               # la canopée monte vers l'intérieur : le premier soleil passe au-dessus d'elle et touche la plage
def couloir(x, y): xa, ya = K.GENS[0][:2]; return np.abs(y - (ya + .4 + (x - xa) * math.cos(K.AZ) / math.sin(K.AZ))) < 5.2      # le soleil qui éclaire les deux promeneurs
def foret():
    g = np.random.default_rng(18); G = Grille(); X_, Y_ = (4.0, 306.0), (-172.0, 128.0); T = {}; NG = len(K.GRANDS)
    def semis(nom, mod, n, e0, e1, dmin, dmax, serre, exc=.10, poids=None, plus=0.0, libre_max=None):
        L = T.setdefault(nom, []); p = None if poids is None else np.array(poids, float) / sum(poids); I = g.choice(len(mod), n, p=p); E = g.uniform(e0, e1, n); HH = g.uniform(.88, 1.14, n); X, Y, Q = g.uniform(*X_, n), g.uniform(*Y_, n), g.random(n); R0, H0 = np.array([m[2] for m in mod]), np.array([m[3] for m in mod]); r, h = R0[I] * E, H0[I] * E * HH; d = X - K.lisiere(Y)
        ok = (d > dmin) & (d < dmax) & (d - r * .75 > -.6) & (K.degage(X, Y) > r * .62 - .2) & (h < np.where(couloir(X, Y), .45 + .272 * np.clip(d, 0, None), h_max(X, Y) * np.where(Q < exc, 1.45, 1.0) + plus)) & ((X > 11.0) | (Y > K.QUAI_N + 1.5))
        for x, y, i, e, hh, a, b in zip(X[ok], Y[ok], I[ok], E[ok], HH[ok], r[ok], h[ok]):
            if G.libre(x, y, a, b, serre): G.pose(x, y, a, b); L.append((x, y, float(K.sol_z(x, y)) - .3 * e, e, e * hh, g.random() * math.tau, i))
    semis("geants", K.GEANTS, 210, .70, .95, 62, 400, 1.35, 0); semis("grands", K.GRANDS, 26000, .74, 1.0, 46, 400, .74, .014, [m[5] for m in K.GRANDS]); semis("grands", K.GRANDS, 40000, .50, .74, 24, 400, .70, .014, [m[5] for m in K.GRANDS]); semis("petits", K.PETITS, 45000, .55, 1.1, 8, 400, .66, .014); semis("buissons", K.BUISSONS, 16000, .6, 1.15, -.4, 26, .60, .03, plus=.1)
    # lisière serrée, puis plantes basses de la clairière et du bord des chemins
    L = T["buissons"]
    for rang, (pas, ec, d0, p_, e0, e1) in enumerate(((1.25, .35, .4, .90, .5, .95), (1.5, .6, 1.8, .85, .6, 1.05), (1.8, .8, 3.8, .75, .6, 1.1))):
        y = Y_[0]
        while y < Y_[1]:
            y += pas * g.uniform(.7, 1.3); i = g.integers(4); e = g.uniform(e0, e1); x = float(K.lisiere(y)) + d0 + g.normal(0, ec)
            dl = max(0.0, x - float(K.lisiere(y))); hm = (.45 + .26 * dl if couloir(x, y) else (.95 + .27 * dl) * g.uniform(.75, 1.45)); ez = min(e * g.uniform(.8, 1.15), hm / K.BUISSONS[i][3]); e = min(e, ez * 1.9)      # plantes basses au bord du sable : le soleil passe au-dessus et touche la plage
            if g.random() < p_ and K.degage(x, y) > .3 and (y > K.QUAI_N + 1.5) and e > .2: L.append((x, y, float(K.sol_z(x, y)) - .10, e, ez, g.random() * math.tau, i))
    for _ in range(900):
        x, y = g.uniform(2, 58), g.uniform(-25, 14); q = K.degage(x, y)
        if -13 < q < .6 and np.hypot((x - 27) / 3.0, y + 11.5) > 9.8 and np.hypot(x, y) > 8.5 and x > K.lisiere(y) and abs(x - K.chemin(y)) > 2.2 and g.random() < .5: e = g.uniform(.25, .6); L.append((x, y, float(K.sol_z(x, y)) - .1, e, e * g.uniform(.6, 1.0), g.random() * 6.28, g.integers(4)))
    # cocotiers penchés vers la mer, par petits groupes : leurs ombres traversent la plage
    C = []; y = Y_[0] + 6
    while y < Y_[1] - 4:
        n = g.integers(1, 4)
        for k in range(n):
            yy = y + g.normal(0, 3.2); x = float(K.lisiere(yy)) + g.uniform(-1.6, 6.5); e = g.uniform(.80, 1.12)
            if K.degage(x, yy) > .9 and yy > K.QUAI_N + 5 and not couloir(x, yy) and not (-26 < yy < 13) and all(np.hypot(x - c[0], yy - c[1]) > 2.6 for c in C): C.append((x, yy, float(K.sol_z(x, yy)) - .1, e, e * g.uniform(.9, 1.15), g.normal(0, .5), g.integers(4)))
        y += g.uniform(7, 19)
    T["cocotiers"] = C; E = []
    for _ in range(2600):
        x, y = g.uniform(20, 290), g.uniform(*Y_); e = g.uniform(.72, 1.0)
        if K.degage(x, y) > 1.5 and 14 * e < h_max(x, y) and not couloir(x, y) and G.libre(x, y, 2.2, 9.0, .50): G.pose(x, y, 2.4, 9.0); E.append((x, y, float(K.sol_z(x, y)), e, e * g.uniform(1.0, 1.4), g.random() * 6.28, g.integers(2)))
    T["elaeis"] = E[:230]; st = 3.3; x, y = np.meshgrid(np.arange(*X_, st), np.arange(*Y_, st)); x, y = x.ravel() + g.normal(0, .8, x.size), y.ravel() + g.normal(0, .8, x.size); d = x - K.lisiere(y); e = np.clip(h_max(x, y) / 9.0 * .62, .22, .85) * g.uniform(.75, 1.1, len(x)); k = (d > 5) & (~couloir(x, y) | (d > 16)) & (K.degage(x, y) > e * 1.7) & ((x > 11) | (y > K.QUAI_N + 1.5)); T["etage"] = np.c_[x, y, K.sol_z(x, y) - .3, e, e * g.uniform(.8, 1.15, len(x)), g.random(len(x)) * 6.28, g.integers(0, 4, len(x))][k]
    T = {k: np.asarray(v, np.float32).reshape(-1, 7) for k, v in T.items()}; np.savez(D + "/foret.npz", **T); print("plantes", {k: len(v) for k, v in T.items()})
    im = np.full((900, 930, 3), 235, np.uint8); S = 3.0; q = lambda x, y: (int((x + 12) * S), int((128 - y) * S))
    for k, c in (("etage", (170, 200, 170)), ("buissons", (120, 170, 60)), ("petits", (60, 140, 60)), ("grands", (40, 100, 30)), ("geants", (20, 40, 160)), ("elaeis", (160, 160, 20)), ("cocotiers", (0, 160, 220))):
        mod = dict(etage=K.PETITS, buissons=K.BUISSONS, petits=K.PETITS, grands=K.GRANDS, geants=K.GEANTS).get(k)
        for p in T[k]: cv2.circle(im, q(p[0], p[1]), max(1, int((mod[int(p[6])][2] if mod else 2.6) * p[3] * S)), c, -1 if k in ("cocotiers", "geants") else 1, cv2.LINE_AA)
    cv2.circle(im, q(0, 0), 8, (0, 0, 255), -1); [cv2.circle(im, q(a[0], a[1]), 4, (255, 0, 255), -1) for a in K.GENS]; cv2.imwrite(K.RACINE + "/epreuves/bf_a18_travail/foret.png", im)
# ------------------------------------------------------------------ sols peints : terre (clairière, sentier), quai, chaussée ; 1 pixel = PX m
def br(h, w, L, g, px): s = max(1, int(L / px / 6)); r = np.random.default_rng(g).normal(size=(h // s + 4, w // s + 4)).astype(f4); r = gaussian_filter(r, max(.6, L / px / s * .42)); r = cv2.resize(r, (w + 4 * s, h + 4 * s), interpolation=cv2.INTER_CUBIC)[:h, :w]; return (r - r.mean()) / r.std()
def ecrire(nom, c, ruo=None): cv2.imwrite(D + "/" + nom + "_c.png", (srgb(c)[..., ::-1] * 255 + .5).astype(np.uint8)); ruo is not None and cv2.imwrite(D + "/" + nom + "_r.png", (np.clip(ruo, 0, 1) * 255).astype(np.uint8))
def melange(c, k, coul): return c * (1 - k[..., None]) + np.asarray(coul, f4) * k[..., None]
def terre():
    """x de K.TX0 à K.TX1, y de K.Y1_P (haut) à K.Y0_P (bas), 8 cm"""
    px = .08; w, h = int((K.TX1 - K.TX0) / px), int((K.Y1_P - K.Y0_P) / px); x = K.TX0 + (np.arange(w) + .5) * px; y = K.Y1_P - (np.arange(h) + .5) * px; X, Y = np.meshgrid(x, y); n03, n1, n4, n15 = (br(h, w, L, i, px) for i, L in enumerate((.3, 1.0, 4.0, 15.0)))
    c = np.array((.050, .042, .023), f4) * (1 + .30 * n03 + .15 * n1)[..., None]; cl = np.hypot((X - K.CLAIRIERE[0]) / K.CLAIRIERE[2], (Y - K.CLAIRIERE[1]) / K.CLAIRIERE[3]); herbe = 1 - pas_(cl + .05 * n4, .86, 1.06); he = np.array((.070, .098, .034), f4) * (1 + .16 * n03 + .13 * n1 + .12 * n4)[..., None]; he = melange(he, pas_(n4 + .5 * n1, .9, 1.7) * .7, (.21, .165, .10)); c = c * (1 - herbe[..., None]) + he * herbe[..., None]
    sable = 1 - pas_(X - K.lisiere(Y) + .9 * n4 + .4 * n1, .2, 2.4); c = melange(c, sable * .8, (.36, .29, .19))
    d = np.abs(X - K.chemin(Y)); k = (1 - pas_(d + .16 * n1 + .10 * n4, .95, 1.45)) * pas_(Y, K.QUAI_N - 6, K.QUAI_N + 1) * (1 - pas_(Y, -18, -15)); orn = np.exp(-((d - .62) / .20) ** 2); c = melange(c, k * .85, (.150, .112, .070)); c = c * (1 + .16 * orn * k)[..., None]
    r = np.hypot((X - 27) / 3.0, Y + 11.5); g_ = (1 - pas_(r + .2 * n1 + .25 * n4, 8.2, 9.6)); c = melange(c, g_ * .85, (.30, .265, .205))
    s = np.clip(X - K.QUAI_X, 0, None); d = np.abs(Y - K.route(s)[..., 1]); acc = (1 - pas_(d + .30 * n1 + .25 * n4, 4.2, 6.2)) * (X > K.QUAI_X - 1); c = melange(c, acc * .9, (.23, .150, .085)); ecrire("terre", np.clip(c * (1 + .05 * n15)[..., None], .004, .8))
def quai():
    """x de K.QX0 à K.QX1, y de K.QUAI_N (haut) à K.QY0 (bas), 4 cm : dalles de béton, joints, traces, ligne jaune usée"""
    px = .04; w, h = int((K.QX1 - K.QX0) / px), int((K.QUAI_N - K.QY0) / px); X, Y = np.meshgrid(K.QX0 + (np.arange(w) + .5) * px, (np.arange(h) + .5) * px); r = np.random.default_rng(4); n02, n1, n5, n18 = (br(h, w, L, 20 + i, px) for i, L in enumerate((.16, 1.0, 5.0, 18.0)))      # Y : distance au bord nord
    c = np.array((.335, .325, .300), f4) * (1 + .055 * n02 + .05 * n1 + .07 * n5 + .05 * n18)[..., None]; DX, DY = 6.0, 5.5; i, j = (X // DX).astype(int), (Y // DY).astype(int); t = r.normal(1, .075, (64, 64)); c = c * t[i % 64, j % 64][..., None]; dj = np.minimum(np.minimum(X % DX, DX - X % DX), np.minimum(Y % DY, DY - Y % DY)); c = c * (1 - .62 * np.exp(-(dj / .022) ** 2) - .16 * np.exp(-(dj / .16) ** 2) * (1 + .5 * n1))[..., None]
    for _ in range(26): xa, ya, L, a = r.uniform(K.QX0, K.QX1), r.uniform(5, h * px), r.uniform(8, 40), r.normal(0, .10); u, v = (X - xa) * math.cos(a) + (Y - ya) * math.sin(a), -(X - xa) * math.sin(a) + (Y - ya) * math.cos(a) + .0012 * (X - xa) ** 2 * r.normal(); q = np.exp(-(np.minimum(np.abs(v - .85), np.abs(v + .85)) / .13) ** 4) * pas_(u, -L / 2, -L / 2 + 3) * (1 - pas_(u, L / 2 - 3, L / 2)); c = c * (1 - .20 * q * np.clip(.7 + .3 * n1, 0, 1))[..., None]
    for _ in range(60): xa, ya, R = r.uniform(K.QX0, K.QX1), r.uniform(2, h * px), r.uniform(.15, .9); q = 1 - pas_(np.hypot(X - xa, (Y - ya) * r.uniform(.8, 1.4)) + .12 * n1 * R, R * .5, R * 1.1); c = c * (1 - r.uniform(.12, .42) * q)[..., None]
    us = np.clip(.62 + .30 * n02 + .30 * n1 * .6, 0, 1); lj = (np.abs(Y - 1.30) < .13) * us; c = melange(c, lj * .9, (.60, .38, .035)); c = melange(c, ((Y < .32) * np.clip(.75 + .2 * n1, 0, 1)) * .7, (.40, .385, .35))
    for yb in (3.6, 9.2): c = c * (1 - .72 * np.exp(-(np.abs(Y - yb) / .055) ** 4) - .14 * np.exp(-((Y - yb) / .30) ** 2))[..., None]                                 # rails du portique, noyés dans le béton
    vo = (np.abs(np.abs(Y - (K.QUAI_N - float(K.route(0.)[1]))) - 3.6) < .07) * us * (X < K.QUAI_X + 1); c = melange(c, vo * .75, (.62, .62, .60)); ecrire("quai", np.clip(c, .004, .85))
def chaussee():
    """abscisse 0 à K.ROUTE_S (gauche à droite), travers de -(ROUTE_L/2) à + (bas en haut), 4 cm"""
    px = .04; w, h = int(K.ROUTE_S / px), int(K.ROUTE_L / px); X, Y = np.meshgrid((np.arange(w) + .5) * px, (np.arange(h) + .5) * px - K.ROUTE_L / 2); r = np.random.default_rng(5); n02, n1, n5 = (br(h, w, L, 30 + i, px) for i, L in enumerate((.12, 1.0, 5.0))); c = np.array((.088, .086, .084), f4) * (1 + .10 * n02 + .08 * n1 + .08 * n5)[..., None]
    for y in (-2.7, -.95, .95, 2.7): c = c * (1 - .13 * np.exp(-((Y - y) / .28) ** 2))[..., None]
    for _ in range(9): xa, ya, a, b = r.uniform(0, K.ROUTE_S), r.uniform(-3, 3), r.uniform(.6, 2.6), r.uniform(.4, 1.1); q = (np.abs(X - xa) < a) & (np.abs(Y - ya) < b); c = np.where(q[..., None], c * .62, c)
    us = np.clip(.60 + .35 * n02 + .25 * n1, 0, 1); c = melange(c, ((np.abs(Y) < .06) & (X % 9 < 3.6)) * us * .85, (.60, .60, .57)); c = melange(c, (np.abs(np.abs(Y) - 3.25) < .055) * us * .8, (.60, .60, .57)); bo = pas_(np.abs(Y) + .10 * n1, 3.42, 3.62); c = melange(c, bo * .85, (.22, .150, .09)); ecrire("chaussee", np.clip(c, .004, .8))
if __name__ == "__main__":
    for n in sys.argv[1:] or ["plage", "foret", "terre", "quai", "chaussee"]: globals()[n]()
