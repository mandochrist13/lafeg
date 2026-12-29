"""bouge.py : flou de bougé de la caméra (obturateur 180°) posé sur l'image finie, pour les plans dont le module de finition contient BOUGE = True. N'agit que dans les passages rapides : rien sous 4 px par image (sur 1600 de large, vitesse médiane), plein effet à 12 ; les moments lents, où l'on lit, restent nets.
   F = prepare(E, cam, D, f)  avant la finition (positions), puis im = F(im)"""
import json, os, numpy as np, cv2
import reproj as RP
from finish import cam_rays
_C = {}
def prepare(E, cam, D, f, bas=4., haut=12., ouverture=.5):
    if D not in _C or str(f - 1) not in _C[D] or str(f + 1) not in _C[D]:      # le fichier des caméras se remplit pendant le calcul : le relire tant qu'une voisine manque, sinon l'image reste nette entre des voisines floues
        m = os.path.getmtime(D + "/cams.json")
        if _C.get(D + "@") != m: _C[D] = json.load(open(D + "/cams.json")); _C[D + "@"] = m
    C = _C[D]; a, b = C.get(str(f - 1)), C.get(str(f + 1)); n = (a is not None) + (b is not None); a, b = a or cam, b or cam
    P = E["pos"].astype(np.float32); h, w = P.shape[:2]; vide = np.abs(P).sum(-1) < 1e-6
    if vide.any(): d, o = cam_rays(cam, h, w); P = np.where(vide[..., None], o + d / np.linalg.norm(d, axis=-1, keepdims=True) * 6e4, P).astype(np.float32)
    q = P[::6, ::6]; xa, ya, _ = RP.project(q, a, h, w); xb, yb, _ = RP.project(q, b, h, w); v = float(np.median(np.hypot(xb - xa, yb - ya))) / max(n, 1) * 1600 / w; k = min(1., max(0., (v - bas) / (haut - bas))); k = k * k * (3 - 2 * k)
    if k <= 0 or not n: return lambda im: im
    def F(im):
        p = P if im.shape[:2] == (h, w) else cv2.resize(P, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST); L = np.clip(im, 0, 1).astype(np.float32) ** 2.2
        return np.clip(RP.motion_blur(L, p, a, b, ouverture * k * 2 / n, 25, 90 * im.shape[1] / 1600), 0, 1) ** (1 / 2.2)
    F.vitesse, F.force = v, k; return F
