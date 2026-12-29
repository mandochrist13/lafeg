import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
GRAIN = .012
O = (-2.45, .15, .88)
def fini(E, cam, f, d):
    im = poussieres(E["rgb"].copy(), E, cam, f, O, ((-.30, .36), (-.10, .75), (.01, .30)), 150, force=.10, bouffees=[(79, -.02, -.02, .004, 46, 1.6), (66, .0, .02, .002, 14, .7)])
    return etal(im, expo=.75)
