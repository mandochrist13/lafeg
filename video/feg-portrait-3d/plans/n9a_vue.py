"""n9a_vue.py : planche de contrôle des personnes du public (pas un plan du film)."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
from b3d import *
import numpy as np
S = reset(); D = LIB + "/n9a"; L = sorted(f for f in os.listdir(D) if f.startswith("g_"))
m = bpy.data.materials.new("gens"); m.use_nodes = True; p = principled(m); a = m.node_tree.nodes.new("ShaderNodeAttribute"); a.attribute_name = "coul"; m.node_tree.links.new(a.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .7
for i, f in enumerate(L):
    z = np.load(D + "/" + f); o = mesh(f, z["v"], z["f"].tolist(), m, True); A = z["a"]; c = z["c"] * np.array([.03, .035, .06]) * A[:, 3:] * (A[:, 3:] > .5) + z["c"] * (z["h"][:, None] & (A[:, 3:] <= .5)) + A[:, :1] * np.array([.10, .05, .03]) + A[:, 1:2] * .006 + A[:, 2:3] * np.array([.30, .05, .03]); at = o.data.attributes.new("coul", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); o.location = ((i % 8 - 3.5) * .74, (i // 8) * 1.2, (i // 8) * .62)
for k in (0, 1): box("t", (6.4, .5, .03), (0, -.44 + 1.2 * k, .725 + .62 * k), material("t", (.12, .07, .04), .3))
hdri("lythwood_room", strength=.6); area((0, 5, 4), (0, 0, 1), 4, 400)
c = camera(lens=50); 
def animate(f): aim(c, (0.0, -8.2, 2.2), (0, 0, 1.38))
run("n9a_vue", 2, animate, [c])
