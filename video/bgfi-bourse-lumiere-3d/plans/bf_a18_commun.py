"""Réglages communs aux plans bf_a18 « Une seule étoile reste » et bf_a19 « Le logo » (Blender, préparation, finition). numpy seulement.

Repère du film : x vers la terre (est), y vers le nord, z au-dessus de la mer moyenne ; mètres. Le phare est en (0, 0) : c'est l'étoile du logo.
A18 : images 1 à 90 (82,25 → 86,00 s). La caméra regarde exactement vers le bas, le nord est en haut de l'image : la mer à gauche, la terre à droite."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as C
RACINE = C.RACINE; DON = os.path.join(RACINE, "lib", "bf_a18"); MER = os.path.join(RACINE, "lib", "n10b")
LAST, FOC, CAPTEUR = C.images("a18"), 24.0, 36.0
def temps(f): return C.temps("a18", f)                               # secondes du film
def image(t): return C.image("a18", t)


# ------------------------------------------------------------------ mouvement : u va de 0 (au-dessus du quai) à 1 (la côte entière, le phare au centre), sans à-coup ; il continue un rien après la coupe
H0, H1, RECUL = 75.0, 320.0, -108.0                                   # altitudes de départ et d'arrivée (m), centre de départ (m au sud du phare)
_T = np.array([82.25, 82.60, 82.95, 83.30, 83.65, 84.00, 84.35, 84.70, 85.10, 85.50, 86.00, 86.60, 87.50])
_U = np.array([0.0, .050, .160, .350, .565, .735, .845, .910, .954, .980, 1.000, 1.012, 1.020])
def _spline(x, y, d0, d1):
    """dérivées secondes d'une courbe cubique lisse (C2), pentes imposées aux bouts"""
    n = len(x); h = np.diff(x); A = np.zeros((n, n)); b = np.zeros(n); A[0, 0], A[0, 1], b[0] = 2 * h[0], h[0], 6 * ((y[1] - y[0]) / h[0] - d0); A[-1, -1], A[-1, -2], b[-1] = 2 * h[-1], h[-1], 6 * (d1 - (y[-1] - y[-2]) / h[-1])
    for i in range(1, n - 1): A[i, i - 1], A[i, i], A[i, i + 1], b[i] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i], 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    return np.linalg.solve(A, b)
_M = _spline(_T, _U, .10, .004)
def avance(t):
    t = float(np.clip(t, _T[0] - .1, _T[-1])); i = int(np.clip(np.searchsorted(_T, t) - 1, 0, len(_T) - 2)); h = _T[i + 1] - _T[i]; a, b = (_T[i + 1] - t) / h, (t - _T[i]) / h
    return float(a * _U[i] + b * _U[i + 1] + ((a ** 3 - a) * _M[i] + (b ** 3 - b) * _M[i + 1]) * h * h / 6)
def bouge(t, k, w): return math.sin(t * w + k) + .5 * math.sin(t * w * 2.17 + 2.3 * k) + .25 * math.sin(t * w * 4.31 + 5.1 * k)
def position(f):
    t = temps(f); u = avance(t); h = H0 * (H1 / H0) ** u; v = .0011 * h * (1 - .75 * min(1, max(0, (t - 83.6) / 1.2)))       # léger bougé d'appareil, qui se calme avec l'arrivée
    uy = avance(t + .16 * float(pas_(t, 82.3, 83.0)) * (1 - float(pas_(t, 84.3, 86.2))))                                    # on glisse vers le nord un peu avant de monter : l'étoile entre plus tôt dans le cadre
    return np.array([5.0 * (1 - u) + v * bouge(t, .7, 1.7), RECUL * (1 - uy) + v * bouge(t, 3.9, 1.4), h])
def matrice(f):
    """caméra → monde (4x4), convention de Blender : l'appareil regarde -Z, le haut de l'image est +Y (le nord)"""
    M = np.eye(4); M[:3, 3] = position(f); return M
def cam(f, w=1600, h=670): return {"matrix": matrice(f).tolist(), "fx": FOC / CAPTEUR, "shift": [0, 0], "res": [w, h]}


# ------------------------------------------------------------------ soleil : le tout premier, bas, à l'est un peu sud (Libreville en décembre) : ombres longues vers la mer
EL, AZ = math.radians(16.0), math.radians(101.0)                      # hauteur ; azimut compté du nord vers l'est
SUN = np.array([math.cos(EL) * math.sin(AZ), math.cos(EL) * math.cos(AZ), math.sin(EL)])
F_SOLEIL, C_SOLEIL = 5.2, (1.0, .74, .47)                             # éclairement face au soleil, couleur
C_CIEL = (.52, .70, 1.0)


# ------------------------------------------------------------------ côte : une seule ligne nord-sud, à peine ondulée
def eau(y):
    """x du bord moyen de l'eau"""
    y = np.asarray(y, float); return -7.6 + 1.5 * np.sin(2 * np.pi * (y + 34) / 236) + .75 * np.sin(2 * np.pi * y / 97 + 1.1) + .28 * np.sin(2 * np.pi * y / 41 + 2.6)
def vers_terre(x, y):
    """distance au bord moyen de l'eau, > 0 côté terre"""
    return np.asarray(x, float) - eau(y)
PLAGE = 11.0                                                          # largeur de la plage, de l'eau aux premières plantes
PENTE = 1 / 7.5                                                       # la même que dans la simulation du ressac (n10b)
def pas_(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def profil(v):
    """altitude du sable selon la distance au bord de l'eau : pente, bourrelet, puis plat"""
    v = np.asarray(v, float); z = v * PENTE; h = 1.62; return np.where(z < h - .5, z, h - .5 * np.exp(-(z - (h - .5)) / .5))
def lisiere(y):
    """x des premières plantes"""
    y = np.asarray(y, float); return eau(y) + PLAGE + .9 * np.sin(2 * np.pi * y / 63 + .4) + .6 * np.sin(2 * np.pi * y / 23 + 1.9)


# ------------------------------------------------------------------ le port : la racine du quai, la route qui entre dans les terres
QUAI_N, QUAI_Z, QUAI_X = -107.5, 2.9, 3.0                             # bord nord du quai (y), hauteur de la dalle, x où le quai devient la route
def route(s):
    """axe de la route selon la distance s (m) comptée depuis x = QUAI_X, vers l'est puis un peu vers le sud-est"""
    s = np.asarray(s, float); x = QUAI_X + s; y = -116.0 - 7.0 * pas_(s, 25, 150) - .055 * np.clip(s - 60, 0, None); return np.stack([x, y], -1)
ROUTE_L = 7.2                                                         # largeur de la chaussée
def z_route(x): return QUAI_Z + .010 * np.clip(np.asarray(x, float) - QUAI_X, 0, None)
def chemin(y):
    """x du sentier de terre qui va du port au phare, derrière les premières plantes"""
    y = np.asarray(y, float); return lisiere(y) + 7.4 + 1.1 * np.sin(2 * np.pi * y / 71 + .8) + .35 * np.sin(2 * np.pi * y / 27)


MAISON = (5.8, -15.4, 2.95)                                           # la maison du phare (bf_phare.maison) : coin sud-ouest de la façade, qui regarde le sud ; 34,4 m de long, puis l'aile de 9 m
CLAIRIERE = (24.0, -5.5, 33.0, 18.0)                                  # centre et demi-axes (m)
# ------------------------------------------------------------------ lampes du port : (x, y, z, puissance, instant où elle s'éteint). Elles s'éteignent une à une, du port vers le phare
def _lampes():
    L = []; t0 = 82.72
    for i, x in enumerate((-58.0, -36.0, -14.0)): L.append((x, QUAI_N - 3.4, QUAI_Z + 8.0, 1.0))                # le long du quai
    for i, s in enumerate((8.0, 30.0, 52.0, 76.0, 102.0)): p = route(s); L.append((p[0], p[1] + ROUTE_L / 2 + 1.3, float(z_route(p[0])) + 7.5, 1.0))        # au bord de la route
    for y in (-96.0, -83.0, -70.0, -57.0, -44.0, -31.0): L.append((float(chemin(y)) - 1.9, y, 3.2 + 3.6, .30))       # petites lampes du sentier
    L += [(MAISON[0] + 9.0, MAISON[1] - 1.0, MAISON[2] + 6.2, .42), (MAISON[0] + 26.0, MAISON[1] - 1.0, MAISON[2] + 6.2, .42)]      # la rampe du nom, sur la maison du phare : la dernière
    n = len(L); return [(*l, t0 + 1.38 * (i / (n - 1)) ** .92) for i, l in enumerate(L)]
LAMPES = _lampes()
# ------------------------------------------------------------------ la file de lampes d'épargne : elle rentre dans les terres et reste allumée tant qu'on la voit
AVEC_FILE = False                                                     # retirée à la demande : vue une demi-seconde, la file ne se comprenait pas ; le quai et ses lampadaires suffisent
N_CHARIOTS, PAS_CHARIOT, V_FILE, S_TETE = 13, 3.05, 4.4, 26.0         # wagonnets, écart (m), vitesse (m/s), abscisse de la tête à 82,25 s
def file_(t):
    """[(x, y, cap)] du tracteur puis des wagonnets à l'instant t ; avant la route (s < 0), ils roulent droit sur le quai"""
    s0 = S_TETE + V_FILE * (t - 82.25); O = []
    for k in range(N_CHARIOTS + 1): s = s0 - (0 if k == 0 else .75 + PAS_CHARIOT * k + .16 * math.sin(k * 2.3)); p, q = route(s), route(s + .4); O.append((p[0], p[1] - .55 + .17 * math.sin(s * .16) + .05 * math.sin(k * 1.7), math.atan2(q[1] - p[1], q[0] - p[0]) + .027 * math.cos(s * .16)))
    return O


# ------------------------------------------------------------------ l'étoile : elle tourne à la vitesse du film (30 degrés par seconde), ralentit et s'arrête, grandes branches au nord, au sud, à l'est et à l'ouest
T_FREIN, T_ARRET = 83.75, 84.60
def angle(t):
    """radians, 0 = nord, vers l'est ; exactement 0 (modulo 90 degrés) à partir de T_ARRET"""
    w = 2 * math.pi / 12; D = T_ARRET - T_FREIN
    if t >= T_ARRET: return 0.0
    if t <= T_FREIN: return -w * (T_FREIN - t) - w * D * .5
    u = (t - T_FREIN) / D; return -w * D * (.5 - (u - (u ** 3 - .5 * u ** 4)))                       # vitesse w (1 - 3u² + 2u³) : départ et arrivée sans secousse
R_ETOILE = 286.0                                                       # longueur des grandes branches (px, image livrée 1920) quand elle est posée : 110 px du logo x 2,6


# ------------------------------------------------------------------ les deux silhouettes : sur le sable sec, au sud du phare, tournées vers la mer
GENS = ((-3.75, -53.2, "epaules_mere", 1.08, -84.0), (-3.30, -52.05, "ouvriere_petite", 1.10, -101.0))      # x, y, corps (lib/n7), échelle, cap (degrés)


# ------------------------------------------------------------------ carte de la plage (bf_a18_prep.py) : y de Y0 à Y1, distance à l'eau de VB à VH, M mètres par pixel
Y0_P, Y1_P, VB, VH, M_P, H_MAX = -170.0, 130.0, -8.0, 18.0, .05, .40
TX0, TX1 = -4.0, 76.0                                                 # carte de la terre (clairière, sentier, bords de route) : x de TX0 à TX1, mêmes y
QX0, QX1, QY0, ROUTE_S = -132.0, 16.0, -156.0, 170.0                  # cartes du quai et de la chaussée
# ------------------------------------------------------------------ forêt : modèles (nom, tirage, rayon, hauteur, palette, poids, réglages) ; posés à une échelle qui grandit vers l'intérieur
GRANDS = [("okoume1", 1, 5.4, 21, "okoume", 1.3, dict(tr=.47, nf=82, s=.125)), ("okoume2", 2, 6.3, 23.5, "okoume", .9, dict(tr=.52, nf=88, s=.13, clair=1)), ("okoume3", 3, 4.6, 19, "clair", .5, dict(tr=.44, nf=80, s=.12)), ("sombre1", 4, 4.6, 18, "sombre", .9, dict(tr=.36, nf=70, s=.105)), ("sombre2", 5, 5.8, 21, "sombre", .7, dict(tr=.58, nf=96, s=.14, plat=.62)),
          ("limba1", 6, 5.0, 19, "clair", .75, dict(tr=.55, nf=30, s=.19, asp=.32, mode="rosette", nt=26)), ("limba2", 7, 5.7, 21, "bleu", .85, dict(tr=.58, nf=32, s=.20, asp=.34, mode="rosette", nt=26)), ("limba3", 8, 4.4, 17, "okoume", .7, dict(tr=.46, nf=30, s=.16, asp=.30, mode="rosette", nt=24)), ("fin1", 9, 5.6, 19.5, "clair", .7, dict(tr=.62, nf=88, s=.128, asp=.40, mode="plume", plat=.45, ouvert=.35, nt=22, vide=.16)),
          ("fin2", 10, 6.4, 22, "bleu", .7, dict(tr=.66, nf=90, s=.134, asp=.40, mode="plume", plat=.42, ouvert=.45, nt=22, vide=.16)), ("liane1", 11, 4.7, 15.5, "liane", .55, dict(tr=.40, nf=74, s=.105, asp=.62, plat=.95, vide=.0)), ("liane2", 12, 5.6, 17, "liane", .35, dict(tr=.42, nf=74, s=.11, asp=.62, plat=.90, vide=.0)), ("parasol1", 13, 3.9, 14.5, None, .5, {}), ("parasol2", 14, 3.2, 12.0, None, .4, {})]
GEANTS = [("geant1", 15, 8.4, 30, "okoume", 1, dict(tr=.58, nf=86, s=.135, ouvert=.85, plat=.42, clair=1)), ("geant2", 16, 7.8, 28, "clair", 1, dict(tr=.72, nf=94, s=.140, asp=.40, mode="plume", ouvert=.9, plat=.36, vide=.16, clair=1)), ("geant3", 17, 9.0, 31, "gris", 1, dict(tr=.62, nf=34, s=.20, asp=.34, mode="rosette", ouvert=.8, plat=.44, clair=1))]
PETITS = [("petit1", 21, 2.6, 8.5, "sombre", dict(tr=.36, nf=70, s=.10)), ("petit2", 22, 2.9, 9.0, "okoume", dict(tr=.40, nf=30, s=.16, asp=.32, mode="rosette")), ("petit3", 23, 2.3, 7.5, "liane", dict(tr=.34, nf=70, s=.095, asp=.6, plat=.9)), ("petit4", 24, 3.1, 9.5, "bleu", dict(tr=.42, nf=76, s=.11))]
BUISSONS = [("buis1", 31, 1.55, 2.7, "liane", dict(tr=.27, nf=60, s=.080, asp=.6, plat=1.0, nl=9)), ("buis2", 32, 1.30, 2.2, "okoume", dict(tr=.26, nf=56, s=.080, plat=1.0, nl=8)), ("buis3", 33, 1.85, 3.2, "clair", dict(tr=.30, nf=26, s=.13, asp=.36, mode="rosette", plat=.9, nl=10)), ("buis4", 34, 1.45, 2.4, "bleu", dict(tr=.27, nf=60, s=.075, asp=.6, plat=1.0, nl=9))]
COCOS = [(10.5, 27, (4.3, 5.2), (-2.0, .8)), (8.6, 25, (4.0, 4.9), (-1.6, -.9)), (12.2, 28, (4.4, 5.3), (-1.2, 1.6)), (9.6, 26, (4.2, 5.0), (-2.6, .2))]      # hauteur, palmes, longueur des palmes, tête penchée vers la mer
def bruit_(x, y, f, g):
    x, y = np.asarray(x, float) * f, np.asarray(y, float) * f; xi, yi = np.floor(x), np.floor(y); u, v = x - xi, y - yi; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); h = lambda a, b: (np.sin(a * 127.1 + b * 311.7 + g * 74.7) * 43758.5453) % 1.0
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v
def sol_z(x, y):
    """altitude du terrain : plage, puis pente très douce et petites bosses ; aplani sous la route et sous la maison du phare"""
    x, y = np.asarray(x, float), np.asarray(y, float); v = vers_terre(x, y); z = profil(v) + .021 * np.clip(v - 12, 0, None) + pas_(v, 14, 40) * (1.5 * bruit_(x, y, 1 / 46, 3) + .5 * bruit_(x, y, 1 / 15, 4) - .9)
    s = np.clip(x - QUAI_X, 0, None); r = np.abs(y - route(s)[..., 1]); k = (1 - pas_(r, ROUTE_L / 2 + .8, ROUTE_L / 2 + 6)) * pas_(x, QUAI_X - 1, QUAI_X + 1); z = z * (1 - k) + (z_route(x) - .06) * k; q = 1 - pas_(np.hypot((x - 27) / 2.6, y + 9), 9, 15); return z * (1 - q) + np.minimum(z, 2.7) * q


# ------------------------------------------------------------------ clairière du phare et couloirs dégagés : pas d'arbre
def degage(x, y):
    """distance (m) à la première zone sans arbre ; négatif dedans"""
    x, y = np.asarray(x, float), np.asarray(y, float); d1 = (np.hypot((x - CLAIRIERE[0]) / CLAIRIERE[2], (y - CLAIRIERE[1]) / CLAIRIERE[3]) - 1) * CLAIRIERE[3]; s = np.clip(x - QUAI_X, 0, None); d2 = np.abs(y - route(s)[..., 1]) - (ROUTE_L / 2 + 2.6); d2 = np.where(x < 16, np.minimum(d2, np.maximum(-(y - QUAI_N) - 26, y - QUAI_N - 1.5)), d2)
    d3 = np.where((y > -104) & (y < -14), np.abs(x - chemin(y)) - .35, 9.0); return np.minimum(np.minimum(d1, d2), d3)


if __name__ == "__main__":
    for f in (1, 7, 12, 18, 24, 30, 36, 42, 48, 54, 60, 70, 80, 90, 100): p = position(f); print(f, "%.2f s  u %.3f  x %.1f y %.1f h %.1f  cadre y [%.0f, %.0f] largeur %.0f  angle %.1f" % (temps(f), avance(temps(f)), *p, p[1] - .314 * p[2], p[1] + .314 * p[2], 1.5 * p[2], math.degrees(angle(temps(f)))))
    print(np.round([(l[4]) for l in LAMPES], 2))
