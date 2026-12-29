import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
from f12d_route_commun import ANCRE, F_BORD, AV, AR, VITESSE
GRAIN = .012
def fini(E, cam, f, d):
    im = poussieres(E["rgb"].copy(), E, cam, f, ANCRE, ((-.50, .80), (-.10, .80), (.01, .30)), 260, source=(1.25, .80, .85), force=.09, lens=32., nombre_f=7., point=.35, portee=1.1, bouffees=[(F_BORD + 1, .004, -.02, .004, 26, .9), (F_BORD + 1 + (AV - AR) / VITESSE, .004, -.02, .004, 30, 1.)])
    return etal(im, expo=.75)


def recompose(E, voisines, f, lit):
    """image sautée (camion arrêté ou presque : 145, 147, 149, 151, 153 à 155, 157 à 159) : le recalage de tools/milieu_flou.py suppose un décor immobile ; ici le camion finit de freiner, puis tangue. Essai sur 141, où il va deux fois plus vite : image refaite et vraie image ne se distinguent qu'à la loupe. Les deux voisines sont donc amenées à mi-chemin par le mouvement mesuré entre elles, puis mélangées."""
    import cv2
    (u, A, _), (v, B, _), _ = voisines; t = (f - u) / (v - u); a, b = (np.clip(q["rgb"], 0, None).astype(np.float32) for q in (A, B)); g = [np.uint8(255 * np.clip((q / (q + .35)).mean(-1) ** .6, 0, 1)) for q in (a, b)]
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); F, G = d.calc(g[0], g[1], None), d.calc(g[1], g[0], None); h, w = F.shape[:2]; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    pris = lambda q, m, k: cv2.remap(q, X - k * m[..., 0], Y - k * m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    E["rgb"] = np.clip((1 - t) * pris(a, F, t) + t * pris(b, G, 1 - t), 0, None); return E
