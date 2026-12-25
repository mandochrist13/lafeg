"""retouche_n1.py <dossier d'origine> <dossier de sortie> [images a-b,c…] — corrections de n1 sur les images finies (les images brutes n'existent plus). À appliquer UNE fois.
  1. jambage() : images 1 à 48, l'intérieur droit de l'arche était noir et se lisait comme un trou ; il reçoit sa propre pierre (lib/n1/passage_coul.png), projetée par la caméra, au ton des claveaux voisins, plus sombre vers la porte.
  2. ombre()   : images 50 à 96, dans l'ombre des contreforts, le bas restait bleu et le haut rose, séparés par la limite crénelée du soleil ; la marche devient un dégradé (la muraille est un plan : l'endroit est exact).
  3. lisere()  : images 20 à 96, fil orange de un à deux pixels sur l'arête droite de l'arche, sous la limite du soleil ; il prend la teinte de la pierre voisine.
  0. coin()    : images paires 24 à 36, éclat blanc dans le coin haut droit, une image sur deux ; la pierre des voisines le remplace.
(Les deux petits oiseaux des images 45 à 62 restent : les effacer sur une partie seulement des images les ferait clignoter.)"""
import sys, os; sys.dont_write_bytecode = True
H_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H_ + "/plans", H_ + "/tools"]
import numpy as np, cv2, n1_commun as G
cv2.setNumThreads(1); f32 = np.float32; W, H, Y0 = 1920, 804, 138
SRC, DST = sys.argv[1], sys.argv[2]
def doux(x): t = np.clip(x, 0, 1); return t * t * (3 - 2 * t)
def flou(x, s): return cv2.GaussianBlur(np.asarray(x, f32), (0, 0), s)
def lire(i): return cv2.imread(f"{SRC}/fini_{i:04d}.png")[Y0:Y0 + H].astype(f32)
im_ = lambda s_: 1 + 24 * s_
NIVEAU = [(1, 8.93), (im_(.30), 8.42), (im_(.95), 7.45), (45, 6.35), (66, 4.60), (82, 3.22), (91, 2.70), (96, 2.60)]
MARCHES = np.array([(-16, .20), (-13.2, -.22), (-11.6, .24), (-9.7, -.20), (-7.9, .17), (-5.5, .03), (-3.6, -.030), (-2.35, .034), (-.55, -.022), (.75, .030), (2.75, -.034), (4.1, .026), (5.6, -.20), (7.1, .22), (9.0, -.19), (10.5, .23), (12.4, -.21)], f32)
def marches(u, f):
    k = 1 + 3.6 * float(doux((f - 30) / 36.0)); c = lambda x, a: a * (k if abs(x) < 5.55 else 1.0); h = np.full(u.shape, c(*MARCHES[0]), f32)
    for a, b in zip(MARCHES, MARCHES[1:]): h = h + (c(*b) - c(*a)) * doux((u - b[0]) / .13 + .5)
    return h + .012 * np.sin(u * 2.3 + .4) + .006 * np.sin(u * 7.1)
def base(f):
    p, v, r = G.camera_a(f); p, v = np.array(p, float), np.array(v, float); z = p - v; z /= np.linalg.norm(z); x = np.cross([0, 0, 1.0], z); x /= np.linalg.norm(x); y = np.cross(z, x); c, s = np.cos(r), np.sin(r); return p, c * x + s * y, -s * x + c * y, z
def rayons(f): p, X, Y, Z = base(f); fx = G.FOCALE / 36.0; x, y = np.meshgrid(np.arange(W), np.arange(H)); a = ((x + .5) / W - .5) / fx; b = (H / 2 - (y + .5)) / W / fx; return p, a[..., None] * X + b[..., None] * Y - Z
def proj(P, f): p, X, Y, Z = base(f); q = np.asarray(P, float) - p; a, b, d = q @ X, q @ Y, -(q @ Z); fx = G.FOCALE / 36.0; return (a / d * fx + .5) * W - .5, H / 2 - b / d * fx * W - .5
def mur(p, d): t = (G.YW - p[1]) / d[..., 1]; return (p + t[..., None] * d).astype(f32)
def arche(P): return np.where(P[..., 2] > G.ZS, np.hypot(P[..., 0], P[..., 2] - G.ZS), np.abs(P[..., 0])) - G.R        # distance à l'arête de l'arche, sur la muraille (négative : dans l'ouverture)
def dedans_arche(p, d):
    """point touché dans l'épaisseur du mur : jambage droit (x = +R) puis cintre (cylindre d'axe y) → (masque, points)"""
    t0 = (G.YW - p[1]) / d[..., 1]; e = p + t0[..., None] * d; o = (np.abs(e[..., 0]) < G.R) & ((e[..., 2] < G.ZS) | (e[..., 0] ** 2 + (e[..., 2] - G.ZS) ** 2 < G.R ** 2)) & (e[..., 2] > G.ZP); t = (G.R - p[0]) / d[..., 0]; q = p + t[..., None] * d
    droit = o & (t > t0) & (q[..., 1] < 0) & (q[..., 2] < G.ZS) & (q[..., 2] > G.ZP); A = d[..., 0] ** 2 + d[..., 2] ** 2; oz = p[2] - G.ZS; B = p[0] * d[..., 0] + oz * d[..., 2]; C = p[0] ** 2 + oz ** 2 - G.R ** 2; tc = (-B + np.sqrt(np.maximum(B * B - A * C, 0))) / A; c = p + tc[..., None] * d
    cint = o & (tc > t0) & (c[..., 1] < 0) & (c[..., 2] >= G.ZS) & ~droit; Q = np.where(cint[..., None], c, q); return (droit | cint) & (Q[..., 0] > 0), Q
T = cv2.imread(H_ + "/lib/n1/passage_coul.png").astype(f32); TM = T.reshape(-1, 3).mean(0); PX = T.shape[1] / (2 * (G.ZS - G.ZP) + np.pi * G.R)
def grain(f, s=1.6): g = cv2.GaussianBlur(np.random.default_rng(f).normal(size=(H, W)).astype(f32), (0, 0), .7); return (g / g.std() * s)[..., None]
def jambage(im, p, d, P, f):
    if f > 48: return im
    m, Q = dedans_arche(p, d); y, z = Q[..., 1], Q[..., 2]; a = G.ZS - G.ZP; s = np.where(z >= G.ZS, a + G.R * np.arctan2(z - G.ZS, -Q[..., 0]), a + np.pi * G.R + (G.ZS - z)); L = flou(im.mean(-1), 1.5); r = m & (y > -1.195) & (y < -.30)
    w = flou(r, .9) * flou(doux((24 - L) / 10), .8) * (1 - doux((f - 40) / 8)); tex = cv2.remap(T, (s * PX).astype(f32), ((y + 1.2) * PX).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) / TM
    e = arche(P); cl = (P[..., 0] > .4) & (e > .06) & (e < .34) & (P[..., 2] > 1) & (P[..., 2] < G.pchip(NIVEAU, f) - .5)
    if cl.sum() < 200: return im
    ton = np.median(im[cl], 0); prof = np.clip((y + 1.2) / .90, 0, 1); k = .60 * (1 - .80 * prof ** .8); pose = flou(tex * ton * k[..., None], 1.1 if f < 30 else .8) + grain(f); return im * (1 - w[..., None]) + pose * w[..., None]
def contreforts(p, d):
    """pixels où un contrefort passe devant la muraille : le rayon traverse son volume (face à 1,35 m du mur, glacis qui remonte vers le mur)"""
    o = np.zeros(d.shape[:2], bool)
    for k in np.linspace(0, 1, 9):
        t = (G.YW - G.CF_P * k - p[1]) / d[..., 1]; x = np.abs(p[0] + t * d[..., 0]); z = p[2] + t * d[..., 2]; o |= (x > G.CF_X - .08) & (x < G.CF_X + G.CF_L + .09) & (z < G.CF_Z[1] + (G.CF_Z[0] - G.CF_Z[1]) * k + .10)
    return o
def ombre(im, p, d, P, f, haut=2.6):
    dose = float(doux((f - 49) / 7.0))
    if dose <= 0: return im
    x, z = P[..., 0], P[..., 2]; v = z - G.pchip(NIVEAU, f) - marches(x - .010 * (f - 40), f); L = flou(im @ np.array([.0722, .7152, .2126], f32), 1.2); o = doux((128 - L) / 34 + .5); m = flou(doux(v / .11 + .5), .8); out = im.copy(); libre = ~contreforts(p, d)
    for x0, x1 in ((-5.36, -2.52), (7.72, 14)):
        zone = libre & (x > x0) & (x < x1) & (z > .35) & (z < 6.9); h_, b_ = zone & (v > .12) & (v < .55) & (L < 112), zone & (v < -.12) & (v > -.55) & (L < 112)
        if h_.sum() < 80 or b_.sum() < 80: continue
        r = np.median(im[b_], 0) / np.median(im[h_], 0); w = (1 - doux(v / haut)) * m * o * flou(zone, 1.0) * dose; out *= 1 + (r - 1) * w[..., None]
    return out
def lisere(im, P, f):
    """le long de l'arête droite, sous la limite du soleil : la teinte et la clarté ne dépassent plus celles de la pierre voisine"""
    if f < 18: return im
    x, z = P[..., 0], P[..., 2]; e = arche(P); v = z - G.pchip(NIVEAU, f) - marches(x - .010 * (f - 40), f); px = max(.022, 1.9 * float(np.linalg.norm(base(f)[0] - np.array([G.R, G.YW, 2.5]))) / (G.FOCALE / 36.0 * W)); ar = flou((x > .3) & (np.abs(e) < px) & (z > .3), .7) * doux((-.10 - v) / .25)
    pi = ((x > .3) & (e > px * 2.2) & (e < px * 2.2 + .22)).astype(f32); vois = np.stack([cv2.boxFilter(im[..., c] * pi, -1, (31, 9), normalize=False) for c in range(3)], -1) / (cv2.boxFilter(pi, -1, (31, 9), normalize=False)[..., None] + 1e-3); ok = doux(cv2.boxFilter(pi, -1, (31, 9), normalize=False) / 12)
    rb = flou(im[..., 2] - im[..., 0], .5); rv = vois[..., 2] - vois[..., 0]; exc = doux((rb - rv - 6) / 16) * ar * ok; cible = vois * np.minimum(1, (im.mean(-1) / np.maximum(vois.mean(-1), 1)))[..., None] * .92; return im * (1 - exc[..., None]) + cible * exc[..., None]
def coin(im, f):
    """images paires 24 à 36 : le coin haut droit, absent des deux voisines au moment du calcul, était rempli de blanc ; il reprend la pierre de l'image suivante, puis de la précédente"""
    if f % 2 or not 24 <= f <= 36: return im
    x0, w, h, hc = 1680, 240, 170, 34; gr = lambda q: flou(cv2.cvtColor(np.clip(q, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY), 1.2); a = im[:h, x0:]
    def prend(g, dx, dy):
        b = lire(g); M = f32([[1, 0, x0 + dx], [0, 1, hc + dy]]); cc, M = cv2.findTransformECC(gr(a)[hc:, :w - 40], gr(b), M, cv2.MOTION_AFFINE, (3, 300, 1e-6), None, 5); M = M.copy(); M[:, 2] -= M[:, 1] * hc
        q = cv2.warpAffine(b, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); yy, xx = np.mgrid[0:h, 0:w].astype(f32); x, y = M[0, 0] * xx + M[0, 1] * yy + M[0, 2], M[1, 0] * xx + M[1, 1] * yy + M[1, 2]; return q, (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2)
    w1, d1 = prend(f + 1, -12, -7); w0, d0 = prend(f - 1, 12, 7); r = np.where(d1[..., None], w1, np.where(d0[..., None], w0, 0)); u = cv2.inpaint(np.clip(r, 0, 255).astype(np.uint8), (~(d1 | d0)).astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(f32); yy, xx = np.mgrid[0:h, 0:w].astype(f32); k = np.clip((62 - np.hypot(w - 1 - xx, yy)) / 16, 0, 1)[..., None]; out = im.copy(); out[:h, x0:] = a * (1 - k) + u * k; return out
os.makedirs(DST, exist_ok=True); L = []
for q in (sys.argv[3] if len(sys.argv) > 3 else "1-96").split(","): a, _, b = q.partition("-"); L += range(int(a), int(b or a) + 1)
if os.path.realpath(SRC) == os.path.realpath(DST): sys.exit("sortie = origine : refusé")
for f in L:
    ent = cv2.imread(f"{SRC}/fini_{f:04d}.png"); p, d = rayons(f); P = mur(p, d); im = ent[Y0:Y0 + H].astype(f32); im = coin(im, f); im = lisere(im, P, f); im = jambage(im, p, d, P, f); im = ombre(im, p, d, P, f); ent[Y0:Y0 + H] = np.clip(im + .5, 0, 255).astype(np.uint8); cv2.imwrite(f"{DST}/fini_{f:04d}.png", ent); print("n1", f, flush=True)
