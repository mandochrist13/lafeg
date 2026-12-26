"""Cartes du plan A02 (à lancer une fois : venv/bin/python plans/bf_a02_prep.py) → lib/bf/a02_*.png
a02_plaque_h.png (16 bits) relief de la gravure « ÉPARGNE » (1 = surface, 0 = fond) ; a02_plaque_u.png usure et crasse ; a02_bois_c.png et a02_bois_h.png (16 bits) : face d'un vieux pieu, calculée."""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); O = R + "/lib/bf/"; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(11)
f4 = np.float32


def bruit(h, w, ey, ex, g):
    """bruit lisse, taille de grain (ey, ex) en pixels"""
    a = g.standard_normal((max(4, int(h / ey) + 4), max(4, int(w / ex) + 4))).astype(f4); a = cv2.resize(a, (int(a.shape[1] * ex), int(a.shape[0] * ey)), interpolation=cv2.INTER_CUBIC); return a[:h, :w] if a.shape[0] >= h and a.shape[1] >= w else cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)


def fbm(h, w, ey, ex, g, n=4, p=.5): return sum(p ** k * bruit(h, w, max(1.01, ey / 2 ** k), max(1.01, ex / 2 ** k), g) for k in range(n)) / sum(p ** k for k in range(n))


# ---------------------------------------------------------------- la plaque : 214 x 60 mm
PX = 16; LM, HM, CAP, INTER = 214, 60, 28.0, 1.5; W, H = LM * PX, HM * PX; S = 2
im = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(im); t = 1000; f = ImageFont.truetype(R + "/lib/bl/polices/Lato-700.ttf", t); b = f.getbbox("E"); cap = b[3] - b[1]; f = ImageFont.truetype(R + "/lib/bl/polices/Lato-700.ttf", int(round(t * CAP * PX * S / cap))); b = f.getbbox("E"); mot = "ÉPARGNE"; ks = [f.getlength(mot[:i + 1]) - f.getlength(mot[i]) if i else 0 for i in range(len(mot))]
xs = [k + i * INTER * PX * S for i, k in enumerate(ks)]; fin = xs[-1] + f.getbbox(mot[-1])[2]; deb = f.getbbox(mot[0])[0]; x0 = (W * S - (fin - deb)) / 2 - deb; y0 = (H * S - (b[3] - b[1])) / 2 - b[1] + 2.6 * PX * S
for x, c in zip(xs, mot): d.text((x0 + x, y0), c, font=f, fill=255)
print("mot : %.1f mm de large, capitales %.1f mm" % ((fin - deb) / PX / S, CAP)); M = np.asarray(im.resize((W, H), Image.LANCZOS), f4) / 255
big = np.asarray(im) > 127; di = cv2.resize(cv2.distanceTransform(big.astype(np.uint8), cv2.DIST_L2, 5), (W, H), interpolation=cv2.INTER_AREA) / (PX * S); do = cv2.resize(cv2.distanceTransform((~big).astype(np.uint8), cv2.DIST_L2, 5), (W, H), interpolation=cv2.INTER_AREA) / (PX * S)   # distances au bord, en mm
Y, X = np.mgrid[0:H, 0:W].astype(f4); xm, ym = X / PX, Y / PX; e = np.minimum(np.minimum(xm, LM - xm), np.minimum(ym, HM - ym)); r_ = 3.0; dx, dy = np.minimum(xm, LM - xm), np.minimum(ym, HM - ym)
h = 1 - np.clip(di / .62, 0, 1) ** .85 * .92                                                                      # parois en biais, fond plat
fil = np.exp(-((e - 2.9) / .28) ** 2); h = h - .42 * fil                                                           # filet gravé tout autour
h = np.minimum(h, 1.) - .035 * np.exp(-(do / .35) ** 2) * (1 - M)                                                  # bord de lettre adouci par les années d'astiquage
g2 = fbm(H, W, 30, 30, rng, 4); ray = np.zeros((H, W), f4)
for _ in range(150): x, y, a, l = rng.uniform(0, W), rng.uniform(0, H), rng.normal(math.pi / 2, .9), rng.uniform(20, 420); cv2.line(ray, (int(x), int(y)), (int(x + math.cos(a) * l), int(y + math.sin(a) * l)), float(rng.uniform(.2, 1)), 1, cv2.LINE_AA)
br = bruit(H, W, 420, 1.6, rng) * .6 + bruit(H, W, 160, 3.2, rng) * .4                                             # brossage vertical
h = h + (.010 * br - .05 * cv2.GaussianBlur(ray, (0, 0), .7)) * (1 - .7 * M); h = np.clip(h, 0, 1.06) / 1.06
fond = np.clip(di / .30, 0, 1); cr = np.clip(1.15 * np.exp(-(do / .55) ** 2) * (1 - M) + .8 * np.exp(-((e - 2.9) / .5) ** 2) + .75 * np.exp(-(e / 1.8) ** 2), 0, 1); tache = np.clip((fbm(H, W, 90, 120, rng, 4) - .25) * 2.2, 0, 1)
for sx, sy in ((9., 9.), (LM - 9., 9.), (9., HM - 9.), (LM - 9., HM - 9.)): rr = np.hypot(xm - sx, ym - sy); cr = np.maximum(cr, .9 * np.exp(-((rr - 3.6) / 1.2) ** 2)); h = np.where(rr < 3.4, np.minimum(h, .80), h)
u = np.stack([fond, np.clip(cr * (.75 + .5 * g2), 0, 1), np.clip(tache * .8 + .25 * np.clip(br, 0, 2) * .4, 0, 1)], -1)
cv2.imwrite(O + "a02_plaque_h.png", (np.clip(h, 0, 1) * 65535).astype(np.uint16)); cv2.imwrite(O + "a02_plaque_u.png", (u[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 6])

# ---------------------------------------------------------------- le pieu : face de 0,24 x 0,48 m, 5 px/mm
P = 5; W, H = 240 * P, 480 * P; Y, X = np.mgrid[0:H, 0:W].astype(f4); x, z = X / P, Y / P                         # mm
wx = 7 * fbm(H, W, 900, 260, rng, 3) + 2.2 * fbm(H, W, 260, 60, rng, 3) + .55 * bruit(H, W, 60, 14, rng); no = [(62, 128, 13, 1.), (186, 350, 10, .9), (150, 40, 6, .8)]; ec = np.zeros((H, W), f4); kn = np.zeros((H, W), f4); kr = np.zeros((H, W), f4)
for a, b_, r, k in no: q = np.hypot((x - a), (z - b_) * .62); ec += np.sign(x - a + 1e-3) * r * 1.25 * np.exp(-(q / (r * 2.0)) ** 2) * k; kn = np.maximum(kn, 1 / (1 + np.exp(np.minimum((q - r) / .7, 60)))); kr = np.where(q < r * 1.02, q, kr)
v = x + wx - ec; axe = 96 + 10 * np.sin(z / 210 + .6); u_ = v - axe; rho = np.sqrt(u_ ** 2 + (34 + 13 * np.sin(z / 330 + 1.1) + z * .035) ** 2); cer = rho / 5.2 + .25 * bruit(H, W, 700, 90, rng); ph = cer % 1; tard = np.where(ph < .72, (ph / .72) ** 2.2, 1 - np.clip((ph - .72) / .28, 0, 1) ** .7)          # cernes : bois tendre creusé, bois dur en relief
cerk = (kr / 2.1 + .3 * bruit(H, W, 40, 40, rng)) % 1; tard = tard * (1 - kn) + kn * (.45 + .4 * cerk)
fib = bruit(H, W, 240, 1.25, rng) * .5 + bruit(H, W, 110, 2.2, rng) * .35 + bruit(H, W, 420, 4.0, rng) * .35; fine = bruit(H, W, 46, 1.05, rng)
h = .60 + .16 * (tard - .5) + .045 * fib + .02 * fine + .05 * fbm(H, W, 700, 260, rng, 3); fente = np.zeros((H, W), f4)
for x0, z0, z1, l in ((38, -20, 250, 1.5), (97, 60, 520, 2.6), (131, -20, 330, 1.7), (171, 150, 420, 1.2), (207, -20, 215, 2.1), (223, 260, 500, 1.3), (74, 300, 500, 1.4), (113, 330, 470, .8), (18, 200, 480, 1.0), (152, 380, 500, 1.1)):
    zc = np.arange(H) / P; ligne = x0 + np.interp(zc, np.linspace(-40, 520, 60), np.cumsum(rng.normal(0, .55, 60))) + 1.3 * np.sin(zc / 23 + x0); la = l * np.clip((zc - z0) / 45, 0, 1) ** .6 * np.clip((z1 - zc) / 90, 0, 1) ** .8 * (1 + .25 * np.sin(zc / 11 + x0) + .2 * np.sin(zc / 4.7)); q = np.abs(x + .45 * wx - ligne[:, None]) / np.maximum(la[:, None] * .5, 1e-3); fente = np.maximum(fente, np.where(la[:, None] > .06, np.exp(-q ** 2.4), 0))
for _ in range(420):                                                                                                # gerces courtes, dans le fil
    a, b_, l, e_ = rng.uniform(0, W), rng.uniform(-50, H), rng.uniform(25, 260), rng.uniform(.25, .85); pts = np.array([(a + .8 * math.sin(k * .7 + a), b_ + l * k / 6) for k in range(7)], np.int32); tmp = pts.reshape(-1, 1, 2); cv2.polylines(fente, [tmp], False, float(e_), 1, cv2.LINE_AA)
fente = np.maximum(fente, cv2.GaussianBlur(fente, (0, 0), .8)); h = h - .55 * fente; clou = [(30, 300), (205, 420)]
g = fbm(H, W, 420, 150, rng, 4); g_ = np.clip(.5 + .55 * g, 0, 1)[..., None]; gris, brun, clair, noir = (np.array(c, f4) for c in ((.250, .222, .190), (.165, .098, .055), (.420, .372, .310), (.020, .015, .012))); c = gris * g_ + brun * (1 - g_); m = np.clip(.52 + .85 * (tard - .5) + .35 * fib, 0, 1)[..., None]; c = c * (.48 + .72 * m) + clair * .30 * np.clip(m - .62, 0, 1); c = c * (1 + .16 * fine[..., None]); c = c * (1 - kn[..., None] * .55) + np.array((.085, .045, .024), f4) * kn[..., None] * .55
sel = np.clip(fbm(H, W, 260, 40, rng, 4) * 1.6 - .55, 0, 1)[..., None]; c = c * (1 - .30 * sel) + np.array((.50, .47, .42), f4) * .30 * sel; som = np.clip(1 - fente * 1.05, 0, 1)[..., None]; c = c * som + noir * (1 - som); c = c * (.80 + .20 * np.clip(1 - np.abs(g[..., None]) * .2, 0, 1)); c = np.clip(c, .004, 1)
srgb = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); cv2.imwrite(O + "a02_bois_c.png", (np.clip(srgb, 0, 1)[..., ::-1] * 255).astype(np.uint8)); cv2.imwrite(O + "a02_bois_h.png", (np.clip(h, 0, 1) * 65535).astype(np.uint16))
A = cv2.resize((np.clip(srgb, 0, 1)[..., ::-1] * 255).astype(np.uint8), (600, 1200), interpolation=cv2.INTER_AREA)[:560]; B = cv2.cvtColor(cv2.resize((np.clip(cv2.imread(O + "a02_plaque_h.png", -1) / 65535., 0, 1) * 255).astype(np.uint8), (1070, 300), interpolation=cv2.INTER_AREA), cv2.COLOR_GRAY2BGR); C = cv2.resize((u[..., ::-1] * 255).astype(np.uint8), (1070, 260), interpolation=cv2.INTER_AREA); cv2.imwrite(R + "/epreuves/a02_cartes.jpg", np.concatenate([A, np.concatenate([B, C], 0)], 1))
