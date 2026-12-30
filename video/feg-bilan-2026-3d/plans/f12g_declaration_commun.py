"""f12g_declaration_commun.py : places, mouvement, forme des feuilles et caméra du plan f12g (la Déclaration de Libreville). Sans Blender (numpy seul) : la scène ET la finition s'en servent.
Repère : origine O sur la table, x vers la droite de l'image, y vers la mer (haut de l'image), z = 0 sur le bois. Mètres, degrés.
La Déclaration (deux feuilles A4 agrafées) sort de dessous le Rapport général du forum : départ à l'image DEPART, arrêt à l'image ARRET."""
import math, os
import numpy as np
E_ = lambda k, d: float(os.environ.get(k, d))
DERNIERE, DEPART, ARRET = 99, 5, 26
TABLE_Z = .745 + .0002; OX, OY = E_("OX", .072), E_("OY", -.0101)      # où se pose O sur la grande table (un joint du plateau passe sous la page arrêtée, le suivant hors du repère écrit ; l'ombre du montant de la fenêtre reste sous les titres)
WA, HA = .210, .297                                             # A4
SH, SAZ, SE = E_("SH", 19.5), E_("SAZ", 26.), E_("SE", 22.)      # le soleil de f12c3 (17 degrés de haut là-bas ; un peu plus ici, pour que l'ombre du rapport n'atteigne pas le logo) : hauteur, azimut depuis la gauche vers la mer, énergie
_h, _a = math.radians(SH), math.radians(SAZ); SD = np.array([-math.cos(_h) * math.cos(_a), math.cos(_h) * math.sin(_a), math.sin(_h)])
# ------------------------------------------------------------------ poses (x, y du centre, angle)
RAPPORT = (E_("GX", -.2325), E_("GY", .0060), E_("GR", 4.4)); EP = .0092      # le Rapport général : posé, il ne bouge pas ; un centimètre d'épaisseur
REPOS = (E_("DX", -.0250), E_("DY", .0075), E_("DR", -3.8))                      # la Déclaration, arrêtée
CACHEE = (RAPPORT[0] + .0075, RAPPORT[1] - .0030, RAPPORT[2] - .9)               # au départ : sous le rapport, il n'en dépasse qu'un filet


def part(f):
    """0 → 1 : part doucement, va le plus vite au tiers du chemin, puis freine longtemps"""
    u = min(1., max(0., (f - DEPART) / float(ARRET - DEPART))); return 1. - (1. - u) ** 3 * (1. + 3. * u)


def decl(f):
    """→ (x, y, angle, souffle) de la Déclaration ; souffle : facteur de la hauteur des ondes du papier (il prend l'air en glissant, puis se repose)"""
    s = part(f); x, y, a = (p + (q - p) * s for p, q in zip(CACHEE, REPOS)); y += .0045 * math.sin(math.pi * s); v = part(f + .5 - 1.5) - part(f - .5 - 1.5)      # la vitesse, avec un peu de retard
    k = .55 + .45 * s + 5.5 * v; return x, y, a, k


# ------------------------------------------------------------------ formes : hauteur du dessus du papier (m) au point (x, y) de la feuille, origine au centre, y vers le haut de la page
AGRAFE = (-WA / 2 + .0072, HA / 2 - .0072); TOURNE2 = E_("TOURNE2", 1.0)     # l'agrafe ; la page 2 a un peu tourné autour d'elle : elle dépasse à droite et en haut
pos_ = lambda q: np.clip(q, 0, None)


def _forme(x, y):
    """→ bombé (le milieu de la feuille ne touche pas la table, ses bords si), coins relevés"""
    u, v = np.clip(x / (WA / 2), -1.08, 1.08), y / (HA / 2); b = E_("GALBE", .0027) * np.sin(np.pi * np.clip((u + 1) / 2, 0, 1) ** .86) ** 2 * (.72 + .28 * np.cos(2.1 * v + .5)) + .00011 * (1 + np.sin(5.3 * u + 2.4 * v)) + .00016 * (1 + np.sin(1.3 * u - 4.6 * v + 1.2))
    g = 1 - .92 * np.exp(-(((x - AGRAFE[0]) / .030) ** 2 + ((y - AGRAFE[1]) / .030) ** 2)); return b * g, .0034 * pos_((u + v - 1.22) / .78) ** 2 + .0030 * pos_(u - v - 1.0) ** 2


def h1(x, y): b, c = _forme(x, y); return .00028 + b + c            # page 1
def h2(x, y): b, c = _forme(x, y); return .00010 + b + .55 * c      # page 2, juste dessous


def hg(x, y):
    """couverture du rapport : souple, un peu bombée, le bord droit à peine ouvert ; rainure le long du dos"""
    u, v = x / (WA / 2), y / (HA / 2); return EP + .00030 * (1 + np.sin(1.9 * u + .8 * v)) + .0012 * pos_((u - .15) / .85) ** 2 * (1 - .15 * v) - .00022 * np.exp(-((x + WA / 2 - .0085) / .0011) ** 2)


# ------------------------------------------------------------------ caméra
FOC = E_("LENS", 50.); D0, PENTE, AZ = E_("DIST", .93), math.radians(E_("PENTE", 61.)), math.radians(E_("AZC", 1.6)); AVANCE = E_("AVANCE", .066)
VISE = np.array([E_("VX", .0050), E_("VY", .0225), 0.]); TITRE = np.array([E_("TX", -.060), E_("TY", .120), .001])      # point visé (assez haut pour que le pied de page, ses coordonnées et son adresse électronique restent hors du cadre) ; point fixe du rapprochement (le titre de la Déclaration)
_c0 = VISE + D0 * np.array([math.sin(AZ) * math.cos(PENTE), -math.cos(AZ) * math.cos(PENTE), math.sin(PENTE)])


def avance(f):
    """0 → 1 : déjà en marche à la première image, s'arrête tout doucement à la 97e"""
    u = min(1., max(0., (f + 3.) / 100.)); return 1. - (1. - u) ** 2 * (1. + .35 * u)


def camera_en(f): k = 1. - AVANCE * avance(f); return TITRE + (_c0 - TITRE) * k, TITRE + (VISE - TITRE) * k      # position, point visé (repère O)


def cam_nue(f, w=1920, h=804):
    """caméra au format de cams.json, sans le léger bougé : pour la maquette"""
    c, t = camera_en(f); z = (c - t) / np.linalg.norm(c - t); x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); y = np.cross(z, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x, y, z; M[:3, 3] = c + np.array([OX, OY, TABLE_Z]); return dict(matrix=M.tolist(), fx=FOC / 36., shift=[0, 0], res=[w, h])
