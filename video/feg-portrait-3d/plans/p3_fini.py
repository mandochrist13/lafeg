"""Finition du plan 3. Images 1 à 5 : rien n'est ajouté (le reflet est l'image déjà finie du plan 2) ; l'étalonnage du plan entre entre les images 5 et 25.
REFLET=0 (secours) : le plan commence à l'image 13 dans une lumière presque blanche qui redescend en 10 images."""
import os
from finish import *
import reproj as RP
GRAIN = float(os.environ.get("GRAIN", .009))
REFLET = int(os.environ.get("REFLET", "1"))


def ease(x, a, b): t = min(1.0, max(0.0, (x-a)/(b-a))); return t*t*(3-2*t)


def fini(E, cam, f, d):
    r = E["rgb"]; k = ease(f, 5, 25) if REFLET else 1.0
    if f >= 62 and "cams" in E: r = RP.motion_blur(r, E["pos"], *E["cams"], shutter=.38)                 # la caméra glisse vers la photo, jusqu'à 23 pixels par image. Avant 62, la passe Position donne le verre et non le reflet
    if k > 0: r = bloom(r, (.055-.040*ease(f, 58, 74))*k, (3, 10, 32, 100)); r = aberration(vignette(r, .20*k), .5*k)      # le halo s'efface devant la photo : noirs profonds
    return to_display(r, exposure=0.0 if REFLET else 2.0*(1-ease(f, 12, 23)))
