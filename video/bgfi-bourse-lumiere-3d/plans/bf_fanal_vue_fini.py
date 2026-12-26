from finish import *
GRAIN = .008
def fini(E, cam, f, d):
    im = bloom(E["rgb"], .10, (3, 10, 32, 110), 40); return to_display(im, "AgX - Medium High Contrast", float(os.environ.get("EXPO", ".4")))
