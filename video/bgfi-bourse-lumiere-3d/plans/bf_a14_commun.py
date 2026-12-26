"""A14 « L'entrée » et A16 « La même fenêtre, à l'aube » : cadre, horaires, places et lumières, communs à Blender et à la finition (numpy seulement).
Repère : x vers la droite, y vers le large (la caméra regarde +y), z au-dessus de l'eau. Une seule caméra et une seule salle pour les deux plans."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K
N14, N16 = K.images("a14"), K.images("a16"); T14, T16 = K.PLANS["a14"][0], K.PLANS["a16"][0]; D14, D16 = K.PLANS["a14"][1], K.PLANS["a16"][1]
LIB = os.path.join(K.RACINE, "lib", "bf_a14")
# ---------------------------------------------------------------- caméra : dans la salle, à 1,6 m du sol ; 40 cm d'avancée, un rien vers la gauche (le tableau reste entier). Exactement la même dans A14 et A16
ZS, OEIL, FOC, HORIZON = 10.0, 1.60, 35.0, .43                                   # sol de la salle au-dessus de l'eau ; hauteur de l'œil ; focale ; hauteur de l'horizon dans l'image (0 = haut)
AVANCE, GLISSE = .40, -.08; DEC = (HORIZON - .5) * 670 / 1600                    # décentrement vertical : les montants restent droits
def avance(plan, t): return (t - T14) / D14 if plan == "a14" else (t - T16) / D16
def oeil(u): return np.array((GLISSE * u, AVANCE * u, ZS + OEIL))
def camera(u, w=1600, h=670):
    """dictionnaire de caméra (celui de finish.py) ; u : avancée de 0 (début du plan) à 1 (fin)"""
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (1, 0, 0), (0, 0, 1), (0, -1, 0), oeil(u); return {"matrix": M.tolist(), "fx": FOC / 36, "shift": [0.0, DEC], "res": [w, h]}
# ---------------------------------------------------------------- le navire : il glisse vers la droite et vient un peu vers nous
CAP_N, V_N = 22.0, 3.0                                                           # angle de la coque avec le plan de l'image (degrés), vitesse (m/s : moins de 6 nœuds)
ETRAVE0 = (.73, 112.0)                                                           # à 61,5 s : place de l'étrave (part de la largeur), distance (m)
def _pose(s):
    ca, sa = math.cos(math.radians(CAP_N)), math.sin(math.radians(CAP_N)); xb = (ETRAVE0[0] - .5) * ETRAVE0[1] * 36 / FOC; return xb - 90 * ca + s * ca, ETRAVE0[1] + 90 * sa - s * sa, -math.radians(CAP_N)
FEUX_QUAI = ((84.5, 14.9, 4.35), (98.0, 14.9, 4.35), (88.6, 51.2, 6.3))             # A16 : trois petites lampes encore allumées sur le quai (repère du navire)
S_QUAI = 17.0                                                                    # A16 : le navire est à quai, là où il serait à 67,2 s
def navire(plan, t):
    """(x, y, rotation z en radians) du milieu du navire"""
    return _pose(V_N * (t - T14)) if plan == "a14" else _pose(S_QUAI)
def matrice(pose, dz=0.0):
    x, y, a = pose[:3]; M = np.eye(4); M[:2, :2] = ((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))); M[:3, 3] = (x, y, dz); return M
# ---------------------------------------------------------------- le bateau pilote : devant l'étrave, plus près de nous et plus vite
CAP_P, V_P, P0_P = 8.0, 3.7, (.655, 90.0)
def pilote(t):
    """(x, y, cap en degrés (0 = nord, 90 = est), tangage, roulis, pilonnement) : l'état attendu par bf_pilote.monde"""
    a = math.radians(CAP_P); s = V_P * (t - T14); x = (P0_P[0] - .5) * P0_P[1] * 36 / FOC + s * math.cos(a); y = P0_P[1] - s * math.sin(a)
    return x, y, 90 + CAP_P, math.radians(.9 * math.sin(1.5 * t + .4) + .3 * math.sin(2.6 * t) + 1.4), math.radians(1.5 * math.sin(1.1 * t + 1.9) + .5 * math.sin(2.2 * t)), .04 * math.sin(1.5 * t - .9)
# ---------------------------------------------------------------- A16 : la grappe de cent une lampes descend dans la travée ouverte (x = 27 du navire)
X_TRAVEE, Z_CHARIOT = 27.0, 34.2
def panier(t):
    """(x, y, z du dessous, rotation z, balancement) du panier à l'instant t (A16)"""
    u = float(np.clip((t - 71.6) / (78.75 - 71.6), 0, 1)); u = u * u * (3 - 2 * u) * .5 + u * .5; x, y, a = navire("a16", t); return x + X_TRAVEE * math.cos(a), y + X_TRAVEE * math.sin(a), 29.0 - 19.2 * u, a, .012 * math.sin(1.05 * t) * (1 - .6 * u)
# ---------------------------------------------------------------- le phare : à gauche, de notre côté de la coque ; ses faisceaux tournent vers la droite et courent le long du nom, de BGFI à CORPORATION
PHARE = np.array((-190.0, 30.0, K.H_FEU))
def _az(p): return math.atan2(p[0] - PHARE[0], p[1] - PHARE[1])
def rayon(t):
    """azimut (radians, 0 = +y, vers +x) d'un faisceau fort à l'instant t : il entre sur la coque, à gauche du nom, juste sur l'éclat"""
    M = matrice(_pose(V_N * (63.30 - T14))); p = M @ np.array((-12.0, -12.0, 5.0, 1.0)); return K.angle(t) + _az(p)
VISE = 7.0; ELEV = -math.degrees(math.atan2(K.H_FEU - VISE, 200.0))              # les faisceaux piquent un peu : ils touchent la coque
# ---------------------------------------------------------------- la salle (m ; z au-dessus du sol de la salle)
VITRE_Y, VITRE_Z0, VITRE_Z1, PENTE = 4.90, .72, 2.47, .25                        # pied de la vitre, appui, linteau ; pente : la vitre penche vers le dehors en montant
MONTANT = 1.47; PUPITRE = (-3.2, 1.34, 3.40, 4.86, .72)                          # montant à droite du tableau ; pupitre de bois : x0, x1, y0, y1, dessus
VEILLEUR = (1.76, 4.24)
# ---------------------------------------------------------------- le tableau à volets : deux rangs de trente-huit volets
COL, RANG, PAS_C, PAS_R = 38, 2, .0685, .138                                     # colonnes, rangs, pas (m)
VOLET_L, VOLET_H, CAP_L = .0625, .127, .0935                                     # largeur et hauteur d'un volet entier, hauteur des capitales
TAB_X0, TAB_Y, TAB_Z0 = -1.915, 4.30, .775                                       # bord gauche du premier volet, plan des volets, bas du rang du bas
CASQUETTE = (TAB_Y - .172, TAB_Z0 + RANG * PAS_R + .029)                          # la casquette qui cache la lampe : son bord avant (y), son dessous (z)
def cellule(r, c): return TAB_X0 + PAS_C * (c + .5), ZS + TAB_Z0 + PAS_R * (RANG - 1 - r + .5)      # centre du volet (rang 0 en haut)
TEXTES = {"a14": [(-9.0, ("PHASE 1 : ENTRÉE EN BOURSE", "ARRANGEUR ET CHEF DE FILE : BGFIBourse")), (66.80, ("PHASE 1 : ENTRÉE EN BOURSE", "45,32 MILLIARDS FCFA LEVÉS"))],
          "a16": [(-9.0, ("PHASE 1 : ENTRÉE EN BOURSE", "45,32 MILLIARDS FCFA LEVÉS")), (72.92, ("PHASE 2 : 2026", "AUGMENTATION DE CAPITAL")), (75.90, ("100,836 MILLIARDS FCFA MOBILISÉS", "TAUX DE SOUSCRIPTION : 125,17 %"))]}
# ---------------------------------------------------------------- ciels : photographies retournées (la lueur à droite, vers la terre), teintées
CIELS = {"a14": dict(nom="syferfontein_0d_clear_puresky", lueur=.597, ecart=74.0, force=.21, teinte=(.52, .78, 1.12)),
         "a16": dict(nom="syferfontein_0d_clear_puresky", lueur=.597, ecart=22.0, force=.30, teinte=(1.0, .86, .92))}
def rot_ciel(plan):
    """rotation (degrés) à donner à hdri() une fois l'image retournée (échelle x = -1)"""
    c = CIELS[plan]; return -(c["lueur"] - .5) * 360 - c["ecart"] - 90
SOLEIL = -(PHARE - np.array((-20.0, 130.0, 7.0)))                                # sens de la lumière du phare vers le nom
def montee(t, d, k=.085): u = np.maximum(0, t - d); return 1 - np.exp(-(u / k) ** 1.25)
def pas(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
if __name__ == "__main__":
    for t in (61.5, 63.3, 65.5, 69.4): print(t, "navire", np.round(navire("a14", t), 2), "pilote", np.round(pilote(t), 2), "rayon", round(math.degrees(rayon(t)) % 45, 1))
    print("rot", rot_ciel("a14"), rot_ciel("a16"), "elev", ELEV, "tableau", cellule(0, 0), cellule(1, 37))
