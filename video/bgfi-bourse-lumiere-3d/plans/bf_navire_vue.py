"""Contrôle du navire seul : image 1 = le flanc comme dans A14, 2 = trois quarts avant, 3 = pont vu d'en haut (A17), 4 = de loin. VUE=pont pour la version pont."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_navire import *; from bf_mer import mer
s = reset(); RES = os.environ.get("RES", "flanc"); N_ = navire(RES, ouverte=6 if RES == "pont" else None)
mer(lambda f: 63.0 + f, force=.7, vent=.6)
w = hdri("syferfontein_0d_clear_puresky", rot=float(os.environ.get("ROT", "-70")), strength=float(os.environ.get("CIEL", ".10")))
so = sun((-.5, -.8, .45), float(os.environ.get("SOL", ".0")), (.8, .9, 1.0), 2.0)
cam = camera(35)
def animate(f):
    if f == 1: aim(cam, (28.0, -97.0, 10.5), (28.0, 0, 10.5))
    elif f == 2: aim(cam, (150.0, -95.0, 9.0), (60, 0, 8.0))
    elif f == 3: aim(cam, (0, -.01, 150), (0, 0, 0)); cam.data.lens = 28
    else: aim(cam, (-10, -430, 14), (0, 0, 14))
    if f != 3: cam.data.lens = 35
run("bf_navire_vue", 4, animate, [cam], bounces=(4, 2, 3, 3, 8))
