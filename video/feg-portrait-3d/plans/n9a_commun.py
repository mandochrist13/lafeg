"""n9a_commun.py : mesures, sièges, calendrier et caméra du plan n9a (lus par n9a.py, n9a_fini.py et le mixage du son).
Repère : l'orateur est debout à l'origine, sur l'estrade (z = 0), tourné vers +Y. La salle descend à z = SOL puis remonte en gradins.
Un angle a se mesure depuis +Y vers +X, autour du centre des arcs (0, YC)."""
import math
import numpy as np

LAST, FPS = 107, 24
F_VOIX, F_FIN, F_MICRO = 69, 93, 95     # le dernier rang s'allume, puis de rang en rang jusqu'au premier ; le sien, sur le pupitre, en dernier ; lus par le son
F_LOGO = 6                              # le logo de la FEG, au fond, est allumé
IPS = lambda s: s * FPS + 1              # seconde du plan → image

# ---------------------------------------------------------------- gradins
SOL, YC = -1.0, 3.0
N, R0, PAS = 12, 4.2, 1.15
RANGS = N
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
    d = np.hypot(P[:, 0], P[:, 1])       # distance à l'orateur : l'onde vient du fond, sous le logo, et descend vers lui
    # petits groupes : une vingtaine de foyers tirés au sort ; chaque micro suit le foyer le plus proche (instant et force), jamais une grille
    g = np.random.default_rng(4177)
    c = g.integers(0, n, 64)
    G = np.hypot(P[:, None, 0] - P[None, c, 0], P[:, None, 1] - P[None, c, 1]) / g.uniform(.8, 1.35, 64)
    k = G.argmin(1)
    force = g.choice([1.0, .55, .18, .04], 64, p=[.32, .22, .24, .22])[k] * np.exp(-(G.min(1) / 1.7) ** 2) * g.choice([1.15, .75, .40, .12], n, p=[.30, .28, .24, .18])
    taille = np.clip(29 * np.exp(g.normal(0, .26, n)) * np.clip(11 / d, .88, 1.2), 18, 40)      # diamètre de la bulle, en pixels pour 1600 de large
    serre = np.clip((A[c][k] - A) * .38, -.30 / rayon(I), .30 / rayon(I)) + g.normal(0, .06, n) / rayon(I)       # les bulles d'un groupe se rapprochent un peu les unes des autres
    x = 1 - (.80 * I / (N - 1) + .20 * np.clip((d - 6.2) / (17.9 - 6.2), 0, 1))
    f = F_VOIX + (F_FIN - 1 - F_VOIX) * np.clip(x, 0, 1) ** (1 / 1.45) + g.normal(0, 1.5, 64).clip(-2.6, 2.6)[k] + rng.normal(0, .7, n).clip(-1.4, 1.4)
    f = np.clip(f, F_VOIX - .3, F_FIN + .5)
    return {"rang": I, "a": A, "vide": vide, "alea": T, "f": f, "force": force, "taille": taille, "serre": serre}


P_ = places()
# deux micros déjà ouverts avant la voix : (rang, angle en degrés)
DEJA = [(3, 17.0), (7, 5.0)]
P_["vide"] |= (P_["rang"] == N - 1) & (np.abs(P_["a"] - math.radians(17.4)) * rayon(N - 1) < .75)      # deux places condamnées devant le projecteur
for _i, _a in DEJA:
    _k = np.flatnonzero(P_["rang"] == _i)
    _k = _k[np.argmin(np.abs(P_["a"][_k] - math.radians(_a)))]
    P_["f"][_k], P_["vide"][_k], P_["force"][_k] = -50, False, .75
ANNEAUX = monde(rayon(P_["rang"]) + MIC_R, P_["a"] + (P_["alea"][:, 0] - .5) * .13 / rayon(P_["rang"]), gradin(P_["rang"]) + MIC_Z + (P_["alea"][:, 1] - .5) * .09)   # chacun a tordu son micro à sa façon

BULLES = monde(rayon(P_["rang"]) + MIC_R, P_["a"] + P_["serre"], ANNEAUX[:, 2] + (P_["alea"][:, 3] - .5) * .16)      # où l'on dessine la bulle de chaque micro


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

def mon_micro(f):
    """éclat de l'anneau doré de l'orateur, sur le pupitre : le dernier, le plus fort"""
    return float(allume(f, F_MICRO))


# ---------------------------------------------------------------- le logo de la FEG, lumineux, au mur du fond, au-dessus du dernier rang
MICRO = (.150 + .35 / .9976 * .035, .470 + .86 / .9976 * .035, 1.512 - .36 / .9976 * .035)      # l'anneau doré, à la base de la bonnette du premier micro du pupitre
LOGO_A, LOGO_Z, LOGO_H = math.radians(-3.3), ZF + 2.42, 1.90      # angle, hauteur du centre, hauteur (m)


def logo(f):
    """éclat du logo : il s'allume à la coupe, tient, puis respire quand l'onde part de lui"""
    return .12 + .88 * _s((f - 1) / (F_LOGO - 1)) + .35 * math.exp(-((f - F_VOIX) / 4.5) ** 2)


# ---------------------------------------------------------------- caméra
FOCALE, OUVERTURE = 33.0, 1.6
BASCULE = float(__import__("os").environ.get("BASCULE", 0.0))   # la netteté reste sur lui jusqu'au bout


def _s(t):
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def _mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def chemin(f):
    """→ position, point visé, distance de mise au point (m)"""
    t = (f - 1) / (LAST - 1)
    k = .30 * t + .70 * _s((t + .10) / 1.14)            # déjà en marche à la coupe, freine à la fin
    p = _mix((.72, -1.26, 1.63), (1.20, -2.28, 1.88), k)
    p = (p[0] + .10 * math.sin(math.pi * k), p[1], p[2])
    v = _mix((-.42, 8.0, 1.50), (-2.05, 12.0, 1.46), k)      # un peu relevée le 25/12 à 14 h : le logo du fond tient dans le cadre
    q = _s((f - (F_VOIX - 3)) / 24) * BASCULE
    d0 = math.dist(p, (.02, .03, 1.62))
    # mise au point de l'orateur vers le milieu de la salle (progression en dioptries, comme une bague)
    foc = 1 / ((1 - q) / d0 + q / 11.5)
    return p, v, foc
