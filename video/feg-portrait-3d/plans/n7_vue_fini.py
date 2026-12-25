from finish import *
def fini(E, cam, f, d): return to_display(vignette(bloom(E["rgb"], .05), .2), exposure=float(os.environ.get("EXPO", .6)))
