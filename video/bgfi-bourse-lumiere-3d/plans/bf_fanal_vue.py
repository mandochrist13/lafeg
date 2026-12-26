"""Contrôle de l'objet : image 1 = le fanal entier (moyen réglage de nuit), 2 = gros plan du nœud, 3 = gros plan du verre, 4 = les trois versions côte à côte et de loin.  RES=haut|moyen"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
import numpy as np, bf_commun as K
from bf_fanal import *
s = reset(); RES = os.environ.get("RES", "haut"); VUE = os.environ.get("VUE", "1")
F = fanal((0, 0, 0), math.radians(float(os.environ.get("RZ", "0"))), float(os.environ.get("W", "5")), True, RES)
for o in F["pieces"]: print("INFO", o.name, len(o.data.polygons), "faces")
bois = pbr("planche", "weathered_brown_planks", 1.4, normal=1.0, rough=(.05, .9), tint=(.85, .75, .66), blend=.1); box("mur", (3, .06, 2), (0, .22, .2), bois); box("sol", (3, 2, .05), (0, 0, -.027), bois)
if "4" in VUE:
    fanal((.24, 0, 0), .3, 5, True, "moyen"); fanal((.46, 0, 0), -.2, 5, True, "loin")
    rng = np.random.default_rng(1); n = 60; p = np.c_[rng.uniform(-.75, -.2, n), rng.uniform(-.1, .1, n), rng.uniform(.1, .7, n)]; C = np.array([BLEU, (.30, .02, .02), (.02, .20, .06), (.45, .22, .02)]); grappe("g", p, None, np.full(n, .22), C[rng.integers(0, 4, n)], rng.uniform(.5, 1.6, n))
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*K.NUIT, 1); bg.inputs[1].default_value = float(os.environ.get("NUIT", ".10"))
area((-1.6, -1.8, 1.5), (0, 0, .2), 1.0, float(os.environ.get("LUNE", "14")), (.62, .78, 1.0), "lune"); area((1.8, .1, .6), (0, 0, .2), .7, float(os.environ.get("MAISON", "5")), (1, .74, .46), "maison")
cam = camera(65, float(os.environ.get("F", "5.6")))
def animate(f):
    if f == 1: aim(cam, (0, -2.0, .30), (0, 0, .172), focus=(0, -.05, .17), lens=65)
    elif f == 2: aim(cam, (-.045, -.80, .33), (-.045, 0, .245), focus=(-.055, -.020, .26), lens=65)
    elif f == 3: aim(cam, (.0, -.75, .14), (0, 0, .110), focus=(0, -.05, .11), lens=65)
    else: aim(cam, (-.1, -2.6, .30), (-.1, 0, .24), focus=(0, -.03, .2), lens=50)
run("bf_fanal_vue", 4, animate, [cam], bounces=(12, 3, 4, 10, 12))
