"""Préparation (une seule fois) : vrais rochers numérisés Poly Haven (CC0) allégés et ramenés à un rayon moyen de 1 m → lib/bf_a06/rocs.blend"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); reset(); O = []
for a in ("namaqualand_boulder_02", "namaqualand_boulder_03", "namaqualand_boulder_05", "boulder_01", "rock_07", "rock_09"):
    d = os.path.join(R, "dl", "a06_ph", "model", a, a + "_1k.blend"); os_ = [o for o in append(d, None).values() if o.type == "MESH"]; os_.sort(key=lambda o: -len(o.data.polygons)); o = os_[0]
    for q in os_:
        if q.name not in bpy.context.scene.objects: link(q)
    bpy.context.view_layer.update(); n = len(o.data.polygons); m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1, 9000 / n); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); c = (v.max(0) + v.min(0)) / 2; r = np.linalg.norm(v - c, axis=1).mean(); v = (v - c) / r; me.vertices.foreach_set("co", v.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update()
    q = bpy.data.objects.new("roc_" + a, me); O.append(q); print("INFO", a, n, "->", len(me.polygons), "etendue", (v.max(0) - v.min(0)).round(2), [x.name for x in me.materials])
bpy.data.libraries.write(os.path.join(R, "lib", "bf_a06", "rocs.blend"), set(O), path_remap="ABSOLUTE", fake_user=True); print("INFO ecrit")
