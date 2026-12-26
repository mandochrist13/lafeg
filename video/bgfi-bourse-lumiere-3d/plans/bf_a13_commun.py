"""A13 « Vingt étoiles » : mesures, calendrier. numpy seulement (Blender et finition). 78 images, 58,25 → 61,50 s.
Repère : la caméra est à l'aplomb de l'origine, regarde vers +y (l'eau) ; x vers la droite ; dessus des pavés à z = 0 ; mètres."""
import math
import numpy as np
import bf_commun as K
N = K.images("a13"); T = lambda f: K.temps("a13", f)
pas = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
PAVE = .49; COLS = [(i - 2) * PAVE for i in range(5)]; RANGS = [3.44 + i * PAVE for i in range(4)]                     # rang 0 : le plus proche
ETOILES = [(x, y) for y in RANGS for x in COLS]; RAYON, ALLONGE = .160, 1.24                                            # étirées en profondeur, comme les marquages au sol : l'image montre le dessin exact du logo
CORPS, ALL_T, Y_T = .164, 1.30, 2.880                                                                                   # corps du texte, étirement, ligne de base
MOTS = ("20 opérations", "de référence", "en CEMAC"); LARG = (5.48, 5.01, 4.28); ESP = 1.02; BLANC = .44           # largeurs en cadratins (Lato gras), blanc entre les mots où passe un joint
Y_BORD = 5.36                                                                                                             # fin des pavés, début des pierres de rive
CAM = (0., 0., 2.2); VISE = 29.35; FOC = 40.; MARGE = 1.045; NET = 3.85                                                   # hauteur, plongée (degrés), focale, marge calculée autour de l'image, mise au point
def mots():
    """[(texte, x de départ, largeur)] et abscisses des joints"""
    L = [w * CORPS * ESP for w in LARG]; b = BLANC * CORPS; x = -(sum(L) + 2 * b) / 2; R, J = [], []
    for m, w in zip(MOTS, L): R.append((m, x, w)); x += w + b; J.append(x - b / 2)
    return R, J[:-1]
# ---------------------------------------------------------------- la grappe passe hors champ, au fond, et monte : (instant, x, y, z du centre)
GRAPPE = [(58.10, -5.2, 11.6, 1.9), (58.75, -3.0, 10.8, 2.6), (59.40, -1.0, 10.0, 3.4), (60.20, 1.0, 9.4, 4.2), (61.50, 2.9, 9.0, 4.9)]
def poids(t):
    """part de chaque position calculée à l'instant t (fondu entre voisines)"""
    w = np.zeros(len(GRAPPE)); I = [g[0] for g in GRAPPE]
    if t <= I[0]: w[0] = 1; return w
    if t >= I[-1]: w[-1] = 1; return w
    i = max(k for k in range(len(I)) if I[k] <= t); u = (t - I[i]) / (I[i + 1] - I[i]); w[i], w[i + 1] = 1 - u, u; return w
# ---------------------------------------------------------------- rangs allumés, du fond vers nous : 5, 10, 15, 20 ; puis le texte
ALLUME = {3: 58.86, 2: 59.06, 1: 59.26, 0: 59.46}; ALLUME_T = 59.60
def front(t):
    """distance (m) jusqu'où la lumière chaude est venue vers nous"""
    P = [(58.20, 6.6), (58.86, 5.08), (59.06, 4.59), (59.26, 4.10), (59.46, 3.61), (59.62, 3.00), (59.95, 1.6), (60.4, .3)]; return float(np.interp(t, [p[0] for p in P], [p[1] for p in P]))
def derive(t):
    """petit mouvement de l'appareil, en mètres (x, y, z) : à peine une avancée"""
    u = (t - 58.25) / 3.25; e = u * u * (3 - 2 * u) * .5 + u * .5; return np.array([.035 * (e - .5), .16 * (e - .5), -.050 * (e - .5)])
LARGE = (0., .28, .20, .21, .31)                                                                                         # mélange fixe des places de la grappe, pour le laiton
