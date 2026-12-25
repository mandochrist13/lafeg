"""n9c_prep.py : hauteurs réelles du sol de la salle sous le chemin (rayons vers le bas, tous les centimètres) → lib/n9c/sol.npz. À lancer une fois :
bash -c '. ./place.sh; blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/n9c_prep.py'"""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
import n9c_commun as K
from n9c_salle import *
from mathutils.bvhtree import BVHTree
V, F, k = [], [], 0
for o in S.objects:
    if o.type == "MESH" and o.name.split(".")[0] in ("sol", "palier", "marche", "pied_marche", "seuil", "terre", "poussieres"):
        me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); q = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", q); q = q.reshape(-1, 4)
        c = co[q].mean(1); ok = (np.abs(c[:, 0]) < 2.2) & (c[:, 1] > -16.6) & (c[:, 1] < 1.8); V += [tuple(p) for p in co]; F += [tuple(int(i) + k for i in f) for f in q[ok]]; k += len(co)
T = BVHTree.FromPolygons(V, F); P = .01; X = np.arange(-1.5, 1.5 + P / 2, P); Y = np.arange(-16.0, 1.4 + P / 2, P); Z = np.zeros((len(Y), len(X)), np.float32); d = Vector((0, 0, -1))
for j, y in enumerate(Y):
    for i, x in enumerate(X):
        h = T.ray_cast(Vector((x, y, 1.0)), d, 1.2)[0]; Z[j, i] = h.z if h else np.nan
os.makedirs(os.path.join(LIB, "n9c"), exist_ok=True); np.savez_compressed(os.path.join(LIB, "n9c", "sol.npz"), Z=Z, x0=X[0], y0=Y[0], p=P)
print("INFO sol", Z.shape, "trous", int(np.isnan(Z).sum()), "z salle %.4f palier %.4f" % (np.nanmedian(Z[Y < -4]), np.nanmedian(Z[(Y > -3) & (Y < 0)])), "objets", len(S.objects), flush=True)
