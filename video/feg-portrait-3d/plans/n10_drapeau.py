"""Tissu du drapeau (plan n10) : simulation de Blender, vent qui forcit, écrite en cache de points PC2 (positions par image).
Usage : blender -b --factory-startup --disable-autoexec --python plans/n10_drapeau.py -- <images> [sortie]
Repère du drapeau : guindant (côté du mât) en x = 0, battant en x = L ; z de -H/2 à H/2 ; le vent souffle vers +x."""
import bpy, sys, math, struct, time, os
E = lambda k, d: float(os.environ.get(k, d))
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]; N = int(a[0]); OUT = a[1]
L, H, NX, NZ = 8.0, 6.0, 96, 72; PRE = 70
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 24; s.frame_start, s.frame_end = 1, PRE+N
g = np.stack(np.meshgrid(np.linspace(0, L, NX+1), np.linspace(-H/2, H/2, NZ+1)), -1).reshape(-1, 2); V = np.c_[g[:, 0], .06*np.sin(g[:, 0]*1.4), g[:, 1]-.10*g[:, 0]]
w = NX+1; F = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(NZ) for i in range(NX)]
me = bpy.data.meshes.new("drapeau"); me.from_pydata(V.tolist(), [], F); o = bpy.data.objects.new("drapeau", me); s.collection.objects.link(o)
vg = o.vertex_groups.new(name="guindant"); vg.add([j*w for j in range(NZ+1)], 1.0, "REPLACE")
m = o.modifiers.new("tissu", "CLOTH"); c = m.settings; c.vertex_group_mass = "guindant"; c.quality = 7; c.mass = E("MASSE", .32); c.air_damping = E("AIR", 1.0)
c.tension_stiffness = c.compression_stiffness = 30; c.shear_stiffness = 12; c.bending_stiffness = .9; c.tension_damping = c.compression_damping = 6; c.shear_damping = 4; c.bending_damping = .6; m.collision_settings.use_self_collision = False; c.time_scale = 1.0
m.point_cache.frame_start, m.point_cache.frame_end = 1, PRE+N
def champ(kind, strength, loc=(0, 0, 0), rot=(0, 0, 0), **k):
    e = bpy.data.objects.new(kind, None); s.collection.objects.link(e); e.location = loc; e.rotation_euler = rot; bpy.context.view_layer.objects.active = e; e.select_set(True)
    with bpy.context.temp_override(active_object=e, object=e, selected_objects=[e]): bpy.ops.object.forcefield_toggle()
    e.field.type = kind; e.field.strength = strength
    for q, v in k.items(): setattr(e.field, q, v)
    return e
v = champ("WIND", 1900, rot=(0, math.radians(90), math.radians(9)), noise=2.2, seed=4, flow=.35)
for f, k in ((1, .8), (PRE, .8), (PRE+int(N*.45), .9), (PRE+int(N*.70), 1.25), (PRE+N, 1.3)): v.field.strength = k*E("VENT", 700); v.field.keyframe_insert("strength", frame=f)
A = math.radians(E("BATT", 26))                                         # le vent tourne un peu, sans cesse : les plis partent du mât et courent vers le battant
for f in range(1, PRE+N+1):
    x = f/24; r = A*(.62*math.sin(2*math.pi*E("HZ", .8)*x+.4)+.30*math.sin(2*math.pi*E("HZ", .8)*1.73*x+1.9)+.16*math.sin(2*math.pi*E("HZ", .8)*2.9*x+4.0)); v.rotation_euler = (0, math.radians(90), math.radians(9)+r); v.keyframe_insert("rotation_euler", frame=f)
t = champ("TURBULENCE", E("TURB", 900), size=E("TAILLE", 2.4), noise=1.0, seed=9, flow=.2); t.location = (0, 0, 0)
for f, x in ((1, 0), (PRE+N, E("DERIVE", 60))): t.location.x = x; t.keyframe_insert("location", frame=f)
P = np.empty((N, len(V), 3), np.float32); t0 = time.time()
for f in range(1, PRE+N+1):
    s.frame_set(f)
    if f > PRE:
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = np.empty(len(V)*3, np.float32); ev.data.vertices.foreach_get("co", q); P[f-PRE-1] = q.reshape(-1, 3)
np.savez_compressed(OUT, P=P, nx=NX, nz=NZ, L=L, H=H)
b = P[:, NX::w]; yy = b[..., 1].mean(1); print("battant y moyen toutes les 8 images :", np.round(yy[::8], 2).tolist()); print("INFO %.1f s ; battant : y de %.2f à %.2f, x moyen %.2f, z moyen %.2f ; vitesse max %.1f m/s" % (time.time()-t0, b[..., 1].min(), b[..., 1].max(), b[..., 0].mean(), b[..., 2].mean(), np.abs(np.diff(P, axis=0)).max()*24))
