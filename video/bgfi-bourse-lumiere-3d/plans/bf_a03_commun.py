"""A03 « Seule, puis réunies » (9,75 → 19,50 s) : ce que partagent Blender et la finition (numpy seulement).
Repère du plan, en mètres : x vers la droite (le long de la rive, vers le phare), y vers la terre, z au-dessus de l'eau. La caméra est sur l'eau, vers y = -600."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K
def pas(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def s5(t): t = np.clip(t, 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
# ---------------------------------------------------------------- caméra
FOC = 40.0
def camera(t):
    """position, cible, focale"""
    g = s5((t - 12.9) / 5.6); m = np.clip((t - 16.9) / 2.6, 0, 1) ** 2.0; x = -128 + 172 * g + .8 * (t - 9.75); y = -440 + 62 * g; z = 3.0 + 70 * m; lacet = math.radians(1.95 + 29.05 * s5((t - 12.6) / 5.7)); tang = math.radians(3.6 - 1.5 * s5((t - 12.3) / 2.6) - 5.6 * s5((t - 16.9) / 2.8)); p = np.array([x, y, z]); d = np.array([math.sin(lacet) * math.cos(tang), math.cos(lacet) * math.cos(tang), math.sin(tang)]); return p, p + d * 600, FOC
# ---------------------------------------------------------------- terrain
def rive(x): x = np.asarray(x, float); return 9 * np.sin(x / 83 + .4) + 5 * np.sin(x / 31 + 1.7) + 430 * pas(x, 285, 930) - 150 * pas(-x, 300, 640)
_g = np.random.default_rng(31); G = [(_g.uniform(.5, 2.4), _g.uniform(.5, 2.4), _g.uniform(0, 6.28), _g.uniform(0, 6.28), _g.uniform(.3, 1)) for _ in range(10)]
def bruit(x, y, e): return sum(np.sin(x / e * a + y / e * b * .7 + p) * np.cos(y / e * b + q) * c for a, b, p, q, c in G) / 3.0
def relief(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = y - rive(x); z = -2.2 + 3.9 * pas(d, -5, 5) + 1.2 * pas(d, 5, 40) + 15 * pas(d, 45, 260) + (46 + 9 * bruit(x, y, 170)) * pas(d, 110, 560) * np.exp(-((x - 640) / 330) ** 2) + 9 * bruit(x, y, 120) * pas(d, 90, 320); return z + pas(y, 560, 1620) * (128 + 40 * bruit(x, y, 520)) + pas(y, 1700, 3400) * (90 + 60 * bruit(x + 900, y, 900))
# ---------------------------------------------------------------- la route qui monte la colline
_P = np.array([(352, 40), (384, 110), (420, 200), (400, 310), (330, 430), (232, 540), (110, 660), (0, 770), (-26, 868), (52, 938), (190, 984), (330, 1040), (398, 1120), (352, 1204), (228, 1262), (98, 1330), (34, 1420), (86, 1510), (196, 1580), (262, 1690), (230, 1840)], float); _P[:2, 1] += rive(352) * np.array([.95, .5])
def courbe(P, k=1800):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], k); m = np.gradient(P, d, axis=0); i = np.clip(np.searchsorted(d, t) - 1, 0, len(P) - 2); h = (d[i + 1] - d[i])[:, None]; u = ((t - d[i]) / h[:, 0])[:, None]; return (2 * u**3 - 3 * u**2 + 1) * P[i] + (u**3 - 2 * u**2 + u) * h * m[i] + (3 * u**2 - 2 * u**3) * P[i + 1] + (u**3 - u**2) * h * m[i + 1]
R = courbe(_P); _t = np.gradient(R, axis=0); _t /= np.linalg.norm(_t, axis=1)[:, None]; RT = _t; RN = np.c_[-_t[:, 1], _t[:, 0]]; RA = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; RZ = np.convolve(np.pad(relief(R[:, 0], R[:, 1]), 40, "edge"), np.ones(81) / 81, "valid") + .5
# ---------------------------------------------------------------- l'usine (face à nous) et ses emprises
UX, UL, UP, UH = 232.0, 126.0, 58.0, 13.0; UY = float(rive(UX)) + 92.0; UZ = 3.4
# ---------------------------------------------------------------- maisons de la rive : (x, y, z, angle, L, l, h, rang) et lampes
SEULE = np.array([-180.0, float(rive(-180)) - 25.0, 2.35])                                     # NOTRE lampe, au bout du petit ponton
def front(x):
    """instant où la lumière arrive au droit de x, le long de la rive"""
    return np.interp(x, [-420, -300, -215, -180, -145, -60, 60, 170, 330, 520, 760], [15.1, 14.3, 13.25, 12.45, 12.75, 13.45, 14.35, 15.05, 15.95, 16.75, 17.45])
def _libre(x, y, r, occ):
    if np.min(np.linalg.norm(R - (x, y), axis=1)) < r + 11: return False
    if UX - UL / 2 - 58 < x < UX + UL / 2 + r + 8 and UY - UP / 2 - 26 - r < y < UY + UP / 2 + r + 10: return False
    return all((x - a) ** 2 + (y - b) ** 2 > (r + c) ** 2 for a, b, c in occ)
def _sites():
    g = np.random.default_rng(77); occ = [(-180., float(rive(-180)) + 13, 9.5)]; M = [(-180., float(rive(-180)) + 13., -.06, 11.5, 8.4, 3.2)]; I = []
    for x, d, a, n, e in ((452, 205, .25, 7, 5), (392, 215, .1, 6, 4), (560, 262, .3, 7, 6), (612, 236, .36, 6, 5), (670, 270, .3, 7, 6), (560, 330, .25, 6, 6), (640, 336, .3, 8, 7), (486, 345, .1, 6, 5), (716, 330, .35, 6, 7), (584, 400, .2, 7, 6), (668, 410, .25, 6, 7), (500, 215, .2, 6, 5), (770, 392, .4, 7, 6), (520, 420, .15, 6, 6)):
        y = float(rive(x)) + d
        if _libre(x, y, n * 2.3, occ): I.append((x, y, a, n, e)); occ.append((x, y, n * 2.75))
    for r_, (d0, d1, n) in enumerate(((13, 17, 60), (36, 48, 60), (66, 120, 90), (120, 300, 110))):
        for _ in range(n * 30):
            if sum(1 for m in M if m[-1] == r_ + 100) > n: break
            x = g.uniform(-440, 800); y = float(rive(x)) + g.uniform(d0, d1); e = 10.2 if r_ < 2 else 11.5
            if _libre(x, y, e, occ): M.append((x, y, g.normal(0, .16) + .10 * (x > 300), g.uniform(8.5, 13.5), g.uniform(7, 9), g.uniform(2.9, 3.4))); occ.append((x, y, e))
    return M, I, occ
MAISONS, IMMEUBLES, OCC = _sites()
def _lampes():
    g = np.random.default_rng(5); P, T, W = [SEULE], [-99.], [9.5]
    for k, (x, y, a, L, l, h) in enumerate(MAISONS):
        z = float(relief(x, y)); c, s_ = math.cos(a), math.sin(a); u = g.uniform(-.32, .32) * L; v = -l / 2 - .75; d = y - float(rive(x))
        if k == 0: continue
        P.append((x + u * c - v * s_, y + u * s_ + v * c, z + g.uniform(1.7, 2.5))); T.append(float(front(x)) + max(d - 14, 0) / 95 + g.normal(0, .11)); W.append(g.uniform(5.5, 11))
        if d < 60 and g.random() < .55: q = g.uniform(-.5, .5) * L * 1.3; P.append((x + q, float(rive(x + q)) + g.uniform(3.5, 7.5), 1.9 + g.uniform(.4, 1.2))); T.append(float(front(x)) + g.normal(0, .16)); W.append(g.uniform(4.5, 9))
    return np.array(P), np.array(T), np.array(W)
LAMPES, TL, IL = _lampes()                     # position, instant d'allumage, intensité (W/sr)
HEURE_MAISON = [float(front(m[0])) + max(m[1] - float(rive(m[0])) - 14, 0) / 95 + .05 for m in MAISONS]; HEURE_MAISON[0] = -99.
# ---------------------------------------------------------------- lampadaires : (position de la tête, instant)
def _lampadaires():
    """du quai jusqu'aux immeubles, deux files serrées (c'est là que l'on comprend « la route ») ; ensuite une file plus lâche qui s'en va dans la colline"""
    o, S1, S = [], 430.0, RA[-1]
    def pose(d, c, h): i = min(int(np.searchsorted(RA, d)), len(R) - 1); o.append((*(R[i] + RN[i] * c * 4.0), RZ[i] + 8.6, i, c, h))
    for d in np.arange(10, S1, 20.0):
        for c in (-1, 1): pose(d, c, 17.72 + .56 * d / S1)
    for k, d in enumerate(np.arange(S1 + 24, S - 5, 32.0)): pose(d, 1 if k % 2 else -1, 18.28 + .34 * ((d - S1) / (S - S1)) ** .8)
    return o
MATS = _lampadaires(); LMAT = np.array([(a, b, c) for a, b, c, *_ in MATS]); TMAT = np.array([m[-1] for m in MATS])
# cour de l'usine : projecteurs
PROJ = np.array([(UX - 112, UY - 40, 17.5), (UX - 70, UY - 47, 17.5), (UX - 24, UY - 47, 17.5), (UX + 22, UY - 47, 17.5), (UX + 62, UY - 42, 17.5)]); TPROJ = 17.40 + np.arange(5) * .07
PHARE = np.array([872.0, float(rive(872)) + 14.0]); HF = 46.0; PH3 = np.array([*PHARE, HF])                                 # le phare, au bout de la baie
if __name__ == "__main__":
    print("maisons", len(MAISONS), "immeubles", len(IMMEUBLES), "lampes", len(LAMPES), "mats", len(MATS), "phare", PH3)
    for t in (9.75, 12.4, 13.8, 15, 16, 17.5, 18.6, 19.46): p, c, f = camera(t); print(t, np.round(p, 1), "lacet", round(math.degrees(math.atan2(c[0] - p[0], c[1] - p[1])), 1), "allumees", int((TL < t).sum()))
