"""Finition du plan n4 (première version : ciel, étalonnage)."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n4_commun as K, reproj as RP
CIEL = os.path.join(HERE, "../lib/hdri/qwantani_morning_puresky/qwantani_morning_puresky_4k.hdr"); GRAIN = float(os.environ.get("GRAIN4", .010)); LUM = np.array([.2126, .7152, .0722], np.float32)
def rot_ciel():
    """monde → HDRI : même rotation que dans n4.py (le soleil du HDRI est ramené à la hauteur voulue)"""
    s = K.SOLEIL; k = np.cross(s, [0, 0, 1.]); k /= np.linalg.norm(k); a = math.radians(20.17)-K.EL; X = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R1 = np.eye(3)+math.sin(a)*X+(1-math.cos(a))*X@X; b = math.radians(-36.08)-math.atan2(s[1], s[0]); return np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1.]])@R1
def ciel(cam, h, w):
    M = np.asarray(cam["matrix"], float).copy(); M[:3, :3] = rot_ciel()@M[:3, :3]; return np.minimum(RP.sky({**cam, "matrix": M.tolist()}, h, w, CIEL), np.array([7, 6.4, 5.6], np.float32))
def fini(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; a = np.clip(E["alpha"], 0, 1)[..., None]; r = E["rgb"]+(1-a)*ciel(cam, h, w)
    r = bloom(r, .07); r = aberration(vignette(r, .24), .5); im = to_display(r, "AgX - Medium High Contrast", exposure=float(os.environ.get("EXPO", 0))); return im
