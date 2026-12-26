"""A06 « L'étoile est un phare » : cadre, horaires et positions, communs à Blender et à la finition (numpy seulement)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K
N = K.images("a06"); T = lambda f: K.temps("a06", f)
# ---------------------------------------------------------------- caméra : sur pied, à 1,7 m de l'eau ; elle ne fait que baisser la tête (rotation pure)
CAM = np.array((-38.9, -95.0, 1.70)); FOC = 28.0; DECENTRE = 100 / 1600        # décentrement vertical (comme une chambre photographique) : garde les murs droits
B0, B1, T0, T1 = 22.5, 3.0, 32.20, 33.80                                         # bascule (degrés) et instants (s). Au départ l'étoile et ses rayons remplissent le cadre et la maison est hors champ ; à la fin le nom est dessous
def pas(x, a, b): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
def bascule(t):
    """départ lourd, arrivée douce, et un rien de repos après l'arrêt"""
    u = min(1.0, max(0.0, (t - T0) / (T1 - T0))); v = u ** .95; return B0 + (B1 - B0) * (v * v * v * (v * (6 * v - 15) + 10)) + .05 * math.exp(-max(0, t - T1) / .35) * math.sin(max(0, t - T1) * 7.0)
def camera(t, w=1600, h=670):
    """dictionnaire de caméra (celui de finish.py) à l'instant t"""
    e = math.radians(bascule(t)); f = np.array((0, math.cos(e), math.sin(e))); r = np.array((1.0, 0, 0)); u = np.cross(r, f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, CAM; return {"matrix": M.tolist(), "fx": FOC / 36, "shift": [0.0, DECENTRE], "res": [w, h]}
CAP = math.atan2(CAM[0] - K.PHARE[0], CAM[1] - K.PHARE[1])                       # cap de la caméra vue du phare (0 = nord, vers l'est) : à ajouter à K.angle pour faisceaux(). Un faisceau fort est face à nous à 31,8 et 34,8 s
F = np.array((K.PHARE[0], K.PHARE[1], K.H_FEU))
# ---------------------------------------------------------------- maison du phare et ses lampes
SOL = 1.30; MAISON = (-50.4, -49.0, SOL); LG = 36.4; N_A, N_B = 15, 18
def _rang(n, y, z): return np.stack([MAISON[0] + 1.75 + (LG - 3.5) * np.arange(n) / (n - 1), np.full(n, MAISON[1] + y), np.full(n, MAISON[2] + z)], -1)
P_A, P_B = _rang(N_A, .30 - 1.30 + .34, 7.02 - .16 - .05), _rang(N_B, .30 - .50, 2.72 - .05)
W_A, W_B = 1350.0, 270.0; ECH_B = 1.15                                          # ECH_B : échelle du bateau (13,3 m)
def montee(t, d, k=.085): u = np.maximum(0, t - d); return 1 - np.exp(-(u / k) ** 1.25)
def lampes(t):
    """(corniche, ligne) : allumage de chaque lampe, de 0 à 1. La corniche s'allume de gauche à droite, pleine quand la voix dit « BGFIBourse » ; la tablette est pleine quand la voix dit « la société de bourse ». Ensuite tout reste allumé jusqu'à la coupe"""
    m = K.MOTS; return montee(t, m["bgfi"] - .38 + .28 * np.arange(N_A) / (N_A - 1)), montee(t, m["societe"] - .50 + .34 * np.arange(N_B) / (N_B - 1))
W_FEU, W_ECLAT = 60000.0, 9000.0
def feu(t):
    """force de la lumière du phare qui se répand autour de la lanterne, et de la clarté froide que la brume renvoie quand un faisceau passe sur nous"""
    a, b = K.eclat(t); return .42 + 1.10 * a + .40 * b, a + .30 * b
# ---------------------------------------------------------------- bateau pilote : de gauche à droite, en venant un peu vers nous
P0, CAPB, VB = np.array((-74.6, -33.6)), 104.0, 4.35                             # position à t = 33 s, cap (degrés, 0 = nord, 90 = est), vitesse (m/s)
def bateau(t):
    """(x, y, cap en degrés, tangage, roulis, pilonnement) à l'instant t"""
    a = math.radians(CAPB); p = P0 + np.array((math.sin(a), math.cos(a))) * VB * (t - 33.0); return p[0], p[1], CAPB, math.radians(1.1 * math.sin(1.55 * t + .4) + .35 * math.sin(2.7 * t) + 1.6), math.radians(1.7 * math.sin(1.15 * t + 1.9) + .5 * math.sin(2.3 * t)), .045 * math.sin(1.55 * t - .9)
# ---------------------------------------------------------------- ciel : dégradé commun à Blender (voûte qui éclaire et se reflète) et à la finition (fond), linéaire
ZENITH, HORIZON, H_CIEL = np.array((.0066, .0125, .0275)), np.array((.0125, .0200, .0340)), .17
def ciel(z): return ZENITH + HORIZON * np.exp(-np.maximum(z, 0)[..., None] / H_CIEL)
FORCE, RUG = .85, .045                                                           # vagues : estuaire calme (les mêmes valeurs dans Blender et en finition)
# ---------------------------------------------------------------- calcul allégé pour le film : le décor immobile est calculé une fois, en couches de lumière, sur une toile un peu plus large que le cadre ;
# chaque image du film ne recalcule que l'eau et le bateau (la bande du bas). bf_a06_fini.py recadre la toile (la caméra tourne sans se déplacer : aucune parallaxe) et assemble.
TOILE = (1840, 760); T_HAUT, T_ECH = 90, 1.5                                     # toile en pixels de l'image à 1600 ; T_HAUT : marge au-dessus du cadre final ; T_ECH : finesse de la toile
COUCHES = ("nuit", "feu", "eclat", "corniche", "ligne"); DECOR = os.path.join(K.RACINE, "lib", "bf_a06", "decor")
def toile():
    """caméra de la toile : même axe que le cadre final, champ plus large"""
    c = camera(1e3); w, h = TOILE; c["fx"] = FOC / 36 * 1600 / w; c["shift"] = [0.0, (335 + DECENTRE * 1600 + T_HAUT - h / 2) / w]; c["res"] = [int(w * T_ECH), int(h * T_ECH)]; return c
def bande(t):
    """(y0, y1) : la bande de l'image à recalculer à l'instant t, de 0 à 1, y vers le bas ; None : pas encore d'eau dans le cadre"""
    c = camera(t); e = math.radians(bascule(t)); y = .5 * 670 + DECENTRE * 1600 + math.tan(e) * c["fx"] * 1600; b = bateau(t); m = np.array((b[0], b[1], 6.75)) - CAM; m = 335 + 100 - (m[2] * math.cos(e) - m[1] * math.sin(e)) / (m[1] * math.cos(e) + m[2] * math.sin(e)) * c["fx"] * 1600; y0 = min(y, m) - 14; return None if y0 > 668 else (max(0.0, y0 / 670), 1.0)
