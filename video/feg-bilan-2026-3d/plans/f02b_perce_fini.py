"""finition de f02b_perce : air chaud autour de l'ampoule (hors champ, au fond à droite), poussière en suspension, halo, étalonnage"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f02_fini_commun import *
GRAIN = .012; X = lambda k, d: float(os.environ.get(k, d)); AMP = (.229, .179, .083)
def fini(E, cam, f, d):
    L = [(AMP, (1., .62, .30), 1.)]; A = air(E, cam, 2.5); im = E["rgb"].copy() + halo(E, cam, f, L, .55, .16, (.0004, .0002, .0006), A=A) * X("HALO", .0016) + poussieres(E, cam, f, L, ((-.16, -.16, .004), (.20, .25, .12)), 240, (0, -.006, .004), 5.6, .00004, X("POUS", 1.1), derive=(-.00012, -.00005, .00010), tourb=.003, A=A)
    im = im * np.array([1.05, 1.0, float(os.environ.get('BLEU', '.88'))], np.float32)                         # blanc un peu plus doré
    return to_display(vignette(bloom(im, .08, (3, 9, 28, 80), 20), .28), os.environ.get("LOOK", "AgX - High Contrast"), X("EXPO", 1.4))
