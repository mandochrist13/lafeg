"""f12d_route_image.py : ce qui est dessiné au crayon sur la feuille, et les mots des deux panneaux.
Lancer : venv/bin/python plans/f12d_route_image.py → lib/f12d/feuille.png (niveaux de gris, 1 = mine de plomb), lib/f12d/mouila.png, lib/f12d/libreville.png"""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f12d_route_commun import *
K = 9000                                                                  # points par mètre
W, H = int((FX1 - FX0) * K), int((FY1 - FY0) * K); POL = "/tmp/claude-0/s/484716051818/scratchpad/feg26/polices/Caveat.ttf"; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "f12d"); os.makedirs(D, exist_ok=True)
g = np.random.default_rng(8); im = np.zeros((H, W), np.float32); S = 4
X = lambda x: (np.asarray(x) - FX0) * K; Y = lambda y: (FY1 - np.asarray(y)) * K
def doux(n, s): v = np.convolve(g.normal(0, 1, n + 6 * s), np.hanning(2 * s + 1) / np.hanning(2 * s + 1).sum(), "same")[3 * s:-3 * s]; return v / max(1e-6, v.std())
def trait(P, e=.0012, f=.95, tremble=.0004, sigma=26, bouts=True):
    """trait de crayon le long des points P (m) : largeur e, force f, main un peu tremblée, pression qui varie"""
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(8, int(t[-1] / .0006)); u = np.linspace(0, t[-1], n); C = np.stack([np.interp(u, t, P[:, i]) for i in (0, 1)], 1)
    if n > 40: C = C + np.stack([doux(n, sigma), doux(n, sigma)], 1) * tremble
    pr = np.clip(1 + .22 * doux(n, 30) if n > 40 else np.ones(n), .5, 1.4); fin = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 7., .25, 1) if bouts else 1.; L = np.zeros((H, W), np.uint8); q = np.stack([X(C[:, 0]), Y(C[:, 1])], 1)
    for i in range(n - 1): a = tuple(int(v * 16) for v in q[i]); b = tuple(int(v * 16) for v in q[i + 1]); cv2.line(L, a, b, int(255 * min(1., f * pr[i] * (fin[i] if bouts else 1))), max(1, int(round(e * K * (.85 + .15 * pr[i])))), cv2.LINE_AA, S)
    np.maximum(im, L.astype(np.float32) / 255, out=im)
# ---- la route : deux bords repassés deux fois, la ligne pointillée
x = np.linspace(FX0 + .012, FX1 + .002, 500); n_ = np.hypot(1, pente(x))
for s in (-1, 1):
    for k, (d, e, f) in enumerate(((0., .0022, .96), (.0013, .0014, .66), (-.0011, .0011, .5))): a = x if k == 0 else x[(x > FX0 + .03 * k + g.uniform(0, .03)) & (x < FX1 + .01)]; m = np.hypot(1, pente(a)); o = s * TRAIT + d * s; trait(np.stack([a - pente(a) / m * o, yc(a) + o / m], 1), e, f, .00038)
xx = FX0 + .026
while xx < FX1 - .012:                                                    # tirets : trois ou quatre allers-retours de mine, bouts irréguliers
    l = g.uniform(.0195, .0235); d = g.normal(0, .0004)
    for q in range(4): u0, u1 = xx + abs(g.normal(0, .0009)), xx + l - abs(g.normal(0, .0011)); a = np.linspace(u0, u1, 14); trait(np.stack([a, yc(a) + d + (q - 1.5) * .00072 + g.normal(0, .00015) + (a - xx - l / 2) * g.normal(0, .02)], 1), .0011, g.uniform(.78, .98), .00012, 12, False)
    xx += l + g.uniform(.0135, .0165)
# ---- les arbres, griffonnés d'un geste
def okoume(cx, cy, h):
    """grand arbre : un tronc droit, une couronne en nuage"""
    for d, f in ((-.0018, .8), (.0016, .85)): trait([(cx + d * 1.5, cy), (cx + d, cy + h * .30), (cx + d * .9, cy + h * .58)], .0011, f, .0003)
    for s in (-1, 1): trait([(cx, cy + h * .50), (cx + s * h * .10, cy + h * .64), (cx + s * h * .20, cy + h * .70)], .0009, .7, .0002)
    for k in range(3):
        t = np.linspace(0, 2 * np.pi * 1.06, 150) + g.uniform(0, 6); r = .93 + .17 * np.abs(np.sin(t * 3.5 + k * .4)) ** .8 + .02 * np.sin(t * 5 + 2 * k); trait(np.stack([cx + h * .36 * r * np.cos(t) * (1 - .05 * k) + g.normal(0, .0008), cy + h * .80 + h * .20 * r * np.sin(t) * (1 - .05 * k)], 1), .0010, .80 - .16 * k, .0003)
    for dx, dy, r in ((-.17, .765, .060), (-.045, .835, .070), (.125, .845, .055), (.045, .735, .065), (.185, .755, .050)): t = np.radians(np.linspace(168, 18, 24)); trait(np.stack([cx + h * (dx + r * np.cos(t)), cy + h * (dy + .62 * r * np.sin(t))], 1), .0010, .62, .0001)      # le feuillage : de petites bosses (pas de zigzag : on y lisait « www »)
    trait([(cx - .014, cy - .0005), (cx + .013, cy + .0008)], .0009, .6, .0003)
def palmier(cx, cy, h):
    trait([(cx, cy), (cx + .002, cy + h * .4), (cx + .007, cy + h * .72)], .0013, .85, .0003); trait([(cx + .0026, cy), (cx + .0046, cy + h * .4), (cx + .0088, cy + h * .72)], .0010, .7, .0003); o = np.array([cx + .0079, cy + h * .72])
    for a, l in ((8, .40), (42, .36), (78, .30), (112, .32), (150, .40), (186, .36), (-22, .33)):
        u = np.linspace(0, 1, 26); a = math.radians(a); P = o + np.stack([np.cos(a) * u * l * h, np.sin(a) * u * l * h - .34 * h * l / .36 * u ** 2.1], 1); trait(P, .0011, .8, .0002)
        for q in range(4, 25, 3):
            for s in (-1, 1): d = P[q] - P[q - 1]; d /= np.linalg.norm(d); trait([P[q], P[q] + h * .060 * (np.array([-d[1], d[0]]) * s + d * .5 + (0, -.5))], .0007, .6, .0001)
    trait([(cx - .010, cy), (cx + .014, cy + .0006)], .0009, .6, .0003)
okoume(-.1950, .0420, .064); palmier(-.0620, .0520, .062)
# ---- le titre
def mot(txt, cap, gras=0, air=0.):
    """mot en Caveat → (image 0..1, ligne de base, bord gauche, largeur, en points) ; cap : hauteur des capitales en points ; gras : épaississement (points) ; air : espace ajouté entre les lettres (fraction de cap)"""
    f = ImageFont.truetype(POL, 400); h = f.getbbox("H"); f = ImageFont.truetype(POL, int(round(400 * cap / (h[3] - h[1])))); a, d = f.getmetrics(); b = f.getbbox(txt); M = 60; e = air * cap; m = Image.new("L", (int(b[2] + 2 * M + e * len(txt)), a + d + 2 * M), 0); D_ = ImageDraw.Draw(m)
    for i, c in enumerate(txt) if air else [(0, txt)]: D_.text((M + f.getlength(txt[:i]) + e * i, M), c, font=f, fill=255, stroke_width=gras, stroke_fill=255)
    return np.asarray(m, np.float32) / 255, M + a, M + b[0], b[2] - b[0] + e * (len(txt) - 1)
t, base, x0, l = mot("Feuille de route", CAP * K, 8); yy, xx = np.mgrid[0:t.shape[0], 0:t.shape[1]].astype(np.float32); u = np.interp(np.arange(t.shape[1]), np.linspace(0, t.shape[1], 60), np.convolve(g.normal(0, 1, 68), np.hanning(9) / 4, "valid")) * 5.; t = cv2.remap(t, xx + 2.5 * np.sin(yy / 61.), yy + u[None].astype(np.float32), cv2.INTER_LINEAR)
i0, j0 = int(Y(YT)) - base, int(X(XT)) - x0; hh, ww = t.shape; print("titre : %.0f mm de large, de x = %.3f à %.3f" % (l / K * 1e3, XT, XT + l / K)); A = im[max(0, i0):i0 + hh, j0:j0 + ww]; np.maximum(A, t[max(0, -i0):][:A.shape[0], :A.shape[1]] * .97, out=A)
for d, e, f in ((0., .0018, .85), (.0016, .0011, .6)): a = np.linspace(XT + .006 + d * 4, XT + l / K - .004 - d * 6, 90); trait(np.stack([a, YT - .0125 - d + .0016 * np.sin((a - XT) * 13 + .5)], 1), e, f, .0004)
# ---- le nom de la route, sous elle, le long de sa courbe
t, base, x0, l = mot(MOT, CAPM * K, 2, .055); q = np.random.default_rng(21); u = np.interp(np.arange(t.shape[1]), np.linspace(0, t.shape[1], 40), np.convolve(q.normal(0, 1, 48), np.hanning(9) / 4, "valid")) * 2.2; j = np.arange(int(X(XM)) - 40, int(X(XM) + l) + 40); xm = FX0 + j / K; yb = yc(xm) - TRAIT - YM; i = np.arange(int(Y(yb.max())) - int(1.4 * CAPM * K), int(Y(yb.min())) + int(.7 * CAPM * K)); jj, ii = np.meshgrid(j, i); sx = (jj - X(XM) + x0).astype(np.float32); sy = (ii - Y(yb)[None] + base).astype(np.float32) + np.interp(sx[0], np.arange(len(u)), u)[None].astype(np.float32); A = im[i[0]:i[-1] + 1, j[0]:j[-1] + 1]; np.maximum(A, cv2.remap(t, sx, sy, cv2.INTER_LINEAR) * .95, out=A); print("%s : %.0f mm de large, de x = %.3f à %.3f" % (MOT, l / K * 1e3, XM, XM + l / K))
# ---- le grain du papier : la mine n'accroche que les bosses
b = lambda s, q: cv2.GaussianBlur(np.random.default_rng(q).normal(0, 1, (H, W)).astype(np.float32), (0, 0), s); n1 = b(1.6, 1); n2 = b(4., 2); n1 /= n1.std(); n2 /= n2.std(); mou = cv2.GaussianBlur(im, (0, 0), 1.5); gr = np.clip(.94 + .16 * n1 + .08 * n2, .40, 1.12); out = np.clip(mou * gr, 0, 1); ga = cv2.GaussianBlur(im, (0, 0), 26) * .10; out = np.maximum(out, ga * np.clip(.5 + .4 * n2, 0, 1))      # un voile de mine étalé par la main
cv2.imwrite(D + "/feuille.png", (out * 255).astype(np.uint8)); cv2.imwrite(D + "/vue.jpg", cv2.resize(255 - (out * 235).astype(np.uint8), (W // 3, H // 3), interpolation=cv2.INTER_AREA)); print("feuille", W, H)
# ---- les panneaux : mots peints au pinceau fin
for nom, txt, l_, h_, cap in (("mouila", "Mouila", MOUILA[0], MOUILA[1], .0170), ("libreville", "Libreville", LIBREVILLE[0], LIBREVILLE[1], .0212)):
    k = 16000; t, base, x0, l = mot(txt, cap * k, *((6, .06) if nom == "mouila" else (9,))); w, h = int(l_ * k), int(h_ * k); c = np.zeros((h, w), np.float32); x = int(w * .5 - l / 2) - x0; y = int(h * .5 + cap * k * (.46 if nom == "mouila" else .5)) - base; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); c = cv2.remap(t, xx - x + 3. * np.sin(yy / 47.), yy - y + 3.5 * np.sin(xx / 210. + 1), cv2.INTER_LINEAR); n = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 14, sigmaY=1.6); n /= n.std(); c = np.clip(c * np.clip(1.02 + .10 * n, .5, 1), 0, 1); print(nom, "mot %.0f mm sur une planchette de %.0f" % (l / k * 1e3, l_ * 1e3)); cv2.imwrite(D + "/%s.png" % nom, (c * 255).astype(np.uint8))
