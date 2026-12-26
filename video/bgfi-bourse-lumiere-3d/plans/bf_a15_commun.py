"""A15 « Vingt-quatre hublots » : cadre, horaires et lumières, communs à Blender et à la finition (numpy seulement). Repère du navire (bf_navire.py) : le flanc est le plan y = -12, la caméra regarde +y."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K, bf_navire as N
T0, DUREE = K.PLANS["a15"]; LIB = os.path.join(K.RACINE, "lib", "bf_a15"); FLANC = -12.0
# ---------------------------------------------------------------- caméra : 50 mm, elle glisse vers la droite le long de la coque et monte ; à la dernière image, « 24 pays » est à la place du nom du navire dans A16 et les deux rangs de hublots encadrent les deux rangs de volets (raccord)
FOC, LARG = 50.0, 23.0; DIST = LARG * FOC / 36
def _doux(u): return u * u * (3 - 2 * u)
def camera(t, w=1600, h=670):
    u = (t - T0) / DUREE; x = -29.3 + 4.1 * (.55 * u + .45 * _doux(np.clip(u, 0, 1))); s = _doux(float(np.clip((u - .10) / .95, 0, 1))); haut = 7.95 + 3.08 * s; z = 3.7 + 1.96 * s; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (1, 0, 0), (0, 0, 1), (0, -1, 0), (x, FLANC - DIST, z); return {"matrix": M.tolist(), "fx": FOC / 36, "shift": [0.0, (haut - z) / LARG - .5 * 670 / 1600], "res": [w, h]}
SUR = 1.12                                                                       # les clés voient 12 % plus large que le cadre, dans le même axe
def camera_cle(k): c = camera(CLES[k]); return dict(c, fx=c["fx"] / SUR, shift=[q / SUR for q in c["shift"]])
CLES = [T0 + DUREE * k / 3 for k in range(4)]; COUCHES = ("ciel", "lampes", "etoile")
# ---------------------------------------------------------------- horaires : un hublot après l'autre, dans l'ordre de lecture (rang du haut, puis rang du bas), de 69,86 à 71,07 s
ALLUME = np.linspace(69.86, 71.07, 24)
def lampes(t): u = np.maximum(t - ALLUME, 0); return (1 - np.exp(-(u / .05) ** 1.3)) * (1 + .55 * np.exp(-u / .16))      # petite pointe à l'allumage, puis elle ne s'éteint plus
def passage(x, t):
    """le faisceau fort de 70,8 s balaie le flanc de gauche à droite"""
    c = N.PAYS_X + 62 * (t - 70.80); d = (np.asarray(x, float) - c); return np.exp(-(d / 4.6) ** 2) + .16 * np.exp(-np.abs(d) / 13)
CIEL = dict(nom="syferfontein_0d_clear_puresky", lueur=.597, ecart=106.0, force=.27, teinte=(1.0, .80, .90))      # la lueur est derrière nous, à droite : c'est la tôle qui rosit
def rot_ciel(): return -(CIEL["lueur"] - .5) * 360 - CIEL["ecart"] - 90
SOLEIL = (.62, .74, -.26)                                                        # sens de la lumière de l'étoile
if __name__ == "__main__":
    for t in (T0, 70.8, T0 + DUREE): c = camera(t); o = np.array(c["matrix"])[:3, 3]; f = lambda x, z: (((x - o[0]) / DIST * c["fx"] - c["shift"][0] + .5) * 1600, 335 - ((z - o[2]) / DIST * c["fx"] - c["shift"][1]) * 1600); print(t, "eau", f(0, 0)[1], "rangs", [tuple(np.round(f(x, z))) for z in N.HUB_Z for x in N.HUB_X[[0, -1]]], "texte", np.round(f(N.PAYS_X, N.PAYS_Z)), np.round(f(N.PAYS_X, N.PAYS_Z + N.CAP_PAYS)), "bande", np.round(f(0, 9.05)[1]))
