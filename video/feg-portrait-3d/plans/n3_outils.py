"""Petits outils du plan 3 : nœuds de matière et constructeur de géométrie (lots de pièces réunies en un seul maillage par matière)."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
from b3d import *
import numpy as np
N3 = os.path.join(LIB, "n3"); TX = os.path.join(LIB, "texture"); LAT = (.250, .088, .034)                       # latérite sèche, en lumière linéaire
# ---------------------------------------------------------------- nœuds
def arbre(m): nt = m.node_tree; return nt, nt.nodes, nt.links, principled(m)
def node(nt, typ, inp=None, **pr):
    n = nt.nodes.new(typ)
    for k, v in pr.items(): setattr(n, k, v)
    for k, v in (inp or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def math_(nt, op, a, b=0., c=0., clamp=False): return node(nt, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
def ramp(nt, v, a, b, lo=0., hi=1., doux=False): return node(nt, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: lo, 4: hi}, clamp=True, interpolation_type="SMOOTHSTEP" if doux else "LINEAR").outputs[0]
def mixc(nt, f, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v if k == 0 else (*v, 1)
    return n.outputs[2]
def image(nt, path, vec, data=True, ext="REPEAT", boite=0.):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    n = node(nt, "ShaderNodeTexImage", {0: vec}, image=im, extension=ext)
    if boite: n.projection, n.projection_blend = "BOX", boite
    return n.outputs[0]
def obj(nt): return node(nt, "ShaderNodeTexCoord").outputs["Object"]
def ech(nt, v, s, dec=(0, 0, 0)): return node(nt, "ShaderNodeMapping", {0: v, "Scale": s if hasattr(s, "__len__") else (s,)*3, "Location": dec}).outputs[0]
def bruit(nt, v, s, det=5., dist=0., rug=.5): return node(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": s, "Detail": det, "Distortion": dist, "Roughness": rug}).outputs[0]
def sep(nt, v): return node(nt, "ShaderNodeSeparateXYZ", {0: v}).outputs
def lien(nt, a, b):
    if isinstance(a, bpy.types.NodeSocket): nt.links.new(a, b)
    else: b.default_value = a if not hasattr(a, "__len__") else (*a, 1)
def source(p, nom, defaut=None):
    i = p.inputs[nom]; return i.links[0].from_socket if i.links else (tuple(i.default_value)[:3] if i.type == "RGBA" else i.default_value)
def salir(m, force=.45, dessus=.6, bas=None, taille=3.0, couleur=LAT, tourne=False, graine=0., lo=.38, hi=.70, rug=.93):
    """poussière de latérite par-dessus une matière : plaques de bruit, faces tournées vers le ciel, bas de la pièce. bas = (z bas, z haut, force)."""
    nt, N, L, p = arbre(m); o = ech(nt, obj(nt), 1., (graine, graine*.7, 0)); n1 = bruit(nt, o, taille, 7., .3, .62); n2 = bruit(nt, o, taille*9, 4.)
    f = math_(nt, "MULTIPLY", ramp(nt, math_(nt, "ADD", math_(nt, "MULTIPLY", n1, .75), math_(nt, "MULTIPLY", n2, .25)), lo, hi, doux=True), force)
    if dessus and not tourne:
        up = ramp(nt, sep(nt, node(nt, "ShaderNodeNewGeometry").outputs["Normal"])[2], .35, .95); f = math_(nt, "ADD", f, math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", up, dessus), ramp(nt, n1, .25, .6, .45, 1.)))
    if bas: f = math_(nt, "ADD", f, math_(nt, "MULTIPLY", ramp(nt, sep(nt, obj(nt))[2], bas[1], bas[0]), math_(nt, "MULTIPLY", n1, bas[2]*1.7)))
    f = math_(nt, "MINIMUM", f, .97); c = mixc(nt, ramp(nt, n2, .3, .7), couleur, tuple(v*1.45 for v in couleur)); lien(nt, mixc(nt, f, source(p, "Base Color"), c), p.inputs["Base Color"])
    r = source(p, "Roughness"); lien(nt, node(nt, "ShaderNodeMix", {0: f, 2: r, 3: rug}).outputs[0], p.inputs["Roughness"]); me = source(p, "Metallic")
    if isinstance(me, bpy.types.NodeSocket) or me > 0: lien(nt, math_(nt, "MULTIPLY", me, math_(nt, "SUBTRACT", 1., f)), p.inputs["Metallic"])
    return m
def relief(m, h, dist, force=1.):
    nt, N, L, p = arbre(m); d = {"Height": h, "Distance": dist, "Strength": force}
    if p.inputs["Normal"].links: d["Normal"] = p.inputs["Normal"].links[0].from_socket
    L.new(node(nt, "ShaderNodeBump", d).outputs[0], p.inputs["Normal"]); return m
def carte(aid, quoi):
    d = os.path.join(TX, aid); return os.path.join(d, next(f for f in sorted(os.listdir(d)) if "_%s_" % quoi in f))
# ---------------------------------------------------------------- géométrie : tout est écrit directement dans le repère du camion
def rotm(rx=0., ry=0., rz=0.): return np.array(Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y") @ Matrix.Rotation(rx, 3, "X"))
class Lot:
    def __init__(s): s.V, s.F, s.M, s.U, s.n = [], [], [], [], 0
    def ajoute(s, V, F, mat=0, uv=None):
        V = np.asarray(V, float); s.V.append(V); s.F += [tuple(int(i)+s.n for i in f) for f in F]; s.M += [mat]*len(F); s.n += len(V)
    def boite(s, taille, loc, r=None, mat=0):
        x, y, z = (np.asarray(taille, float)/2); V = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])
        if r is not None: V = V @ np.asarray(r).T
        s.ajoute(V+np.asarray(loc, float), [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    def tour(s, prof, n=48, axe="x", loc=(0, 0, 0), a0=0., a1=math.tau, sens=1, mat=0, r=None, ferme=False):
        """surface de révolution : prof = [(cote le long de l'axe, rayon), …]"""
        P = np.asarray(prof, float); plein = abs(a1-a0-math.tau) < 1e-6; k = n if plein else n+1; t = a0+(a1-a0)*np.arange(k)/n; A = P[:, None, 0]*sens*np.ones((1, k)); R = P[:, None, 1]
        c = {"x": (A, R*np.cos(t), R*np.sin(t)), "y": (R*np.sin(t), A, R*np.cos(t)), "z": (R*np.cos(t), R*np.sin(t), A)}[axe]; V = np.stack(c, -1).reshape(-1, 3)
        if r is not None: V = V @ np.asarray(r).T
        F = []; m = len(P)
        for i in range(m if ferme else m-1):
            for j in range(n if plein else n):
                a, b = i*k+j, i*k+(j+1) % k; c_, d = ((i+1) % m)*k+(j+1) % k, ((i+1) % m)*k+j; F.append((a, b, c_, d) if sens > 0 else (d, c_, b, a))
        s.ajoute(V+np.asarray(loc, float), F, mat)
    def tube(s, chemin, r=.006, n=8, mat=0, bouts=True):
        P = np.asarray(chemin, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; ref = np.array([.31, .87, .38]); A = np.cross(T, ref); A /= np.maximum(np.linalg.norm(A, axis=1), 1e-9)[:, None]
        for i in range(1, len(P)): a = A[i-1]-T[i]*(A[i-1]@T[i]); A[i] = a/max(np.linalg.norm(a), 1e-9)                                    # repère transporté : le tube ne vrille pas
        B = np.cross(T, A); t = np.arange(n)*math.tau/n; rr = np.broadcast_to(np.asarray(r, float), (len(P),)); V = (P[:, None]+rr[:, None, None]*(np.cos(t)[None, :, None]*A[:, None]+np.sin(t)[None, :, None]*B[:, None])).reshape(-1, 3)
        F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(P)-1) for j in range(n)]
        if bouts: F += [tuple(range(n))[::-1], tuple(range((len(P)-1)*n, len(P)*n))]
        s.ajoute(V, F, mat)
    def ecrou(s, loc, rs, h, axe="x", tour=0., sens=1, mat=0, chanfrein=.12):
        """tête à six pans chanfreinée."""
        t = tour+np.arange(6)*math.tau/6; q = chanfrein; pr = [(0, rs), (h*(1-q), rs), (h, rs*(1-q*1.2))]; V = []
        for a, r in pr:
            c = {"x": np.stack([np.full(6, a*sens), r*np.cos(t), r*np.sin(t)], 1), "z": np.stack([r*np.cos(t), r*np.sin(t), np.full(6, a*sens)], 1), "y": np.stack([r*np.sin(t), np.full(6, a*sens), r*np.cos(t)], 1)}[axe]; V.append(c)
        F = [(i*6+j, i*6+(j+1) % 6, (i+1)*6+(j+1) % 6, (i+1)*6+j) for i in range(2) for j in range(6)]+[tuple(range(12, 18))]; F = F if sens > 0 else [f[::-1] for f in F]; s.ajoute(np.concatenate(V)+np.asarray(loc, float), F, mat)
    def objet(s, nom, mats, biseau=0., seg=2, angle=35, col=None, lisse=True):
        me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in np.concatenate(s.V)], [], s.F); me.update(); mats = mats if isinstance(mats, (list, tuple)) else [mats]
        for m in mats: me.materials.append(m)
        if len(mats) > 1: me.polygons.foreach_set("material_index", s.M)
        if lisse: me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(angle))
        o = bpy.data.objects.new(nom, me)
        if biseau: b = o.modifiers.new("biseau", "BEVEL"); b.width, b.segments, b.limit_method, b.angle_limit, b.harden_normals = biseau, seg, "ANGLE", math.radians(40), True
        return link(o, col)
def applique(o):
    """fige les modificateurs dans le maillage."""
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); return o
def joints(objs, nom):
    """réunit des objets (matières gardées) en un seul maillage, posé à l'origine."""
    tmp = bpy.data.collections.new("tmp"); bpy.context.scene.collection.children.link(tmp)
    for o in objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        tmp.objects.link(o)
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=objs[0], selected_objects=objs, selected_editable_objects=objs, object=objs[0]): bpy.ops.object.join()
    a = objs[0]; tmp.objects.unlink(a); bpy.data.collections.remove(tmp); a.name = nom; return a
def attribut(o, nom, val): o.data.attributes.new(nom, "FLOAT", "POINT").data.foreach_set("value", np.asarray(val, np.float32).ravel())
def lire_attr(nt, nom): return node(nt, "ShaderNodeAttribute", attribute_name=nom).outputs["Fac"]
def vit(x, y, z, seed=0):
    """bruit lisse 3D très simple (sommes de sinus), pour bosseler les tôles."""
    r = np.random.default_rng(seed); s = 0
    for k in range(7): a = r.normal(size=3)*(1.2+.9*k); s = s+np.sin(a[0]*x+a[1]*y+a[2]*z+r.random()*6.28)/(1+.6*k)
    return s/2.2
