"""Plan n4 « Mika Services » : un rouleau compresseur avance vers nous sur un enrobé neuf, noir et luisant, à contre-jour ; caméra posée au ras du bitume. On lit le nom, on voit le bitume, puis l'acier remplit le cadre et recouvre l'objectif. (24 i/s, 77 images)
Mesures, rythme, caméra : n4_commun.py. Textures : n4_prep.py → lib/n4/."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
from b3d import *
import numpy as np, bmesh, n4_commun as K
S = reset(); rng = np.random.default_rng(44); N4 = os.path.join(LIB, "n4"); E_ = lambda k, d: float(os.environ.get(k, d)); Q = E_("FIN4", 1); f4 = np.float32
LIVREE = os.environ.get("LIVREE", "marine")

# ================================================================ nœuds
def node(nt, typ, inp=None, **pr):
    n = nt.nodes.new(typ)
    for k, v in pr.items(): setattr(n, k, v)
    for k, v in (inp or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def M_(nt, op, a, b=0., c=0., clamp=False): return node(nt, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
def ramp(nt, v, a, b, lo=0., hi=1.): return node(nt, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: lo, 4: hi}, clamp=True, interpolation_type="SMOOTHSTEP").outputs[0]
def mixc(nt, f, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v if k == 0 else (*v, 1)
    return n.outputs[2]
def bruit(nt, vec, scale, det=4., dist=0., rough=.5): return node(nt, "ShaderNodeTexNoise", {"Vector": vec, "Scale": scale, "Detail": det, "Distortion": dist, "Roughness": rough}).outputs[0]
def etire(nt, vec, s): return node(nt, "ShaderNodeMapping", {0: vec, "Scale": s}).outputs[0]
def image(nt, path, vec, data=True, ext="REPEAT", interp="Linear"):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return node(nt, "ShaderNodeTexImage", {0: vec}, image=im, extension=ext, interpolation=interp).outputs[0]
def relief(nt, h, dist, force=1., n=None):
    b = node(nt, "ShaderNodeBump", {"Height": h, "Distance": dist, "Strength": force})
    if n is not None: nt.links.new(n, b.inputs["Normal"])
    return b.outputs[0]
def arbre_(m): nt = m.node_tree; return nt, nt.links, principled(m)
def coord(nt, k="Object"): return node(nt, "ShaderNodeTexCoord").outputs[k]
def monde(nt): return node(nt, "ShaderNodeNewGeometry").outputs["Position"]
def sep(nt, v): return node(nt, "ShaderNodeSeparateXYZ", {0: v}).outputs

# ================================================================ matières de la machine
def peinture(name, col, rough=.33, pous=.5, seed=0., arete=True, bit=0.):
    """peinture de chantier : passée, poussiéreuse vers le bas et sur le dessus, écaillée aux arêtes, coulures"""
    m = material(name, col, rough, Coat_Weight=.25, Coat_Roughness=.22); nt, L, p = arbre_(m); o = node(nt, "ShaderNodeVectorMath", {0: monde(nt), 1: (seed, 0, seed*.7)}, operation="ADD").outputs[0]; o = coord(nt)
    n1 = bruit(nt, o, 2.3, 5); n2 = bruit(nt, o, 38., 6, 0, .62); n3 = bruit(nt, etire(nt, o, (26., 26., 1.6)), 1., 5); geo = node(nt, "ShaderNodeNewGeometry"); nz = sep(nt, geo.outputs["Normal"])[2]
    c = mixc(nt, ramp(nt, n1, .35, .7, 0, .22), col, tuple(x*.62+.02 for x in col)); c = mixc(nt, M_(nt, "MULTIPLY", ramp(nt, n3, .52, .74), .32), c, (.10, .065, .042))
    k = M_(nt, "ADD", ramp(nt, nz, .15, .9, 0, .55), ramp(nt, n1, .35, .75, 0, .40)); c = mixc(nt, M_(nt, "MULTIPLY", k, pous), c, (.27, .175, .11)); r = M_(nt, "MULTIPLY_ADD", k, .30, rough)
    if arete:
        b = node(nt, "ShaderNodeBevel", {"Radius": .007}, samples=3); d = node(nt, "ShaderNodeVectorMath", {0: b.outputs[0], 1: geo.outputs["Normal"]}, operation="DOT_PRODUCT").outputs["Value"]; a = ramp(nt, d, .985, .90)
        e = ramp(nt, M_(nt, "ADD", M_(nt, "MULTIPLY", a, .34), n2), .74, .80); c = mixc(nt, e, c, mixc(nt, ramp(nt, bruit(nt, o, 90., 2), .42, .56), (.12, .055, .028), (.20, .19, .18))); r = M_(nt, "MULTIPLY_ADD", e, .2, r)
    h, e_ = n2, .0006
    if bit:                                                                                    # projections de bitume séché, plus denses vers le bas, et rouille
        b1 = M_(nt, "ADD", bruit(nt, o, 11., 7, .4, .66), M_(nt, "MULTIPLY", ramp(nt, sep(nt, monde(nt))[2], .15, 1.35), -.16) if bit < 1 else -.07); k = ramp(nt, b1, .55-.10*bit, .60-.10*bit); g1 = ramp(nt, bruit(nt, o, 95., 3, .2), .66, .70); k = M_(nt, "MAXIMUM", k, g1); ro = ramp(nt, bruit(nt, o, 5., 6, .5, .62), .56, .72, 0, .75)
        c = mixc(nt, ro, c, (.115, .040, .016)); c = mixc(nt, k, c, (.0095, .0085, .008)); r = mixf(nt, k, M_(nt, "MULTIPLY_ADD", ro, .3, r), .46); h = M_(nt, "MULTIPLY_ADD", k, 1.6, n2); e_ = .0016
    L.new(c, p.inputs["Base Color"]); L.new(r, p.inputs["Roughness"]); L.new(relief(nt, h, e_, .6), p.inputs["Normal"]); return m
def mixf(nt, f, a, b): return M_(nt, "ADD", M_(nt, "MULTIPLY", a, M_(nt, "SUBTRACT", 1., f)), M_(nt, "MULTIPLY", b, f))
JAUNE_B = peinture("jaune_b", (.70, .27, .012), .36, .55, 5., True, .55); FLANC = peinture("flanc", (.050, .050, .052), .5, .30, 2., True, 1.)
JAUNE = peinture("jaune", (.74, .285, .012)); SOMBRE = peinture("sombre", (.030, .031, .034), .42, .45); CAOUT = material("caoutchouc", (.018, .018, .019), .62); CHROME = material("chrome", (.75, .75, .74), .10, 1.0); ACIERB = material("acier_brut", (.33, .31, .29), .38, 1.0); LAITON = material("raccord", (.62, .44, .18), .32, 1.0)
VERRE = material("verre", (1, 1, 1), .02, Transmission_Weight=1.); principled(VERRE).inputs["Thin Wall"].default_value = True
def plaque():
    """face avant du capot : texture peinte par n4_prep.py (logo réel, usure)"""
    m = material("plaque", (.5, .5, .5), .35, Coat_Weight=.35, Coat_Roughness=.16); nt, L, p = arbre_(m); q = sep(nt, coord(nt)); uv = node(nt, "ShaderNodeCombineXYZ", {0: M_(nt, "MULTIPLY_ADD", q[0], 1/2.46, .5), 1: M_(nt, "MULTIPLY_ADD", q[2], 1/.60, .5)}).outputs[0]
    L.new(image(nt, N4+"/capot_%s.png" % LIVREE, uv, False, "EXTEND"), p.inputs["Base Color"]); d = node(nt, "ShaderNodeSeparateColor", {0: image(nt, N4+"/capot_data.png", uv, True, "EXTEND")}); L.new(d.outputs[0], p.inputs["Roughness"]); L.new(d.outputs[1], p.inputs["Metallic"]); L.new(M_(nt, "MULTIPLY_ADD", d.outputs[0], .5, .02), p.inputs["Coat Roughness"])
    n = relief(nt, d.outputs[2], .0022, 1.); tole = relief(nt, bruit(nt, coord(nt), 3.2, 1.), .004, 1., n); L.new(tole, p.inputs["Normal"]); L.new(tole, p.inputs["Coat Normal"]); return m
def acier():
    """acier du cylindre : poli par la route, rayures dans le sens du roulement (reflet étiré en travers), film de bitume, eau"""
    m = material("acier", (.60, .585, .56), .22, 1.0); nt, L, p = arbre_(m); uv = coord(nt, "UV"); d = node(nt, "ShaderNodeSeparateColor", {0: image(nt, N4+"/tambour.png", uv)}); film, rug, eau = d.outputs[0], d.outputs[1], d.outputs[2]
    base = mixc(nt, ramp(nt, film, .10, .9), mixc(nt, eau, (.66, .635, .60), (.56, .55, .535)), (.030, .021, .015)); L.new(base, p.inputs["Base Color"]); L.new(ramp(nt, film, .35, .85, 1., .15), p.inputs["Metallic"]); L.new(M_(nt, "MULTIPLY", rug, E_("RUGT", 1.)), p.inputs["Roughness"])
    p.inputs["Anisotropic"].default_value = .72; L.new(node(nt, "ShaderNodeCombineXYZ", {0: 1.}).outputs[0], p.inputs["Tangent"]); h = image(nt, N4+"/tambour_h.png", uv); n = relief(nt, h, .0040, E_("RELT", .8)); onde = relief(nt, bruit(nt, coord(nt), 4., 1.), .0016, 1., n); L.new(onde, p.inputs["Normal"])
    L.new(M_(nt, "MULTIPLY", eau, .9), p.inputs["Coat Weight"]); p.inputs["Coat IOR"].default_value = 1.33; p.inputs["Coat Roughness"].default_value = .03; L.new(onde, p.inputs["Coat Normal"]); return m

# ================================================================ volumes
def lie(o, parent, loc=None, rot=None):
    o.parent = parent
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    return o
def biseau(o, w=.006, seg=3, ang=30):
    m = o.modifiers.new("biseau", "BEVEL"); m.width, m.segments, m.limit_method, m.angle_limit, m.harden_normals = w, seg, "ANGLE", math.radians(ang), True; o.data.polygons.foreach_set("use_smooth", [True]*len(o.data.polygons)); return o
def prisme(name, C, a, b, axe, mat, bev=.006, seg=3):
    """contour 2D fermé (sens direct) extrudé de a à b le long de l'axe ('x' : contour en (y, z) ; 'y' : contour en (x, z))"""
    n = len(C); f = (lambda u, v, w: (w, u, v)) if axe == "x" else (lambda u, v, w: (u, w, v)); V = [f(*c, a) for c in C]+[f(*c, b) for c in C]; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)]
    o = mesh(name, V, F, mat); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return biseau(o, bev, seg) if bev else o
def cyl(name, r, h, mat, axe="z", bev=.002, n=48, r2=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h); R = Matrix.Rotation(math.pi/2, 4, "Y") if axe == "x" else Matrix.Rotation(-math.pi/2, 4, "X") if axe == "y" else Matrix.Identity(4); bm.transform(R); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = link(bpy.data.objects.new(name, me))
    me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); return biseau(o, bev, 2) if bev else o
def tube(name, pts, r, mat, res=6):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth, c.bevel_resolution, c.resolution_u, c.use_fill_caps = r, 3, res, True; s = c.splines.new("NURBS"); s.points.add(len(pts)-1); s.order_u, s.use_endpoint_u = min(4, len(pts)), True
    for q, v in zip(s.points, pts): q.co = (*v, 1)
    c.materials.append(mat); return link(bpy.data.objects.new(name, c))
def revolution(name, P, n, mats, matk, uvk=None):
    """profil (x, r) tourné autour de x ; uvk : indice du tronçon qui porte la texture du cylindre"""
    P = np.array(P, float); t = np.arange(n)*math.tau/n; V = np.stack([np.repeat(P[:, 0], n), np.outer(P[:, 1], np.cos(t)).ravel(), np.outer(P[:, 1], np.sin(t)).ravel()], 1); k = len(P); i = np.repeat(np.arange(k-1), n); j = np.tile(np.arange(n), k-1); j2 = (j+1) % n; F = np.stack([i*n+j, i*n+j2, (i+1)*n+j2, (i+1)*n+j], 1)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); u = me.uv_layers.new(name="UVMap"); x = P[:, 0]/K.L+.5; U = np.stack([np.stack([x[i], j/n], 1), np.stack([x[i], (j+1)/n], 1), np.stack([x[i+1], (j+1)/n], 1), np.stack([x[i+1], j/n], 1)], 1); u.data.foreach_set("uv", U.astype(f4).ravel())
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(matk, np.int32)[i]); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.update(); return link(bpy.data.objects.new(name, me))

ROUL = link(bpy.data.objects.new("ROULEAU", None)); ROUL.location = (K.X0, 4, 0)
def cylindre():
    """virole de 28 mm aux arêtes arrondies, voile en retrait, moyeu et boulons ; tourne avec TAMB"""
    a, R, r = K.L/2, K.R, .013; arc = [(a-r+r*math.sin(q), R-r+r*math.cos(q)) for q in np.linspace(0, math.pi/2, 6)]
    d = [(a-.030, R), (a-r-.004, R)]+arc+[(a, R-.022), (a-.004, R-.027), (a-.012, R-.030), (a-.10, R-.034), (a-.105, .50), (a-.11, .20), (a-.03, .185), (a-.02, .17), (a-.02, .0)]
    P = [(-x, y) for x, y in d[::-1]]+[(0, R)]+d; n0 = len(d); k = [1]*(len(P)-1)
    for i in range(n0-3, n0+3): k[i] = 0
    for i in range(len(P)-1):
        if min(P[i][1], P[i+1][1]) > R-.0135: k[i] = 0
    o = revolution("tambour", P, 640, [acier(), FLANC], k); return o
TAMB = lie(cylindre(), ROUL, (0, 0, K.R))
BOUL = cyl("boulon", .015, .012, ACIERB, "y", .0015, 6); RIV = cyl("ecrou", .024, .02, ACIERB, "x", .002, 6)
def pose(src, parent, loc, rot=None): o = link(bpy.data.objects.new(src.name+"_i", src.data)); o.modifiers.new("b", "BEVEL").width = .0015; return lie(o, parent, loc, rot)
for sg in (-1, 1):
    for i in range(10): a = i*math.tau/10; pose(RIV, TAMB, (sg*(K.L/2-.095), .30*math.cos(a), .30*math.sin(a)))
# ---- bras du portique : caisson de 11 cm, large au moyeu, boulonné sous le capot
def bras(sg, P=None):
    P = P or ROUL
    arc = [(.235*math.cos(q), .70+.235*math.sin(q)) for q in np.radians(np.linspace(-205, 25, 16))]; C = [(-.30, 1.50), (-.30, 1.30)]+arc+[(.30, 1.30), (.30, 1.50)]; x0 = K.L/2+.048; lie(prisme("bras", C[::-1], sg*x0, sg*(x0+.115), "x", JAUNE_B, .010, 4), P)
    lie(cyl("moyeu", .185, .10, FLANC, "x", .012, 48), P, (sg*(x0+.155), 0, .70)); lie(cyl("chapeau", .085, .035, FLANC, "x", .008, 40), P, (sg*(x0+.215), 0, .70)); lie(cyl("graisseur", .009, .03, LAITON, "x", .002, 6), P, (sg*(x0+.240), .012, .715))
    for i in range(8): q_ = (i+.5)*math.tau/8; lie(cyl("vis", .0125, .016, ACIERB, "x", .0015, 6), P, (sg*(x0+.211), .135*math.cos(q_), .70+.135*math.sin(q_)))
    lie(cyl("moyeu_int", .15, .06, ACIERB, "x", .004, 40), P, (sg*(x0-.02), 0, .70)); lie(box("platine", (.16, .70, .035), (0, 0, 0), JAUNE, .005), P, (sg*(x0+.058), 0, 1.462))
    for y in (-.31, -.18): lie(pose(BOUL, P, (0, 0, 0)), P, (sg*(x0+.058)+(.045 if y < -.2 else -.045), -.303, 1.43-(.0 if y < -.2 else .0)))
    for k, (dx, b) in enumerate(((.012, .11), (.052, .07))): h = tube("flexible", [(sg*(x0+.03+dx), -.24, 1.46), (sg*(x0+.03+dx), -.33-b*.3, 1.40), (sg*(x0+.04+dx), -.345-b*.3, 1.20), (sg*(x0+.03+dx), -.31-b*.3, 1.00), (sg*(x0+.05+dx), -.27, .84), (sg*(x0+.10), -.20, .74)], .0125, CAOUT); lie(h, P); lie(cyl("raccord", .017, .05, LAITON, "z", .002, 6), P, (sg*(x0+.03+dx), -.262, 1.452))
for sg in (-1, 1): bras(sg)
# ---- capot : caisse jaune, face avant inclinée de 5 degrés qui porte le nom
prof = [(-.225, 1.47), (.95, 1.47), (.95, 2.115), (-.10, 2.115), (-.155, 2.095)]; lie(prisme("capot", prof, -1.215, 1.215, "x", JAUNE, .022, 5), ROUL)
PLAQ = lie(biseau(prisme("face", [(-1.23, -.30), (1.23, -.30), (1.23, .30), (-1.23, .30)], -.012, .012, "y", plaque(), 0), .007, 3), ROUL, (0, -.222, 1.785), (math.radians(-6.0), 0, 0))
for x in (-1.17, 1.17):
    for z in (-.255, 0., .255): lie(pose(BOUL, PLAQ, (x, -.018, z)), PLAQ)
lie(box("levre", (2.44, .075, .075), (0, 0, 0), SOMBRE, .010), ROUL, (0, -.262, 1.452))
for x in np.linspace(-1.12, 1.12, 9): pose(BOUL, ROUL, (x+rng.normal(0, .002), -.304, 1.455))
def chevrons():
    """bandes de sécurité jaunes et noires, usées, aux deux bouts de la lèvre"""
    m = material("chevrons", (.5, .5, .5), .42, Coat_Weight=.2); nt, L, p = arbre_(m); o = coord(nt); q = sep(nt, o); k = M_(nt, "GREATER_THAN", M_(nt, "FRACT", M_(nt, "MULTIPLY", M_(nt, "ADD", q[0], q[2]), 7.6)), .5); u = ramp(nt, bruit(nt, o, 46., 6, 0, .62), .56, .64); c = mixc(nt, k, (.022, .022, .023), (.66, .36, .015)); c = mixc(nt, M_(nt, "MULTIPLY", u, .85), c, (.10, .075, .055)); L.new(mixc(nt, ramp(nt, bruit(nt, o, 5., 4), .35, .75, 0, .55), c, (.20, .135, .09)), p.inputs["Base Color"]); return m
CHEV = chevrons()
for sg in (-1, 1): lie(box("bande", (.50, .006, .062), (0, 0, 0), CHEV, .001), ROUL, (sg*.955, -.3005, 1.452))
for sg in (-1, 1):                                                     # ouïes d'aération et loquets de part et d'autre du nom
    for i in range(5): lie(box("ouie", (.21, .010, .011), (0, 0, 0), CAOUT, .003), PLAQ, (sg*.955, -.0135, -.205+i*.026))
    lie(box("loquet", (.030, .018, .085), (0, 0, 0), ACIERB, .005), PLAQ, (sg*.735, -.020, -.215))
# ---- phares : boîtier, parabole, verre strié, diodes
LUEUR = bpy.data.materials.new("diode"); LUEUR.cycles.emission_sampling = "NONE"; LUEUR.use_nodes = True; nt = LUEUR.node_tree; nt.nodes.clear(); e = node(nt, "ShaderNodeEmission", {"Color": (1, .86, .66, 1), "Strength": E_("PHARE", 26)}); nt.links.new(e.outputs[0], node(nt, "ShaderNodeOutputMaterial").inputs[0])
for sg in (-1, 1):
    ph = link(bpy.data.objects.new("phare", None)); lie(ph, PLAQ, (sg*.955, -.02, .02)); lie(box("boitier", (.27, .075, .165), (0, 0, 0), SOMBRE, .018, 4), ph, (0, -.02, 0)); lie(box("cadre", (.235, .02, .130), (0, 0, 0), CAOUT, .010, 3), ph, (0, -.056, 0))
    for x in (-.056, .056):
        P = [(0., .010), (.004, .024), (.014, .040), (.026, .048)]; me = revolution("parabole", [(-.030-z, r) for z, r in P], 40, [CHROME], [0]*3); me.rotation_euler = (0, 0, math.radians(90)); lie(me, ph, (x, -.034+.026, 0), (0, 0, math.radians(90))); lie(cyl("diode", .013, .006, LUEUR, "y", 0, 16), ph, (x, -.044, 0)); lie(cyl("glace", .050, .004, VERRE, "y", .001, 40), ph, (x, -.0675, 0))
# ---- deux rampes à diodes sous la lèvre du capot (éclairage de travail) : elles mouillent de lumière l'acier et les grains devant le cylindre
def spot(loc, cible, W, ang, parent, col=(1, .83, .62), r=.035):
    l = bpy.data.lights.new("rampe_diodes", "SPOT"); l.energy, l.spot_size, l.spot_blend, l.color, l.shadow_soft_size = W, math.radians(ang), .8, col, r; o = link(bpy.data.objects.new("rampe_diodes", l)); o.parent = parent; o.location = loc; o.rotation_euler = (Vector(cible)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
for sg in (-1, 1):
    b_ = link(bpy.data.objects.new("rampe_b", None)); lie(b_, ROUL, (sg*.93, -.445, 1.442), (math.radians(-38), 0, 0)); lie(box("corps_d", (.36, .045, .06), (0, 0, 0), SOMBRE, .010, 3), b_)
    for i in range(6): lie(cyl("diode_r", .0165, .006, LUEUR, "y", 0, 16), b_, (-.135+i*.054, -.0245, 0))
    lie(box("bride", (.05, .14, .012), (0, 0, 0), SOMBRE, .003), ROUL, (sg*.93, -.385, 1.470)); SP = spot((sg*.93, -.50, 1.41), (sg*.45, -2.6, 0), E_("DIODE", 70), 110, ROUL)
# ---- deux petits feux sous la lèvre, tournés vers l'acier : lumière rasante qui fait briller l'eau
for x in (-.80, .84): lie(cyl("feu_acier", .028, .05, SOMBRE, "z", .004, 20), ROUL, (x, -.62, 1.385), (math.radians(-28), 0, 0)); spot((x, -.635, 1.345), (x+.06, -.56, .30), E_("WEAU", 13), 80, ROUL, (1, .91, .78), .022)
# ---- rampe d'arrosage et racleur
lie(tube("rampe", [(-1.03, -.43, 1.395), (-.3, -.43, 1.392), (.3, -.43, 1.396), (1.03, -.43, 1.395)], .016, ACIERB), ROUL)
for x in (-1.0, -.34, .33, 1.0): lie(box("patte", (.035, .20, .008), (0, 0, 0), SOMBRE, .002), ROUL, (x, -.345, 1.412), (math.radians(4), 0, 0))
for x in np.linspace(-.92, .92, 8): lie(cyl("buse", .012, .045, LAITON, "z", .002, 6), ROUL, (x+rng.normal(0, .004), -.425, 1.372), (math.radians(-28), 0, 0)); lie(tube("goutte_flex", [(x+.05, -.44, 1.40), (x+.03, -.47, 1.375), (x+.01, -.45, 1.36)], .005, CAOUT), ROUL)
an = math.radians(47); yc, zc = -(K.R+.002)*math.cos(an), K.R+(K.R+.002)*math.sin(an)
lie(box("lame", (2.06, .075, .009), (0, 0, 0), CAOUT, .002), ROUL, (0, yc-.036, zc+.018), (math.radians(-24), 0, 0)); lie(box("porte_lame", (2.12, .050, .016), (0, 0, 0), JAUNE, .004), ROUL, (0, yc-.062, zc+.036), (math.radians(-24), 0, 0))
for sg in (-1, 1): lie(box("biellette", (.014, .040, .24), (0, 0, 0), SOMBRE, .004), ROUL, (sg*1.075, -.43, 1.335), (math.radians(-38), 0, 0))
for x in np.linspace(-.98, .98, 7): pose(BOUL, ROUL, (x+rng.normal(0, .003), yc-.082, zc+.050), (math.radians(66), 0, 0))
# ---- dessus : mains courantes, anneaux, réservoir, cabine (toit, montants, pare-brise), rétroviseurs, gyrophare
for sg in (-1, 1): lie(tube("main_courante", [(sg*1.10, -.05, 2.10), (sg*1.10, -.05, 2.33), (sg*1.10, .02, 2.37), (sg*1.10, .55, 2.37), (sg*1.10, .62, 2.33), (sg*1.10, .62, 2.10)], .016, SOMBRE, 10), ROUL); lie(cyl("bouchon", .06, .05, CAOUT, "z", .008, 24), ROUL, (sg*.55, .25, 2.135))
CAB = link(bpy.data.objects.new("CABINE", None)); lie(CAB, ROUL, (0, 1.30, 0))
lie(box("toit", (1.66, 1.75, .13), (0, 0, 0), JAUNE, .045, 5), CAB, (0, .62, 3.02)); lie(box("casquette", (1.50, .22, .06), (0, 0, 0), SOMBRE, .02, 3), CAB, (0, -.30, 2.955))
for x in (-.74, .74):
    for y, d in ((-.12, .10), (1.42, 0)): lie(prisme("montant", [(x-.045, 1.95), (x+.045, 1.95), (x+.040, 2.98), (x-.040, 2.98)], y-.045, y+.045, "y", SOMBRE, .012), CAB)
lie(box("pare_brise", (1.40, .008, 1.0), (0, 0, 0), VERRE, 0), CAB, (0, -.12, 2.46)); lie(box("tableau", (1.1, .35, .35), (0, 0, 0), SOMBRE, .03), CAB, (0, .15, 2.05))
for x in (-.55, -.27, .27, .55): lie(box("projecteur", (.15, .08, .10), (0, 0, 0), SOMBRE, .012), CAB, (x, -.290, 3.045), (math.radians(8), 0, 0)); lie(box("glace_p", (.125, .006, .075), (0, 0, 0), CHROME, .004), CAB, (x, -.332, 3.039), (math.radians(8), 0, 0))
GYRO = bpy.data.materials.new("gyro"); GYRO.cycles.emission_sampling = "NONE"; GYRO.use_nodes = True; nt = GYRO.node_tree; nt.nodes.clear(); GY = node(nt, "ShaderNodeEmission", {"Color": (1, .27, .012, 1), "Strength": 2.}); nt.links.new(GY.outputs[0], node(nt, "ShaderNodeOutputMaterial").inputs[0]); lie(cyl("gyrophare", .055, .13, GYRO, "z", .02, 24, .045), CAB, (-.62, .1, 3.16)); lie(cyl("gyro_pied", .062, .05, CAOUT, "z", .006, 24), CAB, (-.62, .1, 3.09))
for sg in (-1, 1): lie(tube("bras_retro", [(sg*.78, -.16, 2.90), (sg*.95, -.24, 2.93), (sg*1.10, -.30, 2.90), (sg*1.12, -.30, 2.70)], .012, SOMBRE, 8), CAB); lie(box("retro", (.19, .05, .33), (0, 0, 0), CAOUT, .02, 4), CAB, (sg*1.12, -.31, 2.62), (0, 0, math.radians(sg*-14)))
# ---- arrière simplifié, dans l'ombre : châssis, second cylindre
lie(box("chassis", (1.7, 2.6, .55), (0, 0, 0), FLANC, .03), ROUL, (0, 2.0, 1.45)); 
# second cylindre : le même que le premier (virole, voile en retrait, écrous, acier), avec ses bras et le capot arrière
AR = link(bpy.data.objects.new("ARRIERE", None)); lie(AR, ROUL, (0, 3.45, 0), (0, 0, math.pi)); TAMB2 = lie(link(bpy.data.objects.new("tambour2", TAMB.data)), ROUL, (0, 3.45, K.R))
for sg in (-1, 1):
    bras(sg, AR)
    for i in range(10): a = i*math.tau/10; pose(RIV, TAMB2, (sg*(K.L/2-.095), .30*math.cos(a), .30*math.sin(a)))
lie(box("capot_ar", (2.40, 1.25, .62), (0, 0, 0), JAUNE, .03), ROUL, (0, 3.55, 1.79)); lie(box("levre_ar", (2.44, 1.30, .08), (0, 0, 0), SOMBRE, .01), ROUL, (0, 3.55, 1.45))
# ---- feux de bord : les vrais rouleaux en portent un de chaque côté pour que le conducteur voie l'arête du cylindre ; ils éclairent le flanc, plein, boulonné, taché de bitume
for sg in (-1, 1): lie(box("feu_bord", (.075, .11, .075), (0, 0, 0), SOMBRE, .012, 3), ROUL, (sg*1.29, -.36, 1.50), (math.radians(-20), 0, 0)); spot((sg*1.31, -.40, 1.44), (sg*.95, -.02, .30), E_("WBORD", 16), 75, ROUL, (1, .90, .74), .025)
BOUL.location = RIV.location = (0, 0, -30)

# ================================================================ sol
def fnoise(x, y, f, seed, o=4):
    s = 0; t = 0
    for k in range(o):
        a, b = x*f*2**k, y*f*2**k; i, j = np.floor(a).astype(np.int64), np.floor(b).astype(np.int64); u, v = a-i, b-j; u, v = u*u*(3-2*u), v*v*(3-2*v); h = lambda p, q: (np.sin(p*127.1+q*311.7+(seed+k)*74.7)*43758.5453) % 1.
        s = s+.5**k*((h(i, j)*(1-u)+h(i+1, j)*u)*(1-v)+(h(i, j+1)*(1-u)+h(i+1, j+1)*u)*v); t += .5**k
    return s/t-.5
def grille(name, xs, ys, fz, mat):
    X, Y = np.meshgrid(xs, ys); Z = fz(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(f4); w = len(xs); i = (np.arange(len(ys)-1)[:, None]*w+np.arange(w-1)[None]).ravel(); F = np.stack([i, i+1, i+1+w, i+w], 1).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(4*len(F)); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, 4*len(F), 4)); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.materials.append(mat); me.update(calc_edges=True); return link(bpy.data.objects.new(name, me))
def progr(a, b, d0, d1): n = max(2, int(math.log(1+(b-a)*(d1/d0-1)/ (b-a+1e-9)*1.0)*0+2*(b-a)/(d0+d1))); t = np.linspace(0, 1, n); q = d1/d0; return a+(b-a)*((q**t-1)/(q-1) if abs(q-1) > 1e-6 else t)
XG, XD, NIV = -.94, 1.13, .008                                        # joint avec la voie déjà compactée, bord libre du tapis, épaisseur encore à compacter
def bord_d(y): return XD+.030*fnoise(y*0+3.3, y, 2.2, 5, 3)*2
def bord_g(y): return XG+.018*fnoise(y*0+1.7, y, 3.1, 8, 3)*2
def z_tapis(X, Y, fin=True):
    d = X-bord_d(Y); g = bord_g(Y)-X; z = NIV+.0050*fnoise(X, Y, 3.0, 1, 3)+(.0095*fnoise(X, Y, 42., 2, 2)+.0060*fnoise(X, Y, 120., 3, 2) if fin else 0); t = np.clip(d/.075, 0, 1); z = z*(1-t)+(-.052+.010*fnoise(X, Y, 30., 7, 2))*t; u = np.clip((g+.012)/.028, 0, 1); return z*(1-u)+(-.004)*u
def reflet_vapeur(m, k=1.):
    """l'acier reflète la vapeur claire au-dessus de l'enrobé (la vapeur elle-même est faite à la finition) : lueur vue seulement par les rayons réfléchis, plus forte avec la distance"""
    nt, L, p = arbre_(m); lp = node(nt, "ShaderNodeLightPath"); o = monde(nt); a = M_(nt, "MULTIPLY", lp.outputs["Is Glossy Ray"], ramp(nt, lp.outputs["Ray Length"], .10, 1.7)); n = ramp(nt, bruit(nt, etire(nt, o, (1., 1.6, 1.)), 1.7, 3.), .30, .72, .35, 1.45); L.new(M_(nt, "MULTIPLY", M_(nt, "MULTIPLY", a, n), k*E_("VREF", .022)), p.inputs["Emission Strength"]); p.inputs["Emission Color"].default_value = (.80, .90, 1., 1); m.cycles.emission_sampling = "NONE"; return m
def bitume():
    """film de bitume chaud : noir brun, brillant, gras"""
    m = material("bitume", (.0085, .0078, .0074), .30, Specular_IOR_Level=.42, Coat_Weight=.0); nt, L, p = arbre_(m); o = monde(nt); r = node(nt, "ShaderNodeObjectInfo").outputs["Random"]; n = bruit(nt, o, 260., 3.); g = bruit(nt, o, 7., 3.)
    L.new(mixc(nt, ramp(nt, r, .955, .985), mixc(nt, r, (.0075, .0068, .0064), (.017, .0145, .0125)), (.070, .058, .046)), p.inputs["Base Color"]); L.new(M_(nt, "ADD", ramp(nt, g, .32, .68, .25, .36), M_(nt, "MULTIPLY", r, .10)), p.inputs["Roughness"]); L.new(relief(nt, n, .0007, .8), p.inputs["Normal"]); return m
BITUME = reflet_vapeur(bitume())
def mastic():
    m = material("mastic", (.0060, .0056, .0054), .45, Specular_IOR_Level=.13); nt, L, p = arbre_(m); o = monde(nt); n = bruit(nt, o, 270., 2., 0, .65); L.new(relief(nt, n, .0045, .9), p.inputs["Normal"]); L.new(ramp(nt, bruit(nt, o, 9., 4.), .3, .7, .22, .42), p.inputs["Roughness"]); return m
def compacte():
    """voie déjà compactée : fermée, fine, humide par plaques"""
    m = material("compacte", (.016, .0155, .015), .4); nt, L, p = arbre_(m); o = monde(nt); F = tex_files("asphalt_02"); uv = etire(nt, o, (1/1.6,)*3); d = image(nt, F["disp"], uv); c = image(nt, F["diff"], uv, False); v = bruit(nt, o, 150., 1.)
    eau = ramp(nt, M_(nt, "ADD", bruit(nt, etire(nt, o, (1.6, .35, 1.)), 1., 5.), M_(nt, "MULTIPLY", bruit(nt, o, 14., 3.), .16)), E_("EAU0", .50), E_("EAU1", .70)); L.new(mixc(nt, 1., mixc(nt, .35, (.03, .029, .028), c), (.42, .41, .40), "MULTIPLY"), p.inputs["Base Color"]); L.new(ramp(nt, eau, 0, 1, .40, .075), p.inputs["Roughness"])
    L.new(relief(nt, M_(nt, "MULTIPLY_ADD", d, .3, v), .0030, ramp(nt, eau, 0, 1, .55, .10), relief(nt, bruit(nt, o, 2.6, 2.), .004, 1.)), p.inputs["Normal"]); return m
MAST = reflet_vapeur(mastic()); xs = np.linspace(XG-.03, XD+.12, int(460*Q)); ys = np.r_[progr(-.9, .1, .010, .0040), progr(.1, 3.2, .0042, .012)[1:], progr(3.2, 9., .012, .09)[1:], progr(9., 70, .10, 2.)[1:]]; grille("tapis", xs, ys, z_tapis, MAST); grille("tapis_av", np.linspace(XG-.03, XD+.12, 40), np.linspace(-2.6, -.89, 60), lambda X, Y: z_tapis(X, Y, False), MAST)
VOIE = reflet_vapeur(compacte(), .8); grille("voie", np.linspace(-4.75, XG+.01, 160), np.r_[np.linspace(-3.2, -1.5, 20), progr(-1.45, 9, .02, .10), progr(9.1, 170, .12, 4.)], lambda X, Y: .0022*fnoise(X, Y, 1.1, 21, 3)-.0005, VOIE); grille("voie_loin", np.linspace(XG, XD+.05, 8), np.linspace(9.5, 170, 60), lambda X, Y: X*0+.001, VOIE)
# ---- latérite des accotements
LATE = pbr("laterite", "red_laterite_soil_stones", 2.0, coords="Object", normal=1.2, bump=.012, rough=(.08, .92), tint=(.84, .98, .82))
def z_dr(X, Y): return -.052+.030*fnoise(X, Y, 1.3, 31, 4)*np.clip((X-1.1)/.5, .1, 1)+.012*fnoise(X, Y, 14., 32, 3)+np.clip((X-3.2)/6, 0, 1)**1.5*1.1+.5*np.clip((X-9)/14, 0, 2)
def z_ga(X, Y): return -.05+.035*fnoise(X, Y, .9, 33, 4)+.010*fnoise(X, Y, 11., 34, 3)-.10*np.clip((-X-4.8)/1.2, 0, 1)+.25*np.clip((-X-7)/10, 0, 2)
grille("acc_d", np.r_[progr(XD+.03, 4, .008, .05), progr(4.05, 30, .08, 1.2)], np.r_[np.linspace(-40, -1, 60), progr(-.95, 9, .015, .07), progr(9.1, 150, .1, 4)], z_dr, LATE); grille("acc_g", np.r_[-progr(4.70, 9, .04, .12)[::1], ][::-1], np.r_[np.linspace(-40, 1.8, 60), progr(1.9, 14, .03, .12), progr(14.2, 150, .15, 4)], z_ga, LATE)
grille("piste_av", np.linspace(-9., 3., 120), np.linspace(-140, -2.5, 260), lambda X, Y: -.045+.035*fnoise(X, Y, 1.1, 35, 4), LATE)
TERRE = material("sous_bois", (.030, .030, .013), 1.); grille("fond_g", np.linspace(-160, -8.9, 80), np.linspace(-120, 260, 120), lambda X, Y: z_ga(X, Y)-.02, TERRE); grille("fond_d", np.linspace(29, 160, 60), np.linspace(-120, 260, 120), lambda X, Y: z_dr(X, Y)-.05, TERRE)

# ================================================================ granulats : pierres concassées à arêtes adoucies par le bitume
def pierre(name, mat, k=13, sub=1):
    d = rng.normal(size=(k, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d *= np.array([1.12, .92, .78])*(1+.10*rng.normal(size=(k, 1))); bm = bmesh.new()
    for v in d: bm.verts.new(v)
    r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(14), verts=bm.verts, edges=bm.edges)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.13, segments=2, profile=.6, affect="EDGES", clamp_overlap=True); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); me.materials.append(mat); return bpy.data.objects.new(name, me)
def semer(name, n, y0, y1, dmin, dmax, enf, x0=None, x1=None, mat=BITUME, zf=z_tapis, champ=True, types=9):
    """grains semés dans le champ de l'appareil ; dmin, dmax : diamètres (m) ; enf : enfoncement moyen, en rayons"""
    x = rng.uniform(XG+.004 if x0 is None else x0, XD+.075 if x1 is None else x1, n); y = np.sqrt(rng.random(n)*((y1+.5)**2-(y0+.5)**2)+(y0+.5)**2)-.5 if champ else rng.uniform(y0, y1, n); ok = np.abs(x+.55) < (y+.80)*1.55+.15; x, y = x[ok], y[ok]; n = len(x)
    d = dmin*(dmax/dmin)**(rng.random(n)**1.5); r = d/2; z = zf(x, y)+r*(.35-enf+.45*rng.normal(0, .55, n)).clip(-.75, 1.0); scatter(name, [pierre(name+"p%d" % i, mat, int(rng.integers(11, 17))) for i in range(types)], np.stack([x, y, z], 1), rng.uniform(0, math.tau, (n, 3)), np.stack([r*rng.uniform(.85, 1.2, n), r*rng.uniform(.85, 1.2, n), r*rng.uniform(.7, 1.05, n)], 1)); return n
ng = semer("grain_a", int(66000*Q), -.42, 1.5, .0042, .0145, .42)+semer("grain_b", int(56000*Q), 1.4, 3.4, .0055, .0145, .45)+semer("grain_c", int(17000*Q), 3.3, 7.5, .010, .019, .5)
ng += semer("grain_joint", int(16000*Q), -.42, 6., .004, .013, .25, XG-.030, XG+.045)
ng += semer("grain_libre", int(900*Q), -.25, 3.5, .006, .0165, -.55)                                                        # grains posés dessus, que le cylindre va écraser
st_ = rng.bit_generator.state; ng += semer("grain_libre2", int(5200*Q), .15, 6.5, .007, .0165, -.55); rng.bit_generator.state = st_           # et davantage de grains qui dépassent : ils mordent la ligne de contact des cylindres
ng += semer("grain_voie", int(1500*Q), .4, 6., .003, .011, -.35, XG-.45, XG+.01, zf=lambda x, y: x*0, champ=True)+semer("grain_voie2", int(50*Q), .8, 9., .003, .010, -.35, -4.5, XG-.3, zf=lambda x, y: x*0)
CAIL = material("caillou", (.20, .095, .055), .85); nt, L, p = arbre_(CAIL); L.new(mixc(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"], (.13, .050, .028), (.34, .20, .13)), p.inputs["Base Color"])
ng += semer("cailloux", int(5200*Q), .6, 9., .006, .030, -.1, XD+.09, 5.5, CAIL, z_dr)+semer("bitume_tombe", int(900*Q), .5, 6., .005, .014, -.3, XD+.05, XD+.55, BITUME, z_dr)+semer("cailloux_g", int(2600*Q), 4., 16., .010, .045, -.1, -9, -4.7, CAIL, z_ga)
print("INFO grains", ng)

# ================================================================ végétation
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def feuille(name, c1, c2, glow=.5, rough=.5):
    m = material(name, c1, rough, Specular_IOR_Level=.35, Subsurface_Weight=glow); nt, L, p = arbre_(m); p.inputs["Thin Wall"].default_value = True; a = M_(nt, "MULTIPLY", node(nt, "ShaderNodeObjectInfo").outputs["Random"], .5); L.new(mixc(nt, M_(nt, "MULTIPLY_ADD", node(nt, "ShaderNodeNewGeometry").outputs["Random Per Island"], .5, a), c1, c2), p.inputs["Base Color"]); return m
VERT = [feuille("feuille%d" % i, a, b) for i, (a, b) in enumerate([((.022, .052, .012), (.075, .125, .024)), ((.034, .066, .014), (.120, .150, .030)), ((.016, .040, .015), (.045, .090, .026)), ((.055, .078, .018), (.170, .165, .040))])]
BOIS = material("ecorce", (.070, .057, .045), .95)
def barre(a, b, r, r2=None, n=5):
    a, b = np.array(a, float), np.array(b, float); d = unit(b-a); u = unit(np.cross(d, [.31, .9, .22] if abs(d[2]) > .5 else [0, 0, 1])); v = np.cross(d, u); t = np.arange(n)*math.tau/n; o = np.cos(t)[:, None]*u+np.sin(t)[:, None]*v; r2 = r if r2 is None else r2; j = np.roll(np.arange(n), -1); return np.stack([a+o*r, a+o[j]*r, b+o[j]*r2, b+o*r2], 1)
def melange(name, F, mat, B): o = quads(name, np.concatenate([F, B]), mat); o.data.materials.append(BOIS); o.data.polygons.foreach_set("material_index", np.r_[np.zeros(len(F)), np.ones(len(B))].astype(np.int32)); return o
def arbre(name, R, H, n, s, mat, plat=.8, lobes=(10, 15), vide=.05):
    k = rng.integers(*lobes); g = np.arange(k)*2.39996+rng.random()*6; r0 = R*.80*np.sqrt((np.arange(k)+.3)/k); c = np.c_[r0*np.cos(g), r0*np.sin(g), H*(.96-.07*rng.random(k))-R*plat*.5-(r0/R)**2*R*plat*(.5+.6*rng.random(k))]; ra = R*(.27+.19*rng.random(k))*(1.15-.35*r0/R); nt = 30; i = np.repeat(np.arange(k), nt); d = unit(rng.normal(size=(k*nt, 3))); d[:, 2] = np.where(d[:, 2] < -.3, -d[:, 2], d[:, 2]); q = c[i]+d*ra[i][:, None]*np.array([1, 1, plat+.1])*(.84+.26*rng.random(k*nt))[:, None]; tr = ra[i]*(.21+.18*rng.random(k*nt)); ok = rng.random(k*nt) > vide; q, tr, d = q[ok], tr[ok], d[ok]
    j = rng.integers(0, len(q), n); e = unit(rng.normal(size=(n, 3))+.9*d[j]); P = q[j]+e*tr[j][:, None]*(.45+.65*rng.random(n)**.6)[:, None]; nn = unit(.6*e+np.array([0, 0, .7])+rng.normal(0, .5, (n, 3))); t = unit(np.cross(nn, rng.normal(size=(n, 3)))); b = np.cross(nn, t); u = s*(.55+.9*rng.random(n))[:, None]; F = np.stack([P-t*u, P+b*u*.55-nn*u*.1, P+t*u-nn*u*.2, P-b*u*.55-nn*u*.1], 1)
    B = [barre((0, 0, -1.5), (.1, .1, H*.55), R*.050, R*.032, 7)]+[barre((.1, .1, H*rng.uniform(.3, .55)), v, R*.024, R*.007, 4) for v in c]; return melange(name, F, mat, np.concatenate(B))
def palmier(name, H, n=26):
    haut = np.array([rng.normal(0, .06*H), rng.normal(0, .06*H), H]); T = [(np.array([0, 0, -1.]), .26), (haut*[.2, .2, .4], .19), (haut*[.55, .55, .75], .17), (haut, .15)]; B = [barre(a[0], b[0], a[1], b[1], 8) for a, b in zip(T[:-1], T[1:])]; F = []
    for k in range(n):
        a = k*2.39996+rng.normal(0, .12); el = rng.uniform(-.55, 1.25); Lg = rng.uniform(3.6, 5.0); h = np.array([math.cos(a), math.sin(a), 0]); m = 46; t = np.linspace(.04, 1, m); P = haut+h*(t*Lg*math.cos(el*.7))[:, None]*.95+np.array([0, 0, 1.])*(math.sin(el)*t*Lg*.9-(1.7+1.0*rng.random())*t**2*Lg*.42)[:, None]; D = unit(np.gradient(P, axis=0)); c = unit(np.cross(D, [0, 0, 1.])); B += [barre(P[i], P[i+3], .022*(1-t[i])+.006, .022*(1-t[i+3])+.006, 3) for i in range(0, m-3, 3)]
        w = .92*np.sin(math.pi*np.minimum(1, .14+.86*t))**.6
        for sg in (-1, 1): q = P+c*sg*(w*.62)[:, None]+D*(w*.50)[:, None]-np.array([0, 0, 1.])*(w*rng.uniform(.25, .75, m))[:, None]; mi = (P+q)/2+np.array([0, 0, .05]); e = D*.040; F += [np.stack([P-e, P+e, mi+e*1.1, mi-e*1.1], 1), np.stack([mi-e*1.1, mi+e*1.1, q+e*.25, q-e*.25], 1)]
    return melange(name, np.concatenate(F), VERT[1], np.concatenate(B))
GR = [arbre("ar%d" % i, R, H, int(n*Q), s/Q**.5, VERT[g], p, l, v) for i, (R, H, n, s, g, p, l, v) in enumerate([(6.4, 15, 52000, .15, 0, .95, (12, 17), .04), (7.8, 18, 62000, .16, 2, .8, (14, 20), .06), (5.2, 12.5, 42000, .13, 1, 1.1, (10, 14), .03), (7.0, 16, 52000, .15, 3, .85, (12, 17), .08), (8.6, 21, 64000, .17, 0, .7, (16, 22), .07)])]
BU = [arbre("bu%d" % i, 1.7, 2.7, int(9000*Q), .085/Q**.5, VERT[g], .95, (6, 9), .0) for i, g in enumerate((0, 1, 2, 3))]; PA = [palmier("pa%d" % i, h) for i, h in enumerate((9.5, 12., 7.5))]
def az(d, a): return d*math.sin(math.radians(a)), d*math.cos(math.radians(a))
def planter(name, objs, L_, zf, smin=.85, smax=1.15):
    P = np.array([[*az(d, a), 0] for d, a, *_ in L_]); P[:, 2] = np.where(P[:, 0] > 0, z_dr(P[:, 0], P[:, 1]), z_ga(P[:, 0], P[:, 1])); s = np.array([q[2] if len(q) > 2 else rng.uniform(smin, smax) for q in L_]); pk = np.array([q[3] if len(q) > 3 else rng.integers(len(objs)) for q in L_]); scatter(name, objs, P, None, s, pk)
# rangées : à gauche une trouée laisse passer le soleil au-dessus de la canopée lointaine ; à droite la forêt borde la route
gauche = [(27, -47.5, 1.0, 2), (36, -52, 1.1, 1), (24, -58, .9, 3)]+[(rng.uniform(40, 62), a, rng.uniform(.62, .85)) for a in np.arange(-31, -20, 3.3)]+[(rng.uniform(62, 95), a, rng.uniform(.70, .95)) for a in np.arange(-34, -9, 2.6)]+[(rng.uniform(105, 150), a, rng.uniform(.9, 1.15)) for a in np.arange(-58, -4, 2.4)]
droite = [(rng.uniform(19, 27), a, rng.uniform(.75, 1.0)) for a in (49, 58)]+[(rng.uniform(30, 44), a, rng.uniform(.9, 1.15)) for a in np.arange(17.5, 60, 5.)]+[(rng.uniform(50, 85), a, rng.uniform(.9, 1.2)) for a in np.arange(9, 40, 3.2)]+[(rng.uniform(100, 150), a, 1.1) for a in np.arange(3, 30, 3.)]
planter("arbres_g", [o for o in GR], gauche, z_ga); planter("arbres_d", [o.copy() for o in GR], droite, z_dr); planter("palmiers", PA, [(37, -20.5, 1., 1), (44, -16.0, .9, 0), (24, 24.5, 1.0, 0), (29, 21.0, 1.05, 1), (52, -33.0, .85, 2), (19, 52, .8, 2)], None)
br = [(rng.uniform(11, 24), rng.uniform(20, 60), rng.uniform(.5, 1.3)) for _ in range(46)]+[(rng.uniform(17, 60), rng.uniform(-60, -18), rng.uniform(.4, .95)) for _ in range(90)]; planter("brousse", BU, [q for q in br if (az(q[0], q[1])[0] > 5.2 or az(q[0], q[1])[0] < -8.5)], None)
lis = [(rng.uniform(70, 125), a, rng.uniform(2.6, 4.4)) for a in np.arange(-64, 66, 1.15)]+[(rng.uniform(30, 48), a, rng.uniform(1.3, 2.2)) for a in np.arange(11, 62, 2.6)]; planter("lisiere", [o.copy() for o in BU], lis, None)
derriere = [(rng.uniform(22, 34), a, rng.uniform(.7, 1.0)) for a in list(np.arange(118, 160, 9))+list(np.arange(-160, -115, 9))]+[(rng.uniform(48, 85), a, rng.uniform(.9, 1.2)) for a in list(np.arange(75, 173, 6))+list(np.arange(-173, -70, 6))]+[(rng.uniform(120, 160), a, 1.0) for a in np.arange(172, 189, 3.5)]; planter("arbres_av", [o.copy() for o in GR[:3]], derriere, None)      # derrière l'appareil : l'horizon que reflète l'acier
def herbe(name, n, fx, y0, y1, zf, h=(.12, .42)):
    y = y0+(y1-y0)*rng.random(n)**1.6; x = fx(n); k = fnoise(x, y, .55, 61, 3)+.5+.25*rng.normal(size=n)*.4 > .42; x, y = x[k], y[k]; n = len(x); z = zf(x, y)-.01; a = rng.random(n)*math.tau; t = np.stack([np.cos(a), np.sin(a), 0*a], 1); w = rng.uniform(.0022, .0055, n)[:, None]*(1+y[:, None]*.05); H = rng.uniform(*h, n)[:, None]*(.6+.8*(fnoise(x, y, 1.7, 62, 2)+.5))[:, None]; inc = rng.normal(0, .30, (n, 3))*[1, 1, 0]; P = np.stack([x, y, z], 1); up = np.array([0, 0, 1.]); m = P+(up*.62+inc*.35)*H; q = P+(up*.95+inc*1.15)*H
    return link(quads(name, np.concatenate([np.stack([P-t*w, P+t*w, m+t*w*.8, m-t*w*.8], 1), np.stack([m-t*w*.8, m+t*w*.8, q+t*w*.12, q-t*w*.12], 1)]), HERBE))
HERBE = feuille("herbe", (.075, .110, .020), (.200, .190, .055), .55, .45); herbe("herbe_d", int(120000*Q), lambda n: 2.7+rng.random(n)**1.3*11, 1.5, 34, z_dr); herbe("herbe_g", int(90000*Q), lambda n: -5.9-rng.random(n)**1.3*10, 5, 42, z_ga, (.15, .5))

# ================================================================ second plan : camion-benne garé, ouvriers
def lueur(name, col, force):
    """source visible (diode, optique) : vue par l'appareil seulement, la lumière vient d'une vraie lampe placée au même endroit"""
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = node(nt, "ShaderNodeEmission", {"Color": (*col, 1), "Strength": force}); nt.links.new(e.outputs[0], node(nt, "ShaderNodeOutputMaterial").inputs[0]); return m
LUEUR_C = lueur("optique_c", K.C_PHARES, 22.)
CAM = link(bpy.data.objects.new("CAMION", None)); CAM.location = (-8.4, 28.0, .05); CAM.rotation_euler[2] = math.radians(24); BLANC = peinture("blanc_casse", (.55, .53, .48), .4, .6, 3., False); BENNE = peinture("benne", (.52, .165, .020), .45, .6, 5., False); VITRE = material("vitre", (.02, .025, .03), .05)
for a in [("cab", (2.45, 1.75, 1.75), (0, -2.9, 2.05), BLANC, .10), ("nez", (2.40, .35, .85), (0, -3.85, 1.35), BLANC, .08), ("pare", (2.15, .06, .85), (0, -3.80, 2.45), VITRE, .03), ("parechoc", (2.5, .30, .38), (0, -3.98, .72), SOMBRE, .05), ("grille", (1.5, .05, .42), (0, -4.04, 1.32), SOMBRE, .02), ("chassis_c", (1.0, 7.2, .35), (0, .2, 1.02), SOMBRE, .02), ("benne", (2.5, 5.0, 1.45), (0, 1.35, 2.22), BENNE, .05), ("visiere", (2.5, .9, .10), (0, -1.75, 3.02), BENNE, .03), ("toit_c", (2.2, 1.2, .16), (0, -2.75, 2.98), BLANC, .07)]: lie(box(a[0], a[1], (0, 0, 0), a[3], a[4]), CAM, a[2])
for y in np.linspace(-.9, 3.6, 7): lie(box("nervure", (2.62, .10, 1.4), (0, 0, 0), BENNE, .02), CAM, (0, y, 2.2))
for y in (-2.95, 1.6, 2.95):
    for sg in (-1, 1): lie(cyl("roue", .51, .30 if y < 0 else .56, CAOUT, "x", .05, 40), CAM, (sg*1.02, y, .51)); lie(cyl("jante", .27, .32 if y < 0 else .58, ACIERB, "x", .02, 24), CAM, (sg*1.02, y, .51))
for sg in (-1, 1): lie(box("retro_c", (.22, .10, .50), (0, 0, 0), CAOUT, .04), CAM, (sg*1.48, -3.75, 2.45)); lie(cyl("optique", .11, .05, LUEUR_C, "y", .01, 24), CAM, (sg*.98, -4.04, 1.28))
def ouvrier(name, tenue, gilet, casque):
    """silhouette générique du dépôt (lib/human), habillée en tenue de chantier, casque ; un seul maillage, vue de loin et floue"""
    D = [o for o in append(os.path.join(LIB, "human", "homme.blend")).values() if o.type == "MESH" and "unette" not in o.name]; tmp = bpy.data.collections.new("tmp"); S.collection.children.link(tmp)
    for o in D:
        tmp.objects.link(o)
        for m in o.modifiers:
            if m.type == "SUBSURF": m.levels = m.render_levels = 0
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, M, n0 = [], [], [], 0
    for o in D:
        e = o.evaluated_get(dg); me = e.to_mesh(); W = np.array(o.matrix_world); v = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)@W[:3, :3].T+W[:3, 3]; c = 0 if o.name.startswith("Pantalon") else 1 if o.name.startswith("Veste") else 4 if "oul" in o.name or "emel" in o.name else 3 if "ete" in o.name or "ain" in o.name else 0
        for q in me.polygons: z = v[q.vertices[0], 2]; x = abs(v[q.vertices[0], 0]); F.append(tuple(i+n0 for i in q.vertices)); M.append((2 if (1.06 < z < 1.115 or 1.20 < z < 1.255) and x < .22 else 0 if x > .235 else 1) if c == 1 else c)
        V.append(v); n0 += len(v); e.to_mesh_clear()
    V = np.concatenate(V); top = V[:, 2].max(); tx, ty = V[V[:, 2] > top-.12][:, :2].mean(0); n, m, C = 32, 10, []
    for i in range(m+1):
        for j in range(n): t, f = i/m*math.pi/2, j/n*math.tau; C.append((tx+.120*math.sin(t)*math.cos(f), ty+.142*math.sin(t)*math.sin(f), top-.075+.140*math.cos(t)))
    for j in range(n): f = j/n*math.tau; C.append((tx+.150*math.cos(f), ty+(.170-(.045 if math.sin(f) < -.2 else 0))*math.sin(f)-(.05 if math.sin(f) < -.2 else 0), top-.085))
    F += [(n0+i*n+j, n0+i*n+(j+1) % n, n0+(i+1)*n+(j+1) % n, n0+(i+1)*n+j) for i in range(m+1) for j in range(n)]; M += [5]*((m+1)*n); me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate([V, np.array(C)]).tolist(), [], F)
    for q in (material(name+"t", tenue, .85), material(name+"g", gilet, .7), lueur(name+"r", (.80, .92, 1.), 1.1), material(name+"p", (.05, .028, .018), .5), material(name+"s", (.03, .025, .02), .7), material(name+"c", casque, .3, Coat_Weight=.4)): me.materials.append(q)
    me.polygons.foreach_set("material_index", M); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.update()
    for o in D: bpy.data.objects.remove(o)
    bpy.data.collections.remove(tmp); return link(bpy.data.objects.new(name, me))
if not os.environ.get("SANS_GENS"):
    A1 = ouvrier("ouvrier1", (.030, .055, .12), (.75, .16, .010), (.80, .78, .72)); A1.location = (-5.0, 12.6, 0); A1.rotation_euler[2] = math.radians(35)
    lie(tube("manche", [(0, 0, 0), (0, .05, .8), (.02, .1, 1.62)], .016, BOIS), None, (-4.62, 12.35, .02), (math.radians(-6), math.radians(7), 0)); lie(box("rateau", (.75, .03, .09), (0, 0, 0), ACIERB, .005), None, (-4.62, 12.33, .03), (0, 0, .5))

# ================================================================ lumière : nuit de chantier. Ciel bleu nuit, projecteur à quatre têtes derrière la machine, second mât au bout de la route, projecteur froid à gauche derrière nous
w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); z = sep(nt, node(nt, "ShaderNodeTexCoord").outputs["Generated"])[2]
zen, hor = K.ciel_nuit(1.), K.ciel_nuit(0.); k = M_(nt, "EXPONENT", M_(nt, "MULTIPLY", M_(nt, "MAXIMUM", z, 0.), -1/.16)); bg = node(nt, "ShaderNodeBackground", {"Color": mixc(nt, k, tuple(zen), tuple(hor)), "Strength": E_("CIELF", 1.)}); nt.links.new(bg.outputs[0], node(nt, "ShaderNodeOutputWorld").inputs[0])
def lampe(name, pos, cible, W, ang, col, r): return spot(tuple(pos), cible, W, ang, None, col, r)
def mat_(name, pos, cible, n, l, pied, force, ouvert=.30):
    """mât d'éclairage : fût télescopique, traverse, n têtes à diodes tournées vers la cible"""
    v = Vector(cible)-Vector(tuple(pos)); a = math.atan2(v.x, -v.y); b = math.asin(-v.z/v.length); M = link(bpy.data.objects.new(name, None)); M.location = tuple(pos); M.rotation_euler = (0, 0, a); m = lueur(name+"_l", (1, .93, .80), force)
    for z0, z1, q in ((pied-pos[2], -(pos[2]-pied)*.5, .055), (-(pos[2]-pied)*.5, .05, .038)): lie(cyl("fut", q, z1-z0, ACIERB, "z", .004, 20), M, (0, .16, (z0+z1)/2))
    lie(box("traverse", (n*l*1.42, .06, .06), (0, 0, 0), SOMBRE, .008), M, (0, .13, 0)); lie(box("groupe", (1.5, 1.1, 1.0), (0, 0, 0), JAUNE, .05), M, (0, .3, pied-pos[2]+.75))
    for i in range(n):
        h = link(bpy.data.objects.new("tete", None)); lie(h, M, ((i-(n-1)/2)*l*1.42, 0, 0), (b, 0, 0)); lie(box("corps", (l, .14, l*.72), (0, 0, 0), SOMBRE, .02), h, (0, .075, 0)); o = lie(box("diodes", (l*.86, .012, l*.56), (0, 0, 0), m, .0), h, (0, -.004, 0)); o.visible_glossy = o.visible_diffuse = o.visible_transmission = False
CIBLE = (-.6, .5, 0.); mat_("mat_cle", K.CLE, CIBLE, 4, .42, float(z_dr(np.array(K.CLE[0]), np.array(K.CLE[1]))), 90.); mat_("mat_loin", K.LOIN, (-1.5, 4., 0), 4, .62, 0., 60.)
lampe("cle", K.CLE, CIBLE, E_("WCLE", 19000), 105, K.C_CLE, .30); lampe("loin", K.LOIN, (-1.5, 4., 0), E_("WLOIN", 24000), 75, K.C_LOIN, .45)
for q in K.PHARES: lampe("phare_c", q+np.array([.08, -.2, 0]), (-1., 2., .4), E_("WPH", 1300), 60, K.C_PHARES, .10)
FR = area(tuple(K.FROID), (K.X0, 2.3, 1.75), 1.1, E_("WFROID", 185), K.C_FROID, "froid", 46); FR.visible_camera = False
C = camera(lens=K.FOCALE, fstop=K.OUVERTURE, clip=(.004, 2000))
def animate(f):
    (x, y, z), pit, yaw = K.camera(f); d = K.tremble(f); a, b = math.radians(pit)+d[2], math.radians(yaw)+d[3]; o = Vector((x+d[0], y, z+d[1])); v = Vector((math.sin(b)*math.cos(a), math.cos(b)*math.cos(a), math.sin(a)))
    aim(C, o, o+v*10, focus=K.point(f), roll=d[4]+.004); ROUL.location = (K.X0, K.y_axe(f), .0006*math.sin(f*2.4)); TAMB.rotation_euler = TAMB2.rotation_euler = (K.angle(f), 0, 0)
for f in range(1, K.LAST+1): S.render.motion_blur_shutter = K.obturateur(f); S.render.keyframe_insert("motion_blur_shutter", frame=f); C.data.dof.aperture_fstop = K.diaphragme(f); C.data.dof.keyframe_insert("aperture_fstop", frame=f)
# gyrophare : un éclat tournant, lent
for f in range(1, K.LAST+1): GY.inputs["Strength"].default_value = K.gyro(f); GY.inputs["Strength"].keyframe_insert("default_value", frame=f)
S.render.film_transparent = True                                       # ciel recalculé sans bruit à la finition
VUE = os.environ.get("VUE")
if VUE:                                                                # vues de contrôle
    P = {"face": ((K.X0, 1.6, 1.75), (K.X0, 4, 1.72), 35), "contact": ((-.6, 2.3, .35), (.1, 3.6, .1), 50), "cote": ((4.5, .5, 1.8), (0, 4, 1.1), 35), "dessus": ((0, .2, 1.2), (0, .8, 0), 35), "gauche": ((0, -.4, .14), (-5, 9, 1.6), 50), "droite": ((0, -.4, .14), (4.5, 9, 1.4), 40)}[VUE]
    def animate(f): aim(C, P[0], P[1], lens=P[2], focus=(Vector(P[1])-Vector(P[0])).length); C.data.dof.aperture_fstop = 8; ROUL.location = (K.X0, 4.0, 0); TAMB.rotation_euler = (1.0, 0, 0)
def silhouette(out):
    """triangles de la machine (repère du rouleau, cylindre à l'angle nul) → lib/n4/rouleau.npz : la finition en tire un détourage exact, sans bruit"""
    p = os.path.join(N4, "rouleau.npz")
    if os.path.exists(p) and not os.environ.get("SILH"): return
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); I = np.array(ROUL.matrix_world.inverted()); T = []
    def dans(o):
        while o is not None:
            if o == ROUL: return True
            o = o.parent
        return False
    for o in bpy.data.objects:
        if o.type not in ("MESH", "CURVE") or not dans(o) or o.data.name.startswith("pare_brise") or o == TAMB2: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", v); M = I@np.array(o.matrix_world); v = v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get("vertices", t); T.append(v[t].reshape(-1, 3, 3).astype(f4)); e.to_mesh_clear()
    a = np.arange(97)*math.tau/96; c = np.stack([3.45+K.R*np.cos(a), K.R+K.R*np.sin(a)], 1); g = lambda x, q: np.c_[np.full(96, x), q]; O = np.tile([[3.45, K.R]], (96, 1)); x = K.L/2; A, B = c[:-1], c[1:]        # second cylindre : forme simple, le contour est le même
    U = np.concatenate([np.stack([g(-x, A), g(x, A), g(x, B)], 1), np.stack([g(-x, A), g(x, B), g(-x, B)], 1), np.stack([g(-x, O), g(-x, A), g(-x, B)], 1), np.stack([g(x, O), g(x, B), g(x, A)], 1)]); T.append(U.astype(f4))
    T = np.concatenate(T); np.savez_compressed(p, T=T); G = []
    for o in bpy.data.objects:                                          # ouvrier et camion, en place : la finition leur donne leur vraie distance dans la brume
        r = o
        while r.parent is not None: r = r.parent
        if o.type != "MESH" or not (r == CAM or o.name.startswith(("ouvrier", "manche", "rateau"))): continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get("vertices", t); G.append((v[t].reshape(-1, 3, 3).astype(f4), r == CAM)); e.to_mesh_clear()
    np.savez_compressed(os.path.join(N4, "decor.npz"), gens=np.concatenate([a for a, k in G if not k]), camion=np.concatenate([a for a, k in G if k])); print("INFO silhouette", T.shape)
run("n4", K.LAST, animate, [C, ROUL, TAMB, TAMB2], blur=.5, before=silhouette, bounces=(3, 1, 2, 2, 4), clamp_indirect=4.)
