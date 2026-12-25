"""essai : lunettes seules, vues macro (non utilisé par le plan)."""
import sys, os; HH = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HH, "p3.py")).read().split("# ==== DECOR")[0]; __file__ = os.path.join(HH, "p3.py"); exec(compile(src, "p3.py", "exec"))
hdri("photo_studio_loft_hall", rot=-20, strength=1.0)
for n in S.world.node_tree.nodes:
    if n.type == "MAPPING": n.inputs["Scale"].default_value = (-1, 1, 1)
sun((-.80, -.50, .36), 5, (1, .70, .45), 1.0)
box("sol", (1.5, 1.5, .02), (0, 0, -.01), material("sol", (.25, .15, .09), .35))
root, parts = glasses(); bpy.context.view_layer.update()
W = [np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in parts]; A = np.concatenate(W); print("INFO lunettes", A.min(0), A.max(0)); root.location.z = -A[:, 2].min()
C = camera(lens=75, fstop=8)
V = {1: ((-.03, -.36, .03), (0, 0, .026), 75), 2: ((-.10, -.15, .045), (-.038, 0, .026), 75), 3: ((.26, -.22, .16), (0, .05, .02), 60), 4: ((.09, -.13, .05), (.056, .0, .032), 75), 5: ((-.25, .20, .08), (0, .06, .02), 60)}
def animate(f):
    l, t, n = V.get(f, V[1]); aim(C, l, t, lens=n, focus=Vector(t))
run("p3_essai", 5, animate, [C], bounces=(5, 2, 3, 3, 8))
