import os
from finish import *
GRAIN = .014
def fini(E, cam, f, d):
    im = bloom(E["rgb"].copy(), .09, (3, 9, 28, 80), 24); return to_display(vignette(im, .25), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.6")))
