import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
from f12e_bateau_temps import *
GRAIN = .012
O = (-2.45, .15, .88)
def fini(E, cam, f, d):
    im = poussieres(E["rgb"].copy(), E, cam, f + 600, O, ((-.40, .42), (-.10, .75), (.03, .30)), 150, force=.10, lens=30., nombre_f=5.6, point=.37, graine=21, bouffees=[(CHOC, X_QUAI + .108, -.01, .030, 34, 1.2)])
    return etal(im, expo=.75)
