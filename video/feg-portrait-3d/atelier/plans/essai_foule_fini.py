from finish import *
def fini(E, cam, f, d):
    r = bloom(E["rgb"], .05); r = vignette(r, .22); return to_display(r, exposure=float(os.environ.get("EXPO", 0)))
