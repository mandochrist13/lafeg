"""Contrôle : les trois versions du phare et de sa maison (loin, moyen, haut), de jour gris, côte à côte."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_phare import *
s = reset(); w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.45, .55, .70, 1); b.inputs[1].default_value = .5; sun((-.6, -.6, .6), 2.2, (1, .95, .88), 2.0)
box("sol", (400, 400, 2), (0, 60, 0), material("sol", (.20, .22, .17), .9), 0)
for i, (r, x) in enumerate((("loin", -58), ("moyen", 0), ("haut", 58))): p = phare((x, 0), 1.0, r, feu=0.0, temps=(lambda f: 34.8) if r == "haut" else None, images=2 if r == "haut" else 0); q = maison((x - 26, -26, 1.0), r, 0.0, 0.0); print("INFO", r, "racine", p["racine"].name, "objets", len(p["objets"]), "polygones", sum(len(o.data.polygons) for o in p["objets"] if o.type == "MESH"))
cam = camera(35)
def animate(f): cam.location = (0, -135, 16); aim(cam, (0, -135, 16), (0, 0, 17), f=f)
run("bf_phare_vue", 2, animate, [cam], bounces=(4, 2, 2, 3, 8))
