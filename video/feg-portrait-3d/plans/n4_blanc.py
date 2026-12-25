"""Images 75 à 77 : tout est blanc, aucun rendu nécessaire. venv/bin/python plans/n4_blanc.py <dossier de sortie, fini/n4 par défaut> → fini_0075.png à fini_0077.png"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/../tools", H]
import numpy as np, n4_fini as Z, n4_essai as S
from finish import frame_1080, save_png
d = sys.argv[1] if len(sys.argv) > 1 else H+"/../fini/n4"; os.makedirs(d, exist_ok=True)
for f in (75, 76, 77):
    E = {"rgb": np.full((670, 1600, 3), .25, np.float32), "alpha": np.ones((670, 1600), np.float32)}; im = Z.fini(E, S.cam(f), f, None); save_png("%s/fini_%04d.png" % (d, f), frame_1080(im, f, Z.GRAIN), int(os.environ.get("BITS", 8))); print("BLANC", f, (im.mean((0, 1))*255).round(1), "écart type %.2f" % (im.std()*255))
