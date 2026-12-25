"""essai_familles.py : essai rapide du plan « Derrière eux ». Vue de dessus, soleil au bas de l'image : les ombres se lèvent, debout. Image 1 = ciel couvert ; 2 = soleil."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from b3d import *; import numpy as np, n7_foule as F
S = reset(); rng = np.random.default_rng(5); mats, tissu = F.matieres(); G = [F.personne(i, "v%d" % i, mats, tissu, False) for i in range(24)]
H, W_ = list(range(16)), list(range(16, 24))                       # hommes, femmes
P, R, E, N = [], [], [], []
def met(x, y, i, ech=1., rz=0., z=0.): P.append((x, y, z)); R.append(math.pi + rz); E.append(ech); N.append(i)
rng_ = np.random.default_rng(11)
def famille(x, y, k):
    j = lambda s=.12: rng_.normal(0, s); h, h2 = int(rng_.choice([0, 1, 4, 5, 9, 14])), int(rng_.choice([2, 7, 10])); f, f2 = int(rng_.choice([16, 17, 19])), int(rng_.choice([20, 21, 23]))
    if k == 0: met(x - .55, y + j(), h, 1, j()); met(x + .25, y + j(), f, 1, j()); met(x + .82, y + j(), 9, .60, j())
    elif k == 1: met(x, y + j(), h, 1, j()); met(x, y + .05, 21, .50, j(), 1.03); met(x + .85, y + j(), f2, 1, j())
    elif k == 2: met(x - .95, y + j(), 0, .52, j()); met(x - .35, y + j(), h2, 1, j()); met(x + .35, y + j(), f, 1, j()); met(x + .95, y + j(), 16, .72, j())
    elif k == 3: met(x - .30, y + j(), h, 1, j()); met(x + .45, y + j(), f2, .93, j())
    elif k == 4: met(x - .60, y + j(), f, 1, j()); met(x, y + j(), 5, .55, j()); met(x + .58, y + j(), h2, 1, j())
    else: met(x - .8, y + j(), f2, 1, j()); met(x - .1, y + j(), h, 1, j()); met(x + .52, y + j(), 17, .64, j()); met(x + .98, y + j(), 9, .50, j())
for q, (x, y) in enumerate([(-8.1, -3.4), (-4.7, -3.7), (-1.2, -3.3), (2.3, -3.6), (5.4, -3.4), (8.6, -3.6), (-6.7, .5), (-3.1, .3), (.6, .6), (3.9, .4), (7.2, .6)]): famille(x, y, (q * 5 + 1) % 6)
n = len(P); bande = rng.integers(0, 3, n); C = F.habiller(bande, rng)
F.semer("familles", G, np.array(P), np.array(R), np.array(E), np.array(N), C)
mesh("sol", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], pbr("laterite", "red_laterite_soil_stones", 3.0, normal=1.))
hdri("qwantani_dawn_puresky", strength=.75, tint=(.86, .97, 1.2)); L = sun(Vector((0, -math.cos(math.radians(30)), math.sin(math.radians(30)))), 9., (1., .72, .42), .55); Cc = camera(lens=35); aim(Cc, (0, 0, 19.4), (0, .001, 0))
def animate(f): pass
run("essai_familles", 2, animate, [Cc], bounces=(3, 2, 1, 0, 2))
