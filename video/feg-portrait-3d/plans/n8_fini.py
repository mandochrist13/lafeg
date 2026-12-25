"""Finition du plan n8 : halos, optique, AgX ; les dernières images se fondent dans la première du plan 4."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "tools")]
from finish import *
import n8_commun as C
GRAIN = .009; f4 = np.float32; _c = {}
EXPO = {"a": -0.95, "b": -0.95, "c": 0.0}; PUIS = {"a": 1.13, "b": 1.13, "c": 1.0}                    # exposition (diaphragmes) et contraste de chaque vue
def fini(E, cam, f, d):
    rgb = E["rgb"]; h, w = rgb.shape[:2]; v = C.vue(f); x = C.fondu(f)
    rgb = bloom(rgb, .05, clip=6.0); rgb = vignette(rgb, .30); rgb = aberration(rgb, .5*w/1600); im = to_display(rgb, exposure=EXPO[v])**PUIS[v]; return im*(1-x)+p4(h, w)*x if x > 0 else im
def masque(P, f):
    """pour tools/suite.py (débruitage entre images voisines) : ce qui bouge ou change de lumière ne se mélange pas."""
    m = np.zeros(P.shape[:2], f4); v = C.vue(f)
    if v == "a": return m+f4(.12*C.pas(f, *C.CAM["a"]["bascule"]))
    if v == "c": return m+f4(.30*C.lueur(f)+.004*max(0, f-88))
    x, y = P[..., 0]-C.SITE["b"][0], P[..., 1]-C.SITE["b"][1]; return np.where((np.hypot(x, y) < .055) | (P[..., 2] > .0125), f4(f if f < 68 else 68), m+f4(.12*C.pas(f, *C.CAM["b"]["bascule"])))      # la pince, la travée et leurs ombres
def p4(h, w):
    """première image du plan suivant, telle qu'elle est montée dans le film."""
    if "p4" not in _c: _c["p4"] = cv2.imread(os.path.join(ICI, "..", "fini", "p4", "fini_0001.png"))[138:942, :, ::-1].astype(f4)/255
    return cv2.resize(_c["p4"], (w, h), interpolation=cv2.INTER_AREA)
