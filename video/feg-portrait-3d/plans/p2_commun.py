"""Plan 2 « La porte » : géométrie et rythme communs à p2.py (Blender) et p2_fini.py (finition). Python + numpy seulement.

Repère : x vers la droite, y vers le dehors (la porte est dans le plan y = 0), z vers le haut ; la salle est du côté y < 0. Mètres.
"""
import math
import numpy as np

LAST = 102
# ------------------------------------------------------------------ architecture
Z0 = 0.16                       # niveau du palier devant la porte (une marche au-dessus de la salle)
YM = -3.30                      # nez de la marche
RV = 2.20                       # demi-largeur (et rayon de l'arc) des vantaux
RP = 2.10                       # demi-largeur du passage derrière la feuillure : les vantaux le recouvrent de 10 cm
ZS = 4.95                       # naissance de l'arc (plein cintre) ; sommet des vantaux à 7,15 m
EP = 0.17                       # épaisseur d'un vantail
CHAN = 0.035                    # chanfrein du bout libre (la face du dehors est plus étroite)
JEU = 0.007                     # demi-jeu entre les vantaux fermés
AXE = (2.225, -0.055)           # axe des gonds du vantail droit (x, y) ; le gauche est symétrique
LARG = AXE[0] - JEU             # longueur d'un vantail depuis l'axe
BAS = Z0 + 0.026                 # bas des vantaux (jour sous la porte)
Y1 = 2.70                       # face extérieure de la muraille
HOMME = (0.02, -9.50)           # pieds de l'homme

# ------------------------------------------------------------------ soleil
AZ, EL = math.radians(2.9), math.radians(8.6)       # azimut par rapport à l'axe de la porte (+ = à droite), hauteur
SOLEIL = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)])
DISQUE = math.radians(0.80)     # diamètre apparent (soleil un peu voilé)


# ------------------------------------------------------------------ rythme
def pchip(keys, f):
    """interpolation cubique monotone (Fritsch–Carlson) : ni rebond ni à-coup."""
    x = np.array([k[0] for k in keys], float); y = np.array([k[1] for k in keys], float)
    if f <= x[0]: return float(y[0])
    if f >= x[-1]: return float(y[-1])
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[-1] = d[-1] * .5
    i = int(np.clip(np.searchsorted(x, f) - 1, 0, len(h) - 1)); t = (f - x[i]) / h[i]
    return float(y[i] * (2 * t**3 - 3 * t**2 + 1) + m[i] * h[i] * (t**3 - 2 * t**2 + t) + y[i + 1] * (-2 * t**3 + 3 * t**2) + m[i + 1] * h[i] * (t**3 - t**2))


# image → degrés : la porte cède (13), prend son élan, touche l'homme (40), ouverte aux trois quarts (64), finit en douceur
OUVERTURE = [(12, 0), (14, .8), (16.5, 1.7), (21, 4.9), (27, 11.4), (33, 18.6), (40, 26.8), (48, 37.4), (56, 48.0), (64, 56.6), (75, 65.0), (88, 71.0), (102, 74.0)]


def angles(f):
    """ouverture (radians) du vantail droit et du vantail gauche ; le gauche suit avec un léger retard."""
    return math.radians(pchip(OUVERTURE, f)), math.radians(.975 * pchip(OUVERTURE, f - 1.6))


def smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * t * (t * (6 * t - 15) + 10)


CAM0, CAM1 = (0.05, -21.75, 0.99), (-0.14, -20.15, 1.09)
VISE0, VISE1 = (0.02, 0.0, 3.38), (-0.02, 0.0, 3.48)
FOCALE = 28.0


def chemin(f):
    """caméra : position, point visé (avancée lente, départ et arrivée adoucis)."""
    t = (f - 1) / (LAST - 1); e = .72 * t + .28 * smooth(t); g = lambda a, b: tuple(p + (q - p) * e for p, q in zip(a, b))
    return g(CAM0, CAM1), g(VISE0, VISE1)


# ------------------------------------------------------------------ le soleil passe-t-il ? (lumière dans l'air, poussière, éblouissement)
def arc(x, z):
    """distance signée (m) au bord du passage : > 0 à l'intérieur."""
    d = np.where(z > ZS, RP - np.sqrt(x * x + (np.maximum(z, ZS) - ZS)**2), RP - np.abs(x))
    return np.minimum(d, z - Z0)


def doux(d, l):
    """0 → 1 quand la distance signée d passe de -l à +l (pénombre)."""
    t = np.clip(.5 + .5 * d / np.maximum(l, 1e-4), 0, 1); return t * t * (3 - 2 * t)


def plan_vantail(th, cote):
    """repère d'un vantail (cote = +1 droit, -1 gauche) : axe, direction axe → bout libre, direction de l'épaisseur (vers le dehors quand il est fermé)."""
    c, s = math.cos(th), math.sin(th)
    return (cote * AXE[0], AXE[1]), (-cote * c, -s), (-cote * s, c)


_SA, _CA, _TE = math.sin(AZ), math.cos(AZ), math.tan(EL)


def vantail(x, y, z, th, cote, eq=0.0, eh=0.0):
    """part du soleil arrêtée par un vantail : dans le plan horizontal, son ombre est l'intervalle couvert par ses quatre coins.
    eq, eh : demi-largeurs de lissage ajoutées (latérale, verticale), pour intégrer un tronçon de rayon sans grain."""
    (ax, ay), (ux, uy), (nx, ny) = plan_vantail(th, cote); n0 = -AXE[1]
    lat = lambda u, n: (ax + ux * u + nx * n) * _CA - (ay + uy * u + ny * n) * _SA       # abscisse perpendiculaire aux rayons
    pro = lambda u, n: (ax + ux * u + nx * n) * _SA + (ay + uy * u + ny * n) * _CA       # abscisse le long des rayons (vers le soleil)
    Q = [lat(-.03, n0), lat(LARG, n0), lat(LARG - CHAN, n0 + EP), lat(-.03, n0 + EP)]; q0, q1 = min(Q), max(Q)
    qa, qb = lat(0, n0 + EP / 2), lat(LARG, n0 + EP / 2); pa, pb = pro(0, n0 + EP / 2), pro(LARG, n0 + EP / 2)
    q = x * _CA - y * _SA; p = x * _SA + y * _CA
    e = np.clip((q - qa) / (qb - qa if abs(qb - qa) > 1e-3 else 1e-3), 0, 1); t = pa + (pb - pa) * e - p; u = e * LARG
    xf = AXE[0] - u; h = z + t * _TE; haut = ZS + np.sqrt(np.maximum(RV * RV - xf * xf, 0)); l = np.maximum(t, 0) * DISQUE * .5
    lq, lh = l + eq, l + eh
    return doux(q - q0, lq) * doux(q1 - q, lq) * doux(haut - h, lh) * doux(h - BAS, lh) * (t > 0)


def soleil_porte(x, y, z, f, ang=None, eq=.05, eh=.05):
    """part du soleil (0..1) qui arrive au point (x, y, z), porte et muraille comprises (sans l'homme).
    Pénombre élargie de 5 cm par défaut : c'est ce qu'il faut au recalage des images sautées (masque), sinon un filet clair borde l'ombre du vantail. Donner eq = eh = 0 pour la valeur exacte."""
    a, b = ang or angles(f); v = 1.0
    for yy in (EP, Y1):
        t = (yy - y) / _CA; l = np.maximum(t, 0) * DISQUE * .5
        v = v * np.where(t > 0, doux(arc(x + t * _SA, z + t * _TE), l + np.maximum(eq, eh)), 1.0)
    return v * (1 - vantail(x, y, z, a, 1, eq, eh)) * (1 - vantail(x, y, z, b, -1, eq, eh))
