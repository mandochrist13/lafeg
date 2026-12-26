"""bf_a08_textures.py : l'émail du transmetteur d'ordres (A08), calculé une fois : venv/bin/python plans/bf_a08_textures.py [email verre] → lib/bf/a08_email.png (couleur), a08_relief.png (R relief, V fêlures, B salissures), a08_traces.png (doigts, poussière du verre)
Cadran de rayon RT mm au bord de l'image. Angles en degrés depuis le haut, sens horaire."""
import os, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import bf_commun as K
OUT = K.LIB + "/bf"; os.makedirs(OUT, exist_ok=True); QUOI = sys.argv[1:] or ["email", "verre"]
RT, S, SS = 122., 3072, 2; n = S * SS; px = n / (2 * RT)                          # demi-côté (mm), taille finale, suréchantillonnage, pixels par mm
R1, R2, A0, A1, CAPA, CAPC, YC = 66., 107., 2.6, 73.5, 16.5, 14.5, -41.          # secteurs : rayons, angles ; hauteurs des capitales (mm) ; ligne de COURTAGE
def bruit(s, g, sy=None):
    q = cv2.resize(np.random.default_rng(g).normal(size=(S // 4, S // 4)).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC) if s >= 6 else np.random.default_rng(g).normal(size=(S, S)).astype(np.float32); b = cv2.GaussianBlur(q, (0, 0), s, sigmaY=sy or s); return (b - b.mean()) / b.std()
def verre():
    """traces de chiffon, un pouce, poussière"""
    g = np.random.default_rng(18)
    do = cv2.resize(cv2.imread(K.LIB + "/ambientcg/Fingerprints002/Fingerprints002_2K-JPG_Color.jpg", 0), (S, S)).astype(np.float32) / 255; arc = np.zeros((S, S), np.float32)
    for _ in range(70): r0 = g.uniform(500, 2600); cv2.ellipse(arc, (int(g.uniform(-.2, 1.2) * S), int(g.uniform(-.2, 1.2) * S)), (int(r0), int(r0 * g.uniform(.7, 1.))), 0, 0, 360, float(g.uniform(.1, 1)), int(g.integers(2, 22)), cv2.LINE_AA)
    arc = cv2.GaussianBlur(arc, (0, 0), 5); pou = np.zeros((S, S), np.float32)
    for _ in range(1500): cv2.circle(pou, (int(g.integers(0, S * 16)), int(g.integers(0, S * 16))), int(16 * (.6 + g.exponential(.7))), float(g.uniform(.2, 1) ** 2), -1, cv2.LINE_AA, 4)
    for _ in range(46): a = g.uniform(0, 6.3); q = np.cumsum(np.c_[np.cos(a + np.cumsum(g.normal(0, .22, 16))), np.sin(a + np.cumsum(g.normal(0, .22, 16)))] * g.uniform(3, 9), 0) + g.uniform(0, S, 2); cv2.polylines(pou, [np.round(q * 16).astype(np.int32)], False, float(g.uniform(.2, .5)), 1, cv2.LINE_AA, 4)
    gras = np.clip(.25 * arc + .20 * np.clip(.4 + .5 * bruit(170, 21), 0, 1) + .75 * np.clip(do - .25, 0, 1) * np.clip(bruit(230, 22) - .2, 0, 1), 0, 1)
    cv2.imwrite(OUT + "/a08_traces.png", (np.clip(np.stack([gras, cv2.GaussianBlur(pou, (0, 0), .7), 0 * pou], -1), 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
if "verre" in QUOI: verre()
if "email" not in QUOI: sys.exit()
y, x = np.mgrid[0:n, 0:n].astype(np.float32); X, Y = (x + .5) / px - RT, RT - (y + .5) / px; R = np.hypot(X, Y); A = np.degrees(np.arctan2(X, Y)); del x, y
st = lambda d, e=.09: np.clip(.5 - d / e, 0, 1)                                      # d < 0 dedans, bord net
def coin(d1, d2, r): return np.minimum(np.maximum(d1 + r, d2 + r), 0) + np.hypot(np.maximum(d1 + r, 0), np.maximum(d2 + r, 0)) - r
def secteur(a0, a1, r1, r2, rc=2.2): dr = np.maximum(r1 - R, R - r2); da = np.maximum((a0 - A), (A - a1)) * math.pi / 180 * np.maximum(R, 1); return coin(dr, da, rc)
def lettres(txt, cap, police, air, courbe=None, centre=(0., 0.), kern={}):
    """texte en masque ; courbe : (rayon du milieu des lettres, angle du centre) : chaque lettre garde sa forme, tournée autour du centre du cadran"""
    f = ImageFont.truetype(police, 1000); hb = f.getbbox("H"); ch = hb[3] - hb[1]; k = cap / ch; L = [f.getlength(c) * k for c in txt]; g = [air * cap + kern.get(txt[i:i + 2], 0.) * cap for i in range(len(txt) - 1)] + [0.]; W = sum(L) + sum(g); u = -W / 2; M = np.zeros((n, n), np.float32)
    for c, l, e in zip(txt, L, g):
        T = Image.new("L", (1500, 1500), 0); ImageDraw.Draw(T).text((750 - f.getlength(c) / 2, 750 - ch / 2 - hb[1]), c, 255, font=f); T = cv2.GaussianBlur(np.asarray(T, np.float32) / 255, (0, 0), .35 / (k * px)); s = u + l / 2
        if courbe: r, a = courbe[0], math.radians(courbe[1] + math.degrees(s / courbe[0])); cx, cy, ro = r * math.sin(a), r * math.cos(a), a
        else: cx, cy, ro = centre[0] + s, centre[1], 0.
        q = k * px; ca, sa = math.cos(ro) * q, math.sin(ro) * q; B = np.float32([[ca, -sa, 0], [sa, ca, 0]]); B[:, 2] = np.array([(cx + RT) * px, (RT - cy) * px]) - B[:, :2] @ [750, 750]; M = np.maximum(M, cv2.warpAffine(T, B, (n, n), flags=cv2.INTER_AREA)); u += l + e
    return M, W
red = lambda m: cv2.resize(m, (S, S), interpolation=cv2.INTER_AREA)
am = (A0 + A1) / 2; bleu, sauge = secteur(-A1, -A0, R1, R2), secteur(A0, A1, R1, R2)
la, wa = lettres("ACHAT", CAPA, K.LATO_N, .085, ((R1 + R2) / 2, -am), kern={"AT": -.12, "HA": -.01}); lv, wv = lettres("VENTE", CAPA, K.LATO_N, .085, ((R1 + R2) / 2, am), kern={"VE": -.05, "TE": -.02}); lc, wc = lettres("COURTAGE", CAPC, K.LATO_G, .17, centre=(0., YC), kern={"TA": -.13, "RT": -.03, "AG": -.02})
print("largeurs (mm)", round(wa, 1), round(wv, 1), round(wc, 1), "angle ACHAT", round(math.degrees(wa / ((R1 + R2) / 2)), 1))
fil = lambda r, e: st(np.abs(R - r) - e)                                             # filets concentriques
bord = np.maximum(st(np.abs(bleu) - .42), st(np.abs(sauge) - .42)); graduations = np.zeros_like(R)
for a in np.arange(84., 277., 6.): t = np.abs((A - (a if a <= 180 else a - 360) + 180) % 360 - 180) * math.pi / 180 * R; graduations = np.maximum(graduations, st(t - .28) * st(np.maximum(100.5 - R, R - 105.5)))
encre = np.maximum.reduce([fil(110.6, .38), fil(113.2, .22), graduations, st(np.abs(R - 24.) - .25) * 0])
bas = np.maximum(st(np.abs(R - 107.) - .22), 0) * (np.abs(A) > A1 + 4.); encre = np.maximum(encre, bas)
couches = {k: red(v) for k, v in dict(bleu=st(bleu), sauge=st(sauge), la=la, lv=lv, lc=lc, bord=bord, encre=encre).items()}; Rr = red(R); Ar = red(A); del R, A, X, Y, bleu, sauge
srgb = lambda c: np.array([12.92 * v if v < .0031308 else 1.055 * v ** (1 / 2.4) - .055 for v in c], np.float32)
creme, c_b, c_s, marine = np.float32([.905, .880, .815]), srgb(K.BLEU_LOGO), srgb(K.SAUGE_LOGO), np.float32([.055, .115, .185]); blanc = np.float32([.955, .945, .905]); laiton = np.float32([.72, .56, .30])
v1, v2, v3 = bruit(150, 1), bruit(34, 2), bruit(2.2, 3)
im = np.broadcast_to(creme, (S, S, 3)).astype(np.float32).copy(); met = lambda im, m, c: im * (1 - m[..., None]) + c * m[..., None]
im = met(im, couches["bleu"], c_b * (1 + .035 * v1 + .02 * v2)[..., None]) if False else im * (1 - couches["bleu"][..., None]) + (c_b * (1 + .040 * v1 + .022 * v2)[..., None]) * couches["bleu"][..., None]
im = im * (1 - couches["sauge"][..., None]) + (c_s * (1 + .022 * v1 + .014 * v2)[..., None]) * couches["sauge"][..., None]
im = met(im, couches["encre"], marine); im = met(im, couches["la"], blanc); im = met(im, couches["lv"], marine); im = met(im, couches["lc"], marine); im = met(im, couches["bord"], laiton)
# fêlures fines de l'émail (réseau de Voronoï déformé, presque invisible), poussière brune contre la lunette, trous de vis
g = np.random.default_rng(8); P = g.uniform(0, S, (420, 2)); sub = cv2.Subdiv2D((-200, -200, S + 400, S + 400)); [sub.insert((float(a), float(b))) for a, b in P]; F, _ = sub.getVoronoiFacetList([]); fe = np.zeros((S, S), np.uint8)
for f in F: cv2.polylines(fe, [np.round(np.array(f) * 16).astype(np.int32)], True, 255, 1, cv2.LINE_AA, 4)
gx, gy = np.meshgrid(np.arange(S, dtype=np.float32), np.arange(S, dtype=np.float32)); fe = cv2.remap(fe, gx + 16 * v2 + 1.5 * v3, gy + 16 * np.roll(v2, 500, 0) + 1.5 * np.roll(v3, 300, 1), cv2.INTER_LINEAR).astype(np.float32) / 255; fe *= np.clip(.55 + .55 * bruit(110, 9), 0, 1)
sale = np.exp(-np.maximum(117.5 - Rr, 0) / 1.6) * (1 + .5 * v2) * .75 + np.exp(-np.maximum(117.5 - Rr, 0) / 9.) * (1 + .7 * v1) * .16; mo = g.uniform(0, S, (90, 2)); pt = np.zeros((S, S), np.float32)
for a, b in mo: cv2.circle(pt, (int(a), int(b)), int(g.integers(1, 3)), float(g.uniform(.2, .8)), -1, cv2.LINE_AA)
sale = np.clip(sale + .55 * pt, 0, 1); im = im * (1 - .30 * fe[..., None]) + np.float32([.35, .28, .20]) * .30 * fe[..., None]; im = im * (1 - .62 * sale[..., None]) + np.float32([.30, .215, .125]) * .62 * sale[..., None]
cv2.imwrite(OUT + "/a08_email.png", (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
rel = .5 + .16 * np.maximum(couches["bleu"], couches["sauge"]) + .22 * np.maximum.reduce([couches["la"], couches["lv"], couches["lc"], couches["encre"] * .5]) + .34 * couches["bord"] - .10 * fe
cv2.imwrite(OUT + "/a08_relief.png", (np.clip(np.stack([rel, fe, sale], -1), 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
a = cv2.resize((np.clip(im, 0, 1) * 255).astype(np.uint8)[..., ::-1], (1000, 1000), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.imread(OUT + "/a08_relief.png"), (1000, 1000), interpolation=cv2.INTER_AREA); cv2.imwrite(K.RACINE + "/epreuves/bf_a08_email.jpg", np.concatenate([a, b], 1), [1, 90])
