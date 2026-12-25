"""Plan n6 « Une seule bannière » : à l'entrée d'un immeuble, sur un mur de travertin au soleil d'après-midi, huit plaques de laiton gravées tombent l'une après l'autre dans deux rails de bronze et s'empilent ;
une neuvième, plus large et plus haute, HOLDING ACK, s'abat au sommet et verrouille l'ensemble. (24 i/s, 153 images)
Mesures, instants, chutes et caméra : n6_commun.py. Préparation, une fois : n6_logos.py, n6_gravures.py, n6_textures.py → lib/n6/."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
from b3d import *
import numpy as np, n6_commun as C6
from mathutils.geometry import tessellate_polygon
S = reset(); rng = np.random.default_rng(606); L6 = os.path.join(LIB, "n6"); E_ = lambda k, d: float(os.environ.get(k, d)); LAST = C6.LAST
S.render.use_texture_cache = S.render.use_auto_generate_texture_cache = not os.environ.get("SANS_TX")      # textures filtrées selon la distance : pas de grouillement
# ---------------------------------------------------------------- nœuds
def tree(m): nt = m.node_tree; return nt, nt.nodes, nt.links, principled(m)
def node(nt, typ, inp=None, **pr):
    n = nt.nodes.new(typ)
    for k, v in pr.items(): setattr(n, k, v)
    for k, v in (inp or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def math_(nt, op, a, b=0., c=0., clamp=False): return node(nt, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
def ramp(nt, v, a, b, lo=0., hi=1.): return node(nt, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: lo, 4: hi}, clamp=True).outputs[0]
def mixc(nt, f, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v if k == 0 else (*v, 1)
    return n.outputs[2]
def image(nt, path, vec, data=True, ext="EXTEND"):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return node(nt, "ShaderNodeTexImage", {0: vec}, image=im, extension=ext).outputs[0]
def rvb(nt, c): n = node(nt, "ShaderNodeSeparateColor", {0: c}); return n.outputs[0], n.outputs[1], n.outputs[2]
def bruit(nt, vec, ech, detail=3., **k): return node(nt, "ShaderNodeTexNoise", {"Vector": vec, "Scale": ech, "Detail": detail, **k}).outputs[0]

# ---------------------------------------------------------------- laiton massif brossé : reflet étiré en travers des rayures (lobe net) et voile des micro-rayures et de l'oxyde (lobe large), qui prend le soleil et l'ombre du palmier
AT = json.load(open(L6+"/laiton.json"))
def laiton(nom="laiton", clair=(.900, .665, .225), sombre=(.290, .190, .070), atlas=True):
    m = material(nom, clair, .25, 1.0); nt, N, L, p = tree(m); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); geo = node(nt, "ShaderNodeNewGeometry"); pres = ramp(nt, node(nt, "ShaderNodeCameraData").outputs["View Distance"], 1.1, 2.6, 1., .35)
    if atlas: P, V, D = rvb(nt, image(nt, L6+"/laiton.png", node(nt, "ShaderNodeUVMap", uv_map="UV").outputs[0]))
    else: q = node(nt, "ShaderNodeTexCoord").outputs["Object"]; P, V, D = ramp(nt, bruit(nt, q, 90., 5.), .3, .8, .2, .8), bruit(nt, q, 300., 3.), bruit(nt, q, 900., 2.)
    c = mixc(nt, ramp(nt, P, .05, .95, 0, 1), clair, sombre); L.new(c, p.inputs["Base Color"])
    rug = math_(nt, "ADD", math_(nt, "MULTIPLY_ADD", math_(nt, "SUBTRACT", V, .5), E_("CONTRASTE", .50), E_("RUG", .185)), math_(nt, "MULTIPLY", P, .10)); L.new(node(nt, "ShaderNodeClamp", {0: rug, 1: .10, 2: .75}).outputs[0], p.inputs["Roughness"])
    fc = ramp(nt, math_(nt, "ABSOLUTE", node(nt, "ShaderNodeSeparateXYZ", {0: geo.outputs["True Normal"]}).outputs[1]), .55, .8); tg = node(nt, "ShaderNodeCombineXYZ", {1: math_(nt, "SUBTRACT", 1., fc), 2: fc}).outputs[0]
    p.inputs["Anisotropic"].default_value = E_("ANISO", .82); L.new(tg, p.inputs["Tangent"])
    al = node(nt, "ShaderNodeObjectInfo").outputs["Random"]; oc = node(nt, "ShaderNodeTexCoord").outputs["Object"]                                       # tôle jamais tout à fait plane : chaque plaque casse le reflet à sa façon
    go = node(nt, "ShaderNodeTexNoise", {"Vector": node(nt, "ShaderNodeMapping", {0: oc, 3: (1., 0., .55)}).outputs[0], "W": math_(nt, "MULTIPLY", al, 91.), "Scale": 3.6, "Detail": 1.}, noise_dimensions="4D").outputs[0]
    b0 = node(nt, "ShaderNodeBump", {"Height": go, "Distance": E_("GONDOLE", .0024), "Strength": 1.}); b = node(nt, "ShaderNodeBump", {"Height": D, "Distance": E_("RELIEF", .000014), "Strength": pres, "Normal": b0.outputs[0]}); L.new(b.outputs[0], p.inputs["Normal"])
    v = node(nt, "ShaderNodeBsdfMetallic") if False else node(nt, "ShaderNodeBsdfAnisotropic", {"Color": mixc(nt, .15, c, (.62, .48, .26)), "Roughness": .52, "Normal": b.outputs[0]}, distribution="GGX")
    dif = node(nt, "ShaderNodeBsdfDiffuse", {"Color": mixc(nt, .5, c, (.42, .31, .16)), "Roughness": .6, "Normal": b.outputs[0]})
    m1 = node(nt, "ShaderNodeMixShader", {0: E_("VOILE", .15), 1: p.outputs[0], 2: v.outputs[0]}); m2 = node(nt, "ShaderNodeMixShader", {0: math_(nt, "MULTIPLY_ADD", P, .11, E_("OXYDE", .010)), 1: m1.outputs[0], 2: dif.outputs[0]}); L.new(m2.outputs[0], out.inputs["Surface"]); return m
LAITON = laiton()
def noir():
    m = material("email_noir", (.005, .005, .005), .45, 0., Specular_IOR_Level=.35); nt, N, L, p = tree(m); q = node(nt, "ShaderNodeTexCoord").outputs["Object"]; n = bruit(nt, q, 700., 4.); L.new(ramp(nt, n, .3, .7, .30, .60), p.inputs["Roughness"]); L.new(mixc(nt, ramp(nt, bruit(nt, q, 160., 5.), .5, .8), (.0045, .0042, .0040), (.018, .015, .011)), p.inputs["Base Color"]); return m
NOIR = noir()
def bronze(nom="bronze", c0=(.125, .080, .046), c1=(.045, .030, .020), usure=(.56, .38, .20)):
    """bronze patiné, gras : sombre dans les creux, poli par le frottement sur les arêtes (attribut « bord »)."""
    m = material(nom, c0, .4, 1.0); nt, N, L, p = tree(m); q = node(nt, "ShaderNodeNewGeometry").outputs["Position"]; n1, n2 = bruit(nt, node(nt, "ShaderNodeMapping", {0: q, 3: (1, 1, .45)}).outputs[0], 150., 7.), bruit(nt, q, 520., 3.)
    b = node(nt, "ShaderNodeAttribute", attribute_name="bord").outputs["Fac"]; us = math_(nt, "MULTIPLY", ramp(nt, math_(nt, "MULTIPLY_ADD", n1, .9, math_(nt, "SUBTRACT", b, .55)), .30, .75), b); c = mixc(nt, ramp(nt, n1, .20, .85), c1, c0); L.new(mixc(nt, us, c, usure), p.inputs["Base Color"])
    L.new(math_(nt, "ADD", ramp(nt, n1, .3, .7, .30, .52), math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", n2, .5), .22)), p.inputs["Roughness"]); L.new(node(nt, "ShaderNodeBump", {"Height": n2, "Distance": .00006, "Strength": .8}).outputs[0], p.inputs["Normal"]); return m
BRONZE = bronze(); VIS = material("vis_laiton", (.900, .660, .240), .15, 1.)                  # têtes de vis polies par le tournevis et le chiffon

# ---------------------------------------------------------------- géométrie : contours extrudés, arêtes cassées, gravure en creux
def decale(p, d):
    """contour décalé de d vers sa gauche (vers l'intérieur pour un contour direct)."""
    e = np.roll(p, -1, 0)-p; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-12); n1 = np.stack([-e[:, 1], e[:, 0]], 1); n0 = np.roll(n1, 1, 0); m = (n0+n1)/np.maximum(1+(n0*n1).sum(1), .30)[:, None]; return p+m*d
def rect(l, h, r=.0016, n=5, cx=0., cz=0.):
    a = np.linspace(0, np.pi/2, n+1); return np.concatenate([np.stack([cx+sx*(l/2-r)+r*np.cos(a+t), cz+sz*(h/2-r)+r*np.sin(a+t)], 1) for sx, sz, t in ((1, 1, 0), (-1, 1, np.pi/2), (-1, -1, np.pi), (1, -1, 1.5*np.pi))])
def cercle(r, n=28, cx=0., cz=0.): a = np.arange(n)*math.tau/n; return np.stack([cx+r*np.cos(a), cz+r*np.sin(a)], 1)
class Solide:
    def __init__(s): s.V, s.F, s.N, s.M, s.B = [], [], [], [], []
    def anneau(s, P, y): i = len(s.V); s.V += [(q[0], y, q[1]) for q in P]; return i
    def face(s, idx, nrm, m, b=0.): s.F.append(tuple(idx)); s.N.append(nrm); s.M.append(m); s.B.append(b)
    def plan(s, polys, dep, ny, m):
        """face plane (triangles) limitée par polys[0], percée par les autres."""
        flat = np.concatenate(polys); idx = [i0+j for P, i0 in zip(polys, dep) for j in range(len(P))]
        for a, b, c in tessellate_polygon([[Vector((q[0], q[1], 0)) for q in P] for P in polys]):
            ar = (flat[b][0]-flat[a][0])*(flat[c][1]-flat[a][1])-(flat[c][0]-flat[a][0])*(flat[b][1]-flat[a][1])
            if abs(ar) > 1e-13: s.face((idx[a], idx[b], idx[c]), [(0, ny, 0)]*3, m)
    def paroi(s, P, niveaux, m, bord=None):
        """parois le long d'un contour ; niveaux : (décalage, y, inclinaison de la normale vers l'avant en degrés). Normale vers la DROITE du contour (dehors)."""
        n = len(P); e = np.roll(P, -1, 0)-P; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-12); en = np.stack([e[:, 1], -e[:, 0]], 1); pn = np.roll(en, 1, 0); vif = (en*pn).sum(1) < math.cos(math.radians(26)); av = en+pn; av /= np.maximum(np.linalg.norm(av, axis=1, keepdims=True), 1e-9)
        na = np.where(vif[:, None], en, av); nb = np.where(np.roll(vif, -1)[:, None], en, np.roll(av, -1, 0)); R = [s.anneau(decale(P, d) if d else P, y) for d, y, _ in niveaux]
        for i, ((r0, (_, _, t0)), (r1, (_, _, t1))) in enumerate(zip(zip(R, niveaux), zip(R[1:], niveaux[1:]))):
            c0, s0, c1, s1 = math.cos(math.radians(t0)), -math.sin(math.radians(t0)), math.cos(math.radians(t1)), -math.sin(math.radians(t1)); mm = m[i] if isinstance(m, (list, tuple)) else m
            for j in range(n): k = (j+1) % n; a, b = na[j], nb[j]; s.face((r0+j, r0+k, r1+k, r1+j), [(a[0]*c0, s0, a[1]*c0), (b[0]*c0, s0, b[1]*c0), (b[0]*c1, s1, b[1]*c1), (a[0]*c1, s1, a[1]*c1)], mm, bord if bord and i else 0.)
        return R
    def bloc(s, P, y0, y1, bis, m=0, nb=3, dos=True, trous=(), bordv=1.):
        """prisme plein de contour P (direct) du dos y0 à la face y1 < y0, arêtes arrondies ; trous : contours (sens inverse) déjà posés dans la face, avec leur rang."""
        niv = [(0., y0, 0.)]+[(bis*(1-math.cos(a)), y1+bis*(1-math.sin(a)), math.degrees(a)) for a in np.linspace(0, math.pi/2, nb+1)]; R = s.paroi(P, niv, m, bordv)
        s.plan([decale(P, bis)]+[t for t, _ in trous], [R[-1]]+[i for _, i in trous], -1, m)
        if dos: s.plan([P], [R[0]], 1, m)
    def grave(s, ext, trous, y1, prof, m, fond, bis=.00022, percees=()):
        """creux dans la face y1 : ext (direct) et ses îlots (sens inverse). → liste (contour inversé, rang) à percer dans la face."""
        out, bas = [], []
        for i, P in enumerate([ext]+list(trous)):
            Q = P[::-1]; e = decale(Q, bis); R = s.paroi(Q, [(bis, y1, 78.), (bis*.35, y1+bis*.35, 45.), (0., y1+bis, 8.), (0., y1+prof, 0.)], [m, m, fond])    # Q : métal à gauche, vide à droite
            bas.append((P, len(s.V))); s.anneau(P, y1+prof); (out.append((e, R[0])) if i == 0 else s.plan([e]+[t for t, _ in percees], [R[0]]+[r for _, r in percees], -1, m))
        s.plan([p for p, _ in bas], [i for _, i in bas], -1, fond); return out
    def vis(s, cx, cz, r, y, m, creux, a, saillie=0.):
        """vis fraisée fendue, posée dans son logement ; a : angle de la fente."""
        t = cercle(r+.0003, 30, cx, cz); bas = s.anneau(t, y+.0012); s.plan([t], [bas], -1, creux); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); f = r*.16
        for sg in (-1, 1):
            w = np.linspace(math.asin(f/r), math.pi-math.asin(f/r), 15); P = np.array([(cx, cz)+r*(math.cos(q)*u+math.sin(q)*v*sg) for q in w]); P = P if sg > 0 else P[::-1]
            s.bloc(P, y+.0011, y+.00012-saillie, .00022 if not saillie else r*.16, m, 2, False, bordv=.8)
    def objet(s, nom, mats, uv=None, loc=(0, 0, 0)):
        V = np.array(s.V); F, NN = [], []
        for f, n in zip(s.F, s.N):                                    # sens de parcours accordé à la normale voulue
            P = V[list(f)]; g = np.zeros(3)
            for i in range(1, len(f)-1): g += np.cross(P[i]-P[0], P[i+1]-P[0])
            if g@np.mean(n, 0) < 0: f, n = f[::-1], n[::-1]
            F.append(f); NN += list(n)
        me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F)
        for q in mats: me.materials.append(q)
        me.polygons.foreach_set("material_index", s.M); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.attributes.new("bord", "FLOAT", "FACE").data.foreach_set("value", np.array(s.B, np.float32))
        if uv: idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); me.uv_layers.new(name="UV").data.foreach_set("uv", uv(V[idx]).astype(np.float32).ravel())
        me.update(); me.normals_split_custom_set([Vector(n).normalized() for n in NN]); o = link(bpy.data.objects.new(nom, me)); o.location = loc; return o

# ---------------------------------------------------------------- les neuf plaques
GRAV = json.load(open(L6+"/gravures.json")); PL = []
for k, g in enumerate(GRAV):
    ban = k == 8; l, h = (C6.T_LARG, C6.T_HAUT) if ban else (C6.LARG, C6.HAUT); ep = C6.T_EPAIS if ban else C6.EPAIS; s = Solide(); y1 = -ep/2; percees = []
    for p in g["pieces"]: percees += s.grave(np.array(p["outer"]), [np.array(q) for q in p["trous"]], y1, .0010 if ban else .00075, 0, 1, .00030 if ban else .00020)
    vx, vz, rv = (l/2-.0225, .045, .0050) if ban else (l/2-.0215, .0132, .0036)
    for sx in (-1, 1):
        for sz in (-1, 1): c = cercle(rv+.0003, 30, sx*vx, sz*vz); percees += s.grave(c, [], y1, .0013, 0, 1, .00025); s.vis(sx*vx, sz*vz, rv, y1, 2, 1, rng.uniform(0, math.pi), .0009 if ban else .0007)
    if ban:                                                           # filet gravé tout autour : c'est la plaque de la maison mère ; la face intérieure est percée par le logo et les vis
        a, b = rect(l-.0165, h-.0165, .0030, 5), rect(l-.0190, h-.0190, .0020, 5); percees = s.grave(a, [b[::-1]], y1, .0007, 0, 1, .00018, percees)
    s.bloc(rect(l, h, .0026 if ban else .0018), ep/2, y1, .0019 if ban else .0012, 0, 4, True, percees)
    y0, hpx = AT["rangs"][k]; f = lambda V, y0=y0, hpx=hpx, h=h: np.stack([V[:, 0]/AT["wm"]+.5, 1-(y0+np.clip((h/2-V[:, 2])*AT["metre"], .5, hpx-.5))/AT["haut"]], 1)
    o = s.objet("plaque_%d" % k, [LAITON, NOIR, VIS], f); o.rotation_mode = "XYZ"; PL.append(o)
def place(f):
    t = C6.sec(f)
    for k, o in enumerate(PL):
        dx, dy, z, tx, tz, ry = C6.pose(k, t); ban = k == 8; o.location = (dx, dy+((C6.T_DOS+C6.T_FACE) if ban else (C6.DOS+C6.FACE))/2, z+(C6.T_HAUT if ban else C6.HAUT)/2); o.rotation_euler = (tx, ry, tz)

# ---------------------------------------------------------------- rails en U, pattes vissées, butée
def profil(nom, pts, z0, z1, mat, bis=.0006):
    """profil fermé (x, y) tiré le long de z, arêtes arrondies par biseau."""
    n = len(pts); V = [(x, y, z) for z in (z0, z1) for x, y in pts]; F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(n, 2*n))]; me = bpy.data.meshes.new(nom); me.from_pydata(V, [], F); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    at = bm.faces.layers.float.new("bord"); r = bmesh.ops.bevel(bm, geom=list(bm.edges)+list(bm.verts), offset=bis, segments=3, profile=.5, affect="EDGES", clamp_overlap=True)
    for f in r["faces"]: f[at] = 1.
    bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); o = link(bpy.data.objects.new(nom, me)); w = o.modifiers.new("n", "WEIGHTED_NORMAL"); w.keep_sharp = False; return o
RI, RE, LV, DS = C6.RAIL_INT, C6.RAIL_EXT, C6.LEVRE, C6.DOS; FIXES = []
for sx in (-1, 1):
    U = [(RE, 0.), (RE, LV), (RI, LV), (RI, LV+.0026), (.3014, LV+.0026), (.3014, DS+.0014), (RI, DS+.0014), (RI, 0.)]; FIXES.append(profil("rail_%d" % sx, [(sx*x, y) for x, y in U], -.0005, 1.40, BRONZE))
    for z in C6.PATTES:
        s = Solide(); a = rng.normal(0, .02); s.bloc(rect(.034, .030, .003, 5), 0., -.0042, .0007, 0); s.vis(0., 0., .0052, -.0042, 0, 0, rng.uniform(0, math.pi), .0016); o = s.objet("patte", [BRONZE, NOIR], loc=(sx*(C6.PATTE_X), 0, z+rng.normal(0, .0008))); o.rotation_euler[1] = a; FIXES.append(o)
bl, bh, bs = C6.BUTEE; s = Solide(); s.bloc(rect(2*bl, bh, .0025, 5), 0., -bs, .0014, 0, 4)
for x in (-.285, -.004, .283): s.vis(x, -.0005, .0062, -bs, 0, 0, rng.uniform(0, math.pi), .0020)
FIXES.append(s.objet("butee", [BRONZE, NOIR], loc=(0, 0, -bh/2)))

# ---------------------------------------------------------------- mur de travertin, en panneaux
def pierre():
    m = material("travertin", (.70, .62, .50), .6); nt, N, L, p = tree(m); q = node(nt, "ShaderNodeNewGeometry").outputs["Position"]; x0, x1, z0, z1 = C6.PIERRE; s = node(nt, "ShaderNodeSeparateXYZ", {0: q}); uv = node(nt, "ShaderNodeCombineXYZ", {0: ramp(nt, s.outputs[0], x0-(x1-x0), x1+(x1-x0), -1, 2), 1: ramp(nt, s.outputs[2], z0-(z1-z0), z1+(z1-z0), -1, 2)}).outputs[0]
    L.new(mixc(nt, 1., image(nt, L6+"/pierre_col.jpg", uv, False, "MIRROR"), [E_("PIERRE", .62)*k for k in (1., .965, .90)], "MULTIPLY"), p.inputs["Base Color"]); r, v, _ = rvb(nt, image(nt, L6+"/pierre_don.png", uv, True, "MIRROR")); L.new(v, p.inputs["Roughness"]); p.inputs["Specular IOR Level"].default_value = .42; p.inputs["Diffuse Roughness"].default_value = .35
    b = node(nt, "ShaderNodeBump", {"Height": r, "Distance": E_("PORES", .0022), "Strength": .9}); L.new(b.outputs[0], p.inputs["Normal"]); return m
PIERRE = pierre(); j = C6.JOINT/2
for i, (x0, x1, z0, z1) in enumerate(C6.PANNEAUX):
    bout = abs(x1-C6.COIN) < 1e-6; s = Solide(); a, b, c, d = x0+j, x1-(0 if bout else j), z0+j, z1-j; s.bloc(np.array([[a, c], [b, c], [b, d], [a, d]])-[(a+b)/2, (c+d)/2], .028, 0., .0011, 0, 3); o = s.objet("panneau_%d" % i, [PIERRE], loc=((a+b)/2, abs(rng.normal(0, .0004)), (c+d)/2)); w = np.radians(rng.normal(0, .035, 2)); o.rotation_euler = (w[0], 0, w[1]*.6); FIXES.append(o)
MORT = material("mortier", (.30, .25, .185), .9); FIXES.append(box("joints", (2.7, .03, 2.2), (C6.COIN-1.35-.004, .0170, .235), MORT))
# ---------------------------------------------------------------- à droite, l'entrée : tableau de pierre, montant de bronze, vitre qui reflète la rue, poignée
RETOUR = .17; box("tableau", (.05, RETOUR+.2, 2.2), (C6.COIN-.0255, .028+(RETOUR+.2)/2, .235), PIERRE, .002)
ANO = material("alu_bronze", (.055, .040, .030), .34, 1.); box("montant", (.062, .05, 2.6), (C6.COIN+.036, RETOUR+.022, .3), ANO, .0025); box("parclose", (.012, .02, 2.6), (C6.COIN+.071, RETOUR+.024, .3), ANO, .0015)
def vitre():
    m = bpy.data.materials.new("vitre"); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); lw = node(nt, "ShaderNodeLayerWeight", {0: .5}).outputs["Facing"]; g = node(nt, "ShaderNodeBsdfAnisotropic", {"Color": (.86, .93, 1., 1), "Roughness": .035}, distribution="GGX"); t = node(nt, "ShaderNodeBsdfTransparent", {"Color": (.42, .45, .44, 1)})
    q = node(nt, "ShaderNodeNewGeometry").outputs["Position"]; b = node(nt, "ShaderNodeBump", {"Height": bruit(nt, q, 2.2, 1.), "Distance": .0011, "Strength": 1.}); nt.links.new(b.outputs[0], g.inputs["Normal"]); f = math_(nt, "ADD", E_("VITRE", .10), math_(nt, "MULTIPLY", math_(nt, "POWER", lw, 4.), .6), 0., True); nt.links.new(node(nt, "ShaderNodeMixShader", {0: f, 1: t.outputs[0], 2: g.outputs[0]}).outputs[0], o.inputs[0]); return m
mesh("vitre", [(C6.COIN+.07, RETOUR+.024, -1.), (C6.COIN+1.4, RETOUR+.024, -1.), (C6.COIN+1.4, RETOUR+.024, 1.6), (C6.COIN+.07, RETOUR+.024, 1.6)], [(0, 1, 2, 3)], vitre())
def hall():
    m = bpy.data.materials.new("hall"); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); q = node(nt, "ShaderNodeSeparateXYZ", {0: node(nt, "ShaderNodeNewGeometry").outputs["Position"]}); lampe = lambda x, z, r: ramp(nt, math_(nt, "SQRT", math_(nt, "ADD", math_(nt, "POWER", math_(nt, "SUBTRACT", q.outputs[0], x), 2.), math_(nt, "POWER", math_(nt, "SUBTRACT", q.outputs[2], z), 2.))), r*.4, r, 1., 0.)
    v = math_(nt, "ADD", ramp(nt, q.outputs[2], -.6, 1.2, .02, .09), math_(nt, "MULTIPLY", lampe(2.35, .30, 1.1), .10)); e = node(nt, "ShaderNodeEmission", {"Color": (1., .66, .36, 1), "Strength": v}); nt.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
FOND = mesh("hall", [(.3, 2.6, -1.4), (4.5, 2.6, -1.4), (4.5, 2.6, 2.), (.3, 2.6, 2.)], [(0, 1, 2, 3)], hall()); FOND.visible_diffuse = FOND.visible_glossy = False
box("hall_noir", (.02, 3., 4.), (C6.COIN-.02, 1.75, .3), material("nuit", (.01, .008, .006), .9))
POIGNEE = material("poignee", (.46, .30, .135), .24, 1.)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.0125, depth=.62, location=(C6.COIN+.128, RETOUR-.052, .245)); bpy.context.object.data.materials.append(POIGNEE); bpy.ops.object.shade_smooth()
for z in (-.02, .51): bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.008, depth=.075, location=(C6.COIN+.128, RETOUR-.015, z), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(POIGNEE)

# ---------------------------------------------------------------- palmier : hors champ, il ne donne que son ombre ; deux palmes floues en premier plan
def feuille():
    m = bpy.data.materials.new("palme"); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); a = node(nt, "ShaderNodeAttribute", attribute_name="teinte").outputs["Fac"]; c = mixc(nt, a, (.018, .046, .010), (.058, .098, .021)); d = node(nt, "ShaderNodeBsdfDiffuse", {"Color": c}); t = node(nt, "ShaderNodeBsdfTranslucent", {"Color": mixc(nt, .5, c, (.105, .165, .018))}); g = node(nt, "ShaderNodeBsdfAnisotropic", {"Color": (1, 1, 1, 1), "Roughness": .34}, distribution="GGX")
    m1 = node(nt, "ShaderNodeMixShader", {0: .42, 1: d.outputs[0], 2: t.outputs[0]}); m2 = node(nt, "ShaderNodeMixShader", {0: .022, 1: m1.outputs[0], 2: g.outputs[0]}); nt.links.new(m2.outputs[0], o.inputs[0]); return m
FEUILLE = feuille()
def palme(nom, base, tete, face, n=30, larg=.024, lf=.30, arche=.10, pend=.22, ph=0., souple=1., g=0):
    """une palme bâtie dans le monde : rachis de la base à la tête, arqué ; folioles tournées vers « face » (le soleil, pour une ombre pleine), pendantes, inégales. L'origine de l'objet est au pied."""
    r = np.random.default_rng(900+g); B, H, up = np.array(base, float), np.array(tete, float), np.array([0, 0, 1.]); Lg = np.linalg.norm(H-B); fa = np.array(face, float); fa /= np.linalg.norm(fa); V, T = [], []
    ax = lambda u: (H-B)*u+up*Lg*arche*4*u*(1-u); un = lambda v: v/max(np.linalg.norm(v), 1e-9)
    def repere(u): tg = un(ax(min(1., u+.02))-ax(max(0., u-.02))); nn = un(fa-tg*(fa@tg)); return tg, nn, np.cross(nn, tg)
    for u in np.linspace(0, 1, 17)[:-1]:
        s0, s1 = repere(u)[2], repere(u+1/16)[2]; w0, w1 = .0075*(1-u)+.0018, .0075*(1-u-1/16)+.0018; V.append([ax(u)-s0*w0, ax(u+1/16)-s1*w1, ax(u+1/16)+s1*w1, ax(u)+s0*w0]); T.append(.9)
    for i in range(n):
        for sg in (-1, 1):
            if r.random() < .05: continue
            u = float(np.clip(.08+.92*((i+.5+r.uniform(-.32, .32))/n)**.95, 0, 1)); p = ax(u); tg, nn, s = repere(u); l_ = lf*(math.sin(math.pi*(.17+.78*u))**.7)*r.uniform(.82, 1.10); an = math.radians(64-42*u+r.normal(0, 5)); d = un(tg*math.cos(an)+s*sg*math.sin(an)+nn*r.normal(.10, .10))
            lat = un(np.cross(d, un(nn+s*r.normal(0, .55)))); w = larg*r.uniform(.70, 1.12); q = []; te = r.uniform(0, 1); pe = pend*r.uniform(.6, 1.5)
            for k in np.linspace(0, 1, 7): c = p+d*l_*k-up*l_*pe*k**2.2; e = lat*w*.5*(math.sin(math.pi*min(1, .10+.80*k**.75))**.7 if k < 1 else .03); q.append((c-e, c+e))
            for (a0, a1), (b0, b1) in zip(q, q[1:]): V.append([a0, b0, b1, a1]); T.append(te)
    o = link(quads(nom, np.array(V), FEUILLE)); o.data.attributes.new("teinte", "FLOAT", "FACE").data.foreach_set("value", np.array(T, np.float32)); o.location = B; o.rotation_mode = "XYZ"; PALMES.append((o, None, None, ph, souple)); return o
_az, _el = math.radians(E_("AZ", 53.)), math.radians(E_("EL", 34.)); SOLEIL = Vector((-math.sin(_az)*math.cos(_el), -math.cos(_az)*math.cos(_el), math.sin(_el)))
PALMES = []
# chaque palme est placée d'après l'ombre voulue sur la pierre : (x, z) de l'ombre du pied et de la tête ; distance du pied au mur le long du rayon ; limbe à plat face au soleil
OMBRES = [((-1.04, .86), (-.36, .20), .75, 13, .25), ((-1.02, .34), (-.40, -.16), .70, 12, .22), ((-.66, .92), (.12, .16), 1.05, 13, .25), ((.10, 1.12), (.68, .30), 1.30, 13, .25),
          ((-.34, 1.30), (.44, .60), 2.20, 14, .27), ((.26, .56), (.74, -.06), 1.95, 12, .22)]      # les deux dernières : un palmier plus haut, plus loin, à l'ombre plus floue
for i, (b, h, d0, n, lf) in enumerate(OMBRES):
    v = Vector((h[0]-b[0], 0, h[1]-b[1])); d1 = d0-v.dot(SOLEIL)*.92; palme("palme_%d" % i, Vector((b[0], 0, b[1]))+SOLEIL*d0, Vector((h[0], 0, h[1]))+SOLEIL*d1, SOLEIL+Vector(rng.normal(0, .12, 3)), n, .0165, lf, .07, .16, i*1.7, 1., i)
AVANT = [palme("avant_0", (-.98, -1.00, .40), (-.600, -.92, .050), (.35, -.80, .5), 11, .017, .17, .08, .30, 6., .7, 70), palme("avant_1", (-.80, -1.92, .56), (-.345, -1.80, .245), (.25, -.75, .6), 13, .019, .20, .08, .30, 8., .7, 71)]
BASE = [(o, o.rotation_euler.copy()) for o, *_ in PALMES]
def souffle(f):
    t = C6.sec(f); w = C6.vent(t)
    for (o, r0), (_, _, _, ph, k) in zip(BASE, PALMES): a = math.radians(1.5)*k*w; o.rotation_euler = (r0[0]+a*1.6*math.sin(2.3*t+ph), r0[1]+a*(math.sin(1.7*t+ph*1.3)+.35*math.sin(4.3*t+2*ph)), r0[2]+a*.8*math.sin(1.25*t+ph*.7+1))

# ---------------------------------------------------------------- lumière : soleil d'après-midi, rasant de gauche ; la rue et le ciel en remplissage et en reflet
SUN = sun(SOLEIL, E_("SOLEIL", 11.5), (1., .80, .56), E_("DISQUE", .53))
w = bpy.data.worlds.new("rue"); S.world = w; nt = w.node_tree; nt.nodes.clear(); o_ = nt.nodes.new("ShaderNodeOutputWorld"); mp = node(nt, "ShaderNodeMapping", {0: node(nt, "ShaderNodeTexCoord").outputs["Generated"]}); mp.inputs["Rotation"].default_value[2] = math.radians(E_("TOUR", 32.)); en = node(nt, "ShaderNodeTexEnvironment", {0: mp.outputs[0]}); en.image = bpy.data.images.load(L6+"/rue.hdr")
mp.inputs["Rotation"].default_value[0] = math.radians(-E_("BASCULE", 13.)); lp = node(nt, "ShaderNodeLightPath"); gl = lp.outputs["Is Glossy Ray"]; cl = mixc(nt, gl, mixc(nt, 1., en.outputs[0], (.78, 1.0, 1.14), "MULTIPLY"), en.outputs[0])
bg = node(nt, "ShaderNodeBackground", {0: cl, 1: math_(nt, "ADD", math_(nt, "MULTIPLY", gl, E_("REFLET", 1.15)-E_("CIEL", .62)), E_("CIEL", .62))}); nt.links.new(bg.outputs[0], o_.inputs[0])
def lueur():
    """éclat de soleil renvoyé par une vitre qui passe dans la rue : vu seulement en reflet."""
    m = bpy.data.materials.new("eclat"); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); u = node(nt, "ShaderNodeSeparateXYZ", {0: node(nt, "ShaderNodeTexCoord").outputs["Generated"]}); d = math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", u.outputs[0], .5)); e = node(nt, "ShaderNodeEmission", {"Color": (1., .86, .62, 1), "Strength": math_(nt, "MULTIPLY", math_(nt, "POWER", ramp(nt, d, .0, .5, 1., 0.), 2.), E_("ECLAT", 11.))}); nt.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
GL = mesh("eclat", [(-.42, 0, -1.6), (.42, 0, -1.6), (.42, 0, 2.6), (-.42, 0, 2.6)], [(0, 1, 2, 3)], lueur()); GL.visible_camera = GL.visible_diffuse = GL.visible_shadow = GL.visible_transmission = False

# ---------------------------------------------------------------- mouvement
C = camera(lens=C6.LENS, fstop=C6.FSTOP)
def animate(f):
    p, T, larg, r = C6.camera(f); aim(C, p, T, focus=Vector((T[0], C6.FACE, T[2])), roll=r, shake=.30, f=f); place(f); souffle(f); t = C6.sec(f)
    u = (t-C6.ECLAT[0])/(C6.ECLAT[1]-C6.ECLAT[0]); GL.location = (lerp(-1.05, 3.33, u) if 0 <= u <= 1 else 30., -4.6, 0.)
def cles():
    """plaques : quatre clés par image autour des chocs (vrai flou de mouvement) ; ailleurs, une par image."""
    from bpy_extras import anim_utils
    fr = sorted({1+i/4 for i in range(-4, 4*LAST+5)}); P = []
    for f in fr: place(f); P.append([(*o.location, *o.rotation_euler) for o in PL])
    P = np.array(P)
    for k, o in enumerate(PL):
        ac = bpy.data.actions.new("a_%d" % k); sl = ac.slots.new(id_type="OBJECT", name=o.name); o.animation_data_create(); o.animation_data.action = ac; o.animation_data.action_slot = sl; cb = anim_utils.action_ensure_channelbag_for_slot(ac, sl)
        for c in range(6):
            fc = cb.fcurves.new("location" if c < 3 else "rotation_euler", index=c % 3); fc.keyframe_points.add(len(fr)); fc.keyframe_points.foreach_set("co", np.stack([fr, P[:, k, c]], 1).astype(np.float32).ravel()); fc.keyframe_points.foreach_set("interpolation", [1]*len(fr)); fc.update()
        o.cycles.motion_steps = 3
cles()
ANIM = [C, GL]+[o for o, *_ in PALMES]
if not os.environ.get("SANS_CALCUL"): run("n6", LAST, animate, ANIM, blur=E_("FLOU", .5), bounces=(5, 2, 3, 2, 6), clamp_indirect=4.)
