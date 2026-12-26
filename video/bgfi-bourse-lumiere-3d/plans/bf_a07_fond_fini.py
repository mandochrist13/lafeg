"""Vue nette du dehors de A07 (contrôle seulement : le plan final passe par bf_a07_fini.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_a07_fini import *
def fini(E, cam, f, d): t = C.T(f); im, _ = P5.decor(E, cam, t, C.ouverture(t), C.vert(t)); return to_display(bloom(im.astype(f4), .10, (2, 6, 20), 40), "AgX - Medium High Contrast", EXPO)
