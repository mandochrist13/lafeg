"""A08, finition : halo, coins sombres, courbe ; l'émail éclairé par la lampe reste ivoire, jamais rose."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np, cv2
import bf_commun as K
GRAIN = .011
WB = np.float32((.95, 1.02, 1.0))                                                    # la lampe reste chaude sans tirer au rose
def ivoire(im, d=7.):
    """les tons clairs et peu saturés, entre rose et orangé, glissent de d degrés vers le jaune ; le laiton, les bleus et les mots ne bougent pas"""
    h = cv2.cvtColor(np.clip(im, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); H, S, V = h[..., 0], h[..., 1], h[..., 2]; h[..., 0] = H + d * np.clip(1 - np.abs(H - 24) / 16, 0, 1) * np.clip(V * 1.5 - .2, 0, 1) * np.clip((.60 - S) / .25, 0, 1); return cv2.cvtColor(h, cv2.COLOR_HSV2RGB)
def fini(E, cam, f, d):
    t = K.temps("a08", f); fo, fa = K.eclat(t); im = bloom(E["rgb"], .055 + .03 * fo, (3, 10, 32, 110), 40); im = vignette(im, .30)
    return ivoire(to_display(im * WB, "AgX - Medium High Contrast", float(os.environ.get("EXPO", ".55"))))
