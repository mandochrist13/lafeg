import os
from finish import *
def fini(E, cam, f, d): return to_display(bloom(E["rgb"], .06, clip=20), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "1.0")))
