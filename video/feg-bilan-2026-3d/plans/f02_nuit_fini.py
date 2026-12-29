"""finition de f02_nuit : air chaud autour de l'ampoule, poussière, halo, étalonnage"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f02_fini_commun import *
GRAIN = .013; X = lambda k, d: float(os.environ.get(k, d)); AMP = (-1.06, .22, 2.03)
def pente(f, a, b): t = min(1., max(0., (f - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
def lampe(f): return 1 + .012 * math.sin(f * 1.9) * math.sin(f * .37) - .07 * pente(f, 30, 34) * (1 - pente(f, 52, 60)) - .06 * pente(f, 96, 100) * (1 - pente(f, 112, 120))      # force de l'ampoule : la même que dans f02_nuit.py
def fini(E, cam, f, d):
    L = [(AMP, (1., .56, .22), 1.)]; A = air(E, cam, 9.); im = boule(E["rgb"].copy(), cam, (-1.06, .22, 2.036), X("BOULE", 38) * lampe(f) * np.array((1., .66, .34))) + halo(E, cam, f, L, .5, .9, (.002, .001, .003), r0=.05, A=A) * X("HALO", .010) + poussieres(E, cam, f, L, ((-2.6, -2.2, .5), (1.4, 1.9, 2.7)), 500, (-.72, -.05, 1.2), 2.2, .0006, X("POUS", .8), derive=(.0009, .0003, -.0006), tourb=.05, rmax=.02, A=A)
    im = im + poussieres(E, cam, f, L, ((-1.75, -.10, .80), (-.95, .60, 1.40)), 150, (-.72, -.05, 1.2), 2.2, .0007, X("SCIURE", .9), graine=9, derive=(-.0006, -.0010, -.0050), tourb=.03, rmax=.02, A=A)                 # la sciure qui tombe de la perceuse
    im = im * np.array([1.0, 1.0, .96], np.float32); return to_display(vignette(bloom(im, .10, (3, 9, 28, 80), 30), .30), os.environ.get("LOOK", "AgX - High Contrast"), X("EXPO", 1.0))
