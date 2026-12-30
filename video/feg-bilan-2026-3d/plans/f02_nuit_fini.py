"""finition de f02_nuit : air chaud autour de l'ampoule, poussière, halo, étalonnage"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f02_fini_commun import *
GRAIN = .013; X = lambda k, d: float(os.environ.get(k, d)); AMP = (-1.06, .22, 2.03)
def pente(f, a, b): t = min(1., max(0., (f - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
def lampe(f): return 1 + .012 * math.sin(f * 1.9) * math.sin(f * .37) - .07 * pente(f, 30, 34) * (1 - pente(f, 52, 60)) - .06 * pente(f, 96, 100) * (1 - pente(f, 112, 120))      # force de l'ampoule : la même que dans f02_nuit.py
def recompose_lent(E, V, f, lit):      # pas branchée : 17 s de processeur par image pour un écart d'un tiers de pixel, invisible à 24 images par seconde (la renommer recompose() pour s'en servir)
    """image refaite à partir de ses deux voisines (appelée par suivi.py et bords.py) : moyenne de quatre recompositions décalées d'un quart de pixel. Une seule laissait le bord du menuisier en escalier, lisse une image sur quatre : son contour grésillait."""
    from milieu_flou import milieu; (u, A, ca), (v, B, cb), ct = V; w = E["rgb"].shape[1]; s = ct.get("shift", (0, 0)); S = 0
    for x, y in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)): S = S + milieu(A, ca, B, cb, dict(ct, shift=[s[0] + x / w, s[1] + y / w]), (f - u) / (v - u))["rgb"] / 4
    E["rgb"] = S.astype(np.float32); return E
def recompose(E, V, f, lit):
    """version 4 : pendant les gestes des voisins, la fenêtre est calculée à toutes les images (final/f02_fenetre) : on la pose sur l'image reconstruite, au lieu de mélanger deux silhouettes qui ont bougé"""
    from finish import read_exr
    from f02_fenetre import pose_image
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "final", "f02_fenetre", "%04d.exr" % f)
    return pose_image(E, read_exr(p), V[2]) if os.path.exists(p) and os.path.getsize(p) > 1000 else E
def fini(E, cam, f, d):
    L = [(AMP, (1., .56, .22), 1.)]; A = air(E, cam, 9.); im = boule(E["rgb"].copy(), cam, (-1.06, .22, 2.036), X("BOULE", 38) * lampe(f) * np.array((1., .66, .34))) + halo(E, cam, f, L, .5, .9, (.002, .001, .003), r0=.05, A=A) * X("HALO", .010) + poussieres(E, cam, f, L, ((-2.6, -2.2, .5), (1.4, 1.9, 2.7)), 500, (-.72, -.05, 1.2), 2.2, .0006, X("POUS", .8), derive=(.0009, .0003, -.0006), tourb=.05, rmax=.02, A=A)
    im = im + poussieres(E, cam, f, L, ((-1.75, -.10, .80), (-.95, .60, 1.40)), 150, (-.72, -.05, 1.2), 2.2, .0007, X("SCIURE", .9), graine=9, derive=(-.0006, -.0010, -.0050), tourb=.03, rmax=.02, A=A)                 # la sciure qui tombe de la perceuse
    im = im * np.array([1.0, 1.0, .96], np.float32); return to_display(vignette(bloom(im, .10, (3, 9, 28, 80), 30), .30), os.environ.get("LOOK", "AgX - High Contrast"), X("EXPO", 1.0))
