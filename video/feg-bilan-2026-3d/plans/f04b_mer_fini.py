import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
GRAIN = .011
def fini(E, cam, f, d): return jour(E["rgb"].copy(), expo=.22, sat=1.14)      # un peu plus sombre que les autres plans de jour : la mer et le bois gardent leur couleur
