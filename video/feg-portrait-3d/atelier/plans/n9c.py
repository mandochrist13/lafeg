"""Plan n9c « La feuille de route » (24 i/s, 77 images) : une page de titre au bout d'une longue table ; la caméra relève les yeux : 258 feuilles, rang après rang, mènent à la grande porte ouverte sur le pays, et à lui, debout sur le seuil.
Salle : n9c_salle.py (copie de p2). Mesures, disposition des feuilles, souffle, caméra, soleil : n9c_commun.py. Impression : lib/n9c/*.png (n9c_textures.py). Dehors, air, poussière, étalonnage : n9c_fini.py (rendu sur fond transparent)."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
import n9c_commun as K
from n9c_salle import *
import resource, time as _t
E_ = lambda k, d: float(os.environ.get(k, d)); D = os.path.join(LIB, "n9c"); LAST = K.LAST
VD.rotation_euler, VG.rotation_euler = (0, 0, K.OUVERT[0]), (0, 0, -K.OUVERT[1])
for o in [o for o in S.objects if o.name.split(".")[0] in ("parapet", "chaussee", "gravats", "feuilles")]: bpy.data.objects.remove(o)                 # dehors : rien entre le seuil et le pays ; dedans : le sol a été balayé, on travaille ici
def couper(o, garde):
    """retire d'un objet les sommets pour lesquels garde(x, y, z) est faux"""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if not garde(*(o.matrix_world @ v.co))], context="VERTS"); b.to_mesh(o.data); b.free()
for o in [o for o in S.objects if o.name.split(".")[0] == "terre"]: couper(o, lambda x, y, z: y < 3.3)
dalles("perron", -3.4, 3.4, 1.24, 3.5, Z0 - .02, graine=14, n=(3, 3, 1), creux=False)


# ================================================================ matières
def mixc(t, f, a, b, mode="MIX"):
    n = t.nodes.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v if k == 0 else (*v, 1)
    return n.outputs[2]
def rampe(t, v, a, b, lo=0., hi=1.): return nd(t, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: lo, 4: hi}).outputs[0]
def calc(t, op, a, b, c=None): return nd(t, "ShaderNodeMath", {0: a, 1: b, **({2: c} if c is not None else {})}, operation=op).outputs[0]
def image(t, f, uv, data=True, interp="Linear", ext="EXTEND"):
    im = bpy.data.images.load(f if os.path.isabs(f) else D + "/" + f, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return nd(t, "ShaderNodeTexImage", {0: uv}, image=im, interpolation=interp, extension=ext).outputs[0]


TR_ = (E_("TR", .26), (.86, .74, .56))                                 # part de lumière transmise par le papier (100 g/m²), et sa couleur
BLANC = ((.770, .745, .680), (.835, .815, .760))
def papier(nom, page=False):
    m = material(nom, (.80, .77, .70), .62 if page else .85, Specular_IOR_Level=.30 if page else .07, Diffuse_Roughness=.4); t = m.node_tree; p = principled(m); uv = nd(t, "ShaderNodeUVMap", uv_map="UVMap").outputs[0]
    if page:                                                           # vue de tout près : épair, grain, encre
        g = nd(t, "ShaderNodeSeparateColor", {0: image(t, "papier.png", nd(t, "ShaderNodeVectorMath", {0: nd(t, "ShaderNodeUVMap", uv_map="papier").outputs[0], 1: (1 / .12,) * 3}, operation="MULTIPLY").outputs[0], ext="REPEAT")}).outputs; im = image(t, "page.png", uv, False, "Cubic"); c = mixc(t, 1., mixc(t, rampe(t, g[0], .2, .8), *BLANC), im, "MULTIPLY")
        b = nd(t, "ShaderNodeBump", {"Height": g[1], "Distance": E_("GRAINP", 9e-5), "Strength": 1.}).outputs[0]; t.links.new(b, p.inputs["Normal"]); tr = mixc(t, 1., TR_[1], im, "MULTIPLY")
        noir = calc(t, "SUBTRACT", 1., nd(t, "ShaderNodeRGBToBW", {0: im}).outputs[0]); t.links.new(calc(t, "MULTIPLY_ADD", noir, .20, .70), p.inputs["Roughness"]); t.links.new(calc(t, "MULTIPLY_ADD", noir, -.29, .30), p.inputs["Specular IOR Level"])                       # encre mate : à contre-jour elle reste noire
    else:                                                              # lignes grises et numéro ; ton propre à chaque feuille
        a = nd(t, "ShaderNodeAttribute", attribute_name="alea").outputs["Fac"]; e = calc(t, "MULTIPLY", image(t, "lignes.png", uv), 1.); q = nd(t, "ShaderNodeUVMap", uv_map="numero").outputs[0]; s = nd(t, "ShaderNodeSeparateXYZ", {0: nd(t, "ShaderNodeUVMap", uv_map="feuille").outputs[0]}).outputs
        d = nd(t, "ShaderNodeMath", {0: nd(t, "ShaderNodeMath", {0: calc(t, "SUBTRACT", s[0], .5), 1: 0.}, operation="ABSOLUTE").outputs[0], 1: K_NUM[0] / 2 / K.LA}, operation="LESS_THAN").outputs[0]; d2 = nd(t, "ShaderNodeMath", {0: nd(t, "ShaderNodeMath", {0: calc(t, "SUBTRACT", s[1], K_NUM[2]), 1: 0.}, operation="ABSOLUTE").outputs[0], 1: K_NUM[1] / 2 / K.LO}, operation="LESS_THAN").outputs[0]
        num = calc(t, "MULTIPLY", image(t, "numeros.png", q), calc(t, "MULTIPLY", d, d2)); e = calc(t, "MAXIMUM", e, num); c = mixc(t, e, mixc(t, a, *[tuple(.68 * x for x in q_) for q_ in BLANC]), (.030, .028, .027)); tr = mixc(t, e, tuple(TR_[1]), (.05, .04, .03)); b = None
    t.links.new(c, p.inputs["Base Color"]); tl = nd(t, "ShaderNodeBsdfTranslucent", {0: tr}); mx = nd(t, "ShaderNodeMixShader", {0: TR_[0], 1: p.outputs[0], 2: tl.outputs[0]}); t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    if b: t.links.new(b, tl.inputs["Normal"])
    return m


K_NUM = (.014, .007, .062)                                             # case du numéro : largeur, hauteur (m), place dans la page (fraction depuis le bas)


def okoume(nom, teinte, rug=(.50, .24), vernis=0.):
    """placage d'okoumé (même photo que le bureau p3 et le mur p5), brun-rouge, ciré, usé : fil le long de la table, chaque plateau a le sien"""
    m = pbr(nom, "okoume_veneer", 1.05, "Object", .8, rug, teinte, blend=.2, rot=math.pi / 2); t = m.node_tree; p = principled(m); mp = next(n for n in t.nodes if n.type == "MAPPING"); tc = mp.inputs["Vector"].links[0].from_socket
    r = nd(t, "ShaderNodeObjectInfo").outputs["Random"]; dec = nd(t, "ShaderNodeCombineXYZ", {0: calc(t, "MULTIPLY", r, 13.7), 1: calc(t, "MULTIPLY", r, 31.3), 2: 0.}).outputs[0]; v = nd(t, "ShaderNodeVectorMath", {0: tc, 1: dec}, operation="ADD").outputs[0]; t.links.new(v, mp.inputs["Vector"])
    pos = nd(t, "ShaderNodeNewGeometry").outputs["Position"]; col = p.inputs["Base Color"].links[0].from_socket; ru = p.inputs["Roughness"].links[0].from_socket
    vei = nd(t, "ShaderNodeTexNoise", {"Vector": nd(t, "ShaderNodeVectorMath", {0: v, 1: (22., 1.3, 22.)}, operation="MULTIPLY").outputs[0], "Scale": 1., "Detail": 5., "Roughness": .6}).outputs[0]; col = mixc(t, 1., col, nd(t, "ShaderNodeCombineColor", {0: rampe(t, vei, .3, .7, .62, 1.18), 1: rampe(t, vei, .3, .7, .55, 1.20), 2: rampe(t, vei, .3, .7, .50, 1.20)}).outputs[0], "MULTIPLY")
    us = nd(t, "ShaderNodeTexNoise", {"Vector": pos, "Scale": 3.1, "Detail": 6., "Roughness": .65}).outputs[0]; col = mixc(t, rampe(t, us, .50, .72, 0., .45), col, (.085, .040, .022)); loin = rampe(t, nd(t, "ShaderNodeSeparateXYZ", {0: pos}).outputs[1], -17.5, -4.4)      # vers la porte, le jour rase le bois : couche de cire plus sombre, pour garder l'acajou d'un bout à l'autre
    col = mixc(t, 1., col, nd(t, "ShaderNodeCombineColor", {0: calc(t, "MULTIPLY_ADD", loin, -E_("LOINR", .60), 1.), 1: calc(t, "MULTIPLY_ADD", loin, -E_("LOINV", .66), 1.), 2: calc(t, "MULTIPLY_ADD", loin, -E_("LOINB", .66), 1.)}).outputs[0], "MULTIPLY"); t.links.new(col, p.inputs["Base Color"])
    t.links.new(nd(t, "ShaderNodeMath", {0: ru, 1: rampe(t, us, .30, .70, -.05, .17)}, operation="ADD", use_clamp=True).outputs[0], p.inputs["Roughness"]); ray = nd(t, "ShaderNodeTexNoise", {"Vector": nd(t, "ShaderNodeVectorMath", {0: pos, 1: (60., 7., 1.)}, operation="MULTIPLY").outputs[0], "Scale": 1., "Detail": 3.}).outputs[0]
    p.inputs["Specular IOR Level"].default_value = E_("SPECT", .010); p.inputs["Coat Weight"].default_value = vernis; p.inputs["Coat IOR"].default_value = 1.45; t.links.new(calc(t, "ADD", rampe(t, us, .3, .7, .34, .5), rampe(t, ray, .55, .75, 0., .14)), p.inputs["Coat Roughness"]); return m


# ================================================================ la table : six plateaux de 2,5 m, joints fins, ceinture et pieds carrés
OKOUME = okoume("okoume_table", (.142, .093, .072)); OKOUME2 = okoume("okoume_pieds", (.17, .11, .085), vernis=.05); rt = np.random.default_rng(6); lp = (K.TY1 - K.TY0) / 6
for i in range(6):
    o = box("plateau", (2 * K.TL + rt.normal(0, .0012), lp - .0016, K.TEP), (rt.normal(0, .0009), K.TY0 + (i + .5) * lp, K.ZT - K.TEP / 2 - abs(rt.normal(0, .00025))), OKOUME, .0045, 4)
    for s in (-1, 1): box("ceinture", (.028, lp - .02, .085), (s * (K.TL - .10), K.TY0 + (i + .5) * lp, K.ZT - K.TEP - .0425), OKOUME2, .003, 2)
for i in range(7):
    y = K.TY0 + i * lp + (.13 if i == 0 else -.13 if i == 6 else 0)
    for s in (-1, 1): box("pied", (.085, .085, K.ZT - K.TEP - .001), (s * (K.TL - .155), y, (K.ZT - K.TEP) / 2), OKOUME2, .005, 2)
    box("traverse", (2 * K.TL - .24, .03, .085), (0, y, K.ZT - K.TEP - .0425), OKOUME2, .003, 2)

# ================================================================ les 258 feuilles et la page de titre
def grille(nu, nv): i = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)[None]).ravel(); return np.stack([i, i + 1, i + nu + 1, i + nu], 1)
n, nu, nv = K.NB, K.NU, K.NV; V = K.feuilles(1); assert V.shape[0] == 258 and n == 258; f1 = grille(nu, nv); F = (f1[None] + (np.arange(n) * nu * nv)[:, None, None]).reshape(-1, 4); al = np.random.default_rng(12); var = al.integers(0, 6, n); var = np.where(np.r_[False, var[1:] == var[:-1]], (var + 1) % 6, var)
uu, vv = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); q = np.stack([uu.ravel(), vv.ravel()], -1)[f1]                       # (faces, 4, 2) : place dans la feuille, 0..1 depuis le bas gauche
UV = np.stack([np.stack([(v % 3 + .002 + .996 * q[..., 0]) / 3, 1 - (v // 3 + 1 - .002 - .996 * q[..., 1]) / 2], -1) for v in var])
NC, NL = 16, 17; k = np.arange(n); cu = (q[..., 0] - .5) * K.LA / K_NUM[0] + .5; cv = (q[..., 1] - K_NUM[2]) * K.LO / K_NUM[1] + .5; UN = np.stack([(k % NC)[:, None, None] / NC + cu[None] / NC, 1 - ((k // NC)[:, None, None] + 1) / NL + cv[None] / NL], -1)
FEUILLES = maille("feuilles258", V, F, papier("papier"), UV.reshape(-1, 4, 2), True, {"alea": np.repeat(al.random(n), nu * nv)}); me = FEUILLES.data
me.uv_layers.new(name="numero").data.foreach_set("uv", UN.astype(np.float32).ravel()); me.uv_layers.new(name="feuille").data.foreach_set("uv", np.broadcast_to(q, (n,) + q.shape).astype(np.float32).ravel())
assert len(me.polygons) == 258 * (nu - 1) * (nv - 1); print("INFO feuilles : %d (6 x 43), plus la page de titre" % n)
ft = grille(K.TU, K.TV); uu, vv = np.meshgrid(np.linspace(0, 1, K.TU), np.linspace(0, 1, K.TV)); g = np.stack([uu.ravel(), vv.ravel()], -1); TITRE = maille("page_titre", K.titre(1), ft, papier("papier_titre", True), g[ft], True); TITRE.data.uv_layers.new(name="papier").data.foreach_set("uv", (g[ft] * (K.LO, K.LA)).astype(np.float32).ravel())


def maj(sc, dg=None):
    """les feuilles à l'image courante"""
    f = sc.frame_current + sc.frame_subframe
    for o, P in ((FEUILLES, K.feuilles(f)), (TITRE, K.titre(f))): o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); o.data.update()


bpy.app.handlers.frame_change_pre.append(maj)

# ================================================================ des gens travaillent ici : chaises tirées, lunettes, crayons, tasses
ch = ph_model("dining_chair_02")["dining_chair_02"]; co = np.empty(len(ch.data.vertices) * 3, np.float32); ch.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); dos = 1 if co[co[:, 2] > .8, 1].mean() > 0 else -1; CHAISE = collection("chaise", [ch])
for x, y, a in ((-1.34, -15.7, 14), (-1.16, -12.4, -7), (-1.52, -9.3, 31), (-1.13, -6.7, 5), (1.36, -14.9, -11), (1.22, -11.6, 9), (1.17, -10.75, -4), (1.60, -7.9, -34), (1.15, -5.6, 6)): instance(CHAISE, (x, y, .001), math.radians((90 if x < 0 else -90) * dos + a), 1.0, "chaise")
st = ph_model("stationery_supplies"); lu = ph_model("round_spectacles")["round_spectacles"]
def poser_objet(o, x, y, z, rz, rx=0., s=1.):
    link(o); o.location, o.rotation_euler, o.scale = (x, y, z), (rx, 0, rz), (s,) * 3; return o
def centre(o):
    """origine au milieu, en bas"""
    c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c -= [(c[:, 0].min() + c[:, 0].max()) / 2, (c[:, 1].min() + c[:, 1].max()) / 2, c[:, 2].min()]; o.data.vertices.foreach_set("co", c.ravel()); o.data.update(); return o
O_ = K.OBJETS; ZF = K.ZT + .0009                                     # sur une feuille
for o, k in ((lu, "lunettes"), (st["stationery_supplies_pencil_new_a"], "crayon"), (st["stationery_supplies_pen_fancy"], "stylo")): poser_objet(centre(o), O_[k][0], O_[k][1], ZF, math.radians(O_[k][2]))
poser_objet(centre(st["stationery_supplies_pencil_used"]), -.805, -13.75, K.ZT + .0002, math.radians(82))
KRAFT, VERT, BLANCS = material("chemise_kraft", (.46, .33, .19), .72), material("chemise_verte", (.13, .19, .15), .66), material("liasse", (.74, .71, .64), .7)
def dossier(x, y, a, mat, ep=.011):
    """chemise cartonnée posée sur l'assise d'une chaise"""
    bpy.context.view_layer.update(); z = S.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, .72)), Vector((0, 0, -1)))[1].z; e = link(bpy.data.objects.new("dossier", None)); e.location, e.rotation_euler[2] = (x, y, z + .001), a
    L = [box("chemise", (.245, .320, .0014), (0, 0, .0007), mat, .0006, 1), box("liasse", (.210, .297, ep), (.004, -.003, .0016 + ep / 2), BLANCS, .0008, 1), box("chemise", (.245, .320, .0014), (.003, .002, ep + .0065), mat, .0006, 1)]; L[1].rotation_euler[2] = .012; L[2].rotation_euler = (0, -.030, .02)
    for o in L: o.parent = e
dossier(-1.18, -12.40, .20, KRAFT); dossier(1.38, -14.88, 1.42, VERT, .017)
CERAM = material("faience", (.80, .79, .75), .22, Coat_Weight=.4, Coat_Roughness=.06); CAFE = material("cafe", (.018, .008, .004), .12)
def tour(prof, n=40): pr = np.asarray(prof, float); a = np.arange(n) * math.tau / n; V = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, z)], -1) for r, z in pr]); return V, np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(pr) - 1) for j in range(n)])
def tasse(x, y, a):
    V, F = solide([tour([(.0005, .004), (.022, .003), (.024, 0), (.026, .003), (.027, .010), (.036, .030), (.0395, .052), (.041, .066), (.0405, .0675), (.0385, .066), (.037, .052), (.033, .030), (.024, .012), (.0005, .010)]), tore((.049, 0, .038), .0165, .0042, (1, 0, 0), (0, 0, 1)), tour([(.0005, -.004), (.030, -.004), (.034, -.006), (.036, -.003), (.055, .004), (.072, .011), (.073, .0125), (.071, .0128), (.054, .0062), (.034, 0), (.0005, 0)])]); o = maille("tasse", V, F, CERAM); o.location, o.rotation_euler[2] = (x, y, K.ZT + .0062), a
    V, F = tour([(.0372, .0535), (.020, .0533), (.0005, .0532)]); c = maille("cafe", V, F, CAFE); c.location = o.location
tasse(.800, -12.35, .8); tasse(-.798, -8.6, 2.6); tasse(.803, -16.9, 4.)

# ================================================================ l'homme, de dos sur le seuil
def homme():
    f = os.path.join(LIB, "human", "homme.blend"); e = link(bpy.data.objects.new("homme", None)); O = list(append(f).values())
    for o in O:
        link(o)
        if o.parent is None: o.parent = e
        for m in o.modifiers:
            if m.type == "SUBSURF" and o.name != "Tete": m.levels = m.render_levels = 0 if o.name in ("Veste", "Pantalon") else 1
        k = o.data.shape_keys.key_blocks.get("Souffle") if o.type == "MESH" and o.data.shape_keys else None
        if k:
            for f_ in range(0, LAST + 3, 3): k.value = .5 + .5 * math.sin(f_ / 24 * math.tau * .24 - .9); k.keyframe_insert("value", frame=f_)
    for o in O:                                                        # il parcourt le pays des yeux : la tête tourne à peine vers la gauche
        k = o.data.shape_keys.key_blocks.get("Tete_gauche_8deg") if o.type == "MESH" and o.data.shape_keys else None
        if k:
            for f_ in range(0, LAST + 3, 3): k.value = -.30 + 1.0 * K.smooth((f_ - 46) / 34); k.slider_min = -1; k.keyframe_insert("value", frame=f_)
    v = bpy.data.objects["Veste"]; c = np.empty(len(v.data.vertices) * 3, np.float32); v.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); b = np.clip((1.02 - c[:, 2]) / .27, 0, 1) ** 1.8 * np.clip((.30 - np.abs(c[:, 0] - .02)) / .10, 0, 1); an = np.arctan2(c[:, 0] - .02, -(c[:, 1] - .03)); nx, ny = np.sin(an), -np.cos(an)      # le bas de la veste bouge un peu quand l'air entre
    for nom, ph in (("Vent_a", 0.), ("Vent_b", math.pi / 2)):
        k = v.shape_key_add(name=nom, from_mix=False); w = np.sin(3.2 * an + 7. * c[:, 2] + ph) * b; d = c.copy(); d[:, 0] += nx * w * .030; d[:, 1] += ny * w * .030 - b * .012; k.data.foreach_set("co", d.ravel())
        for f_ in range(0, LAST + 3): s = K.SEC(f_); g = .16 + 1.0 * math.exp(-((s - 1.62) / .42) ** 2) * (s < 1.62) + (s >= 1.62) * (.16 * 0 + 1.0 * math.exp(-(s - 1.62) / .75)); k.value = max(-1, min(1, g * math.sin(7.4 * s + ph))); k.slider_min = -1; k.keyframe_insert("value", frame=f_)
    for n_, sat, val in (("H_Laine", .9, .85), ("H_Laine_pantalon", .9, .85), ("H_Laine_col", .9, .9)):
        m = bpy.data.materials.get(n_)
        if m:
            q = principled(m).inputs["Base Color"]
            if q.links: h = nd(m.node_tree, "ShaderNodeHueSaturation", {"Color": q.links[0].from_socket}); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val; m.node_tree.links.new(h.outputs[0], q)
    m = bpy.data.materials.get("H_Peau")                                 # cheveux ras grisonnants : au-dessus d'une ligne qui monte de la nuque à la tempe
    if m:
        t = m.node_tree; q = principled(m).inputs["Base Color"]; a = bpy.data.objects["Tete"].data; c = np.empty(len(a.vertices) * 3, np.float32); a.vertices.foreach_get("co", c); c = c.reshape(-1, 3); z0 = 1.625 + .75 * np.maximum(c[:, 1] - .02, 0); at = a.attributes.new("cheveux", "FLOAT", "POINT"); at.data.foreach_set("value", np.clip((c[:, 2] - z0) / .014, 0, 1).astype(np.float32))
        k = calc(t, "MULTIPLY", nd(t, "ShaderNodeAttribute", attribute_name="cheveux").outputs["Fac"], rampe(t, nd(t, "ShaderNodeTexNoise", {"Vector": nd(t, "ShaderNodeTexCoord").outputs["Object"], "Scale": 260., "Detail": 3.}).outputs[0], .35, .65, .72, .98)); r = principled(m).inputs["Roughness"]; r0 = r.links[0].from_socket if r.links else r.default_value
        t.links.new(mixc(t, k, q.links[0].from_socket if q.links else tuple(q.default_value)[:3], (.125, .118, .112)), q); t.links.new(nd(t, "ShaderNodeMapRange", {0: k, 3: r0, 4: .85}).outputs[0], r)
    return e, O


HOM, HOM_O = homme(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); HX, HY = K.HOMME; zs = []
for dx, dy in ((-.17, 0), (-.17, .15), (-.17, -.02), (.145, 0), (.145, .12), (.145, -.05)): zs.append(S.ray_cast(dg, Vector((HX + dx, HY + dy, Z0 + .08)), Vector((0, 0, -1)), distance=.16)[1].z)
print("INFO sol sous les pieds :", [round(z, 4) for z in zs]); HOM_Z = max(zs) - .0015

# ================================================================ lumière : le soleil du matin et le ciel par la porte ; dans la salle, un peu de jour chaud par les hautes fenêtres
SOLEIL = sun(K.SOLEIL, E_("SOLEIL", 1.65), (1, .83, .63), math.degrees(K.DISQUE))
def sans(o, **k):
    for a, v in k.items(): setattr(o, "visible_" + a, v)
    return o
CIEL = sans(area((0, Y1 + .12, 3.75), (0, -10, 2.0), 4.4, E_("CIEL", 150.), (.90, .95, 1.0), "ciel_porte", size_y=7.3), camera=False, glossy=False); FR, KF = (1.0, .90, .78), E_("FENETRES", 1.15)
sans(area((-2.6, -25.5, 9.6), (.6, -9, .5), 5.0, 330 * KF, FR, "jour_arriere", size_y=2.4), camera=False)
for y, e in ((-1.9, 210), (-6.35, 330), (-11.55, 360), (-16.75, 360)): sans(area((MUR_X - .06, y, 6.6), (-1.5, y - 1.2, .8), .55, e * KF, FR, "fenetre", spread=80, size_y=2.2), camera=False, glossy=False)
for x, y, c, e, k in ((-MUR_X + .06, -2.1, (-1.5, -1.5, 2.4), 150, .5), (-MUR_X + .06, -7.1, (-3.0, -8.4, 0), 170, .35), (-MUR_X + .06, -12.3, (-3.2, -13.4, 1.), 170, .35)): sans(area((x, y, 5.9), c, k, e * KF, FR, "meurtriere", spread=75, size_y=1.8), camera=False, glossy=False)
LUI = collection("lui", [o for o in HOM_O if o.type == "MESH"])                   # deux lumières pour lui seul : le liseré du matin sur les épaules et les cheveux, un peu de jour de la salle dans le dos du costume
for nom, l, v, tz, e, c in (("liseré", (-.9, 1.9, 4.6), (0, -.1, 1.5), 1.2, E_("LISERE", 700.), (1, .88, .70)), ("dos", (-3.2, -5.2, 3.0), (0, -.1, 1.2), 1.6, E_("DOS", 260.), (1, .93, .84))): sans(area(l, v, tz, e, c, nom), camera=False, glossy=False).light_linking.receiver_collection = LUI
w = bpy.data.worlds.new("dehors"); S.world = w; t = w.node_tree; bg = next(n_ for n_ in t.nodes if n_.type == "BACKGROUND")
z = nd(t, "ShaderNodeSeparateXYZ", {0: nd(t, "ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]; r = nd(t, "ShaderNodeValToRGB", {0: nd(t, "ShaderNodeMapRange", {0: z, 1: -.1, 2: .5}).outputs[0]}); E = r.color_ramp.elements
E[0].position, E[0].color = .10, (.06, .09, .06, 1); E[1].position, E[1].color = 1.0, (.34, .46, .66, 1); q = E.new(.165); q.color = (.16, .22, .20, 1); q = E.new(.18); q.color = (1.0, .93, .82, 1); q = E.new(.45); q.color = (.70, .78, .88, 1)
t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = E_("REFLETS", 1.5); w.cycles_visibility.diffuse = False

# ================================================================ mouvement
C_ = camera(lens=K.FOCALE, fstop=K.OUV, clip=(.03, 400))
def animate(f):
    p, v = K.chemin(f); aim(C_, p, v, focus=K.foyer(f), shake=.35, f=f); g = f / 24; CHAINE.rotation_euler = (math.radians(.10 * math.sin(g * 1.02 + .5)), math.radians(.12 * math.sin(g * 1.02)), .3)
    HOM.location = (HX, HY, HOM_Z); HOM.rotation_euler = (math.radians(.12 * math.sin(g * 1.3)), math.radians(.30 * math.sin(g * .95 + 1.)), math.radians(E_("CAP", 0.)))


def before(out):
    """silhouette de l'homme vue du soleil (il coupe l'air éclairé derrière lui) : grille de 5 mm dans le plan y = HOMME.y"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); V, F, k = [], [], 0
    for o in HOM_O:
        if o.type != "MESH": continue
        e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world; V += [M @ v.co for v in me.vertices]; me.calc_loop_triangles(); F += [tuple(i + k for i in t.vertices) for t in me.loop_triangles]; k += len(me.vertices); e.to_mesh_clear()
    T = BVHTree.FromPolygons(V, F); d = Vector(K.SOLEIL); p = .01; nx, nz = 120, 240; m = np.zeros((nz, nx), np.uint8)
    for j in range(nz):
        for i in range(nx):
            c = Vector((HX + (i + .5 - nx / 2) * p, HY, (j + .5) * p)) - d * 3
            if T.ray_cast(c, d, 6.0)[0] is not None: m[j, i] = 1
    np.savez(os.path.join(out, "homme_ombre.npz"), m=m, p=p, x0=HX - nx / 2 * p)


_c = {}
def _avant(*a): _c["t"] = _t.process_time()
def _apres(*a): print("INFO processeur %.0f s, soit %.1f s à 4 fils seuls ; mémoire %.2f Go" % (_t.process_time() - _c["t"], (_t.process_time() - _c["t"]) / 4, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6), flush=True)
bpy.app.handlers.render_pre.append(_avant); bpy.app.handlers.render_post.append(_apres)
S.render.film_transparent = True; S.cycles.sample_clamp_direct = 8.0
if not os.environ.get("SANS_CALCUL"): run("n9c", LAST, animate, [C_, HOM, CHAINE], before=before, bounces=tuple(int(x) for x in os.environ.get("REB", "4,2,2,3,6").split(",")))
