"""retouche_n5.py <dossier des images finies> <dossier de sortie> [a-b] : trois retouches du plan n5 sur les images finies, calées par la caméra du plan (n5_commun.py), sans calcul 3D.
  sillage : les ondes derrière la première pirogue étaient trop régulières et ne faiblissaient pas ; elles s'éteignent avec la distance, le grain de l'eau voisine prend leur place
  pont    : le tablier et les piles du pont de droite se perdaient dans la nappe d'or ; ils se découpent en sombre d'une rive à l'autre
  bancs   : le liseré brun des bancs de sable, de largeur constante, s'adoucit
Remettre les images d'origine dans le premier dossier avant de relancer : la retouche ne s'applique qu'une fois."""
import math, os, sys
from concurrent.futures import ProcessPoolExecutor
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + "/../plans"]
import numpy as np, cv2
import n5_commun as K
from finish import cam_rays

W, H, Y0 = 1920, 804, 138
f4 = np.float32
lis = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
g_ = lambda a, s: cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT)

def proj(P, f):
    M = K.matrice(f); q = (np.atleast_2d(P) - M[:3, 3]) @ M[:3, :3]; fx = K.FOC / 36 * W; return np.stack([W / 2 + fx * q[:, 0] / -q[:, 2], H / 2 - fx * q[:, 1] / -q[:, 2]], -1)

_c = {}
def garde(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]

def bruit():
    """taches douces, valeurs 0 à 1, qui se répètent sans raccord"""
    r = np.random.default_rng(7).random((256, 256)).astype(f4); a = cv2.GaussianBlur(np.tile(r, (3, 3)), (0, 0), 2.2)[256:512, 256:512]; o = np.argsort(np.argsort(a.ravel())); return (o / (a.size - 1)).reshape(a.shape).astype(f4)

def rive():
    """distance signée au bord des bancs de sable (m), positive sur le sable ; grille « fleuve » quatre fois plus fine autour des bancs"""
    x0, x1, y0, y1, p = K.GRILLES["fleuve"]; F = cv2.imread(K.DON + "/fond.png", 0).astype(f4)
    j0, j1, i0, i1 = int((-60 - x0) / p), int((760 - x0) / p), int((y1 - 1120) / p), int((y1 + 120) / p); C = cv2.GaussianBlur(cv2.resize(F[i0:i1, j0:j1], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), (0, 0), 2)
    d = lambda m: cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) * p / 4; m = C > 236; return (d(m) - d(~m)).astype(f4), x0 + j0 * p, y1 - i0 * p, p / 4

def sillage(I, X, Y, f):
    g, x, y, c, v = K.bateaux(f)[0]; fx, fy = math.sin(c), math.cos(c); a = -((X - x) * fx + (Y - y) * fy) - 4; b = (X - x) * fy - (Y - y) * fx; m = lis(a, -1, 3) * (1 - lis(np.abs(b) - .40 * np.maximum(a, 0), 2, 9))
    if m.max() < .01: return I
    ys, xs = np.nonzero(m > .003); u0, u1, v0, v1 = max(0, xs.min() - 60), min(W, xs.max() + 60), max(0, ys.min() - 60), H
    J, a, b, m = I[v0:v1, u0:u1], a[v0:v1, u0:u1], b[v0:v1, u0:u1], m[v0:v1, u0:u1]; r = np.abs(b) / np.maximum(.354 * a, .5)
    bras = np.maximum(lis(r, .55, .82), .8 * (np.abs(b) < 1.5 + .02 * a)); ga, gi = np.exp(-np.maximum(a - 18, 0) / 66), np.exp(-np.maximum(a - 7, 0) / 17)
    N = garde("bruit", bruit); t1 = cv2.remap(N, ((a * 1.0) % 255).astype(f4), ((b * 1.6 + 40) % 255).astype(f4), cv2.INTER_LINEAR); g = (gi + (ga - gi) * bras) * (1 - (1 - (.25 + .95 * t1)) * lis(a, 14, 40)); g = np.clip(g_(g.astype(f4), 1.5), 0, 1)
    # l'eau voisine, prise 175 m plus à droite dans le paysage (hors du sillage) : même distance, même grain, et elle avance avec la scène ; ses stries fortes sont bridées
    P = np.stack([X[v0:v1, u0:u1].ravel() + K.DR[0] * 175, Y[v0:v1, u0:u1].ravel() + K.DR[1] * 175, np.full(J.shape[0] * J.shape[1], K.EAU)], -1); q = proj(P, f).astype(f4); mx, my = q[:, 0].reshape(a.shape) - .5, q[:, 1].reshape(a.shape) - .5
    S = I[v0:v1]; hi = S - g_(S, 6); tex = cv2.remap(hi, mx.astype(f4), (my - v0).astype(f4), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); am = np.abs(tex).max(-1, keepdims=True); tex = tex / (1 + am / 9)
    ba = g_(J, 8); h = J - ba; neuf = ba + h * g[..., None] + .95 * tex * np.sqrt(np.maximum(1 - g ** 2, 0))[..., None]; O = I.copy(); O[v0:v1, u0:u1] = J + (neuf - J) * m[..., None]; return O

DEP, RIVE = 34.0, 432.0                                             # mètres depuis le bout de droite : avant et après, les arbres des rives passent devant le tablier
def couverture(f, z0, z1, y0, y1, x0, x1, S=8):
    """part de chaque pixel couverte par le tablier et par les piles du pont de droite"""
    a, b = (np.array(p, float) for p in K.PONTS[1]); d = b - a; L = np.hypot(*d); t = d / L; n = np.array([-t[1], t[0]]); h, w = (y1 - y0) * S, (x1 - x0) * S; T, Pi = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8)
    def poly(im, V): q = proj(np.array(V), f); cv2.fillConvexPoly(im, cv2.convexHull(np.round((q - [x0, y0]) * S * 16).astype(np.int32)), 255, cv2.LINE_8, 4)
    for s in np.arange(DEP, RIVE, 10.0): poly(T, [(*(a + t * u + n * k), z) for u in (s, min(s + 10.5, RIVE)) for k in (-4.75, 4.75) for z in (34.2, 37.4)])
    for u in np.arange(38 * .6 + 38, RIVE - 8, 38): poly(Pi, [(*(a + t * (u + e) + n * k), z) for e in (-1.0, 1.0) for k in (-2.4, 2.4) for z in (K.EAU, 34.4)])
    r = lambda im: cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(f4) / 255; return r(T), r(Pi)

def zone_pont(f):
    q = proj([(*K.PONTS[1][0], 36), (*K.PONTS[1][1], 36)], f); return int(q[:, 1].min()) - 22, int(q[:, 1].max()) + 26, int(q[:, 0].min()) - 24, int(q[:, 0].max()) + 24

def contraste(I, f):
    """de combien le tablier est déjà plus sombre que l'eau, près de la rive droite : suit la brume"""
    y0, y1, x0, x1 = zone_pont(f); T, _ = couverture(f, 0, 0, y0, y1, x0, x1); J = I[y0:y1, x0:x1].mean(-1); w = x1 - x0; m = np.zeros_like(T); m[:, int(w * .60):int(w * .80)] = 1; c = T > .55; v = cv2.dilate(T, np.ones((9, 1))) > .3; v &= ~(cv2.dilate(T, np.ones((5, 1))) > .05)
    return 1 - J[c & (m > 0)].mean() / J[v & (m > 0)].mean()

def pont(I, f, k):
    if k <= .003: return I
    y0, y1, x0, x1 = zone_pont(f); T, P = couverture(f, 0, 0, y0, y1, x0, x1); J = I[y0:y1, x0:x1]; lu = J.mean(-1); u = (np.arange(x1 - x0) + .5)[None] / (x1 - x0)
    # seulement sur l'eau claire : les rives et leurs arbres passent devant ; fondu à leur bord
    eau = lis(g_(cv2.erode(lu, np.ones((3, 1))), 1.2), 128, 158); eau = cv2.min(eau, lis(g_(lu, 3), 132, 160))
    s = np.maximum(T, .72 * P) * eau * k * (1 - .28 * u); O = I.copy(); O[y0:y1, x0:x1] = J * (1 - s[..., None] * np.array([1.06, 1.0, .94], f4)); return O

ARBRES = (870.0, 415.0)                                             # image 122 : pied gauche du bosquet qui cache le bout du banc de gauche
def arbres(f):
    """0 sur le bosquet, 1 ailleurs"""
    ra, o = cam_rays(K.cam(122), H, W); v = ra[int(ARBRES[1]), int(ARBRES[0])]; P = o + v * (K.EAU - o[2]) / v[2]; x, y = proj(P, f)[0]; xx, yy = np.mgrid[0:H, 0:W][::-1].astype(f4); return 1 - lis(xx, x - 12, x - 4) * (1 - lis(xx, x + 300, x + 320)) * (1 - lis(yy, y + 1, y + 7))

def bancs(I, X, Y, f):
    D, X0, Y1, p = garde("rive", rive); d = cv2.remap(D, ((X - X0) / p - .5).astype(f4), ((Y1 - Y) / p - .5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=-999) - 6
    m = (d > -60) & (d < 60)
    if m.sum() < 50: return I
    ys, xs = np.nonzero(m); v0, v1, u0, u1 = max(0, ys.min() - 40), min(H, ys.max() + 40), max(0, xs.min() - 40), min(W, xs.max() + 40); J, d = I[v0:v1, u0:u1], d[v0:v1, u0:u1]
    N = garde("bruit", bruit); n = cv2.remap(N, ((X[v0:v1, u0:u1] * .55) % 255).astype(f4), ((Y[v0:v1, u0:u1] * .55) % 255).astype(f4), cv2.INTER_LINEAR); lu = J.mean(-1); clair = lis(g_(lu, 1.5), 84, 104)
    def moy(w, s=9): w = w.astype(f4)[..., None]; q = g_(np.concatenate([J * w, w], -1), s); return q[..., :3] / np.maximum(q[..., 3:], 1e-3), np.minimum(q[..., 3] * 6, 1)
    (A, wa), (E, we) = moy((d > 19) & (d < 400) & (clair > .5)), moy((d < -5) & (d > -40) & (clair > .5)); s = lis(d + 9 * (n - .5), -4, 12)[..., None]; ba = g_(J, 1.1); neuf = E + (A - E) * s + (J - ba)
    q = lis(d, -9, -3) * (1 - lis(d, 15, 25)) * wa * we * clair * (.80 + .20 * n) * arbres(f)[v0:v1, u0:u1]; O = I.copy(); O[v0:v1, u0:u1] = J + (neuf - J) * np.clip(q, 0, 1)[..., None]; return O

def une(a):
    e, s, f, k = a; cv2.setNumThreads(1); im = cv2.imread("%s/fini_%04d.png" % (e, f)); I = im[Y0:Y0 + H].astype(f4); ra, o = cam_rays(K.cam(f), H, W); t = (K.EAU - o[2]) / np.minimum(ra[..., 2], -1e-3); t = np.where(ra[..., 2] < -.02, t, 1e6); X, Y = o[0] + ra[..., 0] * t, o[1] + ra[..., 1] * t
    I = bancs(pont(sillage(I, X, Y, f), f, k), X, Y, f); im[Y0:Y0 + H] = np.clip(np.round(I), 0, 255).astype(np.uint8); q = "%s/fini_%04d.png" % (s, f); cv2.imwrite(q + ".tmp.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 4]); os.replace(q + ".tmp.png", q); return f

if __name__ == "__main__":
    e, s = sys.argv[1:3]; a, b = map(int, (sys.argv[3] if len(sys.argv) > 3 else "42-%d" % K.LAST).split("-")); os.makedirs(s, exist_ok=True); L = list(range(a, b + 1)) if len(sys.argv) < 5 else [int(x) for x in sys.argv[4].split(",")]
    ech = list(range(44, K.LAST + 1, 6)); lire = lambda f: cv2.imread("%s/fini_%04d.png" % (e, f))[Y0:Y0 + H].astype(f4); C = np.array([contraste(lire(f), f) for f in ech]); fin = np.median(C[-4:]); kk = np.clip(np.interp(L, ech, np.convolve(np.pad(C, 1, "edge"), [.25, .5, .25], "valid")) / fin, 0, 1.1) * .165 * lis(np.array(L, float), 44, 60)
    print("contraste du tablier, images", dict(zip(ech, C.round(3))))
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 2))) as X: n = list(X.map(une, [(e, s, f, float(k)) for f, k in zip(L, kk)]))
    print(len(n), "images retouchées")
