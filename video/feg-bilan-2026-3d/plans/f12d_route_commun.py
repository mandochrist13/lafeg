"""f12d_route_commun.py : temps, géométrie et caméra du plan « la feuille de route » (numpy seul : sert à la scène, au dessin de la feuille, à la sciure, à l'animatique et à la finition).
Repère local (mètres) : x = 0 au bord droit de la feuille, là où le camion en sort ; y = 0 au milieu de la route, vers le fond ; z = 0 sur l'établi. ANCRE place ce repère dans l'atelier.
Contrôle instantané du cadre et du minutage, sans Blender : venv/bin/python plans/f12d_route_animatique.py"""
import math
import numpy as np
# ------------------------------------------------------------------ INSTANTS (images, 24 par seconde ; 1 = première image du plan) : c'est ici que l'on décale un geste
DUREE, MARGE = 160, 8                                                     # images montées, images de sécurité après la coupe
DERNIERE = DUREE + MARGE
F_BORD = 62                                                              # les roues avant quittent la feuille (visible à 2,54 s : sur le mot « route » de « a pris la route ») : ne pas déplacer
F_MOUILA = 104                                                             # le nez du camion arrive au panneau « Mouila » (4,33 s)
F_FREIN = 127                                                            # il commence à ralentir
F_LIBRE = 134                                                            # son nez arrive à la planchette « Libreville » (5,6 s)
F_ARRET = 149                                                            # arrêté (6,2 s) ; petit tangage d'arrêt ensuite
VITESSE = .0056                                                          # mètres par image (13,4 cm par seconde)
# ------------------------------------------------------------------ cotes
ANCRE = (-1.95, .15, .88)
FX0, FX1, FY0, FY1 = -.560, .0, -.160, .236                              # la feuille : bords gauche, droit, proche, lointain
AV, AR, NEZ, VOIE = .0600, -.0520, .0888, .0540                           # essieux avant et arrière, pare-chocs, voie (jouet_camion)
TRAIT = .0285                                                            # demi-écart des deux traits de crayon, et des deux ornières
XT, YT, CAP = -.368, .1440, .0450                                        # titre : début, ligne de base, hauteur des capitales
MOT, XM, YM, CAPM = "corridor logistique", -.1780, .0205, .0150             # au crayon sous la route, comme un nom de rue : début, écart de la ligne de base au trait du bas, hauteur des capitales ; il suit la courbe de la route
MOUILA, LIBREVILLE = (.074, .032, .0990, .064), (.112, .039, .0850, .058)     # panneaux : largeur, hauteur, hauteur du centre, écart à la route


def yc(x):
    """milieu de la route : une courbe molle, à plat au bord de la feuille"""
    x = np.asarray(x, float); return .0085 * np.sin(2 * np.pi * x / .60 + .35) - .0085 * math.sin(.35)


def pente(x): return .0085 * 2 * np.pi / .60 * np.cos(2 * np.pi * np.asarray(x, float) / .60 + .35)


def chemin(f):
    """abscisse du milieu du camion à l'image f (nombre réel admis)"""
    x0 = -AV + (min(f, F_FREIN) - F_BORD) * VITESSE
    if f <= F_FREIN: return x0
    T = F_ARRET - F_FREIN; t = min(1., (f - F_FREIN) / T); return x0 + VITESSE * T * (t - t ** 2.2 / 2.2)      # freinage doux d'abord, puis franc


def distance(f):
    """chemin parcouru par les roues (m), le long de la courbe"""
    x = np.linspace(chemin(1), chemin(f), 200); return float(np.sum(np.hypot(np.diff(x), np.diff(yc(x)))))


X_MOUILA = chemin(F_MOUILA) + NEZ + .004
X_LIBRE = chemin(F_LIBRE) + NEZ + .018 + LIBREVILLE[0] / 2                 # le poteau, au milieu de la planchette
SOLEIL = (.480, 1.90, .200)                                               # l'ampoule basse, au fond : à l'arrêt, elle brille entre la cabine et « Libreville »
X_FIN = chemin(F_ARRET)


# ------------------------------------------------------------------ caméra : repères (image, valeur), reliés par des droites puis lissés (σ en images) : jamais d'à-coup, déjà en mouvement à la première image
def lisse(R, f, sigma=9.):
    R = np.asarray(R, float); k = np.arange(-36, 37); w = np.exp(-.5 * (k / sigma) ** 2); w /= w.sum(); x = f + k; v = np.interp(x, R[:, 0], R[:, 1]); a, b = R[0], R[1]; v = np.where(x < a[0], a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0]), v); return float((v * w).sum())


OBJECTIF = 32.
# avance de la caméra sur le camion ; distance à la route ; hauteur ; point visé : avance, écart à la route, hauteur
C_X = [(1, .165), (30, .112), (62, .052), (84, .040), (104, .042), (149, .050), (190, .056)]
C_Y = [(1, -.276), (40, -.286), (90, -.352), (110, -.360), (190, -.368)]
C_Z = [(1, .350), (34, .328), (62, .212), (86, .080), (100, .050), (190, .046)]
V_X = [(1, .165), (30, .113), (62, .056), (84, .044), (104, .046), (149, .054), (190, .060)]
V_Y = [(1, .0340), (34, .0325), (62, .010), (90, .0), (190, .0)]
V_Z = [(1, .0), (34, .002), (62, .018), (90, .0470), (190, .0480)]


def suit(f, sigma=8.): k = np.arange(-24, 25); w = np.exp(-.5 * (k / sigma) ** 2); return float((np.array([chemin(f + q) for q in k]) * w).sum() / w.sum())


def cadre(f):
    """→ position de la caméra, point visé (repère local)"""
    x = suit(f); return (x + lisse(C_X, f), lisse(C_Y, f), lisse(C_Z, f)), (x + lisse(V_X, f), lisse(V_Y, f), lisse(V_Z, f))


if __name__ == "__main__": print("arret du camion %.3f, nez %.3f ; Mouila %.3f ; Libreville %.3f ; depart %.3f" % (X_FIN, X_FIN + NEZ, X_MOUILA, X_LIBRE, chemin(1)))
