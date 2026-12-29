"""finition : poussière dorée du soir, étalonnage chaud"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
import milieu as _mil; _mil.BANDE = dict(pres=1.25) if os.environ.get("BANDE", "1") == "1" else False      # images sautées : bord du chapeau et silhouettes nets ; limité aux abords des silhouettes, sinon les feuilles de l'ananas se défont (tools/milieu_bande.py)
GRAIN = .010; BOUGE = True
def fini(E, cam, f, d):
    e = lambda k, v: float(os.environ.get(k, v)); im = E["rgb"].copy(); im = bloom(im, .06, (3, 9, 28, 80), 30); return etalonne(to_display(vignette(im, .25), "AgX - Medium High Contrast", e("EXPO", .35)), e("SAT", 1.12), .03)
