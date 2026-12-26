"""essai du verre : PHASE = écart (degrés) du grand panneau par rapport à la caméra"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
import numpy as np, bf_commun as K, bf_lentille as Q
s = reset(); rng = np.random.default_rng(11); E = lambda n, d: float(os.environ.get(n, d)); ZC = 1.95; DC = E("DC", 8.2)
R = Q.profils(f=E("F_", 1.25), L=E("CONJ", 1e9), kappa=E("KAPPA", 1.6), bombe=E("BOMBE", .05)); O = Q.optique(ZC, R)
def emis(n, c, e): m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); q = t.nodes.new("ShaderNodeEmission"); q.inputs[0].default_value = (*c, 1); q.inputs[1].default_value = e; o_ = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(q.outputs[0], o_.inputs[0]); return m
# grappe
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.012); o0 = bpy.context.object; o0.data.polygons.foreach_set("use_smooth", [True] * len(o0.data.polygons)); me = o0.data; me.materials.append(emis("lampe", (1., .56, .22), E("LAMPE", 30))); bpy.data.objects.remove(o0)
pts = []; RG = E("RG", .42)
while len(pts) < int(E("NL", 110)):
    p = rng.normal(0, .5, 3) * RG
    if np.linalg.norm(p) < RG and all(np.linalg.norm(p - q) > .036 for q in pts): pts.append(p)
for p in pts: o = link(bpy.data.objects.new("l", me)); o.location = (p[0], p[1], ZC + p[2]); o.scale = (rng.uniform(.8, 1.2),) * 3; o.visible_diffuse = False; o.visible_shadow = False
if E("COEUR", 0): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.10, location=(0, 0, ZC)); c = bpy.context.object; c.data.materials.append(emis("coeur", (1., .92, .80), E("COEUR", 0))); c.visible_diffuse = False
l = bpy.data.lights.new("feu", "POINT"); l.energy, l.color, l.shadow_soft_size = E("FEU", 60), (1, .60, .26), .2; q = link(bpy.data.objects.new("feu", l)); q.location = (0, 0, ZC); q.visible_transmission = q.visible_glossy = q.visible_camera = False
sol = material("sol", (.10, .10, .11), .35); mesh("sol", [(-12, -12, 0), (12, -12, 0), (12, 12, 0), (-12, 12, 0)], [(0, 1, 2, 3)], sol)
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*K.NUIT, 1); bg.inputs[1].default_value = K.NUIT_FORCE
area((-4, -5, 5), (0, 0, 2), 2, E("CLE", 60), (.55, .72, 1.0), "lune")
cam = camera(35)
def animate(f): aim(cam, (0, -DC, 1.7), (0, 0, 1.75)); O["axe"].rotation_euler[2] = -math.radians([0, 6, 15, 30, 45][(f - 1) % 5])
run("bf_lentille_essai", 5, animate, [cam, O["axe"]], bounces=(14, 2, 6, 14, 6), clamp_indirect=E("BORNE", 30))
