"""Prépare la lisière vue par la porte (à lancer une fois) : trois rideaux d'arbres Poly Haven en silhouette → lib/p2_foret/rideau_N.png (alpha).
blender -b --factory-startup --disable-autoexec --python plans/p2_foret.py"""
import sys, os
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_H, "..", "tools")]
from b3d import *
import numpy as np
S = reset(); rng = np.random.default_rng(4); D = os.path.join(LIB, "p2_foret"); os.makedirs(D, exist_ok=True)
M = []
for aid in ("island_tree_01",):                             # le jacaranda (4 millions de faces) prend trop de mémoire pour une silhouette
    O = [o for o in ph_model(aid, "1k").values() if o.type == "MESH"]; c = collection(aid, O); bpy.context.view_layer.update()
    P = np.array([o.matrix_world @ Vector(b) for o in O for b in o.bound_box]); M.append((c, P.min(0), P.max(0))); print("INFO", aid, len(O), "maillages,", sum(len(o.data.polygons) for o in O), "faces, boîte", np.round(P.min(0), 2), np.round(P.max(0), 2), flush=True)
from mathutils import Euler
m = bpy.data.materials.new("noir"); m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.02, .02, .02, 1)
T = []
def arbre(i, x, y, z, h):
    c, lo, hi = M[i]; k = h / (hi[2] - lo[2]); e = instance(c, (x, y, z), rng.uniform(0, 6.28), (k * rng.uniform(.9, 1.15), k * rng.uniform(.9, 1.15), k)); T.append(e)
S.render.film_transparent = True; w = bpy.data.worlds.new("ciel"); S.world = w
A = parse() if "parse" in globals() else None
C_ = camera(lens=18 / math.tan(math.radians(9.0)), clip=(1, 2000)); aim(C_, (0, -21, 1.05), (0, 100, 1.05 + 121 * math.tan(math.radians(3.0))), roll=0)
# rideau : distance (m), nombre, hauteur des arbres, altitude du pied (la forteresse domine un vallon)
LIS = [(85, 30, (7.5, 11), -4.6), (170, 56, (9, 13), -4.4), (330, 90, (11, 16), -5.5)]
S.render.resolution_x, S.render.resolution_y = 1100, 740
for n, (d, k, hh, z0) in enumerate(LIS):
    for e in T: bpy.data.objects.remove(e)
    T.clear(); L = d * math.tan(math.radians(11)); xs = np.linspace(-L, L, k) + rng.normal(0, L / k * .5, k)
    for x in xs: arbre(0, x, d + rng.uniform(-.09, .09) * d, z0 + rng.uniform(-2.2, 1.3) + 1.6 * math.sin(x / d * 21 + n * 2), rng.uniform(*hh))
    cycles(spp=6, bounces=(1, 1, 0, 0, 8), passes=()); S.render.film_transparent = True; S.cycles.use_denoising = False
    im = S.render.image_settings; im.media_type = "IMAGE"; im.file_format = "PNG"; im.color_mode = "RGBA"; im.color_depth = "8"; S.render.filepath = os.path.join(D, "rideau_%d.png" % (n + 1))
    with turn(): bpy.ops.render.render(write_still=True)
    print("IMAGE rideau", n + 1, flush=True)
open(os.path.join(D, "SOURCE.txt"), "w").write("Silhouettes calculées par plans/p2_foret.py d'après un modèle Poly Haven (CC0) :\n" + "".join(open(os.path.join(LIB, "model", a, "SOURCE.txt")).read() + "\n" for a in ("island_tree_01",)) + "Champ : 18 degrés de large (1100 px), centre azimut 0, élévation 3 degrés.\n")
