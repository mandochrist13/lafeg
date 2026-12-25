"""n7_commun.py : réglages partagés du plan n7 « Mille » (instants, caméra, soleil, échelle). Lu par Blender, la finition et le mixage du son."""
import math
LAST = 153; IPS = 24
f_de = lambda s: s * IPS + 1                                        # seconde du plan → numéro d'image
VOIX = {"mille": 1.15, "salaries": 2.07, "derriere_eux": 2.79, "familles": 3.68, "gabonaises": 4.73, "fin": 5.36}
HS = 41.4                                                             # hauteur de la foule (m), du nord au sud
LENS = 28.0                                                           # focale (mm), capteur 36 mm
H0, H1 = 7.4, 89.5                                                    # altitude de départ et d'arrivée (m)
DEPART = (-1.6, 6.9)                                                  # point survolé au départ : limite des bandes verte et jaune
ARRIVEE = (0.0, 0.0)
AZ, EL = math.radians(188), math.radians(27)                          # soleil de fin d'après-midi : à l'ouest, un peu au sud ; 27° de haut
SUN = (math.cos(AZ) * math.cos(EL), math.sin(AZ) * math.cos(EL), math.sin(EL))
SOLEIL = (1.0, .70, .43)


def _pas(t):
    """vitesse de montée (en log d'altitude) : départ déjà en mouvement, accélération sur « derrière eux », arrivée longue et douce"""
    s = lambda x: max(0., min(1., x)) ** 2 * (3 - 2 * max(0., min(1., x)))
    return .115 + .885 * s((t - .75) / 2.35) * (1 - s((t - 3.05) / 1.95)) - .1115 * s((t - 3.6) / 1.4)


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
