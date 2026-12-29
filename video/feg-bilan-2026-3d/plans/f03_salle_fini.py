"""finition : air de la salle (soleil des fenêtres dans la poussière), halo des voyants, étalonnage chaud"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
import milieu as _mil; _mil.BANDE = os.environ.get("BANDE", "0") == "1"      # essayé, pas gardé ici : des éclats clairs apparaissaient près de la calotte beige (images 58 à 72)
GRAIN = .011
SD = (-.936, .1316, .3256)
def fini(E, cam, f, d):
    e = lambda k, v: float(os.environ.get(k, v)); im = E["rgb"].copy(); im = halo_vert(im, e("HV", 1.35)); im = air(im, E, cam, f, carte(d), e("FD", .013), np.array([.10, .095, .085]) * e("FA", 1.), np.array([1., .80, .56]) * e("FS", 2.4), SD); im = bloom(im, .06, (3, 9, 28, 80), 30); return etalonne(to_display(vignette(im, .22), "AgX - Medium High Contrast", e("EXPO", .43)), e("SAT", 1.20), .03)
