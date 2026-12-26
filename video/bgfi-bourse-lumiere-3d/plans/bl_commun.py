"""Pièces communes du film BGFIBourse « lumière » : l'étoile du logo, les deux plaques, le verre."""
import math
# étoile du logo officiel (relevée par bgfi/etoile.py), rayon 1, en partant du haut, dans le sens des aiguilles d'une montre
A, C, D = .0964, .2045, .467          # creux, creux, pointe diagonale
ETOILE = [(0, 1), (A, C), (D, D), (C, A), (1, 0), (C, -A), (D, -D), (A, -C), (0, -1), (-A, -C), (-D, -D), (-C, -A), (-1, 0), (-C, A), (-D, D), (-A, C)]
# proportions du logo : 1 pixel du logo = PX mètres ; origine au centre de l'étoile
PX_BLEUE = dict(x0=-150, x1=0, z0=-135, z1=118)     # plaque bleue  (1678..1828, 36..289), étoile en (1828, 154)
PX_SAUGE = dict(x0=0, x1=142, z0=-115, z1=144)      # plaque sauge  (1828..1970, 10..269)
R_PX = 110


def demi(cote):
    """moitié gauche (-1) ou droite (+1) de l'étoile, de bas en haut."""
    p = [q for q in ETOILE if q[0] * cote > 1e-6]
    return [(0, -1)] + sorted(p, key=lambda q: math.atan2(q[1], q[0] * cote)) + [(0, 1)]


def contour(cote, px, jeu=0.0):
    """contour (x, z) d'une plaque avec sa demi-étoile découpée, en mètres, étoile centrée en (0, 0)."""
    P = PX_BLEUE if cote < 0 else PX_SAUGE
    r = R_PX * px
    loin = (P["x0"] if cote < 0 else P["x1"]) * px
    e = [(cote * jeu + (x * r if abs(x) > 1e-6 else 0), z * r) for x, z in demi(cote)]
    return [(loin, P["z0"] * px), (cote * jeu, P["z0"] * px)] + e + [(cote * jeu, P["z1"] * px), (loin, P["z1"] * px)]
