"""f04c_image.py : la feuille de f04c_texte et les traits rouges.
De faux caractères (traits et arcs tirés au hasard, jamais de vraies lettres) à la taille d'un texte tapé, un peu bus par le papier : on voit un texte, on ne peut rien y lire.
Lancer : venv/bin/python plans/f04c_image.py → lib/f04/page.png (A4 debout, 14 points par mm ; rouge = encre, vert = trait de crayon, bleu = instant où il est tracé, 0 à 255) et lib/f04/trajet.json (chemin de la pointe, mm depuis le centre de la feuille, y vers le haut ; instants en images du plan)"""
import numpy as np, cv2, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04c_temps import *
K = 14; W, H = 210 * K, 297 * K; g = np.random.default_rng(21); im = np.zeros((H, W), np.uint8); S = 4; X = lambda mm: (mm + 105) * K; Y = lambda mm: (148.5 - mm) * K
def pt(x, y): return int(round(x * (1 << S))), int(round(y * (1 << S)))
def signe(x, y, h, gr):
    """un faux caractère : pied en (x, y), hauteur h (points) → largeur ; assemblage de traits et d'arcs qui n'est la lettre d'aucun alphabet"""
    w = h * g.uniform(.50, .95); e = max(1, int(round(gr)))
    seg = lambda a, b: cv2.line(im, pt(x + a[0] * w, y - a[1] * h), pt(x + b[0] * w, y - b[1] * h), 255, e, cv2.LINE_AA, S); arc = lambda c, r, a0, a1: cv2.ellipse(im, pt(x + c[0] * w, y - c[1] * h), pt(r[0] * w, r[1] * h), 0, a0, a1, 255, e, cv2.LINE_AA, S)
    for _ in range(int(g.integers(2, 4))):
        q = g.integers(0, 6); u = g.uniform(.05, .95); ht = 1.45 if g.random() < .18 else 1.; bs = -.4 if g.random() < .10 else 0.
        if q == 0: seg((u, bs), (u + g.normal(0, .05), ht))
        elif q == 1: seg((.05, v := g.choice((.0, .5, 1.))), (.95, v + g.normal(0, .06)))
        elif q == 2: arc((.5, g.choice((.30, .5, .70))), (g.uniform(.25, .45), g.uniform(.25, .48)), (a := g.uniform(0, 360)), a + g.uniform(120, 250))
        elif q == 3: seg((g.uniform(0, .3), 0), (g.uniform(.6, 1), 1))
        elif q == 4: arc((g.choice((.3, .7)), .25), (.24, .24), 0, 360)
        else: seg((g.uniform(0, .4), 1), (g.uniform(.5, 1), .45))
    return w + h * .20
L = []
def ligne(x0, x1, y, h, gr, plein=True):
    x = X(x0); fin = X(x1 if plein else x0 + (x1 - x0) * g.uniform(.35, .8)); mots = []
    while x < fin - h * 2:
        a = x
        for _ in range(int(np.clip(round(g.gamma(3.2, 1.6)), 1, 11))):
            if x > fin: break
            x += signe(x, Y(y), h, gr)
        mots.append((round(a / K - 105, 2), round(x / K - 105, 2))); x += h * .62
    L.append(dict(y=y, x0=x0, x1=round(x / K - 105, 2), h=h / K, mots=mots))
y = 118.; ligne(-83, 12, y, 2.5 * K, 6.0, True); y -= 13
for b in range(5):
    ligne(-83, g.uniform(-40, -10), y, 1.8 * K, 5.0); y -= 7.2; n = (4, 5, 4, 6, 3)[b]
    for i in range(n): ligne(-83 if i else -76, 74, y, 1.45 * K, 3.0, i < n - 1); y -= 6.2
    y -= 5.4
enc = cv2.GaussianBlur(im, (0, 0), 3.4).astype(np.float32) * 1.25; n = cv2.resize(g.random((H // 5, W // 5)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); enc = np.clip(enc * (.84 + .30 * n), 0, 255).astype(np.uint8)
# ------------------------------------------------------------------ le chemin de la pointe : (x, y, hauteur) en mm, à chaque dixième d'image
l = min(L, key=lambda q: abs(q["y"] - LIGNE)); yb = l["y"]; ma = min(l["mots"], key=lambda q: abs(q[0] - BARRE[0])); mb = min(l["mots"], key=lambda q: abs(q[1] - BARRE[1])); xa, xb = ma[0] - 1.2, mb[1] + 1.0; ym = yb + .62 * l["h"]; print("barre de %.1f à %.1f, ligne y = %.1f" % (xa, xb, yb))
def courbe(P, n=60):
    P = np.array(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t /= t[-1]; u = np.linspace(0, 1, n); Q = np.stack([np.interp(u, t, P[:, i]) for i in (0, 1)], 1); k = 7; q = np.pad(Q, ((k, k), (0, 0)), "edge"); q = np.stack([np.convolve(q[:, i], np.ones(2 * k + 1) / (2 * k + 1), "valid") for i in (0, 1)], 1); q[0], q[-1] = P[0], P[-1]; return q
xs = np.linspace(xa, xb, 9); barre = courbe([(x, ym + .22 * np.sin((x - xa) * .16 + .6) + .012 * (x - xa)) for x in xs], 90); xc = xb + 1.6
caret = np.concatenate([courbe([(xc - 2.6, yb - 6.4), (xc + .4, yb + .4)], 30), courbe([(xc + .4, yb + .4), (xc + 3.8, yb - 6.2)], 30)[1:]])
mg = np.concatenate([courbe([(81.0, yb - 4.6), (85.8, yb + 7.0)], 30), courbe([(85.8, yb + 7.0), (91.0, yb - 5.0)], 30)[1:]])
T = [(TB0, TB1, barre), (TC0, TC1, caret), (TM0, TM1, mg)]; sm = lambda t: t * t * (3 - 2 * t); doux = lambda t: .35 * t + .65 * sm(t)
def pointe(f):
    """→ x, y, hauteur au-dessus du papier"""
    for a, b, P in T:
        if a <= f <= b: u = doux((f - a) / (b - a)) * (len(P) - 1); i = min(int(u), len(P) - 2); q = P[i] + (P[i + 1] - P[i]) * (u - i); return q[0], q[1], 0.
    if f < TB0: u = min(1., (TB0 - f) / (TB0 - TE)); q = barre[0]; return q[0] + 74 * u ** 1.5, q[1] + 20 * u ** 1.3, 66 * u ** 1.25
    if f > TM1: q = mg[-1]; return q[0], q[1], 0.                         # puis le crayon tombe : voir f04c_texte.py
    for (a, b, P), (c, d, Q) in zip(T, T[1:]):
        if b < f < c: u = (f - b) / (c - b); v = sm(u); q = P[-1] + (Q[0] - P[-1]) * v; return q[0], q[1], (2.2 + .10 * np.linalg.norm(Q[0] - P[-1])) * 4 * u * (1 - u)
F = np.arange(TE, TS + .01, .1); C = [pointe(f) for f in F]
cov = np.zeros((H, W), np.uint8); tm = np.zeros((H, W), np.uint8); mu = np.zeros((H, W), np.uint8)
FF = np.arange(TB0, TM1, .02)[::-1]
for f in FF:                                                             # du dernier au premier : chaque point garde l'instant de son premier passage
    x, y_, h = pointe(f)
    if h > 0 or not any(a <= f <= b for a, b, _ in T): continue
    v = int(round(255 * (f - TB0) / (TM1 - TB0))); p = pt(X(x), Y(y_)); e = 1. + .16 * np.sin(f * 1.7) + .10 * np.sin(f * 4.1); ba = f <= TB1; cv2.ellipse(tm, p, pt(2.6 * K, 2.6 * K), 0, 0, 360, v, -1, 8, S); cv2.ellipse(cov, p, pt((1.15 if ba else .85) * K * e, (.80 if ba else .55) * K * e), -52 if ba else -30, 0, 360, 255, -1, cv2.LINE_AA, S)
cov = cv2.GaussianBlur(cov, (0, 0), 1.6)
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "f04"); os.makedirs(d, exist_ok=True); cv2.imwrite(d + "/page.png", np.stack([tm, cov, enc], -1)); json.dump({"f": [round(float(f), 1) for f in F], "p": [[round(float(v), 3) for v in q] for q in C], "ligne": yb, "barre": [xa, xb]}, open(d + "/trajet.json", "w")); print("ECRIT", enc.shape, len(C))
