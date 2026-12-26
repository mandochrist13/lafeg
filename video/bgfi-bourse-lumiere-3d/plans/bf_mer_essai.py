import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl_dame import *; import bf_commun as K; from bf_mer import mer
s = reset(); rng = np.random.default_rng(4); H = float(os.environ.get("HAUT", "3.0"))
mer(lambda f: K.temps("a05", f), force=float(os.environ.get("FORCE", "1")), rug=float(os.environ.get("RUG", ".045")))
bet = material("beton", (.55, .54, .50), .7); bois = material("terre", (.05, .06, .04), .9)
box("rive", (900, 60, 3), (0, 430, 1.0), bois); box("tour", (7, 7, 32), (40, 330, 16), bet)
def emis(n, c, e): m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); q = t.nodes.new("ShaderNodeEmission"); q.inputs[0].default_value = (*c, 1); q.inputs[1].default_value = e; o_ = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(q.outputs[0], o_.inputs[0]); return m
ch = emis("chaud", (1, .60, .26), 60)
for k in range(46):
    x, z = rng.uniform(-330, 330), rng.uniform(4, 12); l = bpy.data.lights.new("l", "POINT"); l.energy, l.color, l.shadow_soft_size = 2500, (1, .60, .26), .35; q = link(bpy.data.objects.new("l", l)); q.location = (x, 398, z); bpy.ops.mesh.primitive_uv_sphere_add(radius=.35, location=(x, 398, z)); o = bpy.context.object; o.data.materials.append(ch); o.visible_glossy = False; o.visible_camera = False; q.visible_glossy = False
l = bpy.data.lights.new("feu", "POINT"); l.energy, l.color, l.shadow_soft_size = 60000, tuple(K.BLANC), .8; q = link(bpy.data.objects.new("feu", l)); q.location = (40, 326, 36); q.visible_glossy = False
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*K.NUIT, 1); bg.inputs[1].default_value = .06
cam = camera(35); 
def animate(f): aim(cam, (0, 0, H), (10, 330, 14), focus=300)
run("bf_mer_essai", 24, animate, [cam], bounces=(4, 2, 3, 4, 8))
