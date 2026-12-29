import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
GRAIN = .012
O = (-2.45, .15, .88)
def fini(E, cam, f, d):
    im = poussieres(E["rgb"].copy(), E, cam, f + 200, O, ((-.28, .34), (-.08, .75), (.01, .30)), 130, force=.10, lens=30., nombre_f=9., point=.20, graine=9); return etal(im)
