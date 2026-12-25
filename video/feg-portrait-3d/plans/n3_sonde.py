import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n3_outils import *
reset(); o = next(iter(ph_model("propane_tank", "2k").values())); me = o.data; n = len(me.polygons); print("INFO poly", n, "matrice", [round(v, 3) for r in o.matrix_world for v in r]); 
co = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); cn = np.empty(len(me.loops)*3); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3); vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); P = co[vi]; r = np.hypot(P[:, 0], P[:, 1]); ext = r > .160
for a in np.arange(0, .56, .04): k = ext & (P[:, 2] >= a) & (P[:, 2] < a+.04); print("INFO z %.2f n=%d  nz %.2f  nr %.2f r %.3f" % (a, k.sum(), cn[k, 2].mean() if k.any() else 0, ((cn[k, 0]*P[k, 0]+cn[k, 1]*P[k, 1])/r[k]).mean() if k.any() else 0, r[k].mean() if k.any() else 0))
