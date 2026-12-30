"""f21_voeux_commun.py : ce que la scène et la finition de f21_voeux partagent (sans Blender). Images à 24 i/s, 1 = première image du plan ; mètres, repère de ch_atelier.py.
TOUT ce qui peut être décalé après l'enregistrement de la voix est ici, en tête."""
import math, os
import numpy as np
IPS, LAST = 24, 376                                                      # images calculées (version 2 : 372 images, 15,5 s, + 4 de marge) ; après la 376, la caméra est arrêtée : le décor de la 376 sert jusqu'à la fin
FILM = 530                                                               # version 4 : 514 images dans le film (21,42 s) ; la marge sert à un fondu si l'on en veut un
RETARD = 8                                                               # version 4 (la scène vient avant le président) : tout commence un tiers de seconde plus tard, le temps que l'image s'installe après la coupe. TOUS les instants ci-dessous sont ceux de la scène ; image du film = image de la scène + RETARD
def temps(n): return n - RETARD                                          # image n du plan dans le film → image de la scène (négative ou nulle au tout début) : lumières, textes, feu d'artifice, poussière
def geste(n): return max(1, min(LAST, int(round(1 + (n - 1) ** 2 / (4. * RETARD))) if n <= 2 * RETARD + 1 else n - RETARD))      # image n du film → image calculée (caméra, voisins) : le mouvement part de zéro et rattrape son pas en 17 images
s_ = lambda t: int(round(t * IPS)) + 1                                    # secondes → image

# ------------------------------------------------------------------ LES INSTANTS (images)
ALLUME = 32                                                              # la lampe s'allume (1,30 s), sur le plus grand accord ; montée en deux images
PENCHE = (130, 148)                                                      # la voisine se penche vers l'ancien (5,4 à 6,1 s) ; elle dit « Mais qu'est-ce qu'il fabrique encore ? » de 5,6 à 7,2 s
PARLE = (134, 174)                                                       # elle parle : « Mais qu'est-ce qu'il fabrique encore ? » (5,6 à 7,2 s)
HAUSSE = 164                                                             # l'ancien hausse les épaules (6,8 s, en haut à 7,05 s, sur « encore ? ») puis secoue la tête
REDRESSE = (180, 210)                                                    # elle se redresse (7,45 à 8,7 s) et revient exactement à sa place (la lueur du feu d'artifice sur ses épaules est une couche où elle ne bouge pas)
REPONSE = 219                                                            # le grand accord revient (9,07 s) : Charles vient de répondre « Une chaise de plus. » ; un bouquet part
ACCORD = 406                                                             # « vingt-sept » sur le dernier accord (16,87 s) : les points de 2027 gonflent un peu, le plus beau bouquet part
FEUX = [                                                                 # bouquets lointains : image du départ, (y, z) dans le ciel (plan x = -7,15), rayon (m), couleur du coeur, couleur des braises, force, graine
    (8, (2.86, 2.47), .38, (1., .54, .12), (1., .43, .07), .55, 1),
    (84, (4.78, 2.36), .42, (1., .60, .17), (1., .45, .08), .9, 2),
    (REPONSE - 1, (4.80, 2.40), .44, (1., .50, .15), (1., .41, .08), .9, 7),
    (336, (2.98, 2.46), .44, (1., .54, .12), (1., .45, .08), .85, 5),      # dans le silence entre les deux phrases
    (ACCORD - 1, (2.76, 2.44), .54, (1., .54, .11), (1., .46, .08), 1., 3),
    (436, (4.82, 2.40), .42, (1., .46, .16), (1., .38, .08), .8, 4),
    (468, (2.98, 2.46), .46, (1., .54, .12), (1., .45, .08), .9, 8)]     # version 4 : le film ne finit plus ici, le tout dernier bouquet (image 502) est retiré : la nuit s'éteint avant que le jour se lève
FEN_NETTE = (0, 1)      # entre ces deux images, la poussière devant la fenêtre et le petit éclat de ciel sous le toit s'effacent en fondu ; mettre (0, 1) si l'on refinit tout le plan
#    # couleurs saturées : le bleu du ciel s'y ajoute ; assez de jaune pour que les braises restent or, jamais rouge sang

# ------------------------------------------------------------------ LES TEXTES (sur le mur du fond) : texte, début (s), hauteur de la ligne z (m, bas des capitales), hauteur des capitales (m), graisse
# de l'air autour de 2027 (bord haut des points z = 1,930 ; bord bas 1,270) : 10 cm jusqu'à « Rendez-vous en », 16 cm au-dessus de lui (on lit « Rendez-vous en 2027 » d'un trait), 14 cm jusqu'à la signature ; dossier de la chaise juste sous le numéro
TEXTES = [
    ("De notre table à la vôtre", 2.05, 2.538, .096, "Regular"),
    ("Joyeuses fêtes et bonne année", 3.5, 2.308, .130, "Medium"),
    ("Rendez-vous en", 15.85, 2.035, .108, "Medium"),
    ("Fédération des Entreprises du Gabon", 14.2, 1.029, .096, "Medium"),
    ("+241 11 77 55 95   ·   www.lafeg.ga", 17.22, .843, .096, "Regular"),
    ("À nos membres, à nos partenaires : merci.", 17.87, 2.538, .096, "Regular")]
FIN_TEXTE = {0: 17.47}                                                    # la première ligne, déjà lue et déjà dite, s'efface en une demi-seconde : le merci prend sa place (il était dans la bande noire du haut, où personne ne le voyait) ; il ouvre la dernière image, qui sert de carte
FONDU_TEXTE = .75                                                        # durée de l'apparition (s)
POLICE = "/home/user/lafeg/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"

# ------------------------------------------------------------------ LE CADRE
E_ = lambda k, d: float(os.environ.get(k, d))
CAM = (E_("CX", .0), E_("CY", -2.70), E_("CZ", 1.52)); AXE_DEG, VISE_Z, FOCALE = E_("AXE", 19.6), E_("VZ", 1.42), E_("FOC", 24.); AVANCE = E_("AVANCE", .16)      # la caméra avance de 16 cm, de plus en plus lentement, et s'arrête : la fin est tenue
FOND, GAU = 2.40, -3.00

# ------------------------------------------------------------------ 2027 : la planche percée, la lampe, le mur
F57 = {"2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"), "0": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."), "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#..")}
XC, YC, RC = E_("CHX", -.50), E_("CHY", 1.02), E_("CHROT", 7.)            # la chaise : place, et rotation (degrés, sens direct vu de dessus ; 0 = face au public)
XL, YL, ZL = XC + .004, YC - .122, .5975                                  # la lampe du téléphone, une fois posé
YB, EPB = YC + .125, .0095                                               # la planche debout sur l'assise : plan de sa face avant, épaisseur
X27, Z27, L27 = E_("X27", -.50), E_("Z27", 1.600), E_("L27", 2.24)        # 2027 sur le mur : centre et largeur (entre centres des points extrêmes)
ECART = 2.25                                                             # d'un chiffre au suivant, en pas
def motif(jeu=.022, graine=7):
    """centres des trous de 2027 en pas (x vers la droite, z vers le haut), centrés ; percés à la main : à peine irréguliers"""
    P, x = [], 0.
    for c in "2027":
        for j, l in enumerate(F57[c]): P += [(x + i, 3. - j) for i, q in enumerate(l) if q == "#"]
        x += 4 + ECART
    P = np.array(P); P[:, 0] -= (x - ECART) / 2; return P + np.random.default_rng(graine).normal(0, jeu, P.shape), x - ECART
PTS, LARG = motif(); PAS = L27 / LARG                                     # pas sur le mur
GRAND = (FOND - YL) / (YB + EPB / 2 - YL)                                # agrandissement planche → mur
RPT = .350                                                               # rayon d'un point, en pas
MUR27 = np.stack([X27 + PTS[:, 0] * PAS, np.full(len(PTS), FOND), Z27 + PTS[:, 1] * PAS], 1)
TROUS = np.stack([XL + (MUR27[:, 0] - XL) / GRAND, ZL + (MUR27[:, 2] - ZL) / GRAND], 1); RTROU = RPT * PAS / GRAND      # (x, z) des trous dans la planche ; rayon
PLANCHE = (E_("PLL", .448), .056)                                        # largeur de la planche ; marge au-dessus des points

# ------------------------------------------------------------------ la guirlande : clous (x, y, z), flèche du fil entre deux clous
CLOUS = [((-2.985, -.665, 1.30), 0.), ((-2.985, -.665, 1.80), .0), ((-2.985, -.640, 2.205), .0), ((-2.985, -.080, 2.225), .085), ((-2.985, .420, 2.215), .075), ((-2.985, .880, 2.190), .070), ((-2.965, 1.120, 1.905), .035), ((-2.745, 1.330, 1.672), .030), ((-2.745, 1.800, 1.668), .105), ((-2.745, 2.260, 1.672), .095)]
SAPIN, H_SAPIN = (E_("SX", -2.42), E_("SY", .66), .88), .42              # le sapin de lattes : pied, hauteur
CAMION, BATEAU = ((E_("CAX", -2.27), E_("CAY", .16), .88), E_("CAR", -14.)), ((E_("BAX", -2.36), E_("BAY", -.27), .88), E_("BAR", 27.))      # place et rotation (degrés) des jouets sur l'établi
ECH_JOUETS = 1.35
def rayon_sapin(t): return (.285 * (1 - t) ** .92 + .030) / 2              # demi-longueur des lattes à la hauteur t (0 en bas, 1 en haut)
def _pend(F, pas, chute, graine, jeu=.012):
    """ampoules le long d'un fil F → (attaches, centres)"""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=1))]; g = np.random.default_rng(graine); u = np.arange(pas * .45, d[-1] - .02, pas); u = u + g.uniform(-jeu, jeu, len(u)); A = np.stack([np.interp(u, d, F[:, k]) for k in range(3)], 1)
    return A, A + np.stack([g.uniform(.4, 1., len(u)) * chute * .35, g.uniform(-.15, .15, len(u)) * chute, np.full(len(u), -chute)], 1)
def guirlande(pas=.148, n=16):
    """la grande : autour de la fenêtre, le long de l'étagère → fil (m, 3), attaches, centres des ampoules"""
    F = []
    for ((a, _), (b, f)) in zip(CLOUS, CLOUS[1:]):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; q = np.array(a) * (1 - t) + np.array(b) * t; q[:, 2] -= (4 * f * t * (1 - t))[:, 0]; q[:, 0] += .010 * np.sin(math.pi * t[:, 0]); F.append(q)
    F = np.concatenate(F + [np.array([CLOUS[-1][0]])]); return (F,) + _pend(F, pas, .040, 12)
def petite_guirlande():
    """la petite : elle tourne autour du sapin puis court sur l'établi derrière les jouets"""
    x, y, z = SAPIN; t = np.linspace(.97, .06, 110); a = 2 * math.pi * 3.1 * (1 - t) - 1.25; r = np.array([rayon_sapin(q) for q in t]) + .010; S = np.stack([x + r * np.cos(a), y + r * np.sin(a), z + .030 + (H_SAPIN - .09) * t], 1)
    P = np.array([S[-1], (x - .10, y - .17, z + .012), (x - .20, y - .34, z + .006), (x - .13, y - .56, z + .006), (x - .22, y - .78, z + .006), (x - .12, y - 1.02, z + .006), (x - .19, y - 1.22, z + .006)]); q = np.linspace(0, len(P) - 1, 90); i = np.minimum(q.astype(int), len(P) - 2); u = (q - i)[:, None]; g = np.gradient(P, axis=0); m0, m1 = g[i], g[i + 1]
    C = P[i] * (2 * u ** 3 - 3 * u ** 2 + 1) + m0 * (u ** 3 - 2 * u ** 2 + u) + P[i + 1] * (3 * u ** 2 - 2 * u ** 3) + m1 * (u ** 3 - u ** 2); A1, B1 = _pend(S, .083, .012, 31, .008); A2, B2 = _pend(C[4:], .125, .004, 32, .02); B2[:, 2] = np.maximum(B2[:, 2], z + .0075); return np.concatenate([S, C[1:]]), np.concatenate([A1, A2]), np.concatenate([B1, B2])
FIL, ATTACHES, AMPOULES = guirlande()
FIL2, ATTACHES2, AMPOULES2 = petite_guirlande()

# ------------------------------------------------------------------ les lois de lumière (f réel)
def doux(t): t = min(1., max(0., t)); return t * t * t * (t * (6 * t - 15) + 10)
def lampe(f):
    """la petite lampe : rien avant ALLUME, deux images de montée, petite surtension ; elle gonfle un peu sur le dernier accord"""
    k = f - ALLUME + 1
    return 0. if k <= 0 else (.55 if k == 1 else 1. + .30 * math.exp(-(k - 2) / 5.) + (0. if f < ACCORD else .24 * min(1., (f - ACCORD + 1) / 3.) * math.exp(-(f - ACCORD) / 16.)))
def souffle(f, g):
    """la guirlande respire à peine : gain du groupe g (0 ou 1)"""
    return 1. + .060 * math.sin(f * .047 + 2.1 * g) + .030 * math.sin(f * .113 + 1.3 + 3.7 * g) + .012 * math.sin(f * .61 + 5. * g)
def bouquet(f, k):
    """éclairage donné par le bouquet k à l'image f : un éclair bref, puis la pluie d'or qui meurt"""
    t = (f - FEUX[k][0]) / IPS
    return 0. if t < 0 else FEUX[k][5] * min(1., t / .07) * (.75 * math.exp(-t / .16) + .55 * math.exp(-(t / .95) ** 2))
def feu(f): return sum(bouquet(f, k) for k in range(len(FEUX)))
REPRISES = ((1, 600),)      # plages refinies avec le liseré simple ; il se fond dans l'ancien rendu sur les 6 dernières images de chaque plage (la lueur y est déjà presque éteinte)
def lisere(f): return max((min(1., (b + 1 - f) / 7.) for a, b in REPRISES if a <= f <= b), default=0.)
def nette(f): return min(1., max(0., (f - FEN_NETTE[0]) / (FEN_NETTE[1] - FEN_NETTE[0])))
def avance(f): u = (f - 1) / (LAST - 5.); u = min(1., u); return AVANCE * (1.5 * u - .5 * u ** 3 - .12)
def penche(f): return doux((f - PENCHE[0]) / (PENCHE[1] - PENCHE[0])) * (1 - doux((f - REDRESSE[0]) / (REDRESSE[1] - REDRESSE[0])))
TETE = 60.                                                               # degrés : sa tête tourne sur ses épaules, vers lui ; elle part avant le corps et revient avant lui
def tourne(f): return doux((f - PENCHE[0] + 4) / 15.) * (1 - doux((f - REDRESSE[0] + 4) / 20.))
def parle(f): t = (f - PARLE[0]) / IPS; return 0. if f <= PARLE[0] or f >= PARLE[1] else math.sin(math.pi * (f - PARLE[0]) / (PARLE[1] - PARLE[0])) ** .6 * (math.sin(2 * math.pi * 1.9 * t) + .5 * math.sin(2 * math.pi * 3.1 * t + 1.)) / 1.3      # elle parle : la tête marque les mots
def hausse(f): t = (f - HAUSSE) / 24.; return 0. if t < 0 else doux(t / .22) * (1 - doux((t - .42) / .45))
def non(f): t = (f - HAUSSE - 5) / 24.; return 0. if t < 0 else math.sin(t * 2 * math.pi * 1.55) * math.exp(-((t - .55) / .50) ** 2)
