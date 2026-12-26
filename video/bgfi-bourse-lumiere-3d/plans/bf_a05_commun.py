"""A05 « La passe est fermée » : caméra, horaires, étoile et lampes, communs à Blender et à la finition (numpy seulement). Repère : celui de bf_passe.py (la caméra s'arrête à l'origine, à 3,5 m de l'eau)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K, bf_passe as B
N = K.images("a05"); T = lambda f: K.temps("a05", f); M_ = K.MOTS
def pas(x, a, b): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
def adouci(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---------------------------------------------------------------- caméra : à bord, on avance vers la passe puis on freine ; arrêt devant les flotteurs à 30,4 s
FOC, HAUT, DECENTRE = 35.0, 3.50, 44 / 1600                                       # décentrement vertical : garde les murs droits, l'horizon aux trois cinquièmes
V, T_F, T_A = 1.75, 28.7, 30.45                                                    # vitesse (m/s), début du freinage, arrêt
AXE = np.array((.235, .972))                                                        # on va vers le milieu du cordon
_d = np.linspace(26 - .5, 31.5 + .5, 3000); _v = V * (1 - adouci(_d, T_F, T_A)) + .045 * adouci(_d, T_A - .6, T_A + .2); _s = np.r_[0, np.cumsum(.5 * (_v[1:] + _v[:-1]) * np.diff(_d))]; _s -= np.interp(T_A, _d, _s)
def camera(t, w=1600, h=670):
    """dictionnaire de caméra (celui de finish.py) ; un bateau, même calme, respire : pilonnement de quelques centimètres, roulis d'un tiers de degré, et le nez qui plonge un peu au freinage"""
    s = float(np.interp(t, _d, _s)); fr = pas(t, T_F, T_F + .7) * (1 - pas(t, T_A - .15, T_A + .75)); p = np.array((AXE[0] * s, AXE[1] * s, HAUT + .045 * math.sin(1.30 * t + .5) + .018 * math.sin(2.3 * t))); ro = math.radians(.34 * math.sin(1.05 * t + 1.1) + .10 * math.sin(2.2 * t)); ta = math.radians(.16 * math.sin(1.30 * t + 1.9) - .30 * fr); la = math.radians(.10 * math.sin(.8 * t))
    f = np.array((math.sin(la) * math.cos(ta), math.cos(la) * math.cos(ta), math.sin(ta))); r = np.cross(f, (0, 0, 1.0)); r /= np.linalg.norm(r); u = np.cross(r, f); r, u = r * math.cos(ro) + u * math.sin(ro), u * math.cos(ro) - r * math.sin(ro); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, p
    return {"matrix": M.tolist(), "fx": FOC / 36, "shift": [0.0, DECENTRE], "res": [w, h]}
# ---------------------------------------------------------------- l'étoile : hors champ, derrière nous, à droite. Le faisceau FORT touche le panneau à 28,8 s, la façade à 29,55 s ; les faibles 1,5 s avant et après
ETOILE = np.array((60.0, -40.0, 34.0)); _az = lambda p: math.atan2(p[0] - ETOILE[0], p[1] - ETOILE[1]); C_PAN = np.array(((B.PAN[0] + B.PAN[1]) / 2, B.PAN[2], (B.PAN[3] + B.PAN[4]) / 2)); C_FAC = np.array((B.CAPI[0] + B.LG_C / 2, B.CAPI[1] - 1.55, 7.4)); CAP = _az(C_PAN)
def _el(p): return math.atan2(p[2] - ETOILE[2], math.hypot(p[0] - ETOILE[0], p[1] - ETOILE[1]))
A_P, A_F, E_P, E_F = _az(C_PAN), _az(C_FAC), _el(C_PAN), _el(C_FAC)
def angle(t): return K.angle(t) + CAP                                              # à donner à faisceaux()
def faisceau(t):
    """(azimut, hauteur, force) du faisceau qui balaie la scène à l'instant t : le plus proche du milieu du décor ; force 1 (fort) ou .40 (faible)"""
    m = .5 * (A_P + A_F); k = round((m - angle(t)) / (math.pi / 4)); a = angle(t) + k * math.pi / 4; e = E_P + (E_F - E_P) * float(np.clip((a - A_P) / (A_F - A_P), -.6, 1.6)); return a, e, (1.0 if k % 2 == 0 else .40)
def vers(a, e): return np.array((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
def direction(t): a, e, _ = faisceau(t); return vers(a, e)
def hauteur(a): m = .5 * (A_P + A_F); r = (a - m + math.pi) % (2 * math.pi) - math.pi + m; return E_P + (E_F - E_P) * float(np.clip((r - A_P) / (A_F - A_P), -.6, 1.6))     # chaque faisceau a la sienne, selon son azimut : jamais de saut
def ordre(t):
    """(fort, faible) de 0 à 1 : l'étoile suit l'ordre de lecture, dans la scène comme dans la brume. Elle ne montre d'abord que le panneau (éclat faible de 27,3) et s'éteint avant d'atteindre la façade ; le faisceau fort n'arrive qu'à 28,2, pour « agréé » (28,8) puis « régulateur » (29,55). Entre 28,91 et 29,44 le faible est de toute façon hors du décor : son retour ne se voit pas"""
    return float(adouci(t, 28.20, 28.40)), 1.0 if t > 29.17 else 1 - float(adouci(t, 27.48, 27.66))
def pinceaux(t):
    """les deux faisceaux les plus proches du décor, continus dans le temps : [(azimut, hauteur, force) du fort, la même chose du faible] ; ils ne changent de tour qu'à 45 degrés du décor, éteints"""
    m = .5 * (A_P + A_F); k = math.floor((m - angle(t)) / (math.pi / 4)); R = {}; q = ordre(t)
    for j in (k, k + 1): a = angle(t) + j * math.pi / 4; R[j % 2] = (a, hauteur(a), (1.0 if j % 2 == 0 else .40) * q[j % 2] * (1 - float(adouci(abs(a - m), math.radians(37), math.radians(44.5)))))
    return [R[0], R[1]]
def depart(t): return 1 + 3.0 * float(adouci(t, 30.45, 30.85)) * (t < 31.55)      # fin du plan : le faisceau qui quitte la façade traverse un banc de brume, on le voit repartir en haut à droite, vers sa source (raccord avec A06) ; sans effet sur A07
CONE, W_ETOILE, W_ECLAT = 17.0, 3.4e5, 5000.0                                      # cône de lumière (degrés), puissance du faisceau fort, clarté renvoyée par la brume
def clarte(t): a, b = K.eclat(t - .02); return a + .34 * b
# ---------------------------------------------------------------- les lampes chaudes
def montee(t, d, k=.10): u = np.maximum(0, t - d); return 1 - np.exp(-(u / k) ** 1.3)
N_P, N_FA = 5, 11; W_P, W_F = 300.0, 1050.0
def lampes(t):
    """(panneau, façade) : allumage de chaque lampe, 0 à 1. Le panneau s'allume juste avant « intermédiaire » ; la façade, de gauche à droite, sur « régulateur ». Le panneau baisse alors de moitié : on ne doit pas lire d'un trait « intermédiaire agréé : COSUMAF »"""
    return montee(t, 27.84 + .10 * np.abs(np.arange(N_P) - (N_P - 1) / 2) / 2) * (1 - .55 * float(adouci(t, 29.40, 29.85))), montee(t, 29.36 + .34 * np.arange(N_FA) / (N_FA - 1))
# ---------------------------------------------------------------- ciel et mer : la même nuit que A06
ZENITH, HORIZON, H_CIEL = np.array((.0066, .0125, .0275)), np.array((.0125, .0200, .0340)), .17
def ciel(z): return ZENITH + HORIZON * np.exp(-np.maximum(z, 0)[..., None] / H_CIEL)
FORCE, RUG = .90, .045
def blanc(t):
    """sortie de l'éclat blanc de A04 : 1 à la première image, un voile à la sixième, plus rien à la neuvième (fin douce, sans à-coup)"""
    u = (t - 26.0) * 24 / 8.0; return max(0.0, 1 - u) ** 2.6
