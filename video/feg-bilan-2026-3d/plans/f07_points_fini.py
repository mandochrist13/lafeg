import os, sys, json
from finish import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from f07_crayon_net import crayon_net, chaud
import reproj as RP
GRAIN = .014; _C = {}
def au_relire(E, cam, dos=.008):
    """le fond blanc vu dans les trous est à 90 cm derrière la planche, mais c'est le trou qui en dessine le bord : on le range sur la face arrière de la planche (y = 8 mm), sinon les disques se dédoublent dans les images refaites"""
    P = E["pos"]; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; d = P - o; loin = P[..., 1] > .3; t = (dos - o[1]) / np.where(loin, d[..., 1], 1); E["pos"] = np.where(loin[..., None], o + d * t[..., None], P).astype(np.float32); return E
def cams(d, f):
    if d not in _C: _C[d] = json.load(open(d + "/cams.json"))
    C = _C[d]; return C.get(str(f - 1), C[str(f)]), C.get(str(f + 1), C[str(f)])
def fini(E, cam, f, d):
    rgb = E["rgb"].copy(); X = au_relire(dict(pos=E["pos"]), cam)["pos"]; a, b = cams(d, f); rgb = RP.motion_blur(rgb.astype(np.float32), X, a, b, .5, 25, 80, 1)      # flou de bougé de la caméra (180°) : les passages d'un point à l'autre vont jusqu'à 58 pixels par image
    im = bloom(rgb, .10, (3, 9, 28, 80), 24); return chaud(crayon_net(to_display(vignette(im, .25), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.8"))), float(os.environ.get("CRAYON", ".95"))))
