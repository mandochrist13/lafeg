import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
from f12f_feuille_temps import *
GRAIN = .012
O = (-2.45, .15, .88)
CHALEUR = (1.075, 1.050, 1.0)      # une fois les feuilles réunies, la lumière respire un peu, sans qu'on la voie monter : la première image de f13_dernier est très chaude
# La nappe de la baladeuse : la nuit, son abat-jour n'éclaire qu'un rond de l'établi (comme dans f04, f05 et f12e) ; les feuilles y entrent en se rejoignant. (x, y) du centre et rayons, en mètres depuis l'ancre ; DROITE : rayon du côté droit, plus court, pour que le tiers vide de l'image reste dans la pénombre ; ce qui reste de lumière au bord ; elle rougit en baissant.
NAPPE, DROITE, BORD, ROUGIT = (.010, .010, .190, .150), .165, .16, (.0, .20, .37)


def nappe(rgb, E):
    P = E["pos"]; x = P[..., 0] - O[0] - NAPPE[0]; x = np.where(x > 0, x / DROITE, x / NAPPE[2]); y = (P[..., 1] - O[1] - NAPPE[1]) / NAPPE[3]; g = np.exp(-.62 * (x * x + y * y) ** 1.15).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), rgb.shape[1] / 160.); return rgb * (BORD + (1 - BORD) * g)[..., None] * (1 - (1 - g[..., None]) * np.array(ROUGIT, np.float32))


def fini(E, cam, f, d):
    u = min(1., max(0., (f - COUP0) / 30.)); u = u * u * (3 - 2 * u); im = nappe(E["rgb"].copy(), E)
    im = poussieres(im, E, cam, f + 900, O, ((-.30, .32), (-.12, .50), (.03, .26)), 110, force=.09, lens=40., nombre_f=8., point=.33, graine=33)
    return etal(im * (1 + u * (np.array(CHALEUR, np.float32) - 1)), expo=.75)
