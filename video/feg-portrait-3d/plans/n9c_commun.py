"""n9c_commun.py : mesures et calendrier du plan n9c « La feuille de route », lus par n9c_feuilles.py (papier), n9c.py (Blender), n9c_fini.py (finition) et le mixage du son. Python + numpy seulement.

Repère de la salle : x vers la droite, y vers le dehors (la porte est dans le plan y = 0), z vers le haut. Mètres ; images à 24 i/s, plan numéroté à partir de 1 ; seconde du plan = (image - 1) / 24.
Pour le son : T_ENVOL (la page part), POSES (secondes où les 257 autres feuilles touchent le sol, triées), T_DERNIERE (la page se pose, la 258e)."""
import math, os, random
import numpy as np
import p2_commun as P2
from p2_commun import Z0, YM, RV, RP, ZS, EP, CHAN, JEU, AXE, LARG, BAS, Y1, doux, arc, plan_vantail

LAST, FPS = 77, 24
SEC = lambda f: (f - 1) / FPS
# ------------------------------------------------------------------ le compte : 6 feuilles de large x 43 rangs = 258, page comprise
NX, NY = 6, 43
NB = NX * NY
assert NB == 258
LA, LO = .210, .297                                                  # A4, posées en long : 21 cm en travers, 29,7 cm dans le sens de la marche
PX, PY = .246, .336                                                  # pas moyen : 3,5 à 4 cm de pierre visible entre deux feuilles
NP = 10                                                              # rangs sur le palier, au-dessus de la marche ; les 33 autres dans la salle
Y_BAS, Y_HAUT = -3.365, -3.255                                       # bord du dernier rang de la salle, bord du premier rang du palier (nez de la marche : -3,312)


def rang_y(r):
    """centre du rang r (0 = au seuil, 42 = à nos pieds)"""
    k = NP - 1 - r
    return Y_HAUT + LO / 2 + k * PY if r < NP else Y_BAS - LO / 2 - (r - NP) * PY


PAGE = (33, 3)                                                       # place de la page (rang, colonne) : la dernière libre, là où l'œil la suit
MARCHE = (NP, 1)                                                     # la feuille à cheval sur la marche

# ------------------------------------------------------------------ calendrier (images)
F_NET = (1.0, 18.0)                                                  # la page est nette
F_ENVOL = 18.0                                                       # le courant d'air la prend
F_POINT = (18.5, 31.0)                                               # le point passe de la page à la salle
F_POSES = (9.0, 62.0)                                                # première et dernière des 257 autres feuilles
F_DERNIERE = 63.0                                                    # la page touche le sol
F_JOUR = (62.0, 77.0)                                                # la lumière de la porte gonfle


def calendrier():
    """image où chaque feuille touche le sol {(rang, colonne): image} : de plus en plus nombreuses, puis de plus en plus rares ; ordre tiré au hasard, jamais rang par rang."""
    al = random.Random(258); S = [(r, c) for r in range(NY) for c in range(NX) if (r, c) != PAGE]; a, b = F_POSES
    q = sorted(al.betavariate(2.35, 2.15) for _ in S); q = [(x - q[0]) / (q[-1] - q[0]) for x in q]; al.shuffle(S)
    return {s: a + (b - a) * x for s, x in zip(S, q)}


T_POSE = calendrier()
T_ENVOL, T_DERNIERE = SEC(F_ENVOL), SEC(F_DERNIERE)
POSES = sorted(round(SEC(f), 4) for f in T_POSE.values())


def smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * t * (t * (6 * t - 15) + 10)


# ------------------------------------------------------------------ soleil : le même jour qu'à la fin de p2, un peu plus haut
_e = lambda k, d: float(os.environ.get(k, d))
AZ, EL = math.radians(_e("AZ", 2.6)), math.radians(_e("EL", 12.5))
SOLEIL = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)])
DISQUE = math.radians(.80)
P2._SA, P2._CA, P2._TE, P2.DISQUE = math.sin(AZ), math.cos(AZ), math.tan(EL), DISQUE       # les fonctions de p2_commun lisent ces variables : même calcul, soleil de n9c
OUVERT = (math.radians(87.5), math.radians(84.0))                    # vantaux ouverts à fond : droit, gauche


def soleil_porte(x, y, z, eq=.05, eh=.05):
    """part du soleil (0..1) qui arrive au point (x, y, z) : porte grande ouverte et muraille"""
    return P2.soleil_porte(x, y, z, 1, OUVERT, eq, eh)


def jour(f):
    """gonflement de la lumière de la porte, 0 → 1"""
    return smooth((f - F_JOUR[0]) / (F_JOUR[1] - F_JOUR[0] + 5)) / smooth((LAST - F_JOUR[0]) / (F_JOUR[1] - F_JOUR[0] + 5))


# ------------------------------------------------------------------ caméra : 24 mm, dans l'axe, avance droite d'un mètre
FOCALE = _e("FOCALE", 24.0)
HC = _e("HC", 1.4)
CAM0, CAM1 = (.03, _e("YC", -18.85) - 1.0, HC + .02), (-.02, _e("YC", -18.85), HC)
VISE_Z = _e("VZ", 1.55)                                              # hauteur visée au droit de la porte


def chemin(f):
    t = (f - 1) / (LAST - 1); e = .55 * t + .45 * (1 - (1 - t) ** 2.4)                                     # déjà en marche à la coupe, arrivée amortie
    g = lambda a, b: tuple(p + (q - p) * e for p, q in zip(a, b)); return g(CAM0, CAM1), (.0, 0.0, VISE_Z)


OUV = _e("OUV", 2.8)                                                 # diaphragme
D_PAGE, D_SALLE = .355, 8.2                                          # distances de mise au point (m)


def foyer(f):
    """distance de mise au point : la page, puis la salle (bascule régulière en dioptries)"""
    k = smooth((f - F_POINT[0]) / (F_POINT[1] - F_POINT[0])); return 1 / (1 / D_PAGE * (1 - k) + 1 / D_SALLE * k)


def flou_loin(f, W):
    """rayon, en pixels, de la tache de flou d'un point très éloigné (image de W pixels de large)"""
    F = FOCALE * 1e-3; return .5 * F * F / OUV / max(foyer(f) - F, 1e-3) / 36e-3 * W


if __name__ == "__main__":
    print("feuilles : %d x %d = %d ; autres que la page : %d ; page à la place %s" % (NX, NY, NB, len(POSES), PAGE)); print("rangs de y = %.2f à %.2f m" % (rang_y(NY - 1) - LO / 2, rang_y(0) + LO / 2))
    v = np.array(sorted(T_POSE.values())); print("posées à l'image", {f: int((v <= f).sum()) for f in (1, 10, 14, 18, 24, 32, 40, 45, 50, 55, 60, 62)}); print("T_ENVOL %.3f s, T_DERNIERE %.3f s, première pose %.3f s" % (T_ENVOL, T_DERNIERE, POSES[0]))
