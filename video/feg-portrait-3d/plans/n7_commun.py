"""n7_commun.py : réglages partagés du plan n7 « Derrière eux » (instants, lumière, caméra, chantier). Lu par Blender, la finition, le peintre du sol et le mixage du son."""
import math
LAST = 153; IPS = 24
f_de = lambda s: s * IPS + 1                                          # seconde du plan → numéro d'image
VOIX = {"mille": .70, "salaries_fin": 1.76, "derriere_eux": 2.44, "derriere_eux_fin": 3.48, "familles": 3.55, "fin": 5.37}
T_SOLEIL, T_PLEIN = 2.60, 3.45                                        # le bord du soleil entre dans le cadre à gauche, puis en sort à droite
T_SIGNE = 5.45                                                        # l'enfant lève le bras
AZ, EL = math.radians(270), math.radians(30)                          # le soleil est du côté du bas de l'image, 30° de haut : ombre = 1,73 fois la taille
SUN = (math.cos(AZ) * math.cos(EL), math.sin(AZ) * math.cos(EL), math.sin(EL))
SOLEIL = (1.0, .72, .42)
doux = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x)))

# ------------------------------------------------------------------ caméra : drone à la verticale, 35 mm
LENS = 35.0; CIBLE = (0.0, 0.0); H_FIN = 19.55                        # altitude (m) à la fin de la descente ; largeur du cadre = 1,03 fois l'altitude
V0, V1, TA, TB = .598, .0105, 2.22, 4.00                              # descente en log d'altitude par seconde : régulière jusqu'à TA, amortie jusqu'à TB, puis un souffle


def _vit(t): u = max(0., min(1., (t - TA) / (TB - TA))); return V1 + (V0 - V1) * (.5 + .5 * math.cos(math.pi * u))


_N = 3000; _T = [i * (LAST + 1) / IPS / _N for i in range(_N + 1)]; _C = [0.0]
for _i in range(_N): _C.append(_C[-1] + (_vit(_T[_i]) + _vit(_T[_i + 1])) / 2 * (_T[_i + 1] - _T[_i]))


def chemin(f):
    """part de la descente déjà faite (log d'altitude), à l'image f"""
    t = max(-.2, (f - 1) / IPS); x = t / _T[-1] * _N; i = max(0, min(_N - 1, int(x))); return _C[i] + (_C[i + 1] - _C[i]) * (x - i)


_FIN = chemin(f_de(TB))
def altitude(f): return H_FIN * math.exp(_FIN - chemin(f))
def largeur(f): return altitude(f) * 36 / LENS


def camera(f):
    """→ x, y, z, cap (rad), roulis et tangage résiduels du drone (rad)"""
    h = altitude(f); t = (f - 1) / IPS; r = max(0., 1 - chemin(f) / _FIN); n = lambda k, w: math.sin(t * w + k) + .5 * math.sin(t * w * 2.17 + 2.3 * k) + .25 * math.sin(t * w * 4.3 + 5.1 * k)
    d = .30 * max(0., t - 4.0) + .15 * max(0., min(4.0, t) - 3.0) ** 2                                                   # dérive latérale de 0,3 m/s, prise en douceur pendant l'arrivée
    return CIBLE[0] - .55 + d + .0011 * h * n(1.1, 1.0), CIBLE[1] + .0011 * h * n(3.7, .85), h, math.radians(3.0) * r - .0010 * n(6.3, .7), .00075 * n(2.2, 1.7), .00075 * n(4.4, 1.5)


# ------------------------------------------------------------------ lumière : le bord du nuage passe de gauche à droite, au sol
PENOMBRE = 3.4                                                       # largeur de la pénombre (m)
def bord(f):
    """abscisse (m) du milieu du bord de lumière à l'image f : entre dans le cadre à T_SOLEIL, en sort à T_PLEIN"""
    t = (f - 1) / IPS; u = (t - T_SOLEIL) / (T_PLEIN - T_SOLEIL); a, b = -largeur(f_de(T_SOLEIL)) / 2 - 1.0, largeur(f_de(T_PLEIN)) / 2 + 2.6; return a + (b - a) * u
TROUEES = [(-1, 2.02, .16, .30, -7.5, 1.6), (-1, 2.36, .13, .42, 5.0, 1.1)]     # deux éclaircies fugaces avant le grand passage : (_, instant, durée, force, x au sol, demi-largeur en m)

# ------------------------------------------------------------------ composition finale (groupe, x, y, angle en degrés) : pieds des gens, ombres vers +Y
FINALE = [
    ("escalier", -7.70, .28, 3), ("canne", -3.90, .92, -5), ("signe", -.15, .32, 2), ("attente", 3.50, .84, 6), ("bras", 7.20, .12, -4),
    ("couple", -9.30, -3.22, 6), ("bebe", -5.95, -3.66, -3), ("epaules", -2.20, -3.72, 4), ("parents", 1.62, -3.28, -4), ("pepe", 5.38, -3.68, 3), ("ensemble", 9.10, -3.18, -6),
    ("ouvriere", -11.75, .80, -6), ("couple", 11.00, .95, 5)]            # ces deux-là restent juste hors du cadre final, de part et d'autre
VIDE = (-11.0, 11.0, -7.45, 4.85)                                     # rien d'autre ici : ni corps, ni ombre venue d'en bas

# ------------------------------------------------------------------ plan du chantier (m) : lu par le sol (traces) et par la scène
SOL = (-72., 72., -36., 36.)                                          # emprise de la carte du sol : x0, x1, y0, y1
def lisiere(y): return 59.5 + 2.2 * math.sin(.17 * y + 1.0) + 1.3 * math.sin(.43 * y + 2.2) + .7 * math.sin(1.1 * y) - 3.4 * math.exp(-((y - 23) / 7) ** 2) - 2.6 * math.exp(-((y + 27) / 6) ** 2)   # abscisse de la lisière
ENGINS = [  # (modèle, x, y, cap en degrés)
    ("camion", -62.0, 19.4, -58), ("camion_vide", -56.8, 21.0, -56), ("camion2", -51.4, 22.8, -61),
    ("pelle", -46.2, -21.4, 0), ("camion", -57.2, -14.0, 24), ("rouleau", -34.0, 23.6, 14), ("pickup", -60.4, -5.5, 82), ("pickup2", -14.0, 25.4, 197), ("chargeuse", 38.5, 22.0, 28), ("camion2", 39.0, -24.2, 171)]
CONTENEURS = [("c_bleu", -65.0, 3.4, 91, 0), ("c_rouille", -62.1, 3.0, 88.5, 0), ("c_gris", -65.6, 11.0, 87, 1), ("c_vert", -65.0, -20.5, 4, 0)]
BUSES = [(47.0, -20.4, 12), (51.2, -19.2, 9), (45.0, -24.6, 15)]
FERS = [(54.6, 3.4, 83), (52.2, -2.0, 71), (57.4, -3.6, 96)]
TAS = [("terre", -53.6, -23.8, 4.3, 2.3), ("terre", -48.8, -27.4, 3.0, 1.5), ("gravier", 46.2, 23.0, 3.8, 2.1), ("gravier", 43.2, 27.4, 3.4, 1.8), ("terre", 51.6, 25.6, 3.0, 1.5)]
RESERVES = [(-68, 14.5, -45.5, 29), (-68, -30, -40.0, -9.5), (-68, -9.5, -57.8, 16), (-38.5, 21.2, -29.6, 26.0), (-17.4, 23.6, -10.6, 27.2), (33.0, 18.6, 56, 30), (33.6, -28.5, 56, -16.2), (49.6, -8.6, 62, 9.6)]   # rectangles tenus libres : x0, y0, x1, y1
FLAQUES = [  # (x, y, demi-longueur, demi-largeur, angle)
    (-52.8, 8.2, 3.2, 1.0, 74), (-50.6, -4.6, 2.2, .66, 98), (-41.8, 17.4, 1.5, .46, 55), (-37.4, -14.6, 1.6, .50, -38), (-22.0, -25.2, 1.9, .48, -44), (9.4, -26.4, 2.1, .42, 8), (47.4, 12.4, 1.7, .52, 76), (30.6, 25.6, 1.7, .44, 12), (-4.6, 26.9, 1.3, .34, -6), (46.8, -11.4, 1.3, .40, 20)]
