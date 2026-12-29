import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
GRAIN = .012
O = (-2.45, .15, .88)
def fini(E, cam, f, d):
    im = poussieres(E["rgb"].copy(), E, cam, f + 400, O, ((-.26, .36), (-.08, .75), (.008, .26)), 130, force=.10, source=(.48, .42, .34), lens=30., nombre_f=6.3, point=.25, graine=13); return etal(im)
