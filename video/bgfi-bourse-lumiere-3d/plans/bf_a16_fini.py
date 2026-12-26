"""Finition de A16 : la même que A14 (bf_a14_fini.py), avec le ciel de l'aube, le navire à quai et la grappe. fini(E, cam, f, d) : interface de tools/fini.py (E n'est pas lu)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_a14_fini import *
def fini(E, cam, f, d): return developper(image("a16", K.temps("a16", f), *reversed(E["rgb"].shape[:2])), "a16")
