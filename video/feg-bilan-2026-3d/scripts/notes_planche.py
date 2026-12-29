"""notes_planche.py : les notes au crayon de la planche (dates de l'année 2026), quadrillage et croix de perçage.
Sortie : notes/crayon.png (niveaux de gris, 1 = mine de plomb), notes/crayon.json (rang du trou → note, position)."""
import json, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = "/tmp/claude-0/s/484716051818/scratchpad/"; K = 14                 # pixels par millimètre
PL, PH = 600, 440                                                       # planche, mm
d = json.load(open(SP + "b3d/lib/feg/points.json")); P = np.array(d["points"]); lo, hi = P.min(0), P.max(0); k = 286. / (hi[1] - lo[1] + d["diametre"]); C = (P - (lo + hi) / 2) * k; C[:, 1] *= -1; pas = 40.3 * k
g0 = np.random.default_rng(4); o = np.argsort(-C[:, 1] / 1000 + C[:, 0] / 1000 * .35 + g0.uniform(-.012, .012, len(C))); C = C[o]; R = .56 * pas / 2
_ANCIENNES = ["déc. CAF INVEST", "déc. forum ANPI", "14 janv. Vice-Présidence", "20 janv. CNFE", "18 févr. Serbie", "17 avr. administrateurs", "4 juin Haut Conseil", "12 juin élection", "27 juin Forum", "14 juil. Kimba Connect", "14 août dialogue social", "18 août RSE NL-CONSULTING", "21 août BEAC", "14 sept. ZLECAf", "21 sept. fret, train", "22 sept. Guichet unique", "29 sept. Fiche unique ANPI", "30 sept. emploi PNPE", "7 oct. Banque mondiale", "7 oct. SEEG", "15 oct. budget 2027", "27 oct. 14 start-up", "5 nov. Shanghai", "28 nov. Paris", "15 déc. recyclage", "24 déc. accord-cadre"]
W, H = PL * K, PH * K; g = np.random.default_rng(12)
im = Image.new("L", (W, H), 0); accord = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im); X = lambda x: (x + PL / 2) * K; Y = lambda y: (PH / 2 - y) * K
xs, ys = sorted({round(c / pas * 2) / 2 * pas for c in C[:, 0]}), sorted({round(c / pas * 2) / 2 * pas for c in C[:, 1]})
def trait(x0, y0, x1, y1, w, v):                                         # trait de crayon : un peu tremblé, force variable
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 6)); t = np.linspace(0, 1, n); b = np.cumsum(g.normal(0, .02, n)); b -= np.linspace(b[0], b[-1], n); a = math.atan2(y1 - y0, x1 - x0); p = [(X(x0 + (x1 - x0) * u - math.sin(a) * c), Y(y0 + (y1 - y0) * u + math.cos(a) * c)) for u, c in zip(t, b)]
    for q, r in zip(p, p[1:]): dr.line([q, r], fill=int(np.clip(v + g.normal(0, 14), 0, 255)), width=w)
gx = np.unique(np.round(C[:, 0], 1)); gy = np.unique(np.round(C[:, 1], 1))
def grp(v): 
    out = [[v[0]]]
    for a in v[1:]: (out[-1].append(a) if a - out[-1][-1] < 6 else out.append([a]))
    return [np.mean(q) for q in out]
for x in grp(gx): trait(x, -165 + g.uniform(-6, 6), x, 165 + g.uniform(-6, 6), 3, 70)
for y in grp(gy): trait(-165 + g.uniform(-6, 6), y, 165 + g.uniform(-6, 6), y, 3, 70)
for x, y in C: e = 3.1; trait(x - e, y + g.uniform(-.2, .2), x + e, y + g.uniform(-.2, .2), 6, 190); trait(x + g.uniform(-.2, .2), y - e, x + g.uniform(-.2, .2), y + e, 6, 190)
F = SP + "feg26/polices/Caveat.ttf"
def police(cap):                                                          # cap : hauteur des capitales, en mm
    f = ImageFont.truetype(F, 400)
    try: f.set_variation_by_axes([600])
    except Exception: pass
    h = f.getbbox("H"); f = ImageFont.truetype(F, int(round(400 * cap * K / (h[3] - h[1]))))
    try: f.set_variation_by_axes([600 if cap > 4 else 540])
    except Exception: pass
    return f
def larg(t, f): b = f.getbbox(t); return (b[2] - b[0]) / K
def ecrit(t, f, x, yb, v=235, rot=None, sur=None):                                  # x : bord gauche, yb : ligne de base, mm
    a, d_ = f.getmetrics(); b = f.getbbox(t); M = 40; m = Image.new("L", (b[2] + 2 * M, a + d_ + 2 * M), 0); ImageDraw.Draw(m).text((M, M), t, font=f, fill=v)
    m = m.rotate(g.uniform(-.9, .9) if rot is None else rot, center=(M, M + a), resample=Image.BICUBIC); (sur or im).paste(255, (int(X(x)) - M - b[0], int(Y(yb)) - M - a), m)
rangs = grp(gy)[::-1]; info = []; pris = {}
# les six grandes notes, dans l'ordre de la voix (aller sur la rangée 3, retour sur la rangée 5) : (rang au-dessus, x gauche, date, nom)
f1, f2, f0 = police(6.1), police(3.3), police(3.7)
GRANDES = [(3, -118., "29 septembre", "Fiche unique, ANPI"), (3, -34., "", "CAF INVEST"), (3, 38., "18 août", "NL-CONSULTING"),
           (5, 52., "", "Forum de l’ANPI"), (5, -20., "27 octobre", "Kimba Connect"), (5, -120., "24 décembre", "accord Gouvernement - FEG")]
def trou(x, y): return int(np.argmin(np.hypot(C[:, 0] - x, C[:, 1] - y)))
for r, x, d1, t in GRANDES:
    a, b_ = rangs[r], rangs[r + 1]; yb = b_ + 7.48 + (1.5 if any(c in t for c in "qpgj,") else .8) + (0 if d1 else 1.2); w = larg(t, f1); S = accord if t.startswith("accord") else None; ecrit(t, f1, x, yb, 245, sur=S)
    if d1: ecrit(d1, f2, x + .8, yb + 6.1 + .55, 225, sur=S)
    info.append({"note": (d1 + " " + t).strip(), "grande": True, "trou": trou(x + w / 2, a), "tx": round(x, 1), "ty": round((a + b_) / 2, 1), "tw": round(w, 1), "base": round(yb, 1)}); pris.setdefault(r, []).append((x - 4, x + w + 4))
PETITES = {0: ["14 janv. Vice-Présidence", "20 janv. CNFE", "4 juin Haut Conseil", "25 juin feuille de route"], 1: ["27 juin Forum", "14 juil. Kimba Connect", "14 août dialogue social", "21 août BEAC"], 2: ["14 sept. ZLECAf", "21 sept. fret", "22 sept. Guichet unique", "30 sept. emploi"],
           4: ["7 oct. Banque mondiale", "7 oct. SEEG", "15 oct. budget 2027", "22 oct. Gabon Connect"], 6: ["5 nov. Shanghai", "28 nov. Paris", "1er déc. Nations unies"], 7: ["15 déc. économie circulaire"]}
for r, L in PETITES.items():
    a, b_ = rangs[r], rangs[r + 1]; W_ = [larg(t, f0) for t in L]; libre = 292 - sum(W_); x = -146 + g.uniform(0, 6); e = max(9., libre / max(1, len(L)))
    for t, w in zip(L, W_):
        ecrit(t, f0, x, (a + b_) / 2 - 1.8 + g.uniform(-.6, .6), 205); info.append({"note": t, "grande": False, "trou": trou(x + w / 2, a), "tx": round(x, 1), "ty": round((a + b_) / 2, 1), "tw": round(w, 1)}); x += w + e * g.uniform(.75, 1.0)
print("notes", len(info), "rangs", [round(v, 1) for v in rangs])
from PIL import ImageChops
avant = im; im = ImageChops.lighter(im, accord)                          # « avant » : la planche telle qu'elle est avant le 24 décembre (plan f07)
A = np.asarray(im, np.float32) / 255; b = np.asarray(im.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255; A = np.maximum(A * .75, b)
n = np.asarray(Image.fromarray((g.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; A = np.clip(A * (.55 + .75 * n), 0, 1)
V = np.asarray(avant, np.float32) / 255; V = np.clip(np.maximum(V * .75, np.asarray(avant.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255) * (.55 + .75 * n), 0, 1); Image.fromarray((V * 255).astype(np.uint8)).save(SP + "feg26/notes/crayon_avant.png")
Image.fromarray((A * 255).astype(np.uint8)).save(SP + "feg26/notes/crayon.png"); json.dump({"mm": [PL, PH], "k": K, "trous": C.round(3).tolist(), "rayon": R, "notes": info}, open(SP + "feg26/notes/crayon.json", "w"), ensure_ascii=False, indent=0)
Image.fromarray(255 - (A * 255).astype(np.uint8)).resize((1800, 1320), Image.LANCZOS).save(SP + "feg26/notes/vue.png"); print([i["trou"] for i in info])
