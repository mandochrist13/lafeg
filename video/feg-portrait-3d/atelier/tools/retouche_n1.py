"""retouche_n1.py <dossier d'origine> <dossier de sortie> [images a-b,c…] — corrections de n1 sur les images finies (les images brutes n'existent plus). À appliquer UNE fois.
  1. jambage() : images 1 à 53, l'intérieur droit de l'arche était noir et se lisait comme un trou ; il reçoit sa propre pierre (lib/n1/passage_coul.png), projetée par la caméra, au ton des claveaux voisins, plus sombre vers la porte.
  2. ombre()   : images 41 à 96 (dose douce de 41 à 55), dans l'ombre des contreforts, le bas restait bleu et le haut rose, séparés par la limite crénelée du soleil ; la marche devient un dégradé jusqu'à la porte et sur le flanc du contrefort (la muraille est un plan : l'endroit est exact).
  3. coin()    : images paires 24 à 36, éclat blanc dans le coin haut droit, une image sur deux ; la pierre des voisines le remplace.
(Les deux petits oiseaux des images 45 à 62 restent : les effacer sur une partie seulement des images les ferait clignoter. Le fil orange sur l'arête droite de l'arche reste aussi : c'est le jambage, qui fait face au soleil.)"""
import sys, os; sys.dont_write_bytecode = True
H_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H_ + "/plans", H_ + "/tools"]
import json, numpy as np, cv2, n1_commun as G
cv2.setNumThreads(1); f32 = np.float32; W, H, Y0 = 1920, 804, 138
SRC, DST = sys.argv[1], sys.argv[2]; FACT = None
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
    if f > 53: return im
    m, Q = dedans_arche(p, d); y, z = Q[..., 1], Q[..., 2]; a = G.ZS - G.ZP; s = np.where(z >= G.ZS, a + G.R * np.arctan2(z - G.ZS, -Q[..., 0]), a + np.pi * G.R + (G.ZS - z))
    h = p + ((0 - p[1]) / d[..., 1])[..., None] * d; bord = np.where(h[..., 2] > 4.95, np.hypot(h[..., 0], h[..., 2] - 4.95), np.abs(h[..., 0]))      # où le rayon coupe le plan de la porte : au-delà de son bord réel (2,19 m de l'axe), c'est le mur
    r = m & (bord > 2.19) & (h[..., 0] > 0); w = flou(r, .8) * (1 - doux((f - 46) / 8)); tex = cv2.remap(T, (s * PX).astype(f32), ((y + 1.2) * PX).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) / TM
    e = arche(P); cl = (P[..., 0] > .4) & (e > .06) & (e < .34) & (P[..., 2] > 1) & (P[..., 2] < G.pchip(NIVEAU, f) - .5)
    if cl.sum() < 200: return im
    ton = np.median(im[cl], 0); prof = np.clip((y + 1.2) / 1.2, 0, 1); k = .60 * (1 - .80 * prof ** .9); pose = flou(tex * ton * k[..., None], 1.1 if f < 30 else .8) + grain(f, 1.5); return im * (1 - w[..., None]) + pose * w[..., None]
def contreforts(p, d, m1=.08, m2=.09, m3=.10, n=9):
    """pixels où un contrefort passe devant la muraille : le rayon traverse son volume (face à 1,35 m du mur, glacis qui remonte vers le mur)"""
    o = np.zeros(d.shape[:2], bool)
    for k in np.linspace(0, 1, n):
        t = (G.YW - G.CF_P * k - p[1]) / d[..., 1]; x = np.abs(p[0] + t * d[..., 0]); z = p[2] + t * d[..., 2]; o |= (x > G.CF_X - m1) & (x < G.CF_X + G.CF_L + m2) & (z < G.CF_Z[1] + (G.CF_Z[0] - G.CF_Z[1]) * k + m3)
    return o
clair = lambda im: flou(im @ np.array([.0722, .7152, .2126], f32), 1.2)
def au_dessus(x, z, f): return z - G.pchip(NIVEAU, f) - marches(x - .010 * (f - 40), f)      # hauteur au-dessus de la limite du soleil
def facteurs():
    """teinte du bas divisée par celle du haut, de part et d'autre de la limite du soleil, dans l'ombre de chaque contrefort : mesurée sur les images 50 à 96, puis lissée dans le temps (sinon elle varie de 1 à 2 % d'une image à l'autre). Gardée dans tools/retouche_n1_ombre.json"""
    q = H_ + "/tools/retouche_n1_ombre.json"
    if os.path.exists(q): return {int(k): np.array(v) for k, v in json.load(open(q)).items()}
    F = list(range(50, 97)); R = np.full((len(F), 2, 3), np.nan)
    for i, f in enumerate(F):
        im = lire(f); p, d = rayons(f); P = mur(p, d); x, z = P[..., 0], P[..., 2]; v = au_dessus(x, z, f); L = clair(im); libre = ~contreforts(p, d)
        for c, (x0, x1) in enumerate(((-5.36, -2.52), (7.72, 14))):
            zone = libre & (x > x0) & (x < x1) & (z > .35) & (z < 6.9) & (L < 112); h_, b_ = zone & (v > .12) & (v < .55), zone & (v < -.12) & (v > -.55)
            if h_.sum() >= 80 and b_.sum() >= 80: R[i, c] = np.median(im[b_], 0) / np.median(im[h_], 0)
    S = np.ones_like(R)
    for c in (0, 1):
        ok = ~np.isnan(R[:, c, 0])
        if ok.any():
            for i in range(len(F)): k = np.exp(-.5 * ((np.array(F)[ok] - F[i]) / 3.5) ** 2) + 1e-12; S[i, c] = (R[ok, c] * k[:, None]).sum(0) / k.sum()
    json.dump({f: S[i].round(5).tolist() for i, f in enumerate(F)}, open(q, "w")); return {f: S[i] for i, f in enumerate(F)}
def ombre(im, p, d, P, f, haut=2.6):
    dose = float(doux((f - 40) / 16.0))
    if dose <= 0: return im
    global FACT; FACT = FACT or facteurs(); r = FACT[max(f, 50)]; x, z = P[..., 0], P[..., 2]; o = doux((128 - clair(im)) / 34 + .5); v = au_dessus(x, z, f); e = arche(P); libre = ~contreforts(p, d, .0, .02, .04, 25); hors = e > np.where(z > G.ZS, G.ANN + .03, 0.); out = im.copy()      # jusqu'à la porte, sans toucher les claveaux
    t = (-G.CF_X - p[0]) / d[..., 0]; Q = p + t[..., None] * d; prof = (G.YW - Q[..., 1]) / G.CF_P; flanc = (t > 0) & (prof > 0) & (prof < 1) & (Q[..., 2] > .3) & (Q[..., 2] < G.CF_Z[0] + (G.CF_Z[1] - G.CF_Z[0]) * (1 - prof))      # flanc intérieur du contrefort gauche : la hauteur de l'ombre s'y trouve en suivant le rayon du soleil jusqu'au mur
    k = (G.YW - Q[..., 1]) / G.SOLEIL[1]; vf = au_dessus(Q[..., 0] + k * G.SOLEIL[0], Q[..., 2] + k * G.SOLEIL[2], f); bas = (z > .35) & (z < 6.9)
    for zone, v_, rr in ((libre & (x > -5.42) & (x < 0) & hors & bas & ~flanc, v, r[0]), (flanc, vf, r[0]), (libre & (x > 7.6) & (x < 14) & bas, v, r[1])):
        w = (1 - doux(v_ / haut)) * flou(doux(v_ / .11 + .5), .8) * o * flou(zone, .7) * dose; out *= 1 + (np.asarray(rr, f32) - 1) * w[..., None]
    return out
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
    ent = cv2.imread(f"{SRC}/fini_{f:04d}.png"); p, d = rayons(f); P = mur(p, d); im = ent[Y0:Y0 + H].astype(f32); im = coin(im, f); im = jambage(im, p, d, P, f); im = ombre(im, p, d, P, f); ent[Y0:Y0 + H] = np.clip(im + .5, 0, 255).astype(np.uint8); cv2.imwrite(f"{DST}/fini_{f:04d}.png", ent); print("n1", f, flush=True)
