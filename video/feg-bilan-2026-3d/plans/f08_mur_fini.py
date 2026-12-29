"""finition de f08_mur : la page nette dans l'écran (elle s'allume au clac), air chaud près de l'ampoule (hors champ, en haut à gauche), poussière, halo, étalonnage"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f02_fini_commun import *
from ecrans import *
import f08_temps as K
GRAIN = .012; BOUGE = True; X = lambda k, d: float(os.environ.get(k, d)); PAGE = lire_page(K.PAGE, K.Y0, K.HP)
def fini(E, cam, f, d):
    im = E["rgb"].copy(); A = air(E, cam, 6.); a = f - K.TC - 1; on = 0. if a < 0 else min(1., (a + 1) / 3.) * (1 + .25 * math.exp(-a / 4.)); L = [(K.AMP, (1., .60, .26), 1.)]
    if on: im = pose_ecran(dict(E, rgb=im), cam, f, d, "tel", PAGE, force=X("ECRAN", .38), flou=0., fondu=on)
    im = im + halo(E, cam, f, L, .5, .5, (.0012, .0006, .0018), r0=.05, A=A) * X("HALO", .010) + poussieres(E, cam, f, L, ((1.7, -.9, 1.1), (2.95, 1.3, 2.15)), 260, (2.97, -.2, 1.6), 4.5, .00022, X("POUS", .8), derive=(.0003, -.0004, -.0003), tourb=.02, rmax=.03, A=A)
    im = im * np.array([1.02, 1.0, .95], np.float32); return to_display(vignette(bloom(im, .09, (3, 9, 28, 80), 25), .30), os.environ.get("LOOK", "AgX - High Contrast"), X("EXPO", 1.45))
