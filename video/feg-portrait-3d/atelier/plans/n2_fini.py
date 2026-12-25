"""Finition du plan n2."""
import os
from finish import *
GRAIN = .010
def fini(E, cam, f, d):
    r = E["rgb"]; r = bloom(r, .035, (3, 10, 32, 100)); r = aberration(vignette(r, .22), .5); return to_display(r)
