"""f02b_crayon.py : traits de crayon de f02b_perce (quadrillage léger, croix, bout de note qui restera flou). Lancer : venv/bin/python plans/f02b_crayon.py"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f02b_commun import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = CW * CK, CH * CK; g = np.random.default_rng(8); im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im); X = lambda x: (x + CW / 2) * CK; Y = lambda y: (CH / 2 - y) * CK
def trait(x0, y0, x1, y1, w, v, tr=.02):                                 # un peu tremblé, force variable, bouts qui s'effacent
    n = max(3, int(math.hypot(x1 - x0, y1 - y0) * 1.6)); t = np.linspace(0, 1, n); b = np.cumsum(g.normal(0, tr, n)); b -= np.linspace(b[0], b[-1], n); a = math.atan2(y1 - y0, x1 - x0); p = [(X(x0 + (x1 - x0) * u - math.sin(a) * c), Y(y0 + (y1 - y0) * u + math.cos(a) * c)) for u, c in zip(t, b)]; m = np.convolve(g.normal(0, 1, n + 12), np.ones(13) / 3.6, "valid")
    for i, (q, r) in enumerate(zip(p, p[1:])): e = min(1., 6 * min(t[i], 1 - t[i]) + .35); dr.line([q, r], fill=int(np.clip((v + 20 * m[i]) * e, 0, 255)), width=max(1, int(round(w * (1 + .10 * m[i])))))
for i in range(-5, 6): x = i * P + g.uniform(-.25, .25); trait(x, -CH / 2 + g.uniform(4, 20), x + g.uniform(-.5, .5), CH / 2 - g.uniform(4, 20), 5, 92)
for j in range(-4, 5): y = j * P + g.uniform(-.25, .25); trait(-CW / 2 + g.uniform(4, 16), y, CW / 2 - g.uniform(4, 16), y + g.uniform(-.5, .5), 5, 92)
for i, j in CROIX:                                                       # deux traits appuyés, un point de pointeau au milieu
    e = 6.2; x, y = i * P, j * P; trait(x - e + g.uniform(-.6, .6), y + g.uniform(-.25, .25), x + e + g.uniform(-.6, .6), y + g.uniform(-.25, .25), 24, 255, .012); trait(x + g.uniform(-.25, .25), y - e + g.uniform(-.6, .6), x + g.uniform(-.25, .25), y + e + g.uniform(-.6, .6), 24, 255, .012); dr.ellipse([X(x) - 8, Y(y) - 8, X(x) + 8, Y(y) + 8], fill=250)
f = ImageFont.truetype("/tmp/claude-0/s/484716051818/scratchpad/feg26/polices/Caveat.ttf", int(9.5 * CK))
try: f.set_variation_by_axes([560])
except Exception: pass
for t, x, y, r in (("27 juin Forum", -88, 62, 2.), ("14 juil.", 26, 60, -1.5)):   # deux notes de la vraie planche, hors du point : illisibles à l'image
    m = Image.new("L", (int(90 * CK), int(20 * CK)), 0); ImageDraw.Draw(m).text((20, 20), t, font=f, fill=225); m = m.rotate(r, resample=Image.BICUBIC); im.paste(255, (int(X(x)), int(Y(y))), m)
A = np.asarray(im, np.float32) / 255; b = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255; A = np.maximum(A * .7, b)
n = np.asarray(Image.fromarray((g.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; A = np.clip(A * (.50 + .85 * n), 0, 1)
os.makedirs(os.path.dirname(IMG), exist_ok=True); Image.fromarray((A * 255).astype(np.uint8)).save(IMG); print("ECRIT", IMG, A.shape)
