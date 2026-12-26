"""A07 « La plaque » (37,00 → 39,50 s, 60 images) : horaires, tangage du bateau, deux caméras (à bord, et la même vue du dehors pour la passe), communs à Blender et à la finition (numpy seulement).
Repère du bord, en mètres : la caméra au repos est à l'origine et regarde vers +y ; x vers la droite, z en haut ; la cloison peinte est à YB. Le bateau bouge : à bord tout reste en place, c'est le port qui penche derrière la vitre, et le fanal qui se balance."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K, bf_passe as B
N = K.images("a07"); T = lambda f: K.temps("a07", f)
def pas(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
FOC, OUV, MISE = 50.0, 2.0, 1.49                                                     # objectif, diaphragme, mise au point (m) entre la plaque et le fanal
YB = 1.545                                                                            # face de la cloison
XP, ZP, LP, HP = .0866, -.1067, .440, .115                                             # plaque : centre et taille
XN, ZN, LN, HN = .0866, -.1905, .250, .038                                             # petite plaque : le nom, BGFIBourse
CROCHET = np.array((-.312, 1.400, .330)); Z_ANSE = .1646                               # d'où pend la chaînette (hors champ), haut de l'anse du fanal au repos
# ---------------------------------------------------------------- horaires
T_VERT, T_OUVRE, T_FIN = 38.30, 38.30, 39.50; T_LEVE = 38.96                          # les feux passent au vert et le cordon s'ouvre au même instant (jamais avant : c'est l'agrément qui ouvre la passe) ; puis on lève les yeux vers le vert en perdant la mise au point
def vert(t): return float(pas(t, T_VERT - .02, T_VERT + .10))                          # 0 rouge, 1 vert : les trois ensemble, le temps d'une lampe qui chauffe
def ouverture(t): u = np.clip((t - T_OUVRE) / .90, 0, 1); return float(1 - (1 - u) ** 2.6) * .92        # vite, puis il se range en douceur : la passe est libre aux trois quarts à 38,7, grande ouverte quand on lève les yeux
# ---------------------------------------------------------------- le bateau
def houle(t):
    """roulis, tangage, lacet (radians), pilonnement (m)"""
    r = math.radians(1.0) * math.sin(2 * math.pi * (t - 37.35) / 3.5) + math.radians(.12) * math.sin(5.1 * t); p = math.radians(.17) * math.sin(2 * math.pi * (t - 36.9) / 2.7); l = math.radians(.13) * math.sin(1.5 * t + 1.0); return r, p, l, .035 * math.sin(2 * math.pi * (t - 36.4) / 2.9)
def balance(t):
    """le fanal pendu, vu du bord : il garde la verticale en retard sur le roulis → (angle dans le plan de l'image, angle avant-arrière), radians"""
    return math.radians(1.9) * math.sin(2 * math.pi * (t - 37.62) / 3.5) + math.radians(.55) * math.sin(2 * math.pi * (t - 37.1) / 1.32), math.radians(.7) * math.sin(2 * math.pi * (t - 37.0) / 2.7)
# ---------------------------------------------------------------- caméra à bord
C_A08 = (.470, .673)                                                                    # centre du cadran à la première image de A08, en part de la largeur et de la hauteur
FX = FOC / 36
def vise(t):
    """(lacet, tangage) de la caméra par rapport au bateau : fixe, puis elle se lève vers les feux verts"""
    k = float(pas(t, T_LEVE, T_LEVE + .60)); k = k ** 1.15; return LACET * k, LEVE * k
def rot(la, ta, ro):
    f = np.array((math.sin(la) * math.cos(ta), math.cos(la) * math.cos(ta), math.sin(ta))); r = np.array((math.cos(la), -math.sin(la), 0.0)); u = np.cross(r, f); r, u = r * math.cos(ro) + u * math.sin(ro), u * math.cos(ro) - r * math.sin(ro); return np.stack([r, f, u], 1)                              # colonnes : droite, avant, haut
def pose_bord(t): la, ta = vise(t); g = .020 * float(pas(t, 36.6, 39.3)); m = np.array((.0010 * math.sin(2.1 * t), g, .0008 * math.sin(2.7 * t + 1))); return rot(la, ta, 0.0), m     # la caméra avance de deux centimètres
def _dict(R, p, w, h): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R[:, 0], R[:, 2], -R[:, 1], p; return {"matrix": M.tolist(), "fx": FX, "shift": [0.0, 0.0], "res": [w, h]}
def camera_bord(t, w=1600, h=670): R, p = pose_bord(t); return _dict(R, p, w, h)
# ---------------------------------------------------------------- la même caméra, dans le repère de la passe
MIL = np.array((7.9, 33.8)); P0 = np.array((-11.9, -58.0)); H_OEIL = 2.75; _a = math.atan2(*(MIL - P0)); PXC = 1110 / 1920; HOR = 335 / 804; H_L = 670 / 1600     # milieu du cordon, place du bateau à 38,3 s, hauteur des yeux ; abscisse du cordon et hauteur de l'horizon dans l'image
CAPB = _a - math.atan((PXC - .5) / FX); TANGB = -math.atan((.5 - HOR) * H_L / FX); VIT = .9
def bateau(t):
    r, p, l, z = houle(t); d = np.array((math.sin(_a), math.cos(_a))) * VIT * (t - 38.3); return rot(CAPB + l, TANGB + p, r), np.array((P0[0] + d[0], P0[1] + d[1], H_OEIL + z))
def camera_port(t, w=1600, h=670): Rb, pb = bateau(t); R, p = pose_bord(t); return _dict(Rb @ R, pb + Rb @ p, w, h)
def ecran(cam, P):
    """points (n, 3) → (x, y) en part de la largeur et de la hauteur, et distance"""
    M = np.array(cam["matrix"]); w, h = cam["res"]; q = (np.atleast_2d(P) - M[:3, 3]) @ M[:3, :3]; z = -q[:, 2]; return np.stack([.5 + q[:, 0] / z * cam["fx"], .5 - q[:, 1] / z * cam["fx"] * w / h, z], 1)
LACET = LEVE = 0.0
def _regle():
    """réglage de la levée : à la dernière image, le milieu des trois feux est au centre du cadran de A08"""
    global LACET, LEVE
    t = T(N); LACET, LEVE = math.radians(5), math.radians(10)
    for _ in range(12): x, y, _z = ecran(camera_port(t), B.SIGNAUX[1])[0]; LACET += (x - C_A08[0]) / FX; LEVE += (C_A08[1] - y) * H_L / FX
_regle()
# ---------------------------------------------------------------- la mise au point s'en va : diamètre du rond d'un point à l'infini et d'un objet du bord, en part de la largeur de l'image
D0 = FOC ** 2 / OUV / (MISE * 1000 - FOC) / 36; D_FIN = .50
def rond(t): k = float(np.clip((t - (T_LEVE - .04)) / (T(N) - T_LEVE + .04), 0, 1)) ** 1.35; return D0 * (D_FIN / D0) ** k
def flou_bord(t): return max(0.0, rond(t) - D0)
# ---------------------------------------------------------------- l'étoile : elle passe derrière nous, de gauche à droite ; éclat fort à 37,8 s
def eclat(t): a, b = K.eclat(t); return a + .42 * b
def reste(t): return float(pas(t, 37.62, 37.88)) * math.exp(-max(0.0, t - 37.88) / 2.2)     # après l'éclat, le laiton garde un reste de lumière : le temps de lire, et « deux mille six » se dit à 38,31
def etoile(t): u = np.clip(t - 37.8, -.55, .55); return np.array((.35 + 3.0 * u, -2.9, 1.05))
