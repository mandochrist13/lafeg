"""finition f12b : halo, étalonnage chaud (pas de rayons : le soleil bouge)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
GRAIN = .011
def fini(E, cam, f, d):
    e = lambda k, v: float(os.environ.get(k, v)); im = E["rgb"].copy(); im = halo_vert(im, e("HV", 1.)); im = bloom(im, .08, (3, 9, 28, 80), 30); return etalonne(to_display(vignette(im, .24), "AgX - Medium High Contrast", e("EXPO", .30)), e("SAT", 1.05), .03)
import milieu as _mil; _mil.LUMIERE = True      # trois jours passent : la lumière bascule d'une image à l'autre (tools/milieu.py)
