"""n7_vue.py : contrôle des personnages (planche de variantes vues de dessus et de trois quarts). Images 1, 2, 3 = trois points de vue."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from b3d import *; import numpy as np, n7_commun as K, n7_foule as F
S = reset(); rng = np.random.default_rng(3); ok = [i for i in range(24) if os.path.exists(F.N7 + "/gens_%02d.npz" % i)]
mats, tissu = F.matieres(); G = [F.personne(i, "v%d" % i, mats, tissu, False) for i in ok]; n = len(G); P = np.array([((q % 8) * 1.45 - 5, -(q // 8) * 1.7 + 1.7, 0) for q in range(n)]); bande = np.arange(n) % 3
F.semer("vue", G, P, np.full(n, math.pi) + rng.normal(0, .3, n), np.ones(n), np.arange(n), F.habiller(bande, rng))
mesh("sol", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], pbr("laterite", "red_laterite_soil_stones", 3.0, normal=1.))
hdri("qwantani_dawn_puresky", strength=.55); sun(Vector(K.SUN), 9., K.SOLEIL, .55); C = camera(lens=28)
def animate(f):
    if f == 1: C.data.lens = 28; aim(C, (-1.9, .9, 7.4), (-1.9, .95, 0))
    elif f == 2: C.data.lens = 60; aim(C, (-2.5, 9.0, 6.0), (-1.9, .6, .9))
    else: C.data.lens = 60; aim(C, (-.5, -8.5, 6.0), (.1, -.2, .9))
run("n7_vue", 3, animate, [C], bounces=(3, 2, 1, 0, 2))
