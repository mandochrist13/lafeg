import numpy as np
"""f07_crayon_net.py : renforce le trait de crayon en finition (plans de la planche, f07 et f13). Assombrit seulement ce qui est plus sombre que le bois alentour ; les trous, très clairs, ne comptent pas dans la moyenne (pas de halo autour d'eux)."""
import cv2, numpy as np
def crayon_net(o, k=1.1, r=13., plus=.35):
    o = np.asarray(o, np.float32); L = o @ np.float32([.21, .72, .07]); s = r * o.shape[1] / 1600.; m = (np.clip((.62 - L) / .10, 0, 1)).astype(np.float32); q = cv2.GaussianBlur(m, (0, 0), s) + 1e-4; M = cv2.GaussianBlur(L * m, (0, 0), s) / q
    d = np.clip(L / np.maximum(M, 1e-3) - 1, -.6, 0) * np.clip(q * 3 - .6, 0, 1) * m; d = np.minimum(d + .02, 0); return np.clip(o * (1 + k * d * (1 - plus * np.clip(-d - .35, 0, .25) / .25))[..., None], 0, 1)


def chaud(im, s=1.1, sat=1.15):
    """la planche percée prend la lumière dorée du film : ombres et tons moyens réchauffés, blancs des trous intacts (image d'affichage RVB 0..1)"""
    L = np.float32([.2126, .7152, .0722]); x = im.astype(np.float32); w = np.clip(1 - ((x @ L) - .45) / .55, 0, 1)[..., None]; y = x * (1 - w) + x * np.float32([1 + .09 * s, 1 - .025 * s, 1 - .16 * s]) * w; m = (y @ L)[..., None]
    return np.clip(m + (y - m) * (1 + (sat - 1) * w), 0, 1)
