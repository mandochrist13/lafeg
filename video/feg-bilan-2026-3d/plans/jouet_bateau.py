"""jouet_bateau.py : un petit cargo de bois, jouet de menuisier (à importer après b3d.reset()). Longueur 22 cm.
  bateau(mat=None, charge=True) → vide (axe x vers l'étrave, z vers le haut, origine au milieu, sous la quille). Le poser : b.location = point du bois ; roulis = b.rotation_euler.x, tangage = b.rotation_euler.y
      mat    : bois de la coque (sinon okoumé huilé) ; charge : charnière de laiton de f04 dressée sur le pont, et trois petites cales
      b["charniere"], b["lame"]  vide de la charnière et vide de sa lame levée : ouvre(b, degrés) règle l'ouverture (112 = dressée comme une voile)
      b["cale0"], b["cale1"], b["cale2"]   vides des cales du pont ; b["mat"] : le mât de laiton (pour y nouer un ruban : sommet à (.090, 0, .092))
  Repères utiles (m) : pont à z = .034, gaillard .042, château de x = -.100 à -.056 (toit à z = .086), étrave à x = +.118
Aides partagées avec jouet_ouvriers.py et les plans : taille(…) bois taillé à la lame, tourne_bois(…) bois tourné, peinture_use(…), perce(…), fil(…)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from f04_commun import *
import bmesh


# ------------------------------------------------------------------ bois taillé à la lame
def taille(nom, boite, plans=(), mat=None, r=.7, seg=2, angle=13., graine=1, parent=None, loc=(0, 0, 0), fil_=(1, 0, 0), centre=False):
    """bloc de bois taillé à la lame, en mm : boite ((x0, x1), (y0, y1), (z0, z1)), puis plans de coupe [(point, normale vers le dehors)] ; les arêtes de plus de `angle` degrés sont cassées (r). UV « uv » en mètres le long du fil ; attributs « bord », « bout », « al ». centre : origine au milieu de la boîte"""
    g = np.random.default_rng(graine); B = np.array(boite, float); C = B.mean(1) if centre else np.zeros(3); bm = bmesh.new()
    v = [bm.verts.new((B[0, i], B[1, j], B[2, k])) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([v[i] for i in f])
    for co, no in plans:
        G = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=Vector(co), plane_no=Vector(no).normalized(), clear_outer=True); E = [e for e in G["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if len(E) > 2: bmesh.ops.contextual_create(bm, geom=E)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-3); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
    vives = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0.) > math.radians(angle)]; Bv = set()
    if r and vives: Bv = set(bmesh.ops.bevel(bm, geom=vives, offset=r, offset_type="OFFSET", segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)["faces"])
    bm.normal_update(); bm.faces.index_update(); bm.verts.index_update(); fv = {q: [f for f in q.link_faces if f not in Bv] for q in bm.verts}; NN, UU, FB, FE = [], [], [], []; fi = Vector(fil_).normalized(); d = g.uniform(0, 7, 2)
    for f in bm.faces:
        n = f.normal.copy(); u = fi - n * fi.dot(n); bout = abs(fi.dot(n)); u = u.normalized() if u.length > .30 else (Vector((0, 0, 1)).cross(n) if abs(n.z) < .9 else Vector((1, 0, 0)).cross(n)).normalized(); w = n.cross(u); FB.append(1. if f in Bv else 0.); FE.append(0. if f in Bv else clamp((bout - .30) / .55))
        for l in f.loops:
            p = l.vert.co; UU.append((p.dot(u) * 1e-3 + d[0], p.dot(w) * 1e-3 + d[1] + .19 * round(3 * n.z) + .37 * round(2 * n.x))); G = fv[l.vert]
            NN.append(n if f not in Bv or not G else sum((q.normal for q in G), Vector()).normalized() if len(G) else n)
        if f in Bv and any(not fv[l.vert] for l in f.loops):              # sommets qui n'appartiennent qu'au biseau : moyenne de ses faces
            for k, l in enumerate(f.loops):
                if not fv[l.vert]: NN[len(NN) - len(f.loops) + k] = sum((q.normal for q in l.vert.link_faces), Vector()).normalized()
    for q in bm.verts: q.co = (q.co - Vector(C)) * 1e-3
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.uv_layers.new(name="uv").data.foreach_set("uv", np.array(UU, np.float32).ravel())
    for k, w in (("bord", FB), ("bout", FE)): me.attributes.new(k, "FLOAT", "FACE").data.foreach_set("value", np.array(w, np.float32))
    me.attributes.new("al", "FLOAT", "FACE").data.foreach_set("value", np.full(len(FB), g.random(), np.float32)); me.normals_split_custom_set([tuple(q) for q in NN])
    if mat: me.materials.append(mat)
    o = link(bpy.data.objects.new(nom, me)); o.location = Vector(loc) + Vector(C) * 1e-3; o.parent = parent; return o


def perce(o, trous, mat, n=28):
    """perce o de trous ronds. trous : [(centre, axe, rayon, profondeur)] en mm, dans le repère de l'objet ; mat : matière du fond"""
    bm = bmesh.new()
    for c, a, r, p in trous: M = Matrix.Translation(Vector(c) * 1e-3) @ Vector(a).to_track_quat("Z", "Y").to_matrix().to_4x4(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r * 1e-3, radius2=r * 1e-3, depth=2 * p * 1e-3, matrix=M)
    me = bpy.data.meshes.new("trous"); bm.to_mesh(me); bm.free(); me.materials.append(mat); q = link(bpy.data.objects.new("trous", me)); md = o.modifiers.new("trous", "BOOLEAN"); md.object, md.operation, md.solver = q, "DIFFERENCE", "EXACT"
    if hasattr(md, "material_mode"): md.material_mode = "TRANSFER"
    par, lo = o.parent, o.location.copy(); o.parent = None; o.location = (0, 0, 0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me2; o.parent = par; o.location = lo; bpy.data.objects.remove(q)
    vif(o, 33); w = o.modifiers.new("n", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 90; return o


# ------------------------------------------------------------------ bois tourné
def tourne_bois(nom, P, mat, n=96, parent=None, centre=(0, 0), graine=1, seg=6):
    """pièce de bois tournée (profil en mm, comme tour()) : UV le long du fil (z), attributs « bout » et « al » comme les planches"""
    o = tour(nom, P, mat, n, centre, parent=parent, seg=seg); me = o.data; g = np.random.default_rng(graine); m = len(me.vertices); v = np.empty(m * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); x, y = v[:, 0] - centre[0] * 1e-3, v[:, 1] - centre[1] * 1e-3; r = np.hypot(x, y); R = max(r.max(), 1e-4)
    idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); d = g.uniform(0, 7, 2); th = np.arctan2(y, x)[idx].reshape(-1, 4); th = np.where(th - th[:, :1] < -3, th + TAU, th); th = np.where(th - th[:, :1] > 3, th - TAU, th); me.uv_layers.new(name="uv").data.foreach_set("uv", np.stack([v[idx, 2] + d[0], th.ravel() * R * .8 + r[idx] * .5 + d[1]], 1).astype(np.float32).ravel())
    no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", no); nz = np.zeros(m); nz[idx] = np.abs(no.reshape(-1, 3)[:, 2]); attribut(o, "bout", np.clip((nz - .5) * 1.4, 0, 1)); attribut(o, "al", np.full(m, g.random())); return o


def cercles_du_tour(m, force=.55, pas=1500., prof=.00004):
    """ajoute à un bois les fins cercles laissés par la gouge (axe z de l'objet)"""
    p = principled(m); src = p.inputs["Normal"].links[0].from_socket if p.inputs["Normal"].links else None; z = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs[2]; q = N_(m, "ShaderNodeCombineXYZ", {2: z}).outputs[0]; n = noise(m, etire(m, q, (1, 1, pas)), 1., 3, .7); wire(m, bump(m, n, prof, force, src), "Normal"); return m


def attache(m):
    """la crasse et l'usure de bois_() sont tirées de la place dans le monde : ici elles suivent l'objet, sinon elles glisseraient sur un jouet qui avance"""
    t = m.node_tree; L = [k for n in t.nodes if n.type == "NEW_GEOMETRY" for k in n.outputs["Position"].links]
    if L:
        al = N_(m, "ShaderNodeObjectInfo").outputs["Random"]; d = N_(m, "ShaderNodeVectorMath", {0: N_(m, "ShaderNodeCombineXYZ", {0: al, 1: al, 2: al}).outputs[0], 1: (3.1, 5.3, 2.7)}, operation="MULTIPLY").outputs[0]; p = N_(m, "ShaderNodeVectorMath", {0: objco(m), 1: d}, operation="ADD").outputs[0]
        for q in [k.to_socket for k in L]: t.links.new(p, q)
    return m


def bois_jouet(nom, teinte, aid="okoume_veneer", taille_=.55, r=(.20, .42), vernis=.22, veine=1.9, sale=.26, usure=.34):
    """bois de jouet : poncé, passé à l'huile, patiné par les mains"""
    return bpy.data.materials.get(nom) or attache(bois_(nom, aid, taille_, teinte, r, vernis, usure, .8, sale, .16, veine))


# ------------------------------------------------------------------ peinture usée
def peinture_use(nom, coul, demi=None, bois=(.40, .215, .11), ecaille=.5, usure=.7, r=(.34, .56), ton=.10, graine=0.):
    """peinture à l'huile passée au pinceau, écaillée sur les arêtes : le bois revient. demi : demi-dimensions (mm) du bloc centré sur l'origine de l'objet (sert à trouver les arêtes) ; sinon l'attribut « bord » suffit"""
    m = material(nom, coul, .45, 0., Specular_IOR_Level=.38); co = objco(m); co = N_(m, "ShaderNodeVectorMath", {0: co, 1: (graine, .7 * graine, 1.3 * graine)}, operation="ADD").outputs[0]; a = noise(m, co, 95, 5, .66); b = noise(m, co, 430, 4, .62); c0 = noise(m, co, 28, 4, .6); po = noise(m, etire(m, co, (90, 700, 900)), 1., 3, .6)
    if demi:
        q = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs; d = [math_(m, "SUBTRACT", h * 1e-3, math_(m, "ABSOLUTE", q[i])) for i, h in enumerate(demi)]; lo, hi = math_(m, "MINIMUM", d[0], d[1]), math_(m, "MAXIMUM", d[0], d[1]); me_ = math_(m, "MAXIMUM", lo, math_(m, "MINIMUM", hi, d[2])); pr = remap(m, me_, .0052, .0003)
    else: pr = attr(m, "bord")
    s = math_(m, "ADD", math_(m, "MULTIPLY", a, .62), math_(m, "MULTIPLY", b, .38)); s = math_(m, "ADD", s, math_(m, "MULTIPLY", pr, .20 * usure)); s = math_(m, "ADD", s, math_(m, "MULTIPLY", remap(m, c0, .50, .70), .07 * ecaille)); k = remap(m, s, .665, .690); ko = remap(m, s, .630, .668)
    c = mixc(m, remap(m, c0, .30, .72), tuple(x * (1 - ton) for x in coul), tuple(min(1., x * (1 + ton)) for x in coul)); c = mixc(m, math_(m, "MULTIPLY", remap(m, a, .46, .70), .34), c, tuple(x * y for x, y in zip(coul, (.60, .50, .38)))); c = mixc(m, math_(m, "MULTIPLY", ko, .45), c, tuple(x * y for x, y in zip(coul, (.45, .34, .24))))
    w = mixc(m, remap(m, po, .3, .7), bois, tuple(.55 * x for x in bois)); wire(m, mixc(m, k, c, w), "Base Color"); wire(m, math_(m, "ADD", remap(m, a, .3, .7, *r), math_(m, "MULTIPLY", k, .22), clamp_=True), "Roughness"); n = bump(m, po, .00006, .5); n = bump(m, k, -.00016, .8, n); wire(m, bump(m, b, .00003, .5, n), "Normal"); return m


def fil(nom, P, r=.34, mat=None, parent=None, fleche=0., n=26):
    """fil de lin tendu entre les points P (mm) ; fleche : combien il pend (mm) entre deux points"""
    mat = mat or bpy.data.materials.get("fil_lin") or material("fil_lin", (.50, .385, .25), .85, 0., Specular_IOR_Level=.2, Sheen_Weight=.3); L = []
    for a, b in zip(P, P[1:]):
        t = np.linspace(0, 1, n)[:, None]; q = np.array(a, float) * (1 - t) + np.array(b, float) * t; q[:, 2] -= fleche * 4 * (t[:, 0] * (1 - t[:, 0])); L.append(q if not L else q[1:])
    return tige(nom, np.concatenate(L), r, mat, parent, 8)


def ficelle(nom, P, r=.75, mat=None, parent=None, pas=5.2, lisse=10):
    """ficelle de deux brins tordus le long de points lissés (mm)"""
    mat = mat or bpy.data.materials.get("ficelle") or _mat_ficelle(); A = affine(np.asarray(P, float), lisse); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; m = max(12, int(t[-1] / .55)); q = np.linspace(0, t[-1], m); C = np.stack([np.interp(q, t, A[:, k]) for k in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, [.11, .07, 1.]); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(T, u); O = []
    for k in (0., math.pi): a = q * TAU / pas + k; O.append(tige(nom, C + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * r * .52, r * .62, mat, parent, 8))
    return O


def _mat_ficelle():
    m = material("ficelle", (.52, .39, .24), .9, 0., Specular_IOR_Level=.15, Sheen_Weight=.35); co = objco(m); wire(m, mixc(m, noise(m, co, 900, 3, .6), (.62, .47, .30), (.36, .25, .145)), "Base Color"); return m


# ------------------------------------------------------------------ le cargo (mm)
PONT, GAIL, QUILLE = 34., 42., 0.
BORD = [(-106., 18.), (-97., 27.5), (-80., 31.), (42., 31.), (71., 26.8), (92.5, 15.8), (110., 1.0)]      # demi-contour du pont : de la poupe à l'étrave
DEVERS = [16., 9., 1.5, 9., 17., 25.]                                    # inclinaison de chaque facette vers la quille (degrés)


def _coupes(g, jeu=.0, tour_=0., facettes=True):
    """plans de coupe de la coque, les deux bords ; jeu, tour_ : petites erreurs d'une planche à l'autre (mm, degrés)"""
    P = []
    for s in (-1, 1):
        Q = [(np.array([x, s * y]), t) for (x, y), t in zip(BORD, DEVERS + [0.])]; N = []
        for (a, t), (b, _) in zip(Q, Q[1:]):
            d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * s; e = math.radians(g.normal(0, 1) * tour_); n = np.array([n[0] * math.cos(e) - n[1] * math.sin(e), n[0] * math.sin(e) + n[1] * math.cos(e)]); t_ = math.radians(t); N.append((n, t_)); P.append(((*((a + b) / 2 + n * g.normal(0, 1) * jeu), PONT), (n[0] * math.cos(t_), n[1] * math.cos(t_), -math.sin(t_))))
        if facettes:                                                    # coups de ciseau entre deux facettes, à l'étrave et aux hanches
            for i in (0, 3, 4):
                p = Q[i + 1][0]; n = N[i][0] + N[i + 1][0]; n /= np.linalg.norm(n); t_ = (N[i][1] + N[i + 1][1]) / 2; c = (.55, 0, 0, .75, .95, 0)[i] + g.uniform(-.15, .2); P.append(((*(p - n * c), PONT), (n[0] * math.cos(t_), n[1] * math.cos(t_), -math.sin(t_))))
    P.append(((-106., 0, 17.), (-.62, 0, -.52)))                         # voûte de la poupe
    P.append(((108.6, 0, PONT), (.86, 0, -.50))); return P               # étrave cassée d'un coup de lame


def bateau(mat=None, charge=True, nom="bateau"):
    e = vide(nom); g = np.random.default_rng(12); ok = mat or bois_jouet("bateau_okoume", (.52, .262, .132), taille_=.42); blond = bois_jouet("bateau_blond", (.66, .43, .255), taille_=.40, veine=1.5, sale=.20); brun = bois_jouet("bateau_brun", (.285, .118, .056), taille_=.42, veine=2.2); rouge = peinture_use("bateau_rouge", (.34, .038, .022), None, (.36, .18, .09), .6, 1.0, (.36, .60), .14); noir = bpy.data.materials.get("trou_noir") or material("trou_noir", (.018, .010, .006), .9)
    # ---- coque : trois planches collées, taillées ensemble puis à peine désaffleurées
    for i, (z0, z1, m, j) in enumerate(((0., 13.0, rouge, .10), (13.1, 24.0, brun, .24), (24.1, PONT, blond, .16))): taille("coque%d" % i, ((-112, 122), (-34, 34), (z0, z1)), _coupes(np.random.default_rng(20 + i), j, .5), m, .55, 2, graine=30 + i, parent=e)
    taille("gaillard", ((71., 124), (-34, 34), (PONT + .1, GAIL)), _coupes(np.random.default_rng(24), .15, .4), ok, .75, 2, graine=35, parent=e); taille("dunette", ((-112, -51.), (-34, 34), (PONT + .1, PONT + 4.6)), _coupes(np.random.default_rng(25), .15, .4), ok, .7, 2, graine=36, parent=e)
    # ---- château blanc cassé, un peu écaillé ; hublots percés à la mèche
    ZD = PONT + 4.7; ivoire = (.70, .625, .495); C = {}
    for k, (cx, l, w, z0, h) in {"bas": (-78., 43., 47., ZD, 17.), "haut": (-79., 34., 38., ZD + 17.1, 12.5), "pasDeCote": (-71., 21., 45., ZD + 29.7, 11.)}.items():
        o = taille("chateau_" + k, ((cx - l / 2, cx + l / 2), (-w / 2, w / 2), (z0, z0 + h)), (), peinture_use("ivoire_" + k, ivoire, (l / 2, w / 2, h / 2), ecaille=.55, usure=.62, graine=1.7 * len(k)), .9, 3, graine=40 + len(k), parent=e, centre=True); C[k] = o; T = []
        for s in (-1, 1):
            if k == "bas": T += [((x, s * w / 2, 1.2 + .3 * g.normal()), (0, s, 0), 2.25, 3.) for x in (-14.2, -4.9, 4.6, 14.)]
            if k == "haut": T += [((x, s * w / 2, .6 + .25 * g.normal()), (0, s, 0), 1.9, 3.) for x in (-9.6, .3, 9.8)]
            if k == "pasDeCote": T += [((4.6, s * w / 2, 1.0), (0, s, 0), 2.1, 3.)]
        if k == "pasDeCote": T += [((l / 2, y, 1.0 + .2 * g.normal()), (1, 0, 0), 2.35, 3.) for y in (-16.5, -8.4, .2, 8.3, 16.6)]
        if k == "bas": T += [((l / 2, y, .8), (1, 0, 0), 2.1, 3.) for y in (-13., 13.2)]
        perce(o, T, noir)
    taille("toit", ((-83.8, -58.2), (-24.6, 24.6), (ZD + 40.8, ZD + 43.3)), (), bois_jouet("bateau_fonce", (.155, .070, .034), "smoked_walnut_veneer", .5, veine=1.4), .7, 2, graine=47, parent=e)
    # ---- cheminée tournée, un peu couchée vers l'arrière, une bande rouge
    c = vide(nom + "_cheminee", (-.0905, 0, (ZD + 29.4) * 1e-3)); c.parent = e; c.rotation_euler = (0, math.radians(-7), 0); bt = bpy.data.materials.get("bois_tourne_blond") or cercles_du_tour(bois_jouet("bois_tourne_blond", (.60, .37, .205), "okoume_veneer", .5, (.20, .40), .22, 1.6, .22, .3)); bf = bpy.data.materials.get("bois_tourne_fonce") or cercles_du_tour(bois_jouet("bois_tourne_fonce", (.120, .055, .028), "smoked_walnut_veneer", .5, (.18, .40), .25, 1.4, .3, .3))
    tourne_bois("cheminee_bas", [(0, -1), (8.4, -1), (8.4, 1.4, 1.), (7.5, 3.2, 1.6), (7.1, 13.0, .4), (0, 13.0)], bt, parent=c, graine=3); tour("cheminee_bande", [(0, 12.9), (7.35, 12.9, .3), (7.35, 20.2, .3), (0, 20.2)], peinture_use("bande_rouge", (.40, .040, .024), None, (.42, .22, .11), .5, .8, graine=4.), 96, parent=c); tourne_bois("cheminee_haut", [(0, 20.1), (7.1, 20.1, .3), (7.4, 25.4, 1.), (8.3, 26.6, .7), (8.3, 29.0, .8), (5.6, 29.0, .6), (5.3, 22.), (0, 22.)], bf, parent=c, graine=4)
    # ---- laiton : mât, vergue, clous du pont
    la = laiton_vieux("laiton_bateau", patine=.40, r=(.13, .30), taille=.05); mt = tour("mat", [(0, GAIL - 3), (3.2, GAIL - 3), (3.2, GAIL + .9, .5), (1.35, GAIL + 1.8, .5), (1.15, 90., .3), (2.0, 90.4, .3), (2.35, 92.2, 1.4), (0, 93.6)], la, 40, parent=e); mt.location = (.090, 0, 0); e["mat"] = mt
    v = tige("vergue", [(90., y, 76. + .35 * math.cos(y * .3)) for y in np.linspace(-12.5, 12.5, 9)], [.55, .85, .9, .95, 1.0, .95, .9, .85, .55], la, e, 16)
    def clou(x, y, z, h=3.2, r=1.7): return tour("clou_pont", [(0, z - 1), (.8, z - 1), (.8, z + h - 1.0, .1), (r, z + h - .9, .2), (r * .86, z + h - .1, .45), (0, z + h + .15)], la, 24, (x, y), parent=e)
    for x, y, z in ((103.5, 3.4, GAIL), (103.5, -3.4, GAIL), (77.5, 17., GAIL), (77.5, -17., GAIL), (-101.5, 9., PONT + 4.6), (-101.5, -9., PONT + 4.6)): clou(x, y, z)
    # ---- étais de fil
    fil("etai", [(90., 0, 90.2), (109.6, 0, GAIL + .4)], parent=e, fleche=.4); fil("etai", [(90., 0, 89.6), (-58.8, 0, ZD + 43.6)], parent=e, fleche=4.2, n=50); clou(-59.4, 0, ZD + 43.2, 1.2, 1.2)
    # ---- chargement
    if charge:
        L = []
        def cale_(n, t, c, m, rz, gr): q = vide(nom + "_" + n, (c[0] * 1e-3, c[1] * 1e-3, c[2] * 1e-3)); q.rotation_euler = (0, 0, math.radians(rz)); q.parent = e; taille(n, ((-t[0] / 2, t[0] / 2), (-t[1] / 2, t[1] / 2), (0, t[2])), (), m, .75, 2, graine=gr, parent=q, fil_=(0, 1, 0)); L.append(q); return q
        cale_("cale_a", (15.5, 45., 17.), (-45.6, -.5, PONT + .05), bois_jouet("cale_rose", (.47, .225, .125), taille_=.3), 1.6, 51); cale_("cale_b", (13.5, 24., 12.5), (-45.2, 6.5, PONT + 17.1), bois_jouet("cale_sombre", (.20, .092, .046), "smoked_walnut_veneer", .35, veine=1.3), -5., 52); cale_("cale_c", (12.5, 14., 10.), (-45.8, -14.2, PONT + 17.1), blond, 7., 53)
        for i, q in enumerate(L): e["cale%d" % i] = q
        C = charniere(nom + "_charniere", laiton_vieux("laiton_voile", patine=.42, r=(.15, .34))); C["vide"].parent = e; t = math.radians(TAU0); C["vide"].location = (.0165, .0205, (PONT + WCH * math.sin(t) + (EP_ + JEU) * math.cos(t)) * 1e-3); C["vide"].rotation_euler = (t, 0, 0); e["charniere"], e["lame"] = C["vide"], C["mobile"]; ouvre(e, 112.)
    return e


def ouvre(e, a):
    """ouverture (degrés) de la charnière dressée sur le pont"""
    e["lame"].rotation_euler = (math.radians(180 - a), 0, 0)
