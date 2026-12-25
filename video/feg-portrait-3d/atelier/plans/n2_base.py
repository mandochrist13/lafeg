"""n2_base.py : fonctions de matière, lunettes, bois du bureau, tranche de livre et toile, recopiées de plans/p3.py (même décor que le plan précédent).
À importer après b3d.reset() : les matières sont créées à l'import."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
import numpy as np
rng = np.random.default_rng(5); TEX = os.path.join(LIB, "texture", "p3")

# ---------------------------------------------------------------- petites fonctions de matière
def N_(m, typ, inputs=None, **props):
    """crée un nœud ; inputs = {nom ou rang : valeur, ou sortie d'un autre nœud}"""
    t = m.node_tree if hasattr(m, "node_tree") else m; n = t.nodes.new(typ)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (inputs or {}).items():
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def math_(m, op, a, b=None, c=None, clamp_=False):
    n = N_(m, "ShaderNodeMath", operation=op); n.use_clamp = clamp_; t = m.node_tree if hasattr(m, "node_tree") else m
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]
def remap(m, v, a, b, c=0.0, d=1.0, smooth_=True): return N_(m, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type="SMOOTHSTEP" if smooth_ else "LINEAR").outputs[0]
def mixc(m, f, a, b, mode="MIX"):
    n = N_(m, "ShaderNodeMix", data_type="RGBA", blend_type=mode); t = m.node_tree if hasattr(m, "node_tree") else m
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v if i == 0 else (*v[:3], 1)
    return n.outputs[2]
def wire(m, src, key): m.node_tree.links.new(src, principled(m).inputs[key])
def val(m, name, v=0.0):
    n = N_(m, "ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
def jour(m):
    """le jour dans la pièce, de 0 (nuit, phase du reflet) à 1 : un seul réglage partagé par le ciel, la fenêtre, le soleil, la vapeur"""
    g = bpy.data.node_groups.get("jour")
    if g is None: g = bpy.data.node_groups.new("jour", "ShaderNodeTree"); g.interface.new_socket("v", in_out="OUTPUT", socket_type="NodeSocketFloat"); o = g.nodes.new("NodeGroupOutput"); g.links.new(val(g, "jour", 1.0), o.inputs[0])
    return N_(m, "ShaderNodeGroup", node_tree=g).outputs[0]
def objco(m): return N_(m, "ShaderNodeTexCoord").outputs["Object"]
def noise(m, co, scale, detail=4.0, rough=.5, dist=0.0, scl=None):
    if scl: co = N_(m, "ShaderNodeMapping", {"Vector": co, "Scale": scl}).outputs[0]
    return N_(m, "ShaderNodeTexNoise", {"Vector": co, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}).outputs[0]
def image(m, path, co, data=True, ext="REPEAT", interp="Linear"):
    n = N_(m, "ShaderNodeTexImage", {"Vector": co} if co else None); n.image = bpy.data.images.load(path, check_existing=True); n.extension = ext; n.interpolation = interp
    if data: n.image.colorspace_settings.name = "Non-Color"
    return n.outputs[0]
def bump(m, h, dist, strength=1.0, normal=None):
    d = {"Height": h, "Distance": dist, "Strength": strength}
    if normal: d["Normal"] = normal
    return N_(m, "ShaderNodeBump", d).outputs[0]
def npmesh(name, V, F, mat=None, normals=None, mats=None, midx=None):
    """maillage lisse à partir de tableaux numpy ; F (n, 3 ou 4)"""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new(name); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k))
    me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if normals is not None: me.normals_split_custom_set_from_vertices([tuple(n) for n in normals])
    for q in (mats or [mat]): me.materials.append(q)
    if midx is not None: me.polygons.foreach_set("material_index", midx)
    return link(bpy.data.objects.new(name, me))

def verts(o, M=None):
    a = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get("co", a); a = a.reshape(-1, 3).astype(float); M = np.array(M if M is not None else o.matrix_world); return a @ M[:3, :3].T+M[:3, 3]

# ---------------------------------------------------------------- lunettes : face en acétate taillée dans un champ de distance (mm)
LX, LA, LT, LB = 34.0, 23.0, 20.7, 21.3                                # demi-écart des verres, demi-largeur, demi-hauteurs haute et basse
def lens_f(u, v):
    c, s = math.cos(.07), math.sin(.07); u, v = u*c+v*s, -u*s+v*c; n = 2.20+.20*np.tanh(v/7); b = np.where(v > 0, LT, LB)
    f = ((np.abs(u)/LA)**n+(np.abs(v)/b)**n+1e-12)**(1/n); r = np.hypot(u, v); return r*(1-1/np.maximum(f, 1e-3)), np.arctan2(v, u)   # distance radiale (négative dans le verre)
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def zc(x): return -(x*x)/(2*430.0)
def outline(x, y):
    """distance 2D à la silhouette pleine (sans les trous), et au trou"""
    ax = np.abs(x); u = ax-LX; dl, th = lens_f(u, y); w = 3.9+.75*np.sin(th)+.25*np.cos(th)+.25*np.sin(3*th+.6); rim = dl-w
    yc = 8.4-ax*ax*.020; br = np.maximum(np.abs(y-yc)-(3.0+ax*ax*.006), ax-11.0); d = smin(rim, br, 4.2)
    ax_, ay_, bx_, by_, ra, rb = 53.5, 8.6, 67.5, 10.9, 5.0, 3.5; t = np.clip(((ax-ax_)*(bx_-ax_)+(y-ay_)*(by_-ay_))/((bx_-ax_)**2+(by_-ay_)**2), 0, 1)
    ep = np.hypot(ax-ax_-t*(bx_-ax_), y-ay_-t*(by_-ay_))-(ra+(rb-ra)*t); ep = smax(ep, ax-68.6, 1.6); d = smin(d, ep, 4.5); return d, dl
RHO = 1.15
def front(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; d, dl = outline(x, y); ax = np.abs(x); hh = 2.15+.35*np.exp(-(x/10)**2)-.25*np.clip((ax-56)/12, 0, 1)
    d2 = smax(d, -dl, .3); dz = np.abs(z-zc(x))-hh; a, b = d2+RHO, dz+RHO; e = np.minimum(np.maximum(a, b), 0)+np.hypot(np.maximum(a, 0), np.maximum(b, 0))-RHO
    # plaquettes sculptées dans la masse, au dos
    c, s = math.cos(.36), math.sin(.36); qx, qy, qz = ax-11.6-.0*y, y+6.2, z-zc(x)+3.7; q1 = qx*c-qy*s*-1; q2 = -qx*s*1+qy*c; q1 = qx*c+qy*s; q2 = -qx*s+qy*c; R = (2.3, 7.4, 4.3)
    k0 = np.sqrt((q1/R[0])**2+(q2/R[1])**2+(qz/R[2])**2); k1 = np.sqrt((q1/R[0]**2)**2+(q2/R[1]**2)**2+(qz/R[2]**2)**2)+1e-9; pad = k0*(k0-1)/k1
    return smax(smin(e, pad, 2.2), -(dl+.15), .5)
def front_mesh():
    p = os.path.join(LIB, "model", "p3_lunettes"); os.makedirs(p, exist_ok=True); p += "/face_v2.npz"
    if not os.path.exists(p):
        import openvdb
        h = .2; X, Y, Z = np.arange(-71, 71.01, h), np.arange(-27.5, 28.51, h), np.arange(-14, 4.01, h); A = np.empty((len(X), len(Y), len(Z)), np.float32); gx, gy = np.meshgrid(X, Y, indexing="ij")
        for k, z in enumerate(Z): A[..., k] = front(np.stack([gx, gy, np.full_like(gx, z)], -1))
        g = openvdb.FloatGrid(background=3.0); g.copyFromArray(np.clip(A, -3, 3)); V, F = g.convertToQuads(0.0); V = np.asarray(V, float)*h+np.array([X[0], Y[0], Z[0]]); F = np.asarray(F)[:, ::-1]; e = .02
        def grad(V): return np.stack([front(V+np.eye(3)[i]*e)-front(V-np.eye(3)[i]*e) for i in range(3)], -1)/(2*e)
        for _ in range(3): n = grad(V); V = V-n*(front(V)/np.maximum((n*n).sum(-1), .2))[:, None]
        n = grad(V); n /= np.linalg.norm(n, axis=-1, keepdims=True); c = V[F]; nf = np.cross(c[:, 1]-c[:, 0], c[:, 2]-c[:, 0]); F = F[:, ::-1] if (nf*n[F[:, 0]]).sum(-1).mean() < 0 else F
        np.savez_compressed(p, V=V.astype(np.float32), F=F.astype(np.int32), N=n.astype(np.float32)); print("INFO face des lunettes", len(V), "sommets", V.min(0), V.max(0))
    d = np.load(p); return d["V"], d["F"], d["N"]
def acetate():
    """acétate bleu nuit marbré : veines claires dans la masse, poli, voilé par les doigts"""
    m = material("acetate", (.01, .02, .08), .12, IOR=1.49, Specular_IOR_Level=.5); co = objco(m)
    warp = N_(m, "ShaderNodeTexNoise", {"Vector": co, "Scale": 80.0, "Detail": 3.0}).outputs["Color"]; w = N_(m, "ShaderNodeVectorMath", {0: warp, 1: (.017,)*3, 2: co}, operation="MULTIPLY_ADD").outputs[0]
    st = N_(m, "ShaderNodeMapping", {"Vector": w, "Rotation": (0, .62, 0), "Scale": (1, 1, .30)}).outputs[0]
    vo = N_(m, "ShaderNodeTexVoronoi", {"Vector": st, "Scale": 300.0, "Randomness": 1.0}, feature="DISTANCE_TO_EDGE").outputs["Distance"]; wid = remap(m, noise(m, co, 170, 2), .36, .70, .010, .060); vein = math_(m, "SUBTRACT", 1.0, remap(m, math_(m, "DIVIDE", vo, wid), .45, 1.3))
    vo2 = N_(m, "ShaderNodeTexVoronoi", {"Vector": st, "Scale": 610.0}, feature="DISTANCE_TO_EDGE").outputs["Distance"]; fine = math_(m, "MULTIPLY", math_(m, "SUBTRACT", 1.0, remap(m, vo2, .012, .055)), remap(m, noise(m, co, 120, 2), .50, .66, 0, .42))
    cloud = remap(m, noise(m, w, 130, 4), .36, .72); base = mixc(m, cloud, (.0035, .0065, .026), (.012, .026, .105)); on = remap(m, noise(m, co, 75, 2), .38, .60, .25, .95); v = math_(m, "MAXIMUM", math_(m, "MULTIPLY", vein, on), fine)
    wire(m, mixc(m, v, base, (.215, .290, .520)), "Base Color"); r = noise(m, co, 60, 5); wire(m, remap(m, r, .3, .72, .06, .21), "Roughness"); fineb = noise(m, co, 900, 3); wire(m, bump(m, fineb, .00001, .35), "Normal"); return m
ACE = acetate()
TITANE = material("titane", (.60, .60, .585), .24, 1.0); _r = noise(TITANE, objco(TITANE), 700, 3, scl=(1, .05, 1)); wire(TITANE, remap(TITANE, _r, .3, .7, .16, .34), "Roughness")
def sweep(path, size, power=3.2, sides=20, up=(0, 1, 0), cap=True):
    """balaie une section superelliptique (demi-largeur, demi-hauteur) le long d'un chemin (mm)"""
    P = np.asarray(path, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.asarray(up, float); a = np.cross(T, U); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(a, T); q = np.arange(sides)*2*math.pi/sides; c, s = np.cos(q), np.sin(q)
    k = (np.abs(c)**power+np.abs(s)**power)**(-1/power); V = np.concatenate([P[i]+np.outer(c*k*size[i][0], a[i])+np.outer(s*k*size[i][1], b[i]) for i in range(len(P))]); n = len(P)
    i = np.arange(n-1)[:, None]*sides+np.arange(sides)[None]; j = np.arange(n-1)[:, None]*sides+(np.arange(sides)[None]+1) % sides; F = np.stack([i, i+sides, j+sides, j], -1).reshape(-1, 4)
    if cap:
        V = np.concatenate([V, P[[0, -1]]]); m = len(V)-2; e = np.arange(sides); f = (e+1) % sides; F = np.concatenate([F, np.stack([np.full(sides, m), e, f, np.full(sides, m)], -1), np.stack([np.full(sides, m+1), f+(n-1)*sides, e+(n-1)*sides, np.full(sides, m+1)], -1)])
    return V, F
def tri_fix(V, F):
    """quadrilatères dégénérés (triangles) séparés pour Blender"""
    return [tuple(f[:3]) if f[0] == f[3] else tuple(f) for f in F.tolist()]
def solid(name, V, F, mat, parent=None):
    o = mesh(name, np.asarray(V)*1e-3 @ MM, tri_fix(V, F), mat, True); o.parent = parent; return o
MM = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)               # mm (x droite, y haut, z vers la caméra) → repère Blender (x, -z, y)
def glasses():
    root = link(bpy.data.objects.new("lunettes", None)); TILT = math.radians(8); H = np.array([0, 10.6, -4.0])   # la face penche autour des charnières
    def tilt(P): Q = np.asarray(P, float)-H; c, s = math.cos(TILT), math.sin(TILT); return np.stack([Q[:, 0], Q[:, 1]*c-Q[:, 2]*s, Q[:, 1]*s+Q[:, 2]*c], -1)+H
    V, F, n = front_mesh(); c, s = math.cos(TILT), math.sin(TILT); n = np.stack([n[:, 0], n[:, 1]*c-n[:, 2]*s, n[:, 1]*s+n[:, 2]*c], -1)
    f = npmesh("face", tilt(V)*1e-3 @ MM, F, ACE, n @ MM); f.parent = root; parts = [f]
    for sd in (-1, 1):
        # branche en métal, puis manchon en acétate ; trajet : droit, puis courbé derrière l'oreille
        L = np.linspace(0, 143, 96); beta = np.radians(40)*np.vectorize(smooth)((L-84)/40); dl = np.gradient(L); y = 10.6-np.cumsum(np.sin(beta)*dl); z = -8.0-np.cumsum(np.cos(beta)*dl); x = 66.2+1.6*np.sin(np.clip(L/110, 0, 1)*math.pi)-4.5*np.clip((L-60)/83, 0, 1)**1.6
        P = np.stack([sd*x, y, z], -1); w = np.interp(L, [0, 8, 60, 100, 143], [1.15, 1.0, .85, .8, .7]); h = np.interp(L, [0, 4, 30, 70, 100, 143], [3.3, 3.2, 2.6, 2.0, 1.7, 1.2]); k = L < 126
        V, F = sweep(P[k], np.stack([w, h], -1)[k]); parts.append(solid("branche", V, F, TITANE, root))
        k = L > 92; t = (L[k]-L[k][0])/(143-L[k][0]); en = np.sqrt(np.clip(1-((t-.93)/.07).clip(0)**2, 0, 1)); st = np.clip(t/.03, .55, 1); V, F = sweep(P[k], np.stack([np.interp(t, [0, 1], [1.55, 1.95])*en*st+.02, np.interp(t, [0, .5, 1], [2.5, 3.4, 4.1])*en*st+.02], -1), 2.5); parts.append(solid("manchon", V, F, ACE, root))
        # charnière : platine et barillet
        V, F = sweep([(sd*65.6, 10.6, -6.2), (sd*65.7, 10.6, -7.2), (sd*65.9, 10.6, -8.6), (sd*66.2, 10.6, -10.0)], [(1.7, 2.9), (1.8, 3.1), (1.6, 3.1), (1.2, 3.2)], 4); parts.append(solid("platine", V, F, TITANE, root))
        for dy in (-2.2, 0, 2.2): V, F = sweep([(sd*64.0, 10.6+dy-1.0, -7.4), (sd*64.0, 10.6+dy-.9, -7.4), (sd*64.0, 10.6+dy+.9, -7.4), (sd*64.0, 10.6+dy+1.0, -7.4)], [(1.05, 1.05), (1.25, 1.25), (1.25, 1.25), (1.05, 1.05)], 2, 16, up=(0, 0, 1)); parts.append(solid("barillet", V, F, TITANE, root))
        # deux petits rivets affleurants
        for ry in (8.6, 11.8):
            zf = zc(60.6)+2.15-.25*.38; V, F = sweep(tilt([(sd*60.6, ry, zf-.4), (sd*60.6, ry, zf+.02), (sd*60.6, ry, zf+.10)]), [(.80, .80), (.80, .80), (.62, .62)], 2, 18, up=(0, 1, 0)); parts.append(solid("rivet", V, F, TITANE, root))
        # verre : calotte mince, coordonnées UV pour les traces
        nr, ns = 14, 96; th = np.arange(ns)*2*math.pi/ns; lo, hi = np.zeros(ns), np.full(ns, 30.)
        for _ in range(30): md = (lo+hi)/2; g = lens_f(md*np.cos(th), md*np.sin(th))[0]; lo, hi = np.where(g < 0, md, lo), np.where(g < 0, hi, md)
        R = (np.arange(1, nr+1)/nr)[:, None]*(lo+.25)[None]; u, v = np.r_[0, (R*np.cos(th)).ravel()], np.r_[0, (R*np.sin(th)).ravel()]; X = sd*(LX+u); r2 = u*u+v*v; Z = zc(X)+.4+(23**2-r2)/(2*135.0); V = tilt(np.stack([X, v, Z], -1))
        i = np.arange(nr-1)[:, None]*ns+np.arange(ns)+1; j = np.arange(nr-1)[:, None]*ns+(np.arange(ns)+1) % ns+1; F = np.concatenate([np.stack([i, j, j+ns, i+ns], -1).reshape(-1, 4), np.stack([np.zeros(ns, int), (np.arange(ns)+1) % ns+1, np.arange(ns)+1, np.zeros(ns, int)], -1)])
        F = F if sd > 0 else F[:, ::-1]; fc = [tuple(q) if len(set(q)) == 4 else tuple(dict.fromkeys(q)) for q in F.tolist()]; o = mesh("verre", V*1e-3 @ MM, fc, GLASS, True); uv = o.data.uv_layers.new(name="UVMap"); q = np.stack([(.5+sd*u/50+(0 if sd < 0 else 1))/2, .5+v/50], -1).astype(np.float32)
        vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi); uv.data.foreach_set("uv", q[vi].ravel()); o.parent = root
    return root, parts
def thin_glass(name, trace=None, tint=(1, 1, 1), smear=1.0, refl=1.55, bord=None):
    """verre mince : transparent + reflet de Fresnel (deux faces), voile de traces de doigts éclairé par la lumière. Aucune déformation."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); t.nodes.remove(principled(m)); L = t.links
    geo = N_(m, "ShaderNodeNewGeometry").outputs; cs = math_(m, "ABSOLUTE", N_(m, "ShaderNodeVectorMath", {0: geo["Incoming"], 1: geo["Normal"]}, operation="DOT_PRODUCT").outputs["Value"]); fr = math_(m, "MULTIPLY_ADD", math_(m, "POWER", math_(m, "SUBTRACT", 1.0, cs), 5.0), .96, .04)
    f2 = math_(m, "MULTIPLY", fr, refl, clamp_=True)
    if bord:                                                          # (largeur, hauteur, retrait) : le reflet ne vit qu'au bord, la photo reste nette et profonde
        q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["UV"]}).outputs; dd = [math_(m, "MULTIPLY", math_(m, "SUBTRACT", .5, math_(m, "ABSOLUTE", math_(m, "SUBTRACT", q[i], .5))), bord[i]) for i in (0, 1)]; f2 = math_(m, "MULTIPLY", f2, remap(m, math_(m, "MINIMUM", *dd), bord[2]*.3, bord[2], 1.0, .03))                 # Schlick, le même des deux côtés : le nœud Fresnel, vu de dos, bloquerait toute lumière au-delà de 42 degrés
    tr, gl = N_(m, "ShaderNodeBsdfTransparent", {"Color": (*tint, 1)}), N_(m, "ShaderNodeBsdfAnisotropic", {"Color": (1, 1, 1, 1), "Roughness": .02}); mx = N_(m, "ShaderNodeMixShader", {0: f2, 1: tr.outputs[0], 2: gl.outputs[0]}).outputs[0]
    if trace:
        im = image(m, trace, None, True, "EXTEND"); sp = N_(m, "ShaderNodeSeparateColor", {0: im}); df = N_(m, "ShaderNodeBsdfDiffuse", {"Color": (.75, .75, .75, 1)}).outputs[0]; tl = N_(m, "ShaderNodeBsdfTranslucent", {"Color": (.75, .75, .75, 1)}).outputs[0]; haze = N_(m, "ShaderNodeMixShader", {0: .5, 1: df, 2: tl}).outputs[0]
        L.new(math_(m, "ADD", .02, math_(m, "MULTIPLY", sp.outputs[0], .5)), gl.inputs["Roughness"])
        k = math_(m, "ADD", math_(m, "MULTIPLY", sp.outputs[0], .085*smear), math_(m, "MULTIPLY", sp.outputs[1], .5*smear), clamp_=True); mx = N_(m, "ShaderNodeMixShader", {0: k, 1: mx, 2: haze}).outputs[0]
    L.new(mx, out.inputs["Surface"]); return m
def lens_glass():
    """verre des lunettes. « miroir » 1 : miroir pur (phase du reflet), 0 : verre mince ; « face » 1 : normale du reflet forcée vers la caméra, pour que le verre bombé ne rétrécisse pas l'image."""
    m = bpy.data.materials.new("verre_lunettes"); m.use_nodes = True; t = m.node_tree; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); t.nodes.remove(principled(m)); L = t.links; mi, fa, vo = val(m, "miroir"), val(m, "face"), val(m, "voile", 1.0); inv = lambda x: math_(m, "SUBTRACT", 1.0, x)
    geo = N_(m, "ShaderNodeNewGeometry").outputs; cs = math_(m, "ABSOLUTE", N_(m, "ShaderNodeVectorMath", {0: geo["Incoming"], 1: geo["Normal"]}, operation="DOT_PRODUCT").outputs["Value"]); fr = math_(m, "MULTIPLY", math_(m, "MULTIPLY_ADD", math_(m, "POWER", inv(cs), 5.0), .96, .04), math_(m, "MULTIPLY", vo, 1.55), clamp_=True); fac = math_(m, "MULTIPLY_ADD", inv(mi), fr, mi, True)
    ax = N_(m, "ShaderNodeCombineXYZ"); ax.name = "axe"; nn = N_(m, "ShaderNodeMix", {0: fa, 4: geo["Normal"], 5: ax.outputs[0]}, data_type="VECTOR").outputs[1]; nn = N_(m, "ShaderNodeVectorMath", {0: nn}, operation="NORMALIZE").outputs[0]
    sp = N_(m, "ShaderNodeSeparateColor", {0: image(m, TEX+"/p3_verre.png", None, True, "EXTEND")}).outputs; ro = math_(m, "MULTIPLY", math_(m, "MULTIPLY_ADD", sp[0], .4, .02), inv(fa)); gl = N_(m, "ShaderNodeBsdfAnisotropic", {"Color": (1, 1, 1, 1), "Roughness": ro, "Normal": nn}).outputs[0]; mx = N_(m, "ShaderNodeMixShader", {0: fac, 1: N_(m, "ShaderNodeBsdfTransparent").outputs[0], 2: gl}).outputs[0]
    haze = N_(m, "ShaderNodeMixShader", {0: .5, 1: N_(m, "ShaderNodeBsdfDiffuse", {"Color": (.75, .75, .75, 1)}).outputs[0], 2: N_(m, "ShaderNodeBsdfTranslucent", {"Color": (.75, .75, .75, 1)}).outputs[0]}).outputs[0]; k = math_(m, "MULTIPLY", math_(m, "MULTIPLY_ADD", sp[0], .060, math_(m, "MULTIPLY", sp[1], .45)), math_(m, "MULTIPLY", inv(mi), vo), clamp_=True); L.new(N_(m, "ShaderNodeMixShader", {0: k, 1: mx, 2: haze}).outputs[0], out.inputs["Surface"]); return m
GLASS = lens_glass()


def wood(name, aid, size, tint, gamma=1.0, rough=(.3, .3), coat=0.0, coords="UV", nor=.6, rot=0.0):
    m = material(name); F = tex_files(aid); co = N_(m, "ShaderNodeTexCoord").outputs[coords]; mp = N_(m, "ShaderNodeMapping", {"Vector": co, "Scale": (1/size,)*3, "Rotation": (0, 0, rot)}).outputs[0]
    c = image(m, F["diff"], mp, False); c = N_(m, "ShaderNodeGamma", {0: c, 1: gamma}).outputs[0]; wire(m, mixc(m, 1.0, c, tint, "MULTIPLY"), "Base Color"); wire(m, math_(m, "MULTIPLY_ADD", image(m, F["rough"], mp), rough[1], rough[0]), "Roughness")
    n = N_(m, "ShaderNodeNormalMap", {"Color": image(m, F["nor"], mp), "Strength": nor}).outputs[0]; wire(m, n, "Normal"); p = principled(m); p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .12; return m, mp, co

def desk_mat():
    m, mp, co = wood("okoume_verni", "okoume_veneer", 1.0, (.74, .70, .46), 1.75, (.30, .35), 1.0, "Object", .7); p = principled(m); src = p.inputs["Base Color"].links[0].from_socket
    uv = N_(m, "ShaderNodeMapping", {"Vector": co, "Location": (.5, .30/.7, 0), "Scale": (1/.7, 1/.7, 1)}).outputs[0]; us = N_(m, "ShaderNodeSeparateColor", {0: image(m, TEX+"/p3_vernis.png", uv)}); ter, dust, ray = us.outputs[0], us.outputs[1], us.outputs[2]
    wire(m, mixc(m, math_(m, "MULTIPLY", dust, .42), src, (.46, .42, .37)), "Base Color")
    cr = math_(m, "ADD", math_(m, "MULTIPLY_ADD", ter, .26, .035), math_(m, "MULTIPLY", dust, .25), clamp_=True); wire(m, cr, "Coat Roughness"); wire(m, math_(m, "SUBTRACT", 1.0, math_(m, "MULTIPLY", dust, .6)), "Coat Weight")
    wave = math_(m, "ADD", math_(m, "MULTIPLY", noise(m, co, 26, 2), 1.0), math_(m, "MULTIPLY", noise(m, co, 170, 2), .16)); b = bump(m, wave, .00011); b = bump(m, math_(m, "MULTIPLY", ray, -1.0), .000018, .8, b); wire(m, b, "Coat Normal"); return m

CLOTH = material("toile", (.09, .02, .022), .8, Sheen_Weight=.15); _c = N_(CLOTH, "ShaderNodeMapping", {"Vector": objco(CLOTH), "Scale": (1/.13,)*3}).outputs[0]; _F = tex_files("rough_linen")
def _im(key, data): n = N_(CLOTH, "ShaderNodeTexImage", {"Vector": _c}, projection="BOX", projection_blend=.2); n.image = bpy.data.images.load(_F[key], check_existing=True); n.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; return n.outputs[0]
wire(CLOTH, mixc(CLOTH, N_(CLOTH, "ShaderNodeRGBToBW", {0: _im("diff", False)}).outputs[0], (.060, .012, .014), (.27, .050, .048)), "Base Color"); wire(CLOTH, bump(CLOTH, _im("disp", True), .00025), "Normal")
def paper_edge(name="tranche", dark=(.46, .38, .27), light=(.84, .78, .66)):
    m = material(name, light, .85, Specular_IOR_Level=.2); co = objco(m); a = noise(m, co, 1.0, 3, .6, scl=(9, 9, 2600)); b_ = noise(m, co, 1.0, 2, .5, scl=(60, 60, 900)); h = math_(m, "ADD", math_(m, "MULTIPLY", a, .6), math_(m, "MULTIPLY", b_, .4))
    wire(m, mixc(m, remap(m, h, .32, .66), dark, light), "Base Color"); wire(m, bump(m, h, .00016), "Normal"); return m
