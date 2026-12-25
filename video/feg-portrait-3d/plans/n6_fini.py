"""Finition du plan n6 : halo léger, coins un peu plus sombres, étalonnage chaud/froid, poussière qui saute des rails à chaque choc."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np, cv2, n6_commun as C6
GRAIN = .010
E_ = lambda k, d: float(os.environ.get(k, d))
def fini(E, cam, f, d):
    r = bloom(E["rgb"], .05); r = aberration(vignette(r, .20), .5)
    return to_display(r, exposure=E_("EXPO", -.15))
