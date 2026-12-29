import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f04_fini_commun import *
GRAIN = .010
def fini(E, cam, f, d): return etal(E["rgb"].copy(), expo=.75)
