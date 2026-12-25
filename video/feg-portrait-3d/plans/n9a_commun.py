"""n9a_commun.py : mesures, sièges, calendrier et caméra du plan n9a (lus par n9a.py, n9a_fini.py et le mixage du son).
Repère : l'orateur est debout à l'origine, sur l'estrade (z = 0), tourné vers +Y. La salle descend à z = SOL puis remonte en gradins.
Un angle a se mesure depuis +Y vers +X, autour du centre des arcs (0, YC)."""
import math
import numpy as np

LAST, FPS = 107, 24
F_VOIX, F_FIN = 74, 101                 # première rangée allumée, dernière rangée allumée (images du plan) ; lus par le son
IPS = lambda s: s * FPS + 1              # seconde du plan → image

# ---------------------------------------------------------------- gradins
SOL, YC = -1.0, 3.0
N, R0, PAS = 12, 4.2, 1.15
OUV, ALLEE, LARG_A = math.radians(84), math.radians(25), .575      # demi-ouverture, axe des deux allées, demi-largeur d'une allée
PLACE = .70                              # largeur d'une place
H_TABLE = .74                            # dessus de table
MIC_R, MIC_Z = -.030, 1.055              # l'anneau d'un micro : écart au rayon de la rangée, hauteur au-dessus du gradin
TETE_R = .42                             # la tête d'une personne assise, derrière la table
rayon = lambda i: R0 + PAS * i
gradin = lambda i: SOL + .285 * i + .0055 * i * i
RF = rayon(N - 1) + PAS + .55            # mur du fond
ZF = gradin(N - 1)


def monde(R, a, z):
    return np.stack([R * np.sin(a), YC + R * np.cos(a), np.broadcast_to(z, np.shape(a))], -1)


def troncons(i):
    """les trois portions d'une rangée entre les allées : (angle de début, angle de fin)"""
    e = LARG_A / rayon(i)
    return [(-OUV, -ALLEE - e), (-ALLEE + e, ALLEE - e), (ALLEE + e, OUV)]


def places():
    """toutes les places : rang, angle, occupée, tirage aléatoire (6 nombres), instant d'allumage"""
    rng = np.random.default_rng(909)
    I, A = [], []
    for i in range(N):
        R = rayon(i)
        for a, b in troncons(i):
            n = int((b - a) * R / PLACE)
            u = (np.arange(n) + .5 + (.24 if i % 2 else -.24) + rng.uniform(-.10, .10, n)) / n      # places en quinconce, jamais tout à fait régulières
            I += [i] * n
            A += list(a + (b - a) * u)
    I, A = np.array(I), np.array(A)
    n = len(I)
    T = rng.random((n, 6))
    vide = rng.random(n) < .035 + .05 * (I / (N - 1)) ** 2 + .22 * np.clip((np.abs(A) - math.radians(50)) / math.radians(30), 0, 1)
    P = monde(rayon(I), A, 0)
    d = np.hypot(P[:, 0], P[:, 1])       # distance à l'orateur : l'onde part de lui
    x = .80 * I / (N - 1) + .20 * np.clip((d - 6.2) / (17.9 - 6.2), 0, 1)
    f = F_VOIX + (F_FIN - 2 - F_VOIX) * np.clip(x, 0, 1) ** (1 / 1.45) + rng.normal(0, .8, n).clip(-1.5, 1.9)
    f = np.maximum(f, F_VOIX - .3)
    return {"rang": I, "a": A, "vide": vide, "alea": T, "f": f}


P_ = places()
# deux micros déjà ouverts avant la voix : (rang, angle en degrés)
DEJA = [(3, 17.0), (7, 5.0)]
P_["vide"] |= (P_["rang"] == N - 1) & (np.abs(P_["a"] - math.radians(17.4)) * rayon(N - 1) < .75)      # deux places condamnées devant le projecteur
for _i, _a in DEJA:
    _k = np.flatnonzero(P_["rang"] == _i)
    _k = _k[np.argmin(np.abs(P_["a"][_k] - math.radians(_a)))]
    P_["f"][_k], P_["vide"][_k] = -50, False
ANNEAUX = monde(rayon(P_["rang"]) + MIC_R, P_["a"] + (P_["alea"][:, 0] - .5) * .13 / rayon(P_["rang"]), gradin(P_["rang"]) + MIC_Z + (P_["alea"][:, 1] - .5) * .09)   # chacun a tordu son micro à sa façon


def allume(f, t):
    """éclat d'un anneau à l'image f, allumé à l'image t : montée en 2 images, léger dépassement, puis tenue"""
    u = np.clip((f - t + 1) / 2.2, 0, 1)
    return u * u * (3 - 2 * u) * (1 + .55 * np.exp(-np.maximum(f - t - 1, 0) / 3.2))


def part_allumee(f):
    """part de la salle allumée à l'image f (0 → 1) : la lueur commune qui revient vers l'orateur"""
    ok = ~P_["vide"]
    return float(np.mean(allume(f, P_["f"][ok])))


# ---------------------------------------------------------------- lumière
A_PROJ = math.radians(17.4)              # le projecteur de poursuite est debout sur le palier du fond, entre l'axe et l'allée de droite
POURSUITE = tuple(float(x) for x in monde(np.array(RF - .55), np.array(A_PROJ), ZF + 1.80))   # sa lentille
VISE = (.02, .05, 1.42)                  # ce qu'il éclaire

# ---------------------------------------------------------------- caméra
FOCALE, OUVERTURE = 33.0, 1.6
BASCULE = float(__import__("os").environ.get("BASCULE", .12))   # part de la bascule de point, de l'orateur (0) vers le milieu de la salle (1)


def _s(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def _mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def chemin(f):
    """→ position, point visé, distance de mise au point (m)"""
    t = (f - 1) / (LAST - 1)
    k = .30 * t + .70 * _s((t + .10) / 1.14)            # déjà en marche à la coupe, freine à la fin
    p = _mix((.72, -1.26, 1.63), (1.20, -2.28, 2.02), k)
    p = (p[0] + .10 * math.sin(math.pi * k), p[1], p[2])
    v = _mix((-.42, 8.0, 1.00), (-2.05, 12.0, 1.00), k)
    q = _s((f - (F_VOIX - 3)) / 24) * BASCULE
    d0 = math.dist(p, (.02, .03, 1.62))
    # mise au point de l'orateur vers le milieu de la salle (progression en dioptries, comme une bague)
    foc = 1 / ((1 - q) / d0 + q / 11.5)
    return p, v, foc
