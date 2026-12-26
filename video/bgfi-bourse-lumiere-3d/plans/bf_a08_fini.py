"""A08, finition : halo, coins sombres, courbe ; l'émail éclairé par la lampe reste ivoire, jamais rose. Deux retouches fines sur le laiton, avant le grain :
1. cercle et sonnette : médiane de trois images voisines, replacées par la géométrie exacte (un éclat présent sur une seule image, bruit du calcul, disparaît ; le passage de la lumière, le marteau et les aiguilles ne changent pas) ;
2. sonnette, images 15 à 22 et 51 à 58 : la tache grise monte en douceur au lieu d'apparaître d'un coup (dans la scène, le panneau « eclat_vitre » revient d'un coup de la droite à la gauche).
A besoin des images voisines rangées (<dossier>_c/%04d.npz et cams.json) : après un calcul neuf, relancer tools/suivi.py bf_a08 1-78 --refait."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np, cv2
import bf_commun as K
GRAIN = .011
WB = np.float32((.95, 1.02, 1.0))                                                    # la lampe reste chaude sans tirer au rose
N = K.images("a08"); _r = {}
def ivoire(im, d=7.):
    """les tons clairs et peu saturés, entre rose et orangé, glissent de d degrés vers le jaune ; le laiton, les bleus et les mots ne bougent pas"""
    h = cv2.cvtColor(np.clip(im, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); H, S, V = h[..., 0], h[..., 1], h[..., 2]; h[..., 0] = H + d * np.clip(1 - np.abs(H - 24) / 16, 0, 1) * np.clip(V * 1.5 - .2, 0, 1) * np.clip((.60 - S) / .25, 0, 1); return cv2.cvtColor(h, cv2.COLOR_HSV2RGB)
def _vers(g, P, d):
    """couleur de l'image g, replacée là où sont les points P"""
    if g not in _r:
        if len(_r) > 4: _r.pop(next(iter(_r)))
        _r[g] = np.load("%s_c/%04d.npz" % (d, g))["rgb"].astype(np.float32)
    im = _r[g]; h, w = im.shape[:2]; cam = load_cam(d + "/cams.json", g); m = np.asarray(cam["matrix"], float); q = (P - m[:3, 3]) @ m[:3, :3]; fx = cam["fx"]; sx, sy = cam.get("shift", (0, 0)); x, y = (q[..., 0] / -q[..., 2] * fx - sx + .5) * w - .5, h / 2 - (q[..., 1] / -q[..., 2] * fx - sy) * w - .5; return cv2.remap(im, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def laiton_calme(c, P, f, d):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; r, rc = np.hypot(x, z), np.hypot(x - .2005, z - .055); doux = lambda m, s: cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), s)[..., None]
    k = np.maximum(doux((r > .1215) & (r < .1600) & (y < -.050), 1.2), doux((rc < .0255) & (y < -.012), 1.2)); u, v = _vers(max(1, f - 1), P, d), _vers(min(N, f + 1), P, d); im = c * (1 - k) + np.clip(c, np.minimum(u, v), np.maximum(u, v)) * k
    for g in (14, 50):
        if g < f < g + 9: s = (f - g) / 9; s = s * s * (3 - 2 * s); m = doux((rc < .0215) & (rc > .0085) & (x < .2025) & (z > .0560) & (y < -.012), 1.5); im = im * (1 - m) + (_vers(g, P, d) * (1 - s) + im * s) * m
    return np.maximum(im, 0).astype(np.float32)
def fini(E, cam, f, d):
    besoin = [max(1, f - 1), min(N, f + 1)] + [g for g in (14, 50) if g < f < g + 9]; pret = all(os.path.exists("%s_c/%04d.npz" % (d, g)) for g in besoin)
    if not pret: print("ATTENTION : image %d finie SANS la retouche du laiton (copies voisines absentes) ; relancer avec --refait" % f, flush=True)
    t = K.temps("a08", f); fo, fa = K.eclat(t); im = bloom(laiton_calme(E["rgb"], E["pos"], f, d) if pret else E["rgb"], .055 + .03 * fo, (3, 10, 32, 110), 40); im = vignette(im, .30)
    return ivoire(to_display(im * WB, "AgX - Medium High Contrast", float(os.environ.get("EXPO", ".55"))))
