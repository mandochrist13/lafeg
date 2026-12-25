"""Finition du plan n8 : halos, optique, AgX ; les dernières images se fondent dans la première du plan 4."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "tools")]
from finish import *
import n8_commun as C
GRAIN = .009; f4 = np.float32; _c = {}
EXPO = {"a": 0.0, "b": 0.0, "c": 0.0}
def fini(E, cam, f, d):
    rgb = E["rgb"]; h, w = rgb.shape[:2]; v = C.vue(f); x = C.fondu(f)
    rgb = bloom(rgb, .05, clip=6.0); rgb = vignette(rgb, .30); rgb = aberration(rgb, .5*w/1600); im = to_display(rgb, exposure=EXPO[v]); return im*(1-x)+p4(h, w)*x if x > 0 else im
def p4(h, w):
    """première image du plan suivant, telle qu'elle est montée dans le film."""
    if "p4" not in _c: _c["p4"] = cv2.imread(os.path.join(ICI, "..", "fini", "p4", "fini_0001.png"))[138:942, :, ::-1].astype(f4)/255
    return cv2.resize(_c["p4"], (w, h), interpolation=cv2.INTER_AREA)
