"""Finition du plan n8 : la fenêtre (ciel exact du plan 4) derrière la vue C, halos de la lampe, optique, AgX."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "tools")]
from finish import *
import reproj as RP, n8_commun as C
GRAIN = .010; f4 = np.float32; _c = {}
EXPO = {"a": 0.0, "b": 0.0, "c": 0.0}
def ciel(cam, h, w, flou=0.0):
    """ciel du plan 4 (table azimut 0,125° x hauteur 0,0625°, lumière linéaire)."""
    if "T" not in _c: T = np.load(os.path.join(ICI, "..", "lib", "n8_donnees", "ciel.npy")).astype(f4); _c["T"] = np.concatenate([T, T[:, :8]], 1)
    R, o = cam_rays(cam, h, w); az, el = np.arctan2(R[..., 0], R[..., 1]), np.arcsin(R[..., 2]); s = cv2.remap(_c["T"], ((np.degrees(az) % 360)/.125).astype(f4), np.maximum(np.degrees(el)/.0625, 0).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return s
def fond(E, cam, f, d):
    a = E.get("alpha"); rgb = E["rgb"]
    if a is None or C.vue(f) != "c": return rgb
    h, w = a.shape; return rgb+ciel(cam, h, w)*(1-np.clip(a, 0, 1))[..., None]
def fini(E, cam, f, d):
    rgb = E["rgb"] if E.get("suite") else fond(E, cam, f, d); h, w = rgb.shape[:2]; v = C.vue(f); L = C.lampe(f)
    x = C.fondu(f)
    if "cams" in E:                                                        # flou de mouvement de la caméra (décor fixe) ; aux coupes, vitesse prise d'un seul côté
        a, b = C.VUES[v]; ca, cb = E["cams"]; ca, cb, ob = (cam, cb, 1.0) if f == a else (ca, cam, 1.0) if f == b else (ca, cb, .5); rgb = RP.motion_blur(rgb, E["pos"], ca, cb, shutter=ob, maxlen=48*w/1600)
    rgb = bloom(rgb, .05, clip=6.0); rgb = vignette(rgb, .34); rgb = aberration(rgb, .5*w/1600); im = to_display(rgb, exposure=EXPO[v]); return im*(1-x)+p4(h, w)*x if x > 0 else im
def flou(rgb, r):
    if r < .4: return rgb
    n = int(math.ceil(r))+1; y, x = np.mgrid[-n:n+1, -n:n+1].astype(f4); a = np.arctan2(y, x)+.3; s = math.tau/9; k = np.clip(r*math.cos(s/2)/np.cos((a % s)-s/2)-np.hypot(x, y)+.5, 0, 1); return cv2.filter2D(rgb, -1, k/k.sum(), borderType=cv2.BORDER_REPLICATE)
def p4(h, w):
    """première image du plan suivant, telle qu'elle est montée dans le film."""
    if "p4" not in _c: _c["p4"] = cv2.imread(os.path.join(ICI, "..", "fini", "p4", "fini_0001.png"))[138:942, :, ::-1].astype(f4)/255
    return cv2.resize(_c["p4"], (w, h), interpolation=cv2.INTER_AREA)
