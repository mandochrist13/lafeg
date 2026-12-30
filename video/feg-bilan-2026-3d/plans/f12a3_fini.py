"""finition f12a : air de la salle, halo des deux voyants"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
GRAIN = .011
h, a = math.radians(20.), math.radians(25.); SD = (-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))
def fini(E, cam, f, d):
    e = lambda k, v: float(os.environ.get(k, v)); im = E["rgb"].copy(); im = halo_vert(im, e("HV", 1.35)); im = air(im, E, cam, f, carte(d), e("FD", .024), np.array([.10, .095, .085]) * e("FA", 1.), np.array([1., .80, .56]) * e("FS", 1.6), SD); im = bloom(im, .06, (3, 9, 28, 80), 30); return etalonne(to_display(vignette(im, .22), "AgX - Medium High Contrast", e("EXPO", .50)), e("SAT", 1.14), .03)
