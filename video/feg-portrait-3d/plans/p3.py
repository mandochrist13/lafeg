"""Plan 3 : « Le bureau ». L'homme dans la porte n'était qu'un reflet : la caméra recule, un verre de lunettes se referme sur lui, le jour entre dans le bureau, et la mise au point file vers son portrait, puis la lumière gagne son nom.
24 i/s, 132 images : image i = 8,75 s + (i - 1) / 24 dans le film. REFLET=0 : ouverture de secours sans reflet, qui commence à l'image 13 (9,25 s).
Repère : bureau à z = 0 (mètres), x vers la droite, y vers le fond ; le centre du verre droit (celui qui entoure le visage) est en x = 0, y = 0.
Lumière : fenêtre à gauche, stores à lames verticales ; une seule nappe de soleil avance de gauche à droite : lui (images 60 à 72), puis son nom (101 à 124)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
import numpy as np, subprocess
from mathutils.bvhtree import BVHTree
S = reset(); LAST = 132; REFLET = int(os.environ.get("REFLET", "1")); rng = np.random.default_rng(5)
HERE_ = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(LIB, "texture", "p3"); VUE = os.environ.get("VUE", "")
if not all(os.path.exists(TEX+"/p3_"+k) for k in ("tirage.png", "vernis.png", "verre.png", "plaque.png", "carte.png", "carte.npz", "plan.png", "piece.hdr")):
    subprocess.run([os.path.join(ROOT, "venv", "bin", "python"), os.path.join(HERE_, "p3_textures.py")], check=True)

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

# ==== DECOR
def swept_frame(w, h, prof, name, mat, corner=0.0):
    """moulure d'onglet : prof = [(retrait vers l'intérieur, hauteur vers l'avant), …] ; cadre dans le plan x-z, face vers -y. UV : fil du bois dans la longueur de chaque côté."""
    C4 = [(-w/2, 0, 1, 1), (w/2, 0, -1, 1), (w/2, h, -1, -1), (-w/2, h, 1, -1)]; V, F, U = [], [], []; pl = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])]
    for k in range(4):
        a, b = C4[k], C4[(k+1) % 4]; L = w if k % 2 == 0 else h; i0 = len(V)
        for (d, z) in prof: V += [(a[0]+a[2]*d, -z, a[1]+a[3]*d), (b[0]+b[2]*d, -z, b[1]+b[3]*d)]
        for j in range(len(prof)-1): q = i0+2*j; F.append((q, q+1, q+3, q+2)); o_ = k*.37; U += [(o_+prof[j][0], pl[j]+k*.11), (o_+L-prof[j][0], pl[j]+k*.11), (o_+L-prof[j+1][0], pl[j+1]+k*.11), (o_+prof[j+1][0], pl[j+1]+k*.11)]
    o = mesh(name, V, F, mat); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(U, np.float32).ravel())
    o.data.polygons.foreach_set("use_smooth", [True]*len(F)); return o
def arc(cx, cy, r, a0, a1, n): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def sheet(name, w, h, z0, y, mat, flip=False):
    o = mesh(name, [(-w/2, y, z0), (w/2, y, z0), (w/2, y, z0+h), (-w/2, y, z0+h)], [(0, 1, 2, 3)], mat); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); return o
def wood(name, aid, size, tint, gamma=1.0, rough=(.3, .3), coat=0.0, coords="UV", nor=.6, rot=0.0):
    m = material(name); F = tex_files(aid); co = N_(m, "ShaderNodeTexCoord").outputs[coords]; mp = N_(m, "ShaderNodeMapping", {"Vector": co, "Scale": (1/size,)*3, "Rotation": (0, 0, rot)}).outputs[0]
    c = image(m, F["diff"], mp, False); c = N_(m, "ShaderNodeGamma", {0: c, 1: gamma}).outputs[0]; wire(m, mixc(m, 1.0, c, tint, "MULTIPLY"), "Base Color"); wire(m, math_(m, "MULTIPLY_ADD", image(m, F["rough"], mp), rough[1], rough[0]), "Roughness")
    n = N_(m, "ShaderNodeNormalMap", {"Color": image(m, F["nor"], mp), "Strength": nor}).outputs[0]; wire(m, n, "Normal"); p = principled(m); p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .12; return m, mp, co

# ---------------------------------------------------------------- bureau en okoumé verni, couleur miel
def desk_mat():
    m, mp, co = wood("okoume_verni", "okoume_veneer", 1.0, (.74, .70, .46), 1.75, (.30, .35), 1.0, "Object", .7); p = principled(m); src = p.inputs["Base Color"].links[0].from_socket
    uv = N_(m, "ShaderNodeMapping", {"Vector": co, "Location": (.5, .30/.7, 0), "Scale": (1/.7, 1/.7, 1)}).outputs[0]; us = N_(m, "ShaderNodeSeparateColor", {0: image(m, TEX+"/p3_vernis.png", uv)}); ter, dust, ray = us.outputs[0], us.outputs[1], us.outputs[2]
    wire(m, mixc(m, math_(m, "MULTIPLY", dust, .42), src, (.46, .42, .37)), "Base Color")
    cr = math_(m, "ADD", math_(m, "MULTIPLY_ADD", ter, .26, .035), math_(m, "MULTIPLY", dust, .25), clamp_=True); wire(m, cr, "Coat Roughness"); wire(m, math_(m, "SUBTRACT", 1.0, math_(m, "MULTIPLY", dust, .6)), "Coat Weight")
    wave = math_(m, "ADD", math_(m, "MULTIPLY", noise(m, co, 26, 2), 1.0), math_(m, "MULTIPLY", noise(m, co, 170, 2), .16)); b = bump(m, wave, .00011); b = bump(m, math_(m, "MULTIPLY", ray, -1.0), .000018, .8, b); wire(m, b, "Coat Normal"); return m
DESK = box("bureau", (1.90, 1.18, .032), (.10, .33, -.016), desk_mat(), .0022, 4)

# ---------------------------------------------------------------- pile : un livre mince relié de toile bordeaux, le carnet de cuir par-dessus
CLOTH = material("toile", (.09, .02, .022), .8, Sheen_Weight=.15); _c = N_(CLOTH, "ShaderNodeMapping", {"Vector": objco(CLOTH), "Scale": (1/.13,)*3}).outputs[0]; _F = tex_files("rough_linen")
def _im(key, data): n = N_(CLOTH, "ShaderNodeTexImage", {"Vector": _c}, projection="BOX", projection_blend=.2); n.image = bpy.data.images.load(_F[key], check_existing=True); n.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; return n.outputs[0]
wire(CLOTH, mixc(CLOTH, N_(CLOTH, "ShaderNodeRGBToBW", {0: _im("diff", False)}).outputs[0], (.060, .012, .014), (.27, .050, .048)), "Base Color"); wire(CLOTH, bump(CLOTH, _im("disp", True), .00025), "Normal")
def paper_edge(name="tranche", dark=(.46, .38, .27), light=(.84, .78, .66)):
    m = material(name, light, .85, Specular_IOR_Level=.2); co = objco(m); a = noise(m, co, 1.0, 3, .6, scl=(9, 9, 2600)); b_ = noise(m, co, 1.0, 2, .5, scl=(60, 60, 900)); h = math_(m, "ADD", math_(m, "MULTIPLY", a, .6), math_(m, "MULTIPLY", b_, .4))
    wire(m, mixc(m, remap(m, h, .32, .66), dark, light), "Base Color"); wire(m, bump(m, h, .00016), "Normal"); return m
PAPER = paper_edge(); BT = .0106                                     # épaisseur du livre mince
def thin_book(loc, rz):
    r = link(bpy.data.objects.new("livre", None)); w, d = .156, .216
    for z in (.0010, BT-.0010): b = box("plat", (w, d, .0020), (0, 0, z), CLOTH, .00075, 3); b.parent = r
    b = box("dos", (.0026, d, BT-.0002), (-w/2+.0002, 0, BT/2), CLOTH, .0011, 4); b.parent = r
    b = box("pages", (w-.0062, d-.0068, BT-.0040), (.0004, 0, BT/2), PAPER, .0002, 1); b.parent = r; r.location = loc; r.rotation_euler[2] = rz; return r
def rot2(a, x, y): return Vector((math.cos(a)*x-math.sin(a)*y, math.sin(a)*x+math.cos(a)*y))
TH = math.radians(-7); G = -rot2(TH, LX*1e-3, 0); NB = math.radians(-11)                                                                                         # G : milieu du pont des lunettes
nb = link(ph_model("binder_notebook", names=["binder_notebook_closed"])["binder_notebook_closed"]); nb.rotation_euler[2] = NB; _q = Vector((.0275, -.0140))-rot2(NB, .1599, -.1003); nb.location = (_q.x, _q.y, BT+.0021); _m = _q+rot2(NB, .0745, 0); thin_book((_m.x+.003, _m.y-.001, 0), math.radians(-4.5))
for m_ in {q.material for q in nb.material_slots if q.material}:       # cuir réchauffé vers le bordeaux et l'acajou, comme les accessoires du vrai bureau
    pr_ = principled(m_); bc = pr_.inputs["Base Color"]
    if bc.links: sk = bc.links[0].from_socket; hsv = N_(m_, "ShaderNodeHueSaturation", {"Hue": .492, "Saturation": 1.15, "Value": float(os.environ.get("CUIR", "1.7")), "Color": sk}); m_.node_tree.links.new(hsv.outputs[0], bc)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- lunettes posées : la pose qui abaisse le plus le centre de gravité sans pénétrer le cuir
GL, parts = glasses(); GL.rotation_mode = "XYZ"
def rest():
    nbv = [Vector(v) for v in verts(nb)]; tree = BVHTree.FromPolygons(nbv, [tuple(p.vertices) for p in nb.data.polygons]); bpy.context.view_layer.update()
    P = [verts(o, o.matrix_local) for o in parts if o.name.startswith(("face", "manchon"))]; P = [q for g in P for q in ((g[g[:, 0] < 0], g[g[:, 0] >= 0]) if len(g) > 9000 else (g,))]; P = [q[q[:, 2] < q[:, 2].min()+.004] for q in P]; com = np.array([0, .034, .002])
    def Rm(a, b): return np.array(Matrix.Rotation(TH, 3, "Z") @ Matrix.Rotation(b, 3, "Y") @ Matrix.Rotation(a, 3, "X"))
    def drop(a, b):
        R = Rm(a, b); gap.clear()
        for g in P:                                                  # quatre appuis : bas des deux verres, bout des deux branches
            Q = g @ R.T; Q = Q[np.argsort(Q[:, 2])[:160]]+np.array([G.x, G.y, 0]); d = [-9.]
            for q in Q:
                h = tree.ray_cast(Vector((q[0], q[1], .2)), Vector((0, 0, -1)))[0]
                if h is not None: d.append(h.z-q[2])
            gap.append(max(d))
        return max(gap), max(gap)+(com @ R.T)[2]
    gap = []; a, b, st = .02, 0.0, .03; best = drop(a, b)
    while st > 2e-4:
        for da, db in ((st, 0), (-st, 0), (0, st), (0, -st)):
            t = drop(a+da, b+db)
            if t[1] < best[1]-1e-7: a, b, best = a+da, b+db, t; break
        else: st *= .5
    drop(a, b); print("INFO appuis des lunettes, jeu en mm :", [round(float(max(gap)-g)*1e3, 2) for g in gap]); return a, b, best[0], Rm(a, b)
_a, _b, _z, _R = rest(); GL.rotation_euler = Matrix(_R).to_euler("XYZ"); GL.location = (G.x, G.y, _z); bpy.context.view_layer.update()
L0 = GL.matrix_world @ Vector((LX*1e-3, .0005, 0)); print("INFO lunettes posées : tangage %.2f°, roulis %.2f°, z %.4f ; centre du verre %s" % (math.degrees(_a), math.degrees(_b), _z, tuple(round(x, 4) for x in L0)))

# ---------------------------------------------------------------- le portrait dans son cadre de bois miel
PX = .172e-3; PW, PH_ = 652*PX, 768*PX; MAT_, MO = .0060, .0135; FW, FH = PW+2*(MAT_+MO), PH_+2*(MAT_+MO)
def brass_mat(name, brush=None):
    """laiton satiné, propre : teinte presque unie, brossage très fin (brush : fréquences par axe) qui ne fait varier que la rugosité et un souffle de relief"""
    m = material(name, (.88, .64, .30), .3, 1.0); co = objco(m); q = noise(m, co, 45, 3); wire(m, mixc(m, remap(m, q, .30, .75), (.90, .665, .325), (.85, .605, .275)), "Base Color"); r = remap(m, q, .3, .7, .27, .33)
    if brush: st = noise(m, co, 1.0, 2, .5, scl=brush); r = math_(m, "ADD", r, remap(m, st, .3, .7, -.015, .025)); wire(m, bump(m, st, .0000022, .5), "Normal")
    wire(m, r, "Roughness"); return m
def bois_veine(name, size, color, coords="UV", rot=0.0, fil=((9, 620, 1), (4, 130, 1))):
    """okoumé verni : la vraie photographie du placage, ramenée à ses seules veines et accentuée, sur une teinte choisie"""
    m, mp, co = wood(name, "okoume_veneer", size, (1, 1, 1), 1.0, (.24, .30), .55, coords, .7, rot); d = image(m, tex_files("okoume_veneer")["diff"], mp, False); v = N_(m, "ShaderNodeRGBToBW", {0: d}).outputs[0]
    v = math_(m, "MINIMUM", math_(m, "POWER", math_(m, "DIVIDE", v, .415), 6.5), 1.35); st = noise(m, co, 1.0, 5, .62, .3, scl=fil[0]); lg = noise(m, co, 1.0, 3, .5, .6, scl=fil[1])
    v = math_(m, "MULTIPLY", math_(m, "MULTIPLY", v, remap(m, st, .34, .62, .66, 1.06)), remap(m, lg, .3, .7, .80, 1.12)); g = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "POWER", v, .85), 1: v, 2: math_(m, "POWER", v, 1.12)}).outputs[0]; wire(m, mixc(m, 1.0, g, color, "MULTIPLY"), "Base Color"); return m
def portrait():
    r = link(bpy.data.objects.new("cadre", None)); P = []; honey = bois_veine("bois_miel", .50, (.350, .171, .066)); brass = brass_mat("laiton")
    prof = [(0, 0), (0, .0096)]+arc(.0026, .0098, .0026, 180, 100, 6)+[(.0065, .0129), (.0095, .0119)]+arc(.0100, .0107, .0010, 80, 0, 4)+[(.0110, .0078)]; P.append(swept_frame(FW, FH, prof, "moulure", honey))
    prof = [(.0108, .0060), (.0108, .0088)]+arc(.0118, .0088, .0010, 180, 20, 6)+[(.0134, .0080), (.0135, .0058)]; P.append(swept_frame(FW, FH, prof, "filet", brass))
    card = material("passe_partout", (.82, .79, .72), .9, Specular_IOR_Level=.2); wire(card, bump(card, noise(card, objco(card), 2400, 3), .00004), "Normal"); cut = material("biseau_carton", (.88, .86, .80), .9)
    P.append(swept_frame(FW-.024, FH-.024, [(0, .0044), (0, .0056), (MO+MAT_-.012-.0008, .0056)], "passe_partout", card)); P[-1].location.z = .012; P.append(swept_frame(FW-.024, FH-.024, [(MO+MAT_-.012-.0008, .0056), (MO+MAT_-.012+.0001, .0044)], "biseau", cut)); P[-1].location.z = .012
    pr = bpy.data.materials.new("tirage"); pr.use_nodes = True; t = pr.node_tree; t.nodes.remove(principled(pr)); im = image(pr, TEX+"/p3_tirage.png", N_(pr, "ShaderNodeTexCoord").outputs["UV"], False, "EXTEND", "Cubic")
    t.links.new(N_(pr, "ShaderNodeAddShader", {0: N_(pr, "ShaderNodeBsdfDiffuse", {"Color": im}).outputs[0], 1: N_(pr, "ShaderNodeEmission", {"Color": im, "Strength": val(pr, "lueur")}).outputs[0]}).outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    P.append(sheet("tirage", PW+.001, PH_+.001, MO+MAT_-.0005, -.0043, pr)); P.append(sheet("vitre", FW-.022, FH-.022, .011, -.0066, thin_glass("vitre", None, (.99, .995, .99), bord=(FW-.022, FH-.022, .0085))))
    back = material("dos", (.20, .13, .08), .9); P.append(box("dos", (FW-.004, .003, FH-.004), (0, .0016, FH/2), back)); leg = box("chevalet", (.05, .003, .125), (0, .031, .0585), back); leg.rotation_euler[0] = math.radians(26); P.append(leg)
    for o in P: o.parent = r
    return r, P
FR, frp = portrait(); LEAN, FRZ = math.radians(9.5), math.radians(-6); FR.rotation_euler = (-LEAN, 0, FRZ); FACE = Vector((0, -.0043, MO+MAT_+(716-256)*PX)); YF = .415
FR.location = (0, YF, 0); bpy.context.view_layer.update(); f_ = FR.matrix_world @ FACE; FR.location = (-f_.x, YF-(f_.y-YF), 0); bpy.context.view_layer.update(); F0 = FR.matrix_world @ FACE; print("INFO visage", tuple(round(x, 4) for x in F0), "cadre %.3f x %.3f" % (FW, FH))

# ---------------------------------------------------------------- à droite, à la même distance : chemises turquoise, et dessus la plaque de laiton et de bois
def card_mat(name, color):
    m = material(name, color, .62, Specular_IOR_Level=.35); co = objco(m); f = noise(m, co, 1.0, 4, .6, scl=(700, 700, 2600)); w = noise(m, co, 22, 4); wire(m, mixc(m, remap(m, w, .3, .75, 0, .55), color, tuple(c*.80 for c in color)), "Base Color"); wire(m, bump(m, f, .00005), "Normal"); return m
def chemise(w, d, h, loc, rz, color, name="chemise"):
    """chemise cartonnée à rabats : corps arrondi un peu bombé, plat supérieur qui déborde, liasse visible, élastique d'angle"""
    r = link(bpy.data.objects.new(name, None)); m = card_mat(name, color); B = []
    B.append(box("corps", (w-.0030, d-.0030, h-.0012), (0, 0, (h-.0012)/2), m, .0030, 5)); B.append(box("plat", (w, d, .0011), (.0004, -.0002, h-.00055), m, .00045, 2)); B.append(box("dessous", (w-.0004, d, .0009), (0, .0002, .00045), m, .0004, 2))
    el_ = material("elastique", tuple(c*.42 for c in color), .7); e = box("elastique", (.0052, d+.0022, h+.0020), (w/2-.022, 0, h/2+.0001), el_, .0011, 3); B.append(e)
    for o in B: o.parent = r
    r.location = loc; r.rotation_euler[2] = rz; return r
TURQ = (.075, .400, .455); PLX, PLY = .1725, .3995; HA, HL, HB = .0190, .0032, .0128; STK = HA+HL+HB
chemise(.246, .322, HA, (.209, .5485, 0), math.radians(1.8), TURQ, "chemise_a"); LI = box("liasse", (.229, .300, HL), (.2075, .5455, HA+HL/2), paper_edge("feuilles", (.62, .60, .55), (.90, .89, .85)), .0004, 2); LI.rotation_euler[2] = math.radians(-1.2); chemise(.244, .320, HB, (.2100, .5490, HA+HL), math.radians(-2.6), (.105, .47, .52), "chemise_b")
def plaque():
    r = link(bpy.data.objects.new("plaque", None)); W, D, H_ = .163, .040, .0370; PT = math.radians(13); P = []; bois = bois_veine("bois_plaque", .45, (.200, .092, .037), "Object", 0.0, ((9, 620, 620), (4, 130, 130)))
    o = box("socle", (W, D, H_), (0, D/2, H_/2), bois, 0); me = o.data
    for v in me.vertices:
        if v.co.y < 0: v.co.y += (v.co.z+H_/2)*math.tan(PT)
    b = o.modifiers.new("biseau", "BEVEL"); b.width, b.segments, b.limit_method, b.harden_normals = .0011, 4, "ANGLE", True; me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); P.append(o)
    ml = brass_mat("laiton_plaque", (22, 2600, 2600)); co = objco(ml); uv = N_(ml, "ShaderNodeSeparateXYZ", {0: co}).outputs; q = N_(ml, "ShaderNodeCombineXYZ", {0: math_(ml, "MULTIPLY_ADD", uv[0], 1/.156, .5), 1: math_(ml, "MULTIPLY_ADD", uv[2], 1/.031, .5), 2: 0.0}).outputs[0]; engrave(ml, image(ml, TEX+"/p3_plaque.png", q, True, "CLIP", "Cubic"))
    o = box("plaque_laiton", (.156, .0012, .031), (0, 0, 0), ml, .00035, 3); o.rotation_euler[0] = -PT; o.location = (0, (H_/2)*math.tan(PT)-.0004, H_/2); P.append(o)
    z = np.load(TEX+"/p3_carte.npz"); mc = brass_mat("laiton_carte", (22, 2600, 2600)); co = objco(mc); uv = N_(mc, "ShaderNodeSeparateXYZ", {0: co}).outputs; A = z["bord"]*1e-3; lo, sz = A.min(0), np.ptp(A, axis=0); q = N_(mc, "ShaderNodeCombineXYZ", {0: math_(mc, "MULTIPLY_ADD", uv[0], 1/sz[0], -lo[0]/sz[0]), 1: math_(mc, "MULTIPLY_ADD", uv[2], 1/sz[1], -lo[1]/sz[1]), 2: 0.0}).outputs[0]; engrave(mc, image(mc, TEX+"/p3_carte.png", q, True, "CLIP", "Cubic"))
    for key, mat, e, bev, y in (("bord", bois, .0024, .0005, .0170), ("plaque", mc, .0005, .00025, .0141)): o = npcut("carte_"+key, z[key]*1e-3, e, bev, mat); o.location = (-.034, y, H_-.0016); P.append(o)
    for o in P: o.parent = r
    return r, P
def engrave(m, mask):
    """lettres gravées et noircies : creux, matité, couleur"""
    p = principled(m); c, r = p.inputs["Base Color"].links[0].from_socket, p.inputs["Roughness"].links[0].from_socket; k = remap(m, mask, .30, .70); wire(m, mixc(m, k, c, (.030, .017, .009)), "Base Color"); wire(m, math_(m, "MULTIPLY_ADD", k, .35, r), "Roughness"); wire(m, math_(m, "SUBTRACT", 1.0, k), "Metallic")
    n = p.inputs["Normal"].links[0].from_socket; wire(m, bump(m, math_(m, "SUBTRACT", 1.0, mask), .00016, 1.0, n), "Normal")
def npcut(name, pts, half, bev, mat):
    """découpe dans une plaque : contour fermé (x, z) en mètres, demi-épaisseur, chanfrein"""
    from mathutils.geometry import tessellate_polygon
    P = np.asarray(pts, float); P = P if np.sum(P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]) > 0 else P[::-1]; n = len(P); t = np.roll(P, -2, 0)-np.roll(P, 2, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); ins = np.stack([-t[:, 1], t[:, 0]], -1)
    R = [(P+ins*bev, -half), (P+ins*bev*.29, -half+bev*.29), (P, -half+bev), (P, half-bev), (P+ins*bev, half)]; V = np.concatenate([np.stack([q[:, 0], np.full(n, y), q[:, 1]], -1) for q, y in R]); i = np.arange(n); j = (i+1) % n; F = [(int(a+k*n), int(b+k*n), int(b+(k+1)*n), int(a+(k+1)*n)) for k in range(len(R)-1) for a, b in zip(i, j)]
    T = tessellate_polygon([[Vector((x, z, 0)) for x, z in R[0][0]]])
    def orient(a, b, c, s_): A, B, C_ = (R[0][0][q] for q in (a, b, c)); k = (B[0]-A[0])*(C_[1]-A[1])-(B[1]-A[1])*(C_[0]-A[0]); return (a, b, c) if (k > 0) == s_ else (a, c, b)
    F += [orient(*q, True) for q in T]+[tuple(x+(len(R)-1)*n for x in orient(*q, False)) for q in T]; o = mesh(name, [tuple(v) for v in V], F, mat); f = np.zeros(len(F), bool); f[:n*(len(R)-1)] = True; o.data.polygons.foreach_set("use_smooth", f); return o
PLQ, plp = plaque(); PLQ.location = (PLX, PLY, STK-.0001); PLQ.rotation_euler[2] = math.radians(-6.5); bpy.context.view_layer.update()

# ---------------------------------------------------------------- la vie du bureau : café qui fume, plume ouverte sur un plan
def lathe(name, prof, mats, seg=56, axis="x"):
    """prof : [(cote le long de l'axe, rayon, numéro de matière), …] en mm"""
    n = len(prof); q = np.arange(seg)*2*math.pi/seg; V = np.concatenate([np.stack([np.full(seg, p[0]), p[1]*np.cos(q), p[1]*np.sin(q)], -1) for p in prof])*1e-3; V = V if axis == "x" else V[:, [1, 2, 0]]; i = np.arange(n-1)[:, None]*seg+np.arange(seg)[None]; j = np.arange(n-1)[:, None]*seg+(np.arange(seg)[None]+1) % seg
    F = np.stack([i, i+seg, j+seg, j], -1).reshape(-1, 4); return npmesh(name, V, F[:, ::-1] if axis == "x" else F[:, ::-1], mats=mats, midx=np.repeat([p[2] for p in prof[:-1]], seg))
def dense(P, step):
    Q = []
    for a, b in zip(P, P[1:]): m = max(1, int(math.dist(a[:2], b[:2])/step)); Q += [(a[0]+(b[0]-a[0])*i/m, a[1]+(b[1]-a[1])*i/m, a[2]) for i in range(m)]
    return Q+[P[-1]]
CUP = Vector((.262, .610, STK))
def tasse():
    """grande tasse de porcelaine blanche, posée sur les chemises, derrière la plaque"""
    por = material("porcelaine", (.60, .575, .52), .14, Coat_Weight=.4, Coat_Roughness=.05); caf = material("cafe", (.012, .005, .002), .06); r = link(bpy.data.objects.new("tasse", None)); B = []
    B.append(lathe("bol", dense([(0, .01, 0), (0, 29, 0), (.8, 30.2, 0), (2.4, 30.4, 0), (4, 32.5, 0), (8, 36.5, 0), (14, 39.0, 0), (30, 40.4, 0), (60, 40.8, 0), (88, 41.0, 0), (91, 41.1, 0), (92.2, 40.4, 0), (91.6, 39.2, 0), (84, 38.4, 1), (83.9, .01, 1)], 3), [por, caf], 72, "z"))
    t = np.linspace(0, 1, 48); a = np.radians(112-224*t); path = np.stack([39.5+23*np.cos(a)*(1+.12*np.sin(a)), np.zeros(48), 47+25*np.sin(a)], -1); path[0], path[-1] = (38.5, 0, 72.5), (38.0, 0, 22.0); V, F = sweep(path, np.stack([4.6-.8*np.sin(math.pi*t), 2.9-.3*np.sin(math.pi*t)], -1), 2.4, 18, up=(0, 1, 0)); B.append(mesh("anse", V*1e-3, tri_fix(V, F), por, True))
    for o in B: o.parent = r
    r.location = CUP; r.rotation_euler[2] = math.radians(-24); return r
tasse()
def vapeur():
    """filets de vapeur : un écran transparent derrière lequel rien n'est caché ; bruit à trois dimensions qui monte, animé image par image"""
    m = bpy.data.materials.new("vapeur"); m.use_nodes = True; t = m.node_tree; t.nodes.remove(principled(m)); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["UV"]}).outputs; T = t.nodes.new("ShaderNodeValue"); T.name = "temps"; T = T.outputs[0]
    x, y = math_(m, "MULTIPLY", math_(m, "SUBTRACT", q[0], .5), .16), math_(m, "MULTIPLY", q[1], .30); up = math_(m, "MULTIPLY", T, -.085); vec = lambda k, l, s_: N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", x, k), 1: math_(m, "MULTIPLY", math_(m, "ADD", y, up), l), 2: math_(m, "MULTIPLY", T, s_)}).outputs[0]
    n1 = noise(m, vec(9, 7, .10), 1.0, 2); amp = math_(m, "MULTIPLY_ADD", y, .55, .012); xx = math_(m, "MULTIPLY_ADD", math_(m, "SUBTRACT", n1, .5), amp, x); w = math_(m, "MULTIPLY_ADD", y, .105, .015); env = math_(m, "POWER", 2.718, math_(m, "MULTIPLY", -1.0, math_(m, "POWER", math_(m, "ABSOLUTE", math_(m, "DIVIDE", xx, w)), 2.0)))
    v2 = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", xx, 62), 1: math_(m, "MULTIPLY", math_(m, "ADD", y, up), 15), 2: math_(m, "MULTIPLY", T, .16)}).outputs[0]; n2 = noise(m, v2, 1.0, 3, .52); fil = remap(m, math_(m, "SUBTRACT", 1.0, math_(m, "ABSOLUTE", math_(m, "MULTIPLY_ADD", n2, 2.0, -1.0))), .60, .98)
    fade = math_(m, "MULTIPLY", remap(m, q[1], .0, .14), math_(m, "SUBTRACT", 1.0, remap(m, q[1], .38, .97))); k = math_(m, "MULTIPLY", math_(m, "MULTIPLY", env, fade), math_(m, "MULTIPLY_ADD", fil, .36, .05), clamp_=True)
    em = N_(m, "ShaderNodeEmission", {"Color": (1, .97, .93, 1), "Strength": math_(m, "MULTIPLY", jour(m), float(os.environ.get("VAPEUR", "1.5")))}).outputs[0]; mx = N_(m, "ShaderNodeMixShader", {0: k, 1: N_(m, "ShaderNodeBsdfTransparent").outputs[0], 2: em}).outputs[0]; t.links.new(mx, out.inputs["Surface"])
    o = sheet("vapeur", .16, .30, 0, 0, m); o.location = (CUP.x+.002, CUP.y-.006, CUP.z+.084); o.rotation_euler[2] = math.radians(-4); o.visible_shadow = False; return m
VAP = vapeur()
def feuille():
    nx, ny = 64, 46; W, H_ = .420, .297; X, Y = np.meshgrid(np.linspace(-W/2, W/2, nx), np.linspace(-H_/2, H_/2, ny)); d = np.maximum(0, (-X*.80-Y*.60)-.165); Z = .0011+.0004*np.sin(X*31+1)*np.cos(Y*24)+.0003*np.sin(X*70+Y*50)+3.2*d**2; V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1); i = np.arange(nx*ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    m = material("papier", (.82, .81, .78), .85, Specular_IOR_Level=.2); wire(m, mixc(m, 1.0, image(m, TEX+"/p3_plan.png", N_(m, "ShaderNodeTexCoord").outputs["UV"], False), (.86, .85, .82), "MULTIPLY"), "Base Color"); o = npmesh("feuille", V, F, m); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi)
    o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([X.ravel()/W+.5, Y.ravel()/H_+.5], -1)[vi].astype(np.float32).ravel()); o.location = (-.196, .004, 0); o.rotation_euler[2] = math.radians(9); return o
feuille()
def plume(loc, rz, z=0.0):
    """stylo-plume ouvert, capuchon posté à l'arrière : résine bleu nuit, bagues et plume dorées. Axe x, plume vers +x."""
    res = material("resine", (.006, .010, .030), .09, Coat_Weight=.6, Coat_Roughness=.04); w = noise(res, objco(res), 50, 5); wire(res, remap(res, w, .35, .7, .05, .20), "Roughness"); gold = material("dore", (.92, .66, .30), .15, 1.0); q = noise(gold, objco(gold), 300, 4); wire(gold, remap(gold, q, .3, .7, .10, .24), "Roughness"); r = link(bpy.data.objects.new("plume", None)); B = []
    B.append(lathe("corps", dense([(-66, .01, 0), (-65.8, 3.2, 0), (-64, 5.0, 0), (-60, 5.7, 0), (-30, 6.2, 0), (0, 6.35, 0), (22, 6.2, 0), (30, 5.9, 0), (30.2, 6.1, 1), (31.6, 6.1, 1), (31.8, 5.5, 0), (38, 5.05, 0), (48, 4.55, 0), (51, 4.75, 0), (52.4, 5.0, 1), (53.4, 4.9, 1), (53.8, 4.0, 0), (54, .01, 0)], 2), [res, gold], 64))
    B.append(lathe("capuchon", dense([(-96, .01, 0), (-95.8, 3.0, 0), (-94, 5.4, 0), (-90, 6.5, 0), (-89.8, 6.9, 1), (-88.4, 6.9, 1), (-88.2, 6.7, 0), (-60, 7.2, 0), (-42, 7.35, 0), (-41.8, 7.6, 1), (-37.6, 7.6, 1), (-37.4, 7.35, 0), (-33, 7.3, 0), (-32.4, 7.0, 0), (-32.6, 6.3, 0)], 2), [res, gold], 64))
    L = np.linspace(0, 1, 26); path = np.stack([-89+42*L, np.zeros(26), 6.2+3.0*np.sin(np.clip(L*6, 0, 1)*math.pi/2)-1.7*L**1.5], -1); V, F = sweep(path, np.stack([np.interp(L, [0, .9, 1], [1.5, 1.1, 1.4]), np.interp(L, [0, .9, 1], [.55, .5, .9])], -1), 3, 16, up=(0, 0, 1)); B.append(mesh("agrafe", V*1e-3, tri_fix(V, F), gold, True))
    ns, nt = 40, 21; s_ = np.linspace(0, 1, ns); ww = np.interp(s_, [0, .18, .34, .55, .8, .95, 1], [3.5, 3.9, 4.15, 3.1, 1.35, .45, .28]); R = 4.4; t = np.linspace(-1, 1, nt); X = np.repeat(53+23*s_[:, None], nt, 1); a = t[None]*np.arcsin(np.clip(ww/R, 0, .985))[:, None]; Y = R*np.sin(a); Z = R*np.cos(a)-R+3.6-1.3*s_[:, None]**1.6
    top = np.stack([X, Y, Z], -1).reshape(-1, 3); low = top-[0, 0, .32]; i = np.arange(ns*nt).reshape(ns, nt); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); n = ns*nt; rim = np.concatenate([i[0], i[:, -1][1:], i[-1][::-1][1:], i[:, 0][::-1][1:-1]]); rj = np.roll(rim, -1); F = np.concatenate([f[:, ::-1], f+n, np.stack([rim, rj, rj+n, rim+n], -1)])
    pl_ = material("plume_or", (.93, .68, .32), .14, 1.0); c_ = N_(pl_, "ShaderNodeSeparateXYZ", {0: objco(pl_)}).outputs; slit = math_(pl_, "MULTIPLY", math_(pl_, "LESS_THAN", math_(pl_, "ABSOLUTE", c_[1]), .00013), math_(pl_, "GREATER_THAN", c_[0], .0625)); hole = math_(pl_, "LESS_THAN", math_(pl_, "SQRT", math_(pl_, "ADD", math_(pl_, "POWER", math_(pl_, "SUBTRACT", c_[0], .0622), 2.0), math_(pl_, "POWER", c_[1], 2.0))), .00075); k = math_(pl_, "MAXIMUM", slit, hole); wire(pl_, mixc(pl_, k, (.93, .68, .32), (.01, .008, .006)), "Base Color"); wire(pl_, math_(pl_, "SUBTRACT", 1.0, k), "Metallic")
    B.append(npmesh("plume", np.concatenate([top, low])*1e-3, F, pl_)); B.append(lathe("conduit", [(53, .01, 0), (53.1, 2.9, 0), (62, 2.6, 0), (69, 1.5, 0), (73.5, .5, 0), (74, .01, 0)], [res], 32)); B[-1].location.z = .0002
    for o in B: o.parent = r
    r.location = (loc[0], loc[1], z+.0086); r.rotation_euler = (math.radians(20), math.radians(1.2), rz); return r
def pile_gauche():
    """à gauche du portrait : dossiers en cours, plans roulés"""
    chemise(.236, .300, .0250, (-.2095, .5400, 0), math.radians(-2.2), (.085, .43, .48), "chemise_c"); q = box("liasse", (.224, .290, .0110), (-.2060, .5370, .0305), paper_edge("feuilles_2", (.60, .58, .54), (.90, .89, .86)), .0004, 2); q.rotation_euler[2] = math.radians(1.6); chemise(.232, .298, .0180, (-.2070, .5385, .0360), math.radians(1.0), TURQ, "chemise_d")
    n, nx, R = 220, 40, 20.5; th = np.linspace(0, 2*math.pi*3.2, n); rr = R-.42*th/(2*math.pi)*2.2; X = np.linspace(-.21, .21, nx); P = np.stack([rr*np.cos(th), rr*np.sin(th)], -1)*1e-3; V = np.stack([np.repeat(X, n), np.tile(P[:, 0], nx), np.tile(P[:, 1], nx)], -1); i = np.arange(nx*n).reshape(nx, n); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    m = material("papier_roule", (.84, .83, .80), .85, Specular_IOR_Level=.2); wire(m, mixc(m, 1.0, image(m, TEX+"/p3_plan.png", N_(m, "ShaderNodeTexCoord").outputs["UV"], False), (.86, .85, .82), "MULTIPLY"), "Base Color"); o = npmesh("plans_roules", V, F, m); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi)
    U = np.stack([np.repeat((X+.21)/.42, n), np.tile(np.cumsum(np.r_[0, np.hypot(*np.diff(P, axis=0).T)])/.297, nx)], -1); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", U[vi].astype(np.float32).ravel()); o.rotation_euler = (math.radians(200), 0, math.radians(7)); o.location = (-.255, .490, .0540+.0206)
pile_gauche()
plume((-.170, .4085), math.radians(4.5), .0540) if REFLET else plume((-.098, -.058), math.radians(7))

# ---------------------------------------------------------------- le fond, très flou : fenêtre à stores verticaux clairs, un peu de ciel, meuble bas en bois
def emis(name, color, strength=1.0, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.remove(principled(m)); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); c = (*color, 1)
    if tex: c = mixc(m, 1.0, image(m, tex_files(tex)["diff"], N_(m, "ShaderNodeMapping", {"Vector": objco(m), "Rotation": (math.radians(90), 0, math.radians(90)), "Scale": (1, 1, 1)}).outputs[0], False), color, "MULTIPLY")
    t.links.new(N_(m, "ShaderNodeEmission", {"Color": c, "Strength": math_(m, "MULTIPLY", jour(m), strength)}).outputs[0], out.inputs["Surface"]); return m
FOND = float(os.environ.get("FOND", "1.0"))
def fond():
    B = []; Y = 3.0; sky = emis("ciel", (.62, .80, 1.0), 1.55*FOND); q = N_(sky, "ShaderNodeSeparateXYZ", {0: N_(sky, "ShaderNodeNewGeometry").outputs["Position"]}).outputs[2]; e = next(n for n in sky.node_tree.nodes if n.type == "EMISSION"); sky.node_tree.links.new(mixc(sky, remap(sky, q, .2, 1.3), (.93, .96, 1.0), (.50, .72, 1.0)), e.inputs["Color"]); B.append(sheet("ciel", 7, 2.2, .1, Y+.4, sky))
    r_ = np.random.default_rng(12); tone = [emis("lame_%d" % k, tuple(c*v for c in (.98, .90, .76)), .60*FOND) for k, v in enumerate((.86, .95, 1.03, 1.12))]; x = -2.6; k = 0
    while x < 3.0:
        a = math.radians(r_.normal(47, 4) if not (.30 < x < .62) else r_.normal(66, 3)); w = .127; c, s_ = math.cos(a)*w/2, math.sin(a)*w/2; o = mesh("lame", [(x-c, Y-s_, .235), (x+c, Y+s_, .235), (x+c, Y+s_, 1.75), (x-c, Y-s_, 1.75)], [(0, 1, 2, 3)], tone[int(r_.integers(4))]); B.append(o); x += .1125+r_.normal(0, .002)
    alu = emis("alu", (.10, .105, .115), .55*FOND); B += [box("montant", (.055, .05, 1.7), (x_, Y+.16, 1.0), alu) for x_ in (-.36, 1.28, 2.6)]; honey = emis("meuble", (.62, .36, .17), .62*FOND, "okoume_veneer"); pier = emis("pilier", (.62, .37, .18), .50*FOND, "okoume_veneer"); B.append(box("pilier", (.62, .3, 2.2), (-.80, Y+.02, .7), pier))
    B.append(box("tablette", (6, .30, .035), (.2, Y-.10, .195), honey)); B.append(box("meuble", (6, .5, .9), (.2, Y-.05, -.36), honey)); top = emis("dessus", (.20, .085, .040), .5*FOND); B.append(box("dessus", (6, .56, .035), (.2, Y-.10, .108), top))
    for x_ in (-1.3, -.42, .46, 1.34, 2.2): B.append(box("joint", (.012, .02, .9), (x_, Y-.305, -.36), top))
    return B
BG = fond()
el = link(ph_model("carved_wooden_elephant")["carved_wooden_elephant"]); el.location = (.66, 2.72, .126); el.rotation_euler[2] = math.radians(205); el.scale = (1.9,)*3
va = link(ph_model("brass_vase_03")["brass_vase_03"]); va.location = (.13, 2.74, .126); va.rotation_euler[2] = 1.0; va.scale = (1.35,)*3

# ---------------------------------------------------------------- lumière
def monde(strength):
    """pièce photographiée, retournée et neutralisée (p3_textures.py) : reflets et remplissage"""
    w = bpy.data.worlds.new("piece"); S.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); e = N_(t, "ShaderNodeTexEnvironment", {"Vector": N_(t, "ShaderNodeTexCoord").outputs["Generated"]}); e.image = bpy.data.images.load(TEX+"/p3_piece.hdr"); bg = N_(t, "ShaderNodeBackground", {"Color": e.outputs[0], "Strength": math_(t, "MULTIPLY", jour(t), strength)}); out = N_(t, "ShaderNodeOutputWorld"); t.links.new(bg.outputs[0], out.inputs[0])
monde(float(os.environ.get("AMB", "1.1")))
WIN = area((-1.75, -.55, .95), (.05, .25, .05), 1.5, float(os.environ.get("JOUR", "46")), (1.0, .985, .965), "fenetre", 180, 1.5)        # la fenêtre de gauche, derrière et à côté de la caméra : jour doux
WIN.data.use_nodes = True; WIN.data.node_tree.links.new(jour(WIN.data.node_tree), next(n for n in WIN.data.node_tree.nodes if n.type == "EMISSION").inputs["Strength"])
SUN = Vector((-.80, -.50, .37)).normalized(); UX = np.array([-SUN.y, SUN.x])/math.hypot(SUN.x, SUN.y)                                  # u = abscisse horizontale en travers du soleil
def soleil(direction, target, power, color, D=9.0, radius=.050, half=7.5):
    """soleil derrière un store à lames verticales : projecteur lointain dont le motif est calculé dans le nuanceur de la lampe, donc sans bruit. Renvoie u (m, repère du monde) et l'intensité à câbler."""
    l = bpy.data.lights.new("soleil", "SPOT"); l.energy, l.color, l.shadow_soft_size, l.spot_size, l.spot_blend = power, color, radius, math.radians(2*half), .15; l.use_nodes = True; o = link(bpy.data.objects.new("soleil", l)); d = Vector(direction).normalized(); o.location = Vector(target)+d*D; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    t = l.node_tree; em = next(n for n in t.nodes if n.type == "EMISSION"); geo = N_(t, "ShaderNodeNewGeometry").outputs; tr = lambda s_, k: N_(t, "ShaderNodeSeparateXYZ", {0: N_(t, "ShaderNodeVectorTransform", {"Vector": s_}, vector_type=k, convert_from="WORLD", convert_to="OBJECT").outputs[0]}).outputs
    q, P0 = tr(geo["Incoming"], "VECTOR"), tr(geo["Position"], "POINT"); z = math_(t, "ABSOLUTE", q[2]); u, w = (math_(t, "MULTIPLY_ADD", math_(t, "DIVIDE", q[i], z), D, P0[i]) for i in (0, 1)); return o, t, em, math_(t, "ADD", u, float(UX @ np.array(target[:2]))), w
SL, ST_, EM_, _u, _w = soleil(SUN, (.0, .20, .05), float(os.environ.get("SOL", "9000")), (1.0, .80, .60))
BORD, LUN = val(ST_, "bord"), val(ST_, "lunettes")                   # bord droit de la nappe qui avance ; soleil sur les lunettes
def motif(t, u, w):
    vec = N_(t, "ShaderNodeCombineXYZ", {0: u, 1: w, 2: 0.0}).outputs[0]; uu = math_(t, "ADD", math_(t, "MULTIPLY_ADD", w, .05, u), math_(t, "MULTIPLY", math_(t, "SUBTRACT", noise(t, vec, 4.0, 1), .5), .012)); s_ = .013
    def slab(a, b): l = remap(t, uu, a-s_, a+s_) if not isinstance(a, bpy.types.NodeSocket) else None; r = remap(t, math_(t, "SUBTRACT", uu, b), -s_*1.3, s_*1.3); return math_(t, "MULTIPLY", l, math_(t, "SUBTRACT", 1.0, r))
    lui = slab(-.425, BORD); gl = math_(t, "ADD", slab(-.098, -.030), slab(.004, .062)); av = math_(t, "ADD", slab(.105, .165), slab(.205, .30)); cafe = slab(-.545, -.450); leaf = remap(t, noise(t, vec, 9.0, 2, .5), .34, .60, .74, 1.0)
    return math_(t, "ADD", math_(t, "MULTIPLY", lui, .88), math_(t, "MULTIPLY", leaf, math_(t, "ADD", math_(t, "MULTIPLY", gl, LUN), math_(t, "ADD", math_(t, "MULTIPLY", av, .85), math_(t, "MULTIPLY", cafe, .8)))))      # soleil uni sur le portrait
ST_.links.new(math_(ST_, "MULTIPLY", jour(ST_), motif(ST_, _u, _w)), EM_.inputs["Strength"])
def seul_brillant(o):
    for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"): setattr(o, "visible_"+k, False)
    return o
# éclat du laiton : un panneau réservé à la plaque, dans l'axe du reflet, qui arrive avec la nappe de soleil
PLC = bpy.data.collections.new("plaque_seule"); [PLC.objects.link(o) for o in plp]; ECL = area((0, -1, 1), (PLX, PLY, .06), .75, 1.0, (1, .90, .74), "eclat", 180, .75); ECL.light_linking.receiver_collection = PLC
# trait d'éclat sur le filet de laiton du cadre : il court le long du haut, puis descend le côté droit, vers la plaque
FIL = frp[1].data.materials[0]; TRAIT = val(FIL, "trait", -1.0)
def eclat_filet():
    m = FIL; u = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["UV"]}).outputs[0]; haut = math_(m, "GREATER_THAN", u, .70); P_ = math_(m, "ADD", math_(m, "MULTIPLY", haut, math_(m, "SUBTRACT", .74+FW, u)), math_(m, "MULTIPLY", math_(m, "SUBTRACT", 1.0, haut), math_(m, "SUBTRACT", FW+.37+FH, u))); cote = math_(m, "GREATER_THAN", u, .365); d = math_(m, "DIVIDE", math_(m, "SUBTRACT", P_, TRAIT), .016)
    wire(m, math_(m, "MULTIPLY", math_(m, "MULTIPLY", cote, math_(m, "POWER", 2.718, math_(m, "MULTIPLY", -1.0, math_(m, "MULTIPLY", d, d)))), 5.0), "Emission Strength"); principled(m).inputs["Emission Color"].default_value = (1, .80, .46, 1)
eclat_filet()

# ---------------------------------------------------------------- caméra : recul sur l'axe verre-visage (le reflet), arrêt sur les lunettes, bascule 61-73, avancée lente, ouverture vers la plaque
C = camera(lens=65, fstop=2.8); AX = (F0-L0).normalized(); D0, D1, PUSH, DCAR = .058, .345, .075, 31.0; C60 = L0-AX*D1; C1 = Vector((-.165, -.585, .031)); AXN = GLASS.node_tree.nodes["axe"]
# le miroir est à peine basculé vers le haut : les rayons réfléchis passent au-dessus du bureau, l'image n'est ni coupée ni déformée
SORT = Vector((-AX.x, -AX.y, 0)).normalized()*math.cos(math.radians(10))+Vector((0, 0, math.sin(math.radians(10)))); NMIR = (SORT-AX).normalized(); mir = lambda v: v-NMIR*(2*v.dot(NMIR))
for i in range(3): AXN.inputs[i].default_value = NMIR[i]
print("INFO caméra à 61", tuple(round(x, 4) for x in C60), "distances %.3f %.3f" % (D1, (F0-C60).length))
def carte():
    """l'image du plan 2, 31 m derrière la caméra, visible des seuls rayons de réflexion ; à l'image 1 elle remplit exactement le cadre"""
    m = bpy.data.materials.new("carte"); m.use_nodes = True; t = m.node_tree; t.nodes.remove(principled(m)); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); im = N_(m, "ShaderNodeTexImage", {"Vector": N_(m, "ShaderNodeTexCoord").outputs["UV"]}); im.image = bpy.data.images.load(TEX+"/carte_p2.exr"); im.extension, im.interpolation = "CLIP", "Cubic"
    sing = math_(m, "MULTIPLY_ADD", N_(m, "ShaderNodeLightPath").outputs["Is Singular Ray"], .70, .30)      # le verre la voit en plein, le laiton de la plaque n'en garde qu'une lueur
    t.links.new(N_(m, "ShaderNodeEmission", {"Color": im.outputs[0], "Strength": math_(m, "MULTIPLY", val(m, "force", 1.0), sing)}).outputs[0], out.inputs["Surface"]); W = 1.40*(DCAR+D0)*36/65; H_ = W*im.image.size[1]/im.image.size[0]; ri = AX.cross(Vector((0, 0, 1))).normalized(); up = mir(ri.cross(AX).normalized()); ri = mir(ri)
    o = mesh("carte", [(-W/2, -H_/2, 0), (W/2, -H_/2, 0), (W/2, H_/2, 0), (-W/2, H_/2, 0)], [(0, 1, 2, 3)], m); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); o.matrix_world = Matrix.Translation(L0+SORT*DCAR) @ Matrix((ri, up, ri.cross(up))).transposed().to_4x4()
    for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"): setattr(o, "visible_"+k, False)
    return o
CARTE = carte() if REFLET else None
def key(sock, v, f): sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
def distance(f): return (D0+(D1-D0)*ease(f, 1, 61) if REFLET else D1)-PUSH*ease(f, 66, 154)/ease(LAST, 66, 154)
def pan(f): return math.radians(7.2)*ease(f, 62, 106)-math.radians(1.5)*ease(f, 24, 50)*(1-ease(f, 62, 92))
def camera_loc(f):
    if REFLET: return L0-AX*distance(f), 1.0
    a0 = ease(13, -4, 79); a = (ease(f, -4, 79)-a0)/(1-a0); return C1.lerp(C60, a)+AX*(D1-distance(f)), a
LUEUR = bpy.data.materials["tirage"].node_tree.nodes["lueur"].outputs[0]; G_JOUR, V_ = bpy.data.node_groups["jour"].nodes["jour"].outputs[0], GLASS.node_tree.nodes
def animate(f):
    loc, a = camera_loc(f); u = Matrix.Rotation(-pan(f), 3, "Z") @ AX; u.z -= math.radians(.35)*ease(f, 62, 106); u = u if REFLET else (Vector((-.050, .0, .0345))-C1).normalized().lerp(u, a); u.normalize()
    k = ease(f, 60, 74); foc = L0+Vector((-.004, -.003, .0225)); dg, dp = (foc-loc).dot(u), (F0-loc).dot(u); inv = lerp(1/dg, 1/dp, k); inv = lerp(1/(DCAR+distance(f)), inv, ease(f, 34, 51)) if REFLET else inv; fin = ease(f, 126, 133); inv = lerp(inv, 1/.54, fin); aim(C, loc, loc+u, focus=1/inv, shake=.10*ease(f, 4, 40) if REFLET else .10, f=f)
    C.data.dof.aperture_fstop = lerp(lerp(lerp(8.0, 4.6, ease(f, 8, 40)), 2.8, ease(f, 60, 78)) if REFLET else 2.8, 1.3, fin); C.data.dof.keyframe_insert("aperture_fstop", frame=f)
    tj = clamp((f-26)/25); J = .0015+.9985*(.5*tj+.5*tj*tj*(3-2*tj))**2 if REFLET else 1.0; key(G_JOUR, J, f); mi = 1-ease(f, 36, 60) if REFLET else 0.0; key(V_["miroir"].outputs[0], mi, f); key(V_["face"].outputs[0], 1-ease(f, 74, 90) if REFLET else 0.0, f); key(V_["voile"].outputs[0], 1-.95*ease(f, 60, 76), f)
    if CARTE: B_ = 1-.45*ease(f, 45, 57)-.55*ease(f, 58, 74); CARTE.scale = (1-.20*ease(f, 1, 58),)*3; key(CARTE.data.materials[0].node_tree.nodes["force"].outputs[0], B_/(mi+(1-mi)*.062), f)
    key(LUEUR, float(os.environ.get("LUEUR", "0.9"))*J*ease(f, 52, 72), f); key(BORD, lerp(-.432, -.306, ease(f, 52, 71))+.128*ease(f, 100, 123), f); key(LUN, ease(f, 40, 54)*(1-.86*ease(f, 60, 80)) if REFLET else 1-.86*ease(f, 50, 72), f); T_ = VAP.node_tree.nodes["temps"].outputs[0]; key(T_, f/24+3.0, f); key(TRAIT, lerp(-.05, FW+FH+.05, ease(f, 96, 120, "smooth")), f)
    p = PLQ.matrix_world @ Vector((0, .004, .0185)); n = (PLQ.matrix_world.to_3x3() @ Vector((0, -math.cos(math.radians(13)), math.sin(math.radians(13))))).normalized(); e = (camera_loc(114)[0]-p).normalized(); r = (2*n.dot(e)*n-e).normalized(); g = ease(f, 100, 123); ECL.location = p+r*1.25+Vector((-1.15*(1-g), 0, 0)); ECL.rotation_euler = (p-ECL.location).to_track_quat("-Z", "Y").to_euler(); ECL.data.energy = J*float(os.environ.get("ECLAT", "9"))*(.10+.90*g)
    if VUE:                                                          # vues de contrôle : VUE=contact, pile, dessus, cadre…
        l, t, n = {"contact": ((-.10, -.20, .055), (-.03, .0, .040), 50), "pile": ((-.24, -.30, .10), (-.05, .03, .02), 45), "dessus": ((-.45, -.80, .66), (.05, .25, .0), 35), "cadre": ((.02, .02, .09), (.07, .415, .075), 45), "bouts": ((.16, -.02, .07), (0, .14, .04), 60), "plaque": ((.12, .13, .075), (.165, .40, .066), 60), "gauche": ((-.10, .12, .10), (-.17, .42, .065), 60), "tasse": ((.20, .22, .12), (.262, .610, .10), 60)}[VUE]; aim(C, l, t, lens=n, focus=Vector(t)); C.data.dof.aperture_fstop = 11; C.data.dof.keyframe_insert("aperture_fstop", frame=f); key(G_JOUR, 1.0, f); key(V_["miroir"].outputs[0], 0.0, f)
if os.environ.get("ZONE") == "photo":                                       # ne calcule que le tirage photo et ses abords (retouche du portrait) ; tools/zone.py pose le résultat sur l'image entière
    from bpy_extras.object_utils import world_to_camera_view as wcv
    def zone(scene, *_):
        o = bpy.data.objects["tirage"]; q = [wcv(scene, C, o.matrix_world @ Vector(c)) for c in o.bound_box]; r = scene.render; r.use_border, r.use_crop_to_border = True, False; f = scene.frame_current; mx, my = (.030, .071) if f < 126 else (.055, .131)
        r.border_min_x, r.border_max_x = max(0, min(v.x for v in q)-mx), min(1, max(v.x for v in q)+mx); r.border_min_y, r.border_max_y = max(0, min(v.y for v in q)-my), min(1, max(v.y for v in q)+my)
    bpy.app.handlers.frame_change_post.append(zone)
run("p3"+("_"+VUE if VUE else ""), LAST, animate, [C, ECL]+([CARTE] if CARTE else []), bounces=(5, 2, 3, 3, 12))
