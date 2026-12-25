"""Finition du plan 5 : halo d'objectif léger, coins un peu plus sombres, tons chauds tenus (l'ambre du halo et l'or du laiton ne virent ni au rose ni au crème)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np, cv2
GRAIN = .009
E_ = lambda k, d: float(os.environ.get(k, d))
def ambre(d, k):
    """les hautes lumières chaudes gardent leur couleur : moins de bleu là où la courbe AgX les délave."""
    l = d@np.array([.2126, .7152, .0722], np.float32); t = np.clip((l-.30)/.40, 0, 1); t = t*t*(3-2*t); d = d.copy(); d[..., 2] -= k*t*np.clip(d[..., 0]-d[..., 2], 0, 1); return np.clip(d, 0, 1)
def laiton(d, k):
    """à côté du halo ambré, l'or sombre des faces paraît olive : on le tourne de quelques degrés vers le cuivre et on le désature un peu. Le bois et le halo, déjà plus rouges, ne bougent pas."""
    r, v, b = d[..., 0], d[..., 1], d[..., 2]; m = np.minimum(np.minimum(r, v), b); e = np.maximum(d.max(-1)-m, 1e-4); h = (v-b)/e; t = np.clip((h-.585)/.075, 0, 1)*np.clip((e/np.maximum(d.max(-1), 1e-4)-.55)/.25, 0, 1); t = cv2.GaussianBlur((k*t*t*(3-2*t)).astype(np.float32), (0, 0), .8)
    d = d.copy(); d[..., 0] = r*(1+.05*t); d[..., 1] = v*(1-.035*t); d[..., 2] = b+.085*t*r; return np.clip(d, 0, 1)
def fini(E, cam, f, d):
    r = bloom(E["rgb"], .07); r = aberration(vignette(r, .15), .5)
    return laiton(ambre(to_display(r, exposure=E_("EXPO", 0)), E_("AMBRE", .28)), E_("LAITON", .55))
