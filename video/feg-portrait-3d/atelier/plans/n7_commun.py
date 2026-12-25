"""n7_commun.py : réglages partagés du plan n7 « Derrière eux » (instants, lumière, caméra, chantier). Lu par Blender, la finition, le peintre du sol et le mixage du son."""
import math
LAST = 153; IPS = 24
f_de = lambda s: s * IPS + 1                                          # seconde du plan → numéro d'image
VOIX = {"mille": .70, "salaries_fin": 1.76, "derriere_eux": 2.44, "derriere_eux_fin": 3.48, "familles": 3.55, "fin": 5.37}
T_SOLEIL, T_PLEIN = 2.60, 3.45                                        # le bord du soleil entre dans le cadre à gauche, puis en sort à droite
T_SIGNE, LEVE = 4.90, .62                                             # l'enfant lève le bras, en LEVE secondes
AZ, EL = math.radians(270), math.radians(30)                          # le soleil est du côté du bas de l'image, 30° de haut : ombre = 1,73 fois la taille
SUN = (math.cos(AZ) * math.cos(EL), math.sin(AZ) * math.cos(EL), math.sin(EL))
SOLEIL = (1.0, .72, .42)
doux = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x)))

# ------------------------------------------------------------------ caméra : hélicoptère immobile à 200 m, exactement au-dessus de la dernière famille ; objectif zoom de 65 à 360 mm
H_HELICO = 200.0; CIBLE = (0.0, 0.0); L0, L1 = 110.0, 20.5           # largeur du cadre (m) au début et à la fin
C0, C1 = (-11.5, 1.6), (-.45, -.20)                                     # centre du cadre au début et à la fin
VA, VB, T1, T2 = .09, .0105, 2.50, 4.15                               # vitesse du zoom (log de largeur par seconde) : lente pendant « mille salariés », vive sur « derrière eux », puis un souffle
VMAX = None                                                          # calculée plus bas pour arriver exactement à L1


def _vit(t, vm): u = max(0., min(1., t / T1)) if t < T1 else 1 - max(0., min(1., (t - T1) / (T2 - T1))); v0 = VA if t < T1 else VB; return v0 + (vm - v0) * (.5 - .5 * math.cos(math.pi * u))


VMAX = (math.log(L0 / L1) - (VA * T1 + VB * (T2 - T1)) / 2) / (T2 / 2)
_N = 3000; _T = [i * (LAST + 1) / IPS / _N for i in range(_N + 1)]; _C = [0.0]
for _i in range(_N): _C.append(_C[-1] + (_vit(_T[_i], VMAX) + _vit(_T[_i + 1], VMAX)) / 2 * (_T[_i + 1] - _T[_i]))


def chemin(f):
    """part du zoom déjà faite (log de largeur), à l'image f"""
    t = max(0., (f - 1) / IPS); x = t / _T[-1] * _N; i = max(0, min(_N - 1, int(x))); return _C[i] + (_C[i + 1] - _C[i]) * (x - i)


def largeur(f): return L0 * math.exp(-chemin(f))


LF = largeur(LAST)                                                    # largeur à la dernière image : le déplacement suit le zoom jusqu'au bout, sans à-coup
def derive(u, d=.8): return 0. if u <= 0 else (u * u / (2 * d) if u < d else u - d / 2)          # dérive finale, vitesse installée en d secondes


def cadre(f, bouge=True):
    """→ centre x, y (m), largeur (m), rotation (rad) du cadre au sol ; bouge : avec le léger flottement de l'appareil et la dérive finale"""
    w = largeur(f); t = (f - 1) / IPS; q = (w - LF) / (L0 - LF); x, y, r = C1[0] + (C0[0] - C1[0]) * q, C1[1] + (C0[1] - C1[1]) * q, math.radians(3.0) * max(0., 1 - chemin(f) / math.log(L0 / L1))
    if bouge:
        n = lambda k, v: math.sin(t * v + k) + .5 * math.sin(t * v * 2.17 + 2.3 * k) + .25 * math.sin(t * v * 4.3 + 5.1 * k); x += .0016 * w * n(1.1, 1.0) + .135 * derive(t - 3.1, 1.6); y += .0016 * w * n(3.7, .85); r -= .0010 * n(6.3, .7)
    return x, y, w, r


# ------------------------------------------------------------------ les vues fixes : une par palier de zoom ; toutes les images du film en sont tirées (n7_film.py)
PALIERS = [116., 86., 64., 47., 35.5, 27., 21.9]                      # largeur (m) de chaque vue
VUES = list(range(201, 208)); VIVES = 400                             # images 201 à 207 : les vues ; 400 + f : la dernière vue avec les gestes de l'image f
SOLEIL_DES = 47.5                                                     # les vues plus larges ne sont jamais vues au soleil


def vue(k):
    """cadre (x, y, largeur, rotation) de la vue k (0 à 6) : celui du film quand il a cette largeur, un peu plus grand que lui"""
    W = PALIERS[k]; lw = max(L1, min(L0, W / 1.05)); a, b = 1., LAST * 1.
    if W < L1 * 1.10: f = 118.
    else:
        for _ in range(50): m = (a + b) / 2; a, b = (m, b) if largeur(m) > lw else (a, m)
        f = a
    x, y, _, r = cadre(f, False); return x, y, W, r


def camera(f):
    """→ x, y, largeur, rotation du cadre pour une image du film, une vue (201…) ou une vue vivante (400 + f)"""
    if f >= VIVES: return vue(len(PALIERS) - 1)
    if f >= VUES[0]: return vue(min(len(PALIERS) - 1, f - VUES[0]))
    return cadre(f)
GESTES = 117                                                          # première image du film calculée avec les gestes
FENETRE = (-5.85, 2.60, -5.4, 4.6)                                     # partie de la dernière vue recalculée pour les gestes (x0, x1, y0, y1 au sol) : la grand-mère et le petit, l'enfant qui fait signe, le petit perché sur l'épaule, la petite aux couettes
def instant(f): return f - VIVES if f >= VIVES else (1 if f >= VUES[0] else f)      # image du film dont les gestes sont montrés


# ------------------------------------------------------------------ lumière : le bord du nuage passe de gauche à droite, au sol
PENOMBRE = 3.4                                                       # largeur de la pénombre (m)
def bord(f):
    """abscisse (m) du milieu du bord de lumière à l'image f : entre dans le cadre à T_SOLEIL, en sort à T_PLEIN"""
    t = (f - 1) / IPS; u = (t - T_SOLEIL) / (T_PLEIN - T_SOLEIL); c0, c1 = cadre(f_de(T_SOLEIL)), cadre(f_de(T_PLEIN)); a, b = c0[0] - c0[2] / 2 - 1.0, c1[0] + c1[2] / 2 + 2.6; return a + (b - a) * u
TROUEES = [(-1, 2.02, .16, .30, -7.5, 1.6), (-1, 2.36, .13, .42, 5.0, 1.1)]     # deux éclaircies fugaces avant le grand passage : (_, instant, durée, force, x au sol, demi-largeur en m)

# ------------------------------------------------------------------ composition finale (groupe, x, y, angle en degrés) : pieds des gens, ombres vers +Y
FINALE = [  # « +nom » : une personne seule
    ("escalier", -7.95, .72, 7), ("canne", -4.55, -.18, -9), ("signe", -.42, .70, 4), ("attente", 3.00, .02, 12), ("bras", 6.95, .62, -8),
    ("couple", -8.82, -3.02, -8), ("bebe", -6.05, -3.70, 9), ("epaules", -2.55, -3.42, -5), ("parents", 1.10, -3.77, 6), ("pepe", 5.35, -3.35, -7), ("ensemble", 8.24, -3.67, 8),
    ("+escalier_pere", -4.35, -3.75, 8), ("+ensemble_lui", 4.88, .88, -12), ("+parents_pere", 3.10, -3.72, 14), ("+ensemble_elle", 1.62, .98, -9), ("+couple_lui", -2.62, .86, 10),
    ("ouvriere", -11.75, .80, -6), ("couple", 11.00, .95, 5)]            # ces deux-là restent juste hors du cadre final, de part et d'autre
VIDE = (-10.55, 10.2, -6.85, 4.0)                                     # rien d'autre ici : ni corps, ni ombre venue d'en bas (foule de base)
SERRE = (-11.45, 10.65, -7.75, 4.75)                                  # au plus près : les personnes ajoutées contre la place réservée restent hors de ce rectangle (ombre comprise, rien n'entre dans le dernier cadre)

HORS_CHAMP = (549, 827, 960, 1011, 1120, 6006, 473, 6025)             # groupes du semis retirés de la scène à la relecture : les cinq premiers se tenaient sous le bras ou contre le godet de la pelle ; les trois autres dessinaient le bord droit, tout droit, de la place gardée aux ombres

# ------------------------------------------------------------------ plan du chantier (m) : lu par le sol (traces) et par la scène
SOL = (-72., 72., -36., 36.)                                          # emprise de la carte du sol : x0, x1, y0, y1
def lisiere(y): return 38.5 + 2.2 * math.sin(.17 * y + 1.0) + 1.3 * math.sin(.43 * y + 2.2) + .7 * math.sin(1.1 * y) - 3.4 * math.exp(-((y - 23) / 7) ** 2) - 2.6 * math.exp(-((y + 27) / 6) ** 2)   # abscisse de la lisière
ENGINS = [  # (modèle, x, y, cap en degrés)
    ("camion", -62.0, 19.4, -58), ("camion_vide", -56.8, 21.0, -56), ("camion2", -51.4, 22.8, -61),
    ("pelle", -45.2, -14.6, 0), ("camion", -55.8, -7.4, 24), ("rouleau", -34.0, 21.4, 14), ("pickup", -59.6, 2.6, 82), ("pickup2", -14.0, 22.4, 197), ("chargeuse", 19.6, 18.4, 28), ("camion2", 20.4, -17.2, 171)]
CONTENEURS = [("c_bleu", -62.0, 10.4, 91, 0), ("c_rouille", -59.1, 10.0, 88.5, 0), ("c_gris", -65.6, 14.0, 87, 1), ("c_vert", -60.0, -19.0, 4, 0)]
BUSES = [(28.6, -13.8, 12), (33.0, -12.6, 9), (28.4, -18.2, 15)]
FERS = [(34.4, 8.0, 83), (32.2, .5, 71), (36.6, -3.6, 96)]
FERS_CENTRE = (-3.3, -5.85, 6, .58)                                     # un petit lot de fers au sol, juste sous le dernier cadre : la foule le contourne (x, y, angle, échelle)
TAS = [("terre", -52.6, -17.0, 4.3, 2.3), ("terre", -47.8, -20.6, 3.0, 1.5), ("gravier", 27.3, 19.4, 3.8, 2.1), ("gravier", 24.3, 23.8, 3.4, 1.8), ("terre", 32.6, 22.0, 3.0, 1.5)]
RESERVES = [(-68, 14.5, -45.5, 29), (-68, -30, -40.0, -9.5), (-68, -9.5, -57.8, 16), (-38.5, 21.2, -29.6, 26.0), (-17.4, 23.6, -10.6, 27.2), (33.0, 18.6, 56, 30), (33.6, -28.5, 56, -16.2), (49.6, -8.6, 62, 9.6)]   # rectangles tenus libres : x0, y0, x1, y1
FLAQUES = [  # (x, y, demi-longueur, demi-largeur, angle)
    (-52.8, 8.2, 3.2, 1.0, 74), (-50.6, -4.6, 2.2, .66, 98), (-41.8, 17.4, 1.5, .46, 55), (-35.4, -10.6, 1.6, .50, -38), (-24.0, -17.2, 1.9, .48, -44), (9.4, -19.4, 2.1, .42, 8), (27.0, 10.4, 1.7, .52, 76), (6.0, 22.0, 1.7, .44, 12), (25.6, -8.4, 1.3, .40, 20)]
