"""Essai : une foule casquée vue de dessus dessine le Gabon. Un ouvrier = la silhouette MakeHuman habillée en tenue de travail + casque."""
import sys, os, json, math; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/tools")
from b3d import *; import numpy as np
S = reset(); rng = np.random.default_rng(5); a = sys.argv[sys.argv.index("--")+1:]
D = append("/tmp/claude-0/s/484716051818/scratchpad/b3d/lib/human/homme.blend"); O = list(D.values())
for o in O: print("OBJ", o.name, o.type, len(o.data.vertices) if o.type == "MESH" else "", [m.name for m in o.data.materials if m] if o.type == "MESH" else "", [round(x, 2) for x in o.dimensions], [round(x, 2) for x in o.location], [m.type for m in o.modifiers])
# un seul maillage par ouvrier, sans subdivision
for o in O:
    link(o)
    for m in o.modifiers:
        if m.type == "SUBSURF": m.levels = m.render_levels = 0
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def matiere(n, c, r=.8, **k): return material(n, c, r, **k)
PEAU = [matiere("peau%d" % i, c, .55) for i, c in enumerate(((.095, .050, .030), (.060, .032, .020), (.135, .075, .045)))]
TENUE = [matiere("tenue%d" % i, c, .85) for i, c in enumerate(((.035, .065, .135), (.050, .075, .115), (.16, .13, .085), (.030, .045, .070)))]
GILET = [matiere("gilet%d" % i, c, .75) for i, c in enumerate(((.80, .20, .012), (.62, .72, .03)))]; GRIS = matiere("bande", (.62, .62, .60), .35)
CASQ = [matiere("casque_vert", (.005, .23, .075), .32, Coat_Weight=.4), matiere("casque_jaune", (.90, .52, .010), .32, Coat_Weight=.4), matiere("casque_bleu", (.030, .125, .46), .32, Coat_Weight=.4)]
SOUL = matiere("soulier", (.03, .025, .02), .7)
def fusion(nom, it, ig, ic, ip):
    V, F, M, mats = [], [], [], [TENUE[it], GILET[ig], GRIS, PEAU[ip], SOUL, CASQ[ic]]; n0 = 0
    for o in O:
        if o.type != "MESH" or "unette" in o.name or "erre" in o.name: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = np.array(o.matrix_world); v = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        k = 0 if o.name.startswith("Pantalon") else 1 if o.name.startswith("Veste") else 4 if "oul" in o.name else 3 if ("ete" in o.name or "ain" in o.name) else 0
        for p in me.polygons:
            z = v[p.vertices[0], 2]; x = abs(v[p.vertices[0], 0]); q = k
            if k == 1: q = 2 if (1.06 < z < 1.11 or 1.20 < z < 1.25) and x < .22 else (0 if x > .235 else 1)
            F.append(tuple(i+n0 for i in p.vertices)); M.append(q)
        V.append(v); n0 += len(v); e.to_mesh_clear()
    V = np.concatenate(V); top = V[:, 2].max(); tx, ty = V[V[:, 2] > top-.12][:, :2].mean(0)
    # casque : calotte, nervure, bord
    n, m = 28, 9; C = []
    for i in range(m+1):
        t = i/m*math.pi/2; r, h = math.sin(t), math.cos(t)
        for j in range(n): f = j/n*math.tau; C.append((tx+.118*r*math.cos(f), ty+.138*r*math.sin(f), top-.075+.135*h+.010*max(0, 1-abs(math.cos(f))*7)*r))
    for j in range(n): f = j/n*math.tau; C.append((tx+(.145)*math.cos(f), ty+(.165+(.035 if math.sin(f) > .2 else 0))*math.sin(f), top-.083))
    for i in range(m+1):
        for j in range(n): F.append((n0+i*n+j, n0+i*n+(j+1) % n, n0+(i+1)*n+(j+1) % n, n0+(i+1)*n+j)); M.append(5)
    V = np.concatenate([V, np.array(C)]); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F)
    for q in mats: me.materials.append(q)
    me.polygons.foreach_set("material_index", M); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(); return bpy.data.objects.new(nom, me)
types = {c: [fusion("ouv%d_%d" % (c, i), int(rng.integers(4)), int(rng.random() < .3), c, int(rng.integers(3))) for i in range(4)] for c in range(3)}
for o in O: o.hide_render = True
print("INFO sommets par ouvrier", len(types[0][0].data.vertices))
# contour du Gabon
G = json.load(open("/home/user/lafeg/video/feg-portrait-kit/geo/gabon.json")); print("INFO clés", list(G)[:12])
import re
d = next(G[k] for k in ("gabon", "country", "land_gabon", "outline") if k in G); d = d if isinstance(d, str) else d.get("d", "")
rings = [np.array([[float(z) for z in q.split()] for q in re.findall(r"-?[\d.]+ -?[\d.]+", r)]) for r in d.split("M") if r.strip()]; R = max(rings, key=len); R = R*[1, -1]; R -= (R.min(0)+R.max(0))/2; HAUT = 46.0; R *= HAUT/np.ptp(R[:, 1]); print("INFO contour", len(R), np.ptp(R, axis=0))
def dedans(P):
    x, y = P[:, 0], P[:, 1]; k = np.zeros(len(P), bool); A, B_ = R, np.roll(R, -1, 0)
    for (x0, y0), (x1, y1) in zip(A, B_): c = ((y0 > y) != (y1 > y)); k ^= c & (x < (x1-x0)*(y-y0)/(y1-y0+1e-12)+x0)
    return k
def semis(p):
    gx, gy = np.meshgrid(np.arange(-40, 40, p), np.arange(-40, 40, p*.87)); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*p/2; Q = np.c_[gx.ravel(), gy.ravel()]; return Q[dedans(Q)]
p = 1.6
for _ in range(30):
    n = len(semis(p)); 
    if abs(n-985) < 6: break
    p *= (n/985)**.5
Q = semis(p); print("INFO %d ouvriers, pas %.2f m" % (len(Q), p)); Q = Q+rng.normal(0, .13*p, Q.shape)
t = (Q[:, 1]-R[:, 1].min())/np.ptp(R[:, 1]); band = np.where(t > 2/3, 0, np.where(t > 1/3, 1, 2))
for c in range(3):
    k = band == c; scatter("foule%d" % c, types[c], np.c_[Q[k], np.zeros(k.sum())], np.c_[np.zeros((k.sum(), 2)), rng.normal(0, .35, k.sum())], rng.uniform(.93, 1.05, k.sum()))
sol = pbr("laterite", "red_laterite_soil_stones", 3.0, normal=1.2, bump=.2, tint=(1.05, .92, .85)); mesh("sol", [(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [(0, 1, 2, 3)], sol)
hdri("qwantani_dawn_puresky", strength=.55); az, el = math.radians(20), math.radians(14); sun(Vector((math.cos(az)*math.cos(el), math.sin(az)*math.cos(el), math.sin(el))), 9.0, (1, .72, .46), .6)
C = camera(lens=24)
def animate(f):
    h = {1: 7.0, 2: 20.0, 3: 84.0}[max(1, min(3, int(f)))]; aim(C, (.4, -.9, h), (.4, -.6, 0), lens=24, f=f)
run("essai_foule", 3, animate, [C], bounces=(3, 2, 1, 0, 2))
