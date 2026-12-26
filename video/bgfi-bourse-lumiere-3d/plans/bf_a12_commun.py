"""A12 « La levée » : mesures, calendrier, trajets. numpy seulement (Blender et finition). 150 images, 52,00 → 58,25 s.
Repère : mur dans le plan y = 0, face vers -y ; x vers la droite ; z en haut ; mètres."""
import math
import numpy as np
import bf_commun as K
N = K.images("a12"); T = lambda f: K.temps("a12", f)
pas = lambda x, a, b: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(min(1., max(0., (x - a) / (b - a))))
def cle(P, t):
    """valeur lissée passant par les repères [(instant, valeur)], sans dépassement"""
    if t <= P[0][0]: return P[0][1]
    if t >= P[-1][0]: return P[-1][1]
    i = next(k for k in range(len(P) - 1) if P[k][0] <= t <= P[k + 1][0]); s = [(P[k + 1][1] - P[k][1]) / (P[k + 1][0] - P[k][0]) for k in range(len(P) - 1)]
    def m(j):
        if j in (0, len(P) - 1) or s[j - 1] * s[j] <= 0: return 0.
        a, b = P[j][0] - P[j - 1][0], P[j + 1][0] - P[j][0]; return 3 * (a + b) / ((2 * b + a) / s[j - 1] + (b + 2 * a) / s[j])
    h = P[i + 1][0] - P[i][0]; u = (t - P[i][0]) / h; return P[i][1] * (2 * u ** 3 - 3 * u * u + 1) + m(i) * h * (u ** 3 - 2 * u * u + u) + P[i + 1][1] * (3 * u * u - 2 * u ** 3) + m(i + 1) * h * (u ** 3 - u * u)
# ---------------------------------------------------------------- textes : ligne de base (m), corps (m), centre
XT = -4.60; TXT = dict(l1=("+ de 1 600 milliards", 6.42, 1.61), l2=("FCFA levés", 4.66, 1.61), l0=("LEVÉE DE FONDS", 2.95, 1.09))      # corps Blender : 1,61 -> 105 px (Tenor), 1,09 -> 74 px (Lato gras) sur l'image livrée
# ---------------------------------------------------------------- la charge : centre (x, y), hauteur du dessous du panier (m), dimensions
CX, CY = 4.98, -4.70; DIM = (5.20, 2.90, 2.74); POULIE = 11.6
def z_charge(t):
    """elle attend au ras du quai pendant que l'appareil recule, part sur « lèvent » (54,22) et ne s'arrête plus : .8 m/s, un peu plus vite quand la grande phrase s'allume, .55 m/s à la coupe"""
    return cle([(51.4, .15), (52.0, .20), (53.7, .25), (54.25, .48), (55.2, 1.24), (56.0, 2.00), (57.0, 2.70), (58.25, 3.38), (58.8, 3.66)], t)
def balance(t):
    """petit balancement qui s'éteint, jamais tout à fait nul"""
    a = .010 * math.exp(-(t - 52.) / 4.5) + .0030; return (a * .6 * math.sin(2 * math.pi * t / 3.7 + .6), a * math.sin(2 * math.pi * t / 4.3))
def tourne(t): return .035 * math.sin(t * .9 + 1)
# ---------------------------------------------------------------- caméra : elle part de notre fanal et recule jusqu'à tout voir ; à hauteur d'homme
P0, P1 = np.array((1.42, -10.15, 1.74)), np.array((.30, -22.4, 1.62))
def recul(t): return cle([(51.0, -.02), (52.0, .030), (52.7, .145), (53.45, .50), (54.1, .78), (55.0, .93), (56.0, .985), (57.4, 1.)], t)
def camera(t):
    """(position, point visé, focale, distance de mise au point). Première image : la flamme du fanal est là où s'arrête le rond de lumière chaude de A11 (.56, .66 de l'image utile), la poutre du panier commence là où commençait la règle"""
    e = recul(t); g = cle([(51.0, 0.), (52.0, .02), (52.6, .13), (53.35, .60), (54.05, .94), (54.8, .993), (56.0, 1.)], t); p = P0 + (P1 - P0) * e + np.array((0, -.30 * pas(t, 56., 62.), 0)); lacet = math.radians(18.05) * (1 - g); foc = 40 + (32 - 40) * e
    site = math.radians(cle([(51.0, 2.6), (52.0, 2.75), (52.8, 3.15), (54.0, 4.4), (55.6, 5.4), (57.4, 5.75), (59., 5.80)], t)); c = p + 10 * np.array((math.sin(lacet) * math.cos(site), math.cos(lacet) * math.cos(site), math.sin(site))); return tuple(p), tuple(c), foc, 4.35 + (18.5 - 4.35) * e
# ---------------------------------------------------------------- la lumière qui monte sur le mur (finition) : hauteur du front (m) à l'instant t, près de la charge
def front(t):
    """il passe LEVÉE DE FONDS sur « lèvent » (53,9 à 54,3), attend juste sous la grande phrase, puis la découvre d'un geste quand le haut de la charge arrive à son niveau (55,4 à 55,8)"""
    return cle([(51.8, 1.9), (53.3, 2.25), (53.85, 2.48), (54.28, 3.95), (54.50, 4.16), (55.30, 4.28), (55.50, 5.10), (55.86, 8.90), (56.3, 9.6), (57., 9.95), (58.6, 10.45)], t)
def penombre(t):
    """(sous le bord, au-dessus du bord), en m : net tant qu'il attend sous la grande phrase, très large quand il passe sur des lettres (les mots sortent entiers d'une lueur, jamais tranchés) et au début (pas de mur en deux tons)"""
    k = cle([(52.0, 1.4), (52.9, 1.1), (53.7, .50), (53.90, .60), (54.12, 1.10), (54.32, .70), (54.6, .37), (55.25, .40), (55.52, 1.6), (55.80, 2.2), (56.3, 1.6), (59., 1.1)], t); return k, k - .03
OUVRIERS = ((4, -.42, -8.35, .70, .985), (16, .66, -8.60, .60, 1.0))              # variante, x, y, lacet (0 : face au mur ; + : vers la charge), taille
def tetes(t, i):
    """formes clés du cou : (tourné vers la charge, levé vers elle) ; ils la suivent des yeux, l'un un peu après l'autre"""
    x, y = OUVRIERS[i][1:3]; u = t - .22 - .16 * i; d = math.hypot(CX - x, CY - y); return (.44 + .05 * i) * pas(u, 51.5, 53.6), -min(1.05, max(0., math.degrees(math.atan2(z_charge(u) + DIM[2] * .5 - 1.62, d)) / 16.) * .82 + .10)
def souffle(t, i):
    """les deux ouvriers ne sont pas des statues : ils se balancent à peine d'un pied sur l'autre (rotation autour des pieds, radians)"""
    a, b = 1.7 * i, .9 * i; return (.0035 * math.sin(2 * math.pi * t / (3.1 + .7 * i) + a), .0055 * math.sin(2 * math.pi * t / (4.7 + .9 * i) + b), .020 * math.sin(2 * math.pi * t / (5.9 + i) + a + b))
def eclat_lampes(t):
    """de près, les lampes sont posées pour qu'on voie chaque flamme ; de loin, l'air et le nombre les font briller davantage"""
    return cle([(52.0, 1.0), (52.7, 1.1), (54.2, 2.2), (56., 3.0), (59., 3.2)], t)
# ---------------------------------------------------------------- la charge, corps solide : sert à refaire les images sautées et le flou de bougé (finition)
HAUT_LOC = DIM[2] + 1.795                                                                # axe des poulies au-dessus du dessous du panier (C["haut"] dans bf_portique)
def matrice_charge(t):
    """4 x 4 : repère de la charge → monde (comme bf_portique.poser_charge)"""
    bx, by = balance(t); rz = tourne(t); c, s = math.cos, math.sin; Rx = np.array([[1, 0, 0], [0, c(bx), -s(bx)], [0, s(bx), c(bx)]]); Ry = np.array([[c(by), 0, s(by)], [0, 1, 0], [-s(by), 0, c(by)]]); Rz = np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]]); R = Rz @ Ry @ Rx; a = np.array([0, 0, HAUT_LOC]); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array([CX, CY, z_charge(t)]) + a - R @ a; return M
def dans_charge(X, t):
    """points (positions monde à l'instant t) qui appartiennent à la charge : panier, palonnier, crochet"""
    M = matrice_charge(t).astype(np.float32); Q = (X - M[:3, 3]) @ M[:3, :3]; return (np.abs(Q[..., 0]) < DIM[0] / 2 + .14) & (Q[..., 1] > -DIM[1] / 2 - .5) & (Q[..., 1] < DIM[1] / 2 + .16) & (Q[..., 2] > -.07) & (Q[..., 2] < HAUT_LOC + .45)
def bouge_charge(X, t0, t1):
    """positions monde vues à l'instant t0 → où sont les mêmes points à t1 (seule la charge bouge)"""
    D = matrice_charge(t1) @ np.linalg.inv(matrice_charge(t0)); return np.where(dans_charge(X, t0)[..., None], X @ D[:3, :3].T.astype(np.float32) + D[:3, 3].astype(np.float32), X)
RANGS = (21, 11, 7)                                                                      # rangs de lampes (dims_pour dans bf_portique)
def vacille(X, t, force=0.):
    """N'EST PLUS UTILISÉ (force 0) : la lumière de nos lampes est fixe, une flamme qui tremble ferait bougie. Chaque flamme tremble un peu, pour elle-même : facteur de lumière de chaque pixel, d'après la lampe qui s'y trouve (trois battements lents sans rapport entre eux) ; notre fanal et ce qu'il éclaire (sa plaque, les alentours) ont leur propre battement"""
    M = matrice_charge(t).astype(np.float32); Q = (X - M[:3, 3]) @ M[:3, :3]; L, P, H = DIM; nx, ny, nz = RANGS
    i = np.round((Q[..., 0] + L / 2 - .18) * (nx - 1) / (L - .36)); j = np.round((Q[..., 1] + P / 2 - .19) * (ny - 1) / (P - .38)); k = np.floor((H - .150 - Q[..., 2]) * nz / (H - .20)); seul = (Q[..., 1] < -P / 2 - .02) | ((Q[..., 1] < -P / 2 + .03) & (np.abs(Q[..., 0] + L / 2 - .66) < .42) & (np.abs(Q[..., 2] - H * .56) < .47)) | (np.abs(Q[..., 0]) > L / 2 + .05) | (Q[..., 1] > P / 2 + .05) | (Q[..., 2] < -.05) | (Q[..., 2] > H + .05); i, j, k = (np.where(seul, -7., a).astype(np.float64) for a in (i, j, k))
    al = lambda a, b, c: (lambda q: q - np.floor(q))(np.sin(i * a + j * b + k * c) * 43758.5453); a, b, c = al(12.9898, 78.233, 37.719), al(39.346, 11.135, 83.155), al(73.156, 52.235, 9.151); on = lambda f, p: np.sin(2 * math.pi * (f * t + p))
    return (1 + force * (.55 * on(1.3 + 1.1 * a, b) + .40 * on(3.1 + 1.6 * b, c) + .25 * on(6.2 + 2.0 * c, a))).astype(np.float32)
