"""f12d_route_tapis.py : le tapis de sciure et ses deux ornières (hauteurs), les grains, les éclats, où poser les copeaux.
Lancer : venv/bin/python plans/f12d_route_tapis.py → lib/f12d/tapis.npz"""
import os, sys, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f12d_route_commun import *
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "f12d"); PAS = .0008; X0, X1, Y0, Y1 = .0, .900, -.300, .440; g = np.random.default_rng(31)
x = np.arange(X0, X1, PAS); y = np.arange(Y0, Y1, PAS); XX, YY = np.meshgrid(x, y); H_, W_ = XX.shape
def bruit(l, q, a=None):
    """bruit lisse d'échelle l (m), écart type 1 ; a : allongement selon x"""
    r = np.random.default_rng(q); s = l / PAS / 2.2; k = max(1, int(s / 3)); m = 8; h, w = H_ // k + 2 * m, W_ // k + 2 * m; b = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), s / k * (a or 1), sigmaY=s / k)[m:-m, m:-m]; b = cv2.resize(b, (W_, H_), interpolation=cv2.INTER_CUBIC); return b / b.std()
lis = lambda t, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))
gros, moyen, petit, fin, grain = bruit(.085, 1), bruit(.030, 2), bruit(.010, 3), bruit(.0040, 4), bruit(.0017, 5)
d = (YY - yc(XX)) / np.hypot(1, pente(XX)); r = np.minimum(np.abs(d - TRAIT), np.abs(d + TRAIT)) + .0004 * fin + .0006 * petit; sil = 1 - lis(r, .0074, .0098)      # 1 au fond d'une ornière
bord = lis(XX + .0016 * moyen + .0012 * petit, -.0015, .0075) * (1 - lis(XX + .02 * gros, .80, .90)) * (1 - lis(YY + .035 * gros + .012 * moyen, .25, .36)) * lis(YY + .025 * gros + .010 * moyen, -.262, -.195)
pres = np.exp(-(d / .085) ** 2)                                            # le tapis est plus épais près de la route
T = (.0021 + .0008 * pres + .00055 * gros + .00030 * moyen + .00010 * petit) * bord; T = np.maximum(T, .0008 * bord)      # couche douce et continue : seul le pourtour s'éclaircit
bourrelet = .0015 * np.exp(-((r - .0122) / .0026) ** 2) * np.clip(.80 + .30 * moyen + .22 * petit, .15, 1.6) * bord
h = (T + bourrelet) * (1 - sil) + (.00014 * petit + .00020 * fin + .00022 * grain) * np.clip(T / .0010, 0, 1) * (1 - .8 * sil) - .0007 * (1 - np.clip(bord, 0, 1)) - .00025
h = np.where(sil > .5, np.minimum(h, -.00025 + .00022 * np.clip(fin - .7, 0, 2)), h).astype(np.float32); couvert = h > .00005; print("tapis : épaisseur moyenne %.1f mm, bois nu %.0f %%" % (h[couvert].mean() * 1e3, 100 * (~couvert).mean()))
# ---- lignes gardées : fines près de la route, plus larges ailleurs
L = [0]
while L[-1] < H_ - 4: yy = y[L[-1]]; L.append(L[-1] + (1 if -.085 < yy < .085 else 2))
L = np.array([q for q in L if q < H_])
def lit(px, py): i = np.clip(np.round((py - Y0) / PAS).astype(int), 0, H_ - 1); j = np.clip(np.round((px - X0) / PAS).astype(int), 0, W_ - 1); return h[i, j], sil[i, j], bord[i, j]
# ---- grains : posés sur le tapis, plus nombreux au bord des ornières et là où le tapis s'arrête
def seme(n, fx, fy, garde, q):
    r_ = np.random.default_rng(q); px = r_.uniform(*fx, n); py = r_.uniform(*fy, n); z, s, b = lit(px, py); return px, py, z, s, b, r_
P = []
px, py, z, s, b, r_ = seme(230000, (.0, .82), (-.15, .16), 1, 7); k = r_.random(len(px)) < np.where(s > .5, .11, np.where(z > .00005, .52, .50 * np.clip(b * 2.2, .05, 1))); P.append(np.stack([px, py, np.maximum(z, 0) + .00010], 1)[k])
px, py, z, s, b, r_ = seme(90000, (.0, .88), (-.27, .42), 1, 8); k = (r_.random(len(px)) < np.where(z > .00005, .30, .30 * np.clip(b * 1.6, .06, 1))) & ((py < -.15) | (py > .16)); P.append(np.stack([px, py, np.maximum(z, 0) + .00010], 1)[k])
m = 900; q = np.stack([-np.abs(g.gamma(1.1, .012, m)), g.normal(0, .075, m), np.zeros(m)], 1); q[:, 2] = -1.; P.append(q)      # quelques grains sur le bord de la feuille (z = -1 : à poser sur le papier)
P = np.concatenate(P); ech = np.clip(np.exp(g.normal(math.log(.50), .42, len(P))), .20, 1.55); print("grains", len(P))
# ---- éclats : petits copeaux plats
m = 4200; e = np.stack([g.uniform(.002, .86, m), g.normal(.03, .15, m)], 1); z, s, b = lit(e[:, 0], e[:, 1]); k = (s < .2) & (b > .25) & (e[:, 1] > -.25); E = np.c_[e, np.maximum(z, 0)][k]; print("éclats", len(E))
np.savez_compressed(D + "/tapis.npz", x=x.astype(np.float32), y=y[L].astype(np.float32), h=h[L].astype(np.float32), grains=P.astype(np.float32), ech=ech.astype(np.float32), eclats=E.astype(np.float32), pas=PAS, coin=np.array([X0, Y0]), plein=h[::2, ::2].astype(np.float16))
v = np.clip((h - h.min()) / (.007) * 255, 0, 255).astype(np.uint8); cv2.imwrite(D + "/tapis.jpg", cv2.resize(v[::-1], None, fx=1.2, fy=1.2))
