"""A11, finition : le blanc de l'éclat de A10 devient le papier, halo léger, coins sombres (c'est la nuit : moyenne de 75 à 85 sur 255 une fois le blanc passé, et le rond de lampe guide l'œil), encre plus franche, courbe."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np
import bf_commun as K
GRAIN = .010
WB = np.float32((1.02, 1.0, .97)); BLANC_PAPIER = np.float32((1., .997, .988)); L_ = np.float32((.2126, .7152, .0722)); E_ = lambda n, v: float(os.environ.get(n, v))
def blanc(t):
    """part de blanc : tout au début, puis l'éclat fort de 49,8 rallume un peu la page"""
    k = max(0., 1 - (t - 49.5) / .40); fo, _ = K.eclat(t); return min(1., k ** 1.5 + .30 * fo * (t > 49.55))
def fini(E, cam, f, d):
    # le blanc n'est pas un voile : la page est éblouie (16 fois trop claire), puis la nuit revient
    t = K.temps("a11", f); b = blanc(t); im = bloom(E["rgb"], .05, (3, 10, 32, 110), 40); im = vignette(im, .38 * (1 - b)); y = (im * L_).sum(-1, keepdims=True); im = np.clip(y + (im - y) * E_("SATUR", 1.12), 0, None); im = im * (np.maximum((im * L_).sum(-1, keepdims=True), 1e-6) / .18) ** (E_("CONTRASTE", 1.22) - 1); im = to_display((im * (1 + E_("EBLOUI", 16.) * b * b) * WB).astype(np.float32), "AgX - Medium High Contrast", E_("EXPO", .24))
    return 1 - (1 - im) * (1 - b ** 2.4 * BLANC_PAPIER)
