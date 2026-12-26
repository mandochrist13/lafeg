"""A09, finition : halo, coins sombres, courbe."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np
import bf_commun as K
GRAIN = .011
WB = np.float32((.95, 1.02, 1.0))                                                    # la même que A08
def fini(E, cam, f, d):
    t = K.temps("a09", f); fo, _ = K.eclat(t); s = min(1., max(0., (t - 44.50) / .50)); s = s * s * (3 - 2 * s)      # s : la lueur de la lentille grandit dans la vitre, le reste baisse un peu, comme un diaphragme qui se ferme
    im = bloom(E["rgb"], .06 + .03 * fo + .06 * s, (3, 10, 32, 110), 40); im = vignette(im, .34)
    return to_display(im * WB, "AgX - Medium High Contrast", float(os.environ.get("EXPO", ".60")) - .30 * s)
