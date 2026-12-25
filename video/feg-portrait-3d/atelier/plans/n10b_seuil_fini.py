"""Contrôle de la couche du seuil seule, sur fond gris clair (la vraie finition est dans n10b_fini.py)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import n10b_fini as F
def fini(E, cam, f, d): a, c = F.lisse_porte(E["rgb"], E["alpha"]); return to_display(c*F.PORTE_K+(1-a)*.8)
