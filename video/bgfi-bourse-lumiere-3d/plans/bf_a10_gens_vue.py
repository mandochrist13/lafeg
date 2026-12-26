import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
s = reset()
for k, f in enumerate(("homme.blend", "homme_depot.blend")):
    O = append(os.path.join(LIB, "human", f)); print("INFO", f, {n: (o.type, len(o.data.vertices) if o.type == "MESH" else 0, tuple(round(x, 2) for x in o.dimensions)) for n, o in O.items()})
    e = link(bpy.data.objects.new("e", None)); e.location = (-.8 + 1.6 * k, 0, 0)
    for n, o in O.items(): link(o); o.parent = e
sol = mesh("sol", [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], material("sol", (.30, .30, .31), .55))
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = next(n_ for n_ in w.node_tree.nodes if n_.type == "BACKGROUND"); bg.inputs[0].default_value = (.6, .7, 1, 1); bg.inputs[1].default_value = .5
area((2.6, -2.2, 2.6), (0, 0, 1), 1.2, 160, (1, .85, .7), "a")
cam = camera(40)
def animate(f): p = ((0, -5, 1.3), (-4.4, -2.2, 1.3), (4.4, -2.2, 1.3), (0, 5, 1.3))[(f - 1) % 4]; aim(cam, p, (0, 0, .9))
run("bf_a10_gens_vue", 4, animate, [cam], bounces=(4, 2, 2, 2, 8))
