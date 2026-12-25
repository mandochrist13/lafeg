"""Plan n1 « Le nom sur la pierre » : géométrie, caméra et lumière communes à n1_prep.py (relief), n1.py (Blender) et n1_fini.py (finition). Python + numpy seulement.

Repère (celui de p2) : x vers la droite, y vers le fond (la porte est dans le plan y = 0, comme dans p2), z vers le haut. L'appareil est dehors, du côté y < 0.
La dernière image reprend EXACTEMENT la caméra de la première image de p2 : la porte tombe au même endroit du cadre."""
import math
import numpy as np

LAST = 96
FPS = 24
# ------------------------------------------------------------------ architecture (m)
YW = -1.20                      # face extérieure de la muraille ; la porte est 1,20 m derrière
K = (21.75 + YW) / 21.75        # l'ouverture, plus proche de l'appareil que la porte de p2, est réduite d'autant : même contour à l'image
R = 2.20 * K                    # demi-largeur et rayon de l'arche (2,08 m)
ZS = .99 + (4.95 - .99) * K     # naissance de l'arche (4,73 m)
ZA = ZS + R                     # clé (6,81 m)
ZP = .23                        # niveau du palier devant la porte
YP = -3.05                      # nez du palier
ANN = .40                       # largeur de l'anneau de claveaux : la pierre gravée repose dessus
DALLE = (-4.76, 4.76, 7.22, 9.24)       # pierre gravée : x0, x1, z0, z1 (son bord haut est hors champ à la fin)
LIG1 = (7.875, .665)            # COLAS GABON : pied des lettres, hauteur
LIG2 = (7.335, .325)            # GROUPE BOUYGUES
LARG1, LARG2 = 8.30, 6.10       # longueurs visées
CORDON = (10.55, 10.93)         # corniche au-dessus de l'inscription
CF_X, CF_L, CF_P = 5.42, 2.24, 1.35     # contreforts : bord intérieur, largeur, saillie au pied
CF_Z = (6.15, 7.05)             # haut de la face, haut du glacis contre le mur
HAUT = 15.2

# ------------------------------------------------------------------ soleil : bas, de la gauche, rasant (16,5 degrés du mur)
AZ, EL = math.radians(16.5), math.radians(14.5)
SOLEIL = np.array([-math.cos(EL) * math.cos(AZ), -math.cos(EL) * math.sin(AZ), math.sin(EL)])


def smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * t * (t * (6 * t - 15) + 10)


def pchip(keys, f):
    """interpolation cubique monotone : ni rebond ni à-coup."""
    x = np.array([k[0] for k in keys], float); y = np.array([k[1] for k in keys], float)
    if f <= x[0]: return float(y[0])
    if f >= x[-1]: return float(y[-1])
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = int(np.clip(np.searchsorted(x, f) - 1, 0, len(h) - 1)); t = (f - x[i]) / h[i]
    return float(y[i] * (2 * t**3 - 3 * t**2 + 1) + m[i] * h[i] * (t**3 - 2 * t**2 + t) + y[i + 1] * (-2 * t**3 + 3 * t**2) + m[i + 1] * h[i] * (t**3 - t**2))


# ------------------------------------------------------------------ caméra : 28 mm ; tout près des lettres, en contre-plongée, puis recul en grue qui descend
FOCALE = 28.0
CAM1, VISE1 = np.array([.05, -21.75, .99]), np.array([.02, 0.0, 3.38])        # = p2, image 1
CAM0, VISE0 = np.array([-3.75, YW - 3.90, 6.75]), np.array([-1.30, YW, 8.10])
ROULIS0 = math.radians(-6.0)                                                   # léger dévers au départ : la ligne de lettres ne tombe pas
ARRIVEE = 90                                                                   # immobile ensuite


def avance(f):
    """0 → 1 : la grue est déjà lancée à la coupe, prend de la vitesse, puis se pose."""
    u = min(1.0, max(0.0, (f - 1) / (ARRIVEE - 1))); v0 = .62                  # quintique : pente v0 au départ, arrivée à vitesse et accélération nulles
    return min(1.0, v0 * u + (10 - 6 * v0) * u**3 + (-15 + 8 * v0) * u**4 + (6 - 3 * v0) * u**5)


def chemin(f):
    e = avance(f); d0, d1 = YW - CAM0[1], YW - CAM1[1]
    d = d0 * (d1 / d0) ** (e ** .92) * .55 + (d0 + (d1 - d0) * e) * .45         # recul : entre l'exponentielle (agrandissement régulier) et la droite
    w = (d - d0) / (d1 - d0); q = 1 - (1 - e) ** 1.7
    x = CAM0[0] + (CAM1[0] - CAM0[0]) * q; z = CAM0[2] + (CAM1[2] - CAM0[2]) * (.35 * w + .65 * e)
    a = 1 - (1 - e) ** 1.35                                                    # le regard rejoint l'axe un peu avant le corps
    vx = VISE0[0] + (VISE1[0] - VISE0[0]) * a; vz = VISE0[2] + (VISE1[2] - VISE0[2]) * (e ** 1.25); vy = YW * (1 - e)
    return (x, YW - d, z), (vx, vy, vz)


def roulis(f): return ROULIS0 * (1 - avance(f)) ** 2.5
