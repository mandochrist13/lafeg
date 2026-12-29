"""finition : air léger du matin, halo des voyants, étalonnage clair"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
import milieu as _mil; _mil.BANDE = dict(pres=1.25) if os.environ.get("BANDE", "1") == "1" else False      # images sautées : les lattes n'ondulent plus autour des têtes (tools/milieu_bande.py)
GRAIN = .009
h, a = math.radians(20.), math.radians(25.); SD = (-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))
def fini(E, cam, f, d):
    e = lambda k, v: float(os.environ.get(k, v)); im = E["rgb"].copy(); im = halo_vert(im, e("HV", 1.2)); im = air(im, E, cam, f, carte(d), e("FD", .007), np.array([.13, .14, .145]) * e("FA", 1.), np.array([1., .88, .72]) * e("FS", 1.6), SD); im = bloom(im, .06, (3, 9, 28, 80), 30); return etalonne(to_display(vignette(im, .18), "AgX - Medium High Contrast", e("EXPO", .64)), e("SAT", 1.22), .02)
