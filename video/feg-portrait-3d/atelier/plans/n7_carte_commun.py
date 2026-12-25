"""n7_carte_commun.py : réglages partagés du plan n7 « Mille » (instants, caméra, soleil, échelle). Lu par Blender, la finition et le mixage du son."""
import math
LAST = 153; IPS = 24
f_de = lambda s: s * IPS + 1                                        # seconde du plan → numéro d'image
VOIX = {"mille": 1.15, "salaries": 2.07, "derriere_eux": 2.79, "familles": 3.68, "gabonaises": 4.73, "fin": 5.36}
HS = 41.4                                                             # hauteur de la foule (m), du nord au sud
LENS = 28.0                                                           # focale (mm), capteur 36 mm
H0, H1 = 7.1, 89.3                                                    # altitude de départ et d'arrivée (m)
DEPART = (1.9, 6.9)                                                  # point survolé au départ : limite des bandes verte et jaune
ARRIVEE = (0.0, 0.0)
AZ, EL = math.radians(188), math.radians(30)                          # soleil de fin d'après-midi : à l'ouest, un peu au sud ; 30° de haut
SUN = (math.cos(AZ) * math.cos(EL), math.sin(AZ) * math.cos(EL), math.sin(EL))
SOLEIL = (1.0, .70, .43)


_V = [(0., .075), (.5, .135), (1.1, .30), (1.68, .49), (2.2, .64), (2.8, .86), (3.15, .97), (3.5, .97), (4.0, .64), (4.4, .30), (4.73, .125), (5.2, .040), (5.8, .015), (6.4, .008)]        # vitesse de montée (part de log d'altitude par seconde) : déjà en mouvement au premier temps fort, élan sur « derrière eux », arrivée sur « gabonaises »


def _pas(t):
    """spline de Catmull-Rom sur _V"""
    if t <= _V[0][0]: return _V[0][1]
    if t >= _V[-1][0]: return _V[-1][1]
    i = next(k for k in range(len(_V) - 1) if t <= _V[k + 1][0]); g = lambda k: 0. if k in (0, len(_V) - 1) else (_V[k + 1][1] - _V[k - 1][1]) / (_V[k + 1][0] - _V[k - 1][0]); h = _V[i + 1][0] - _V[i][0]; u = (t - _V[i][0]) / h
    return _V[i][1] * (2 * u ** 3 - 3 * u * u + 1) + g(i) * h * (u ** 3 - 2 * u * u + u) + _V[i + 1][1] * (3 * u * u - 2 * u ** 3) + g(i + 1) * h * (u ** 3 - u * u)


_N = 3000; _T = [i * (LAST - 1) / IPS / _N for i in range(_N + 1)]; _C = [0.0]
for _i in range(_N): _C.append(_C[-1] + (_pas(_T[_i]) + _pas(_T[_i + 1])) / 2)


def montee(f):
    """0 → 1 : part du chemin (en log d'altitude) à l'image f"""
    t = max(0., min(1., (f - 1) / (LAST - 1))) * _N; i = min(_N - 1, int(t)); return (_C[i] + (_C[i + 1] - _C[i]) * (t - i)) / _C[-1]


def altitude(f): return H0 * (H1 / H0) ** montee(f)


def camera(f):
    """→ x, y, z, cap (rad), roulis et tangage résiduels du drone (rad)"""
    h = altitude(f); u = (h - H0) / (H1 - H0); t = (f - 1) / IPS
    n = lambda k, w: math.sin(t * w + k) + .5 * math.sin(t * w * 2.17 + 2.3 * k) + .25 * math.sin(t * w * 4.3 + 5.1 * k)
    a = .0021 * (1 - .55 * u)
    x = DEPART[0] + (ARRIVEE[0] - DEPART[0]) * u + .004 * h * n(1.1, 1.0) * (1 - .7 * u); y = DEPART[1] + (ARRIVEE[1] - DEPART[1]) * u + .004 * h * n(3.7, .85) * (1 - .7 * u)
    return x, y, h, math.radians(4.4) * (1 - montee(f)) ** 1.15 + .0012 * n(6.3, .7) * (1 - .8 * u), a * n(2.2, 1.7), a * n(4.4, 1.5) + math.radians(3.2) * (1 - montee(f)) ** 2


# ------------------------------------------------------------------ plan du chantier (m) : lu par le sol (traces) et par la scène
SOL = (-66., 66., -33., 33.)                                            # emprise de la carte du sol : x0, x1, y0, y1
def lisiere(y): return 41.5 + 2.2 * math.sin(.17 * y + 1.0) + 1.3 * math.sin(.43 * y + 2.2) + .7 * math.sin(1.1 * y) - 3.2 * math.exp(-((y - 22) / 7) ** 2)   # abscisse de la lisière
ENGINS = [  # (modèle, x, y, cap en degrés)
    ("camion", -45.6, 18.6, -58), ("camion_vide", -40.6, 19.6, -56), ("camion2", -35.4, 21.2, -61),
    ("pelle", -30.6, -17.2, 0), ("camion", -40.5, -11.0, 24), ("rouleau", -24.0, 17.6, 14), ("pickup", -52.0, -5.5, 82), ("pickup2", -15.6, 20.6, 197), ("chargeuse", 26.6, 15.2, 28), ("camion2", 31.5, -20.4, 171)]
CONTENEURS = [("c_bleu", -52.6, 3.4, 91, 0), ("c_rouille", -49.7, 3.0, 88.5, 0), ("c_gris", -53.4, 11.0, 87, 1), ("c_vert", -55.2, -14.0, 4, 0)]
BUSES = [(23.6, -17.6, 12), (27.6, -16.5, 9), (21.4, -21.6, 15)]
FERS = [(30.6, 2.4, 83), (28.4, -1.2, 71), (33.6, -1.6, 96)]
TAS = [("terre", -38.0, -19.6, 4.3, 2.3), ("terre", -33.6, -22.8, 3.0, 1.5), ("gravier", 32.2, 18.0, 3.8, 2.1), ("gravier", 29.5, 22.6, 3.4, 1.8), ("terre", 35.0, 23.6, 3.0, 1.5)]
FLAQUES = [  # (x, y, demi-longueur, demi-largeur, angle)
    (-28.8, 3.2, 3.6, 1.05, 74), (-30.6, -3.6, 2.4, .70, 98), (-25.8, 9.4, 1.5, .46, 55), (-34.5, 9.6, 1.9, .55, 80), (-22.4, -12.6, 1.6, .50, -38), (-17.0, -18.2, 1.9, .48, -44), (6.4, -22.6, 2.1, .42, 8), (-37.4, -4.6, 1.5, .45, 30),
    (25.4, -9.4, 1.6, .52, 76), (27.0, 6.8, 1.1, .36, 100), (21.6, 20.6, 1.7, .44, 12), (-4.6, 22.9, 1.3, .34, -6), (15.6, -17.4, 1.1, .38, 20), (-19.6, 13.0, .9, .30, 40)]
