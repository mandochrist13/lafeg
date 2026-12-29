import os
from finish import *
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from f07_crayon_net import crayon_net, chaud
GRAIN = .014
def fini(E, cam, f, d):
    im = bloom(E["rgb"].copy(), .10, (3, 9, 28, 80), 24); return chaud(crayon_net(to_display(vignette(im, .25), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.8"))), float(os.environ.get("CRAYON", ".95"))))
