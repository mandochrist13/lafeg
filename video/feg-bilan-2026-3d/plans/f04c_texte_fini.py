import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
from f04c_temps import R0, R1
GRAIN = .011
def fini(E, cam, f, d):
    u = min(1., max(0., (f - R0) / 34.)); u = u * u * (3 - 2 * u); im = E["rgb"].copy()
    if R0 - 1 < f < R1: im = flou_camera(im, E, d, f, .5)                 # le recul est rapide : flou de bougé d'un obturateur à 180 degrés
    return jour(im, -.18 + .62 * u)                                       # le diaphragme s'ouvre quand on quitte la feuille au soleil
