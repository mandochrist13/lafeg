"""Finition du plan 5 : halo d'objectif léger, coins un peu plus sombres, tons chauds tenus (l'ambre du halo et l'or du laiton ne virent ni au rose ni au crème)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np
GRAIN = .009
E_ = lambda k, d: float(os.environ.get(k, d))
def ambre(d, k):
    """les hautes lumières chaudes gardent leur couleur : moins de bleu là où la courbe AgX les délave."""
    l = d@np.array([.2126, .7152, .0722], np.float32); t = np.clip((l-.30)/.40, 0, 1); t = t*t*(3-2*t); d = d.copy(); d[..., 2] -= k*t*np.clip(d[..., 0]-d[..., 2], 0, 1); return np.clip(d, 0, 1)
def fini(E, cam, f, d):
    r = bloom(E["rgb"], .07); r = aberration(vignette(r, .15), .5)
    return ambre(to_display(r, exposure=E_("EXPO", 0)), E_("AMBRE", .28))
