"""Plan n9b « 258 » : gros plan sur le pupitre, sous la petite lampe. Un document de 258 feuilles se feuillette tout seul ; dans l'ordre, chaque page porte son numéro ; la dernière se pose : 258, recommandations, 2026. (24 i/s, 77 images)
Feuilles : lib/n9b/*.pc2 (n9b_pages.py, simulation). Impression : lib/n9b/*.png (n9b_textures.py). Mesures et calendrier : n9b_commun.py. Le fond (la salle, ses micros allumés, très flous) est posé en finition (n9b_fini.py) : rendu sur fond transparent.
Repère du pupitre : x vers la droite, y vers la salle en montant la pente, z perpendiculaire au plateau."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
from b3d import *
import numpy as np, subprocess, n9b_commun as K
S = reset(); D = os.path.join(LIB, "n9b"); E_ = lambda k, d: float(os.environ.get(k, d)); LAST = K.LAST; rng = np.random.default_rng(258); W, H, EP = K.W, K.H, K.EP
for f_, q in (("feuilles.pc2", "n9b_pages.py"), ("page258.png", "n9b_textures.py")):
    if not os.path.exists(os.path.join(D, f_)): subprocess.run([os.path.join(ROOT, "venv", "bin", "python"), os.path.join(H_, q)], check=True)
M = np.load(os.path.join(D, "maillage.npz"))

# ================================================================ nœuds
def tree(m): nt = m.node_tree; return nt, nt.links, principled(m)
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
def image(nt, path, vec, data=True, ext="REPEAT", interp="Linear"):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return node(nt, "ShaderNodeTexImage", {0: vec} if vec else None, image=im, extension=ext, interpolation=interp).outputs[0]
def uvs(nt, nom="UVMap"): return node(nt, "ShaderNodeUVMap", uv_map=nom).outputs[0]
def mise(nt, v, e): return node(nt, "ShaderNodeVectorMath", {0: v, 1: (e, e, e)}, operation="MULTIPLY").outputs[0]
def sep(nt, v): return node(nt, "ShaderNodeSeparateXYZ", {0: v}).outputs

# ================================================================ papier : 100 g/m², blanc cassé, laisse passer un peu de lumière ; l'encre n'est que d'un côté
CREME, OMBRE = (.800, .762, .672), (.86, .66, .40)
def papier(nom, encre=None, couleur=None, fin=False):
    """encre : fonction(nt) → part d'encre 0..1 ; couleur : fonction(nt) → couleur imprimée (page 258)"""
    m = material(nom, CREME, .78, Specular_IOR_Level=.32, Diffuse_Roughness=.5); nt, L, p = tree(m); pap = uvs(nt, "papier"); t = image(nt, D + "/papier.png", mise(nt, pap, 1 / .120)); q = node(nt, "ShaderNodeSeparateColor", {0: t}).outputs
    dos = node(nt, "ShaderNodeNewGeometry").outputs["Backfacing"]; fond = mixc(nt, ramp(nt, q[0], .2, .8), (.775, .732, .636), (.822, .787, .702))
    if couleur: c = mixc(nt, 1., fond, couleur(nt), "MULTIPLY"); noir = math_(nt, "SUBTRACT", 1., node(nt, "ShaderNodeRGBToBW", {0: couleur(nt)}).outputs[0])
    elif encre: noir = encre(nt); c = mixc(nt, noir, fond, (.013, .011, .009))
    else: noir, c = None, fond
    if noir is not None: c = mixc(nt, dos, c, fond)
    L.new(c, p.inputs["Base Color"]); tr = mixc(nt, ramp(nt, q[0], .15, .85, .25, .75), (.62, .47, .28), OMBRE); 
    if noir is not None:
        va = nt.nodes.new("ShaderNodeValue"); va.name = "transparence_encre"
        for f_, v_ in ((1, .86), (K.F_POSE - 3, .86), (K.F_POSE + 1.5, .06)): va.outputs[0].default_value = v_; va.outputs[0].keyframe_insert("default_value", frame=f_)
        tr = mixc(nt, math_(nt, "MULTIPLY", noir, va.outputs[0]), tr, (.02, .012, .006))
    tl = node(nt, "ShaderNodeBsdfTranslucent", {0: tr}); mx = node(nt, "ShaderNodeMixShader", {0: E_("TRANSLU", .24), 1: p.outputs[0], 2: tl.outputs[0]}); o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); L.new(mx.outputs[0], o.inputs[0])
    if fin:
        b = node(nt, "ShaderNodeBump", {"Height": q[1], "Distance": 3.2e-5, "Strength": 1.}); L.new(b.outputs[0], p.inputs["Normal"]); L.new(b.outputs[0], tl.inputs["Normal"])
        if noir is not None: L.new(ramp(nt, math_(nt, "SUBTRACT", noir, dos), 0, 1, .80, .55), p.inputs["Roughness"]); L.new(ramp(nt, math_(nt, "SUBTRACT", noir, dos), 0, 1, .32, .22), p.inputs["Specular IOR Level"])
    return m
def page_uv(nt): return uvs(nt, "UVMap")
PA = papier("page_a", lambda nt: image(nt, D + "/planche_a.png", page_uv(nt), True, "EXTEND")); PB = papier("page_b", lambda nt: image(nt, D + "/planche_b.png", page_uv(nt), True, "EXTEND"))
P258 = papier("page_258", couleur=lambda nt: image(nt, D + "/page258.png", page_uv(nt), False, "EXTEND", "Cubic"), fin=True)
def tranche():
    """bord coupé des feuilles : chacune sa valeur, par paquets"""
    m = material("tranche", (.72, .66, .55), .85); nt, L, p = tree(m); a = node(nt, "ShaderNodeAttribute", attribute_name="alea").outputs["Fac"]; L.new(mixc(nt, a, (.40, .345, .26), (.80, .745, .64)), p.inputs["Base Color"]); return m
TR = tranche()

# ================================================================ maillages des feuilles
def grille(ni, nj, base=0): i, j = np.meshgrid(np.arange(ni - 1), np.arange(nj - 1), indexing="ij"); a = base + i * nj + j; return np.stack([a, a + 1, a + nj + 1, a + nj], -1).reshape(-1, 4)
def maille(nom, V, F, mats, idx=None, uv=None, pap=None, alea=None, lisse=None):
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, F.shape[1])); me.update(calc_edges=True)
    for q in mats: me.materials.append(q)
    if idx is not None: me.polygons.foreach_set("material_index", np.asarray(idx, np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool) if lisse is None else lisse)
    for n_, u in (("UVMap", uv), ("papier", pap)):
        if u is not None: me.uv_layers.new(name=n_).data.foreach_set("uv", np.asarray(u, np.float32).ravel())
    if alea is not None: me.attributes.new("alea", "FLOAT", "FACE").data.foreach_set("value", np.asarray(alea, np.float32))
    return link(bpy.data.objects.new(nom, me))
def cache(o, fichier):
    m = o.modifiers.new("vol", "MESH_CACHE"); m.cache_format, m.filepath, m.play_mode, m.time_mode, m.interpolation = "PC2", os.path.join(D, fichier), "CUSTOM", "FRAME", "LINEAR"; pas, fa, fb = int(M["pas"]), int(M["fa"]), int(M["fb"])
    for f in (fa, fb): m.eval_frame = (f - fa) * pas; m.keyframe_insert("eval_frame", frame=f)
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points: k.interpolation = "LINEAR"
    o.cycles.use_motion_blur = True; o.cycles.use_deform_motion = True; o.cycles.motion_steps = 3; return o
q, q2, R5, R2 = M["q"], M["q2"], M["R5"], M["R2"]; nq, nr = len(q), len(R5) + 2; grp = {}
def teinte_feuille(k):                                                 # par paquets de 3 à 12 feuilles, plus une part propre à chacune
    if not grp:
        r = np.random.default_rng(12); a, i = .6, 0
        while i <= K.NB + 1:
            a = r.uniform(.30, .95)
            for _ in range(int(r.integers(3, 12))): grp[i] = np.clip(a + r.normal(0, .10), 0, 1); i += 1
    return grp[k]
F, ID, UV, PP, AL, LI = [], [], [], [], [], []; rangs = list(range(K.K0, K.NB))
for n_, k in enumerate(rangs):
    b = n_ * nq * nr; f1 = grille(2, nq, b); f2 = grille(nr - 2, nq, b + 2 * nq); F += [f1, f2]; ga = k >= K.NB - 12; ID += [np.full(len(f1), 2), np.full(len(f2), 0 if ga else 1)]; AL += [np.full(len(f1) + len(f2), teinte_feuille(k))]; LI += [np.ones(len(f1) + len(f2), bool)]
    u, v = q / W, (R5 + H / 2) / H; c, l, nc, nl = ((k - K.NB + 12) % 4, (k - K.NB + 12) // 4, 4, 3) if ga else ((k - K.K0) % 13, (k - K.K0) // 13, 13, int(np.ceil((K.NB - 12 - K.K0) / 13))); U, V = np.meshgrid(u, v); G = np.stack([(c + U) / nc, 1 - (l + 1 - V) / nl], -1).reshape(-1, 2); dec = rng.random(2) * .12; Pp = np.stack(np.meshgrid(q, R5), -1).reshape(-1, 2) + dec
    UV += [np.zeros((len(f1) * 4, 2)), G[(f2 - b - 2 * nq).ravel()]]; PP += [np.zeros((len(f1) * 4, 2)), Pp[(f2 - b - 2 * nq).ravel()]]
FEUILLES = cache(maille("feuilles", M["A"], np.concatenate(F), [PA, PB, TR], np.concatenate(ID), np.concatenate(UV), np.concatenate(PP), np.concatenate(AL), np.concatenate(LI)), "feuilles.pc2")
F2 = grille(len(R2), len(q2)); U, V = np.meshgrid(q2 / W, (R2 + H / 2) / H); G = np.stack([U, V], -1).reshape(-1, 2); Pp = np.stack(np.meshgrid(q2, R2), -1).reshape(-1, 2); DERNIERE = cache(maille("page258", M["B"], F2, [P258], None, G[F2.ravel()], Pp[F2.ravel()]), "page258.pc2")
# pile fixe : la tranche des 85 premières feuilles, un dessus, un chant
fx = M["fixes"]; nf = len(fx); V, F, AL = [], [], []
for i in range(nf): b = len(V) * nq; V += [np.stack([fx[i, j, :, 0], np.full(nq, -H / 2 + K.DECAL[i + 1]), fx[i, j, :, 1]], -1) for j in (0, 1)]; F.append(grille(2, nq, b)); AL.append(np.full(nq - 1, teinte_feuille(i + 1)))
PILE = maille("pile", np.concatenate(V), np.concatenate(F), [TR], None, None, None, np.concatenate(AL)); hautp = fx[-1, 0]; bout = fx[:, 0, -1]
c = np.concatenate([hautp, bout[::-1]]); V = np.concatenate([np.stack([c[:, 0], np.full(len(c), y), c[:, 1] - 1e-5], -1) for y in (-H / 2, H / 2)]); CHANT = maille("chant", V, grille(2, len(c)), [papier("page_pile")], None, None, np.zeros((4 * (len(c) - 1), 2)))
LIVRE = link(bpy.data.objects.new("livre", None)); PUPITRE = link(bpy.data.objects.new("pupitre", None))
FEUILLES.parent = DERNIERE.parent = PILE.parent = CHANT.parent = LIVRE

# ================================================================ couverture : toile vert sombre, garde vert nuit
def toile():
    m = material("toile", (.0060, .028, .0150), .72, Sheen_Weight=.25, Sheen_Roughness=.4); nt, L, p = tree(m); co = node(nt, "ShaderNodeTexCoord").outputs["Object"]; h = image(nt, D + "/toile.png", mise(nt, co, 1 / .018)); L.new(node(nt, "ShaderNodeBump", {"Height": h, "Distance": .00012, "Strength": 1.}).outputs[0], p.inputs["Normal"])
    us = node(nt, "ShaderNodeTexNoise", {"Vector": co, "Scale": 38., "Detail": 5.}).outputs[0]; L.new(mixc(nt, ramp(nt, us, .35, .75), (.0045, .022, .0118), (.0082, .035, .0190)), p.inputs["Base Color"]); return m
TOILE = toile(); GARDE = material("garde", (.0100, .040, .0225), .82); EC, CH = .0026, .0040           # carton de 2,6 mm, débord de 4 mm
CD = box("plat_droit", (W + CH + .002, H + 2 * CH, EC), ((W + CH - .002) / 2, 0, -EC / 2 - EP * 1.2), TOILE, .0011, 4); CG = box("plat_gauche", (W + CH, H + 2 * CH, EC), (-K.DOS - (W + CH) / 2 - .004, 0, -EC / 2 - EP * 1.2), TOILE, .0011, 4); DOSL = box("dos", (K.DOS + .012, H + 2 * CH, .0012), (-K.DOS / 2, 0, -EC + .0002), TOILE, .0005, 3)
GD = box("garde_droite", (W - .001, H - .001, .0002), (W / 2, 0, -EP * 1.05), GARDE); GG = box("garde_gauche", (W - .001, H - .001, .0002), (-K.DOS - W / 2, 0, -EP * 1.05), GARDE)
for o in (CD, CG, DOSL, GD, GG): o.parent = LIVRE

# ================================================================ pupitre : okoumé verni, filet de laiton, réglette de laiton qui retient le livre
def okoume(nom, teinte=(.235, .215, .215), ech=1.7, chant=False):
    """placage de la salle : textures du plan p5 (okoumé moiré), teinté, verni ; ech : fil plus serré qu'au plan p5"""
    m = material(nom, (.25, .10, .04), .46); nt, L, p = tree(m); co = node(nt, "ShaderNodeTexCoord").outputs["Object"]; q = sep(nt, co); a, b = (q[1], q[2]) if chant else (q[0], q[1]); uv = node(nt, "ShaderNodeCombineXYZ", {0: math_(nt, "MULTIPLY_ADD", a, ech / 5.12 / .38, .19 / .38), 1: math_(nt, "MULTIPLY_ADD", b, ech / 2.048 / .40, .19 / .40)}).outputs[0]
    col = image(nt, D + "/bois_col.jpg", uv, False, "MIRROR"); fin = image(nt, D + "/bois_fin.jpg", uv, True, "MIRROR"); c = mixc(nt, 1., col, teinte, "MULTIPLY"); c = mixc(nt, ramp(nt, fin, .25, .55, .30, 0.), c, (.022, .010, .006)); L.new(c, p.inputs["Base Color"]); L.new(c, p.inputs["Specular Tint"]); p.inputs["Specular IOR Level"].default_value = .55; p.inputs["Anisotropic"].default_value = .5
    ruban = node(nt, "ShaderNodeTexNoise", {"Vector": node(nt, "ShaderNodeCombineXYZ", {0: math_(nt, "MULTIPLY", a, 1.6), 1: math_(nt, "MULTIPLY", b, 22.)}).outputs[0], "Scale": 1., "Detail": 2.5, "Distortion": .4}).outputs[0]; b0 = node(nt, "ShaderNodeBump", {"Height": ruban, "Distance": .0016, "Strength": 1.}); L.new(node(nt, "ShaderNodeBump", {"Height": fin, "Distance": .00008, "Strength": 1., "Normal": b0.outputs[0]}).outputs[0], p.inputs["Normal"])
    p.inputs["Coat Weight"].default_value = E_("COUCHE", .7); v = node(nt, "ShaderNodeTexNoise", {"Vector": co, "Scale": 9., "Detail": 5.}).outputs[0]; d_ = image(nt, LIB + "/p5/laiton_doigts.jpg", mise(nt, co, 4.1)); L.new(math_(nt, "ADD", ramp(nt, v, .3, .7, E_("VERNIS", .10), E_("VERNIS", .10) + .06), math_(nt, "MULTIPLY", d_, .14)), p.inputs["Coat Roughness"]); c0 = node(nt, "ShaderNodeBump", {"Height": node(nt, "ShaderNodeTexNoise", {"Vector": co, "Scale": 8., "Detail": 1.5}).outputs[0], "Distance": .0007, "Strength": 1.}); L.new(node(nt, "ShaderNodeBump", {"Height": fin, "Distance": .000028, "Strength": 1., "Normal": c0.outputs[0]}).outputs[0], p.inputs["Coat Normal"]); return m
BOIS = okoume("okoume"); BOIS2 = okoume("okoume_moulure", (.185, .165, .165), 2.1); BOIS3 = okoume("okoume_chant", (.185, .165, .165), 2.1, True)
def laiton():
    m = material("laiton", (.95, .635, .185), .22, 1.); nt, L, p = tree(m); co = node(nt, "ShaderNodeTexCoord").outputs["Object"]; g = node(nt, "ShaderNodeTexNoise", {"Vector": co, "Scale": 30., "Detail": 4.}).outputs[0]; d_ = image(nt, LIB + "/p5/laiton_doigts.jpg", mise(nt, co, 5.)); L.new(math_(nt, "ADD", ramp(nt, g, .3, .7, .16, .30), math_(nt, "MULTIPLY", d_, .14)), p.inputs["Roughness"]); L.new(mixc(nt, ramp(nt, g, .35, .75), (.95, .635, .185), (.78, .48, .13)), p.inputs["Base Color"]); return m
LAITON = laiton(); YH, YB, XG, XD = .106, -.190, -.340, .330            # bords du plateau
PL = [box("plateau", (XD - XG, YH - YB, .020), ((XG + XD) / 2, (YH + YB) / 2, -.010), BOIS, .0025, 4), box("baguette_haut", (XD - XG + .02, .012, .028), (0, YH + .006, -.009), BOIS2, .0050, 5), box("baguette_droite", (.016, YH - YB, .030), (XD + .008, (YH + YB) / 2, -.009), BOIS3, .0055, 5),
      box("filet_haut", (XD - XG - .05, .0028, .002), (0, YH - .0115, -.0006), LAITON, .0004, 2), box("filet_droit", (.0028, YH - YB - .06, .002), (XD - .026, (YH + YB) / 2, -.0006), LAITON, .0004, 2), box("reglette", (.575, .0045, .0062), (-.012, -H / 2 - CH - .0045, .0031), LAITON, .0016, 4)]
for o in PL: o.parent = PUPITRE
LIVRE.parent = PUPITRE; LIVRE.location, LIVRE.rotation_euler = (-.004, 0, EC + EP * 1.4), (0, 0, math.radians(-.9))
PUPITRE.location, PUPITRE.rotation_euler = (0, .50, 1.10), (math.radians(E_("PENTE", 20.)), 0, 0)

# ================================================================ lampe de lecture (laiton) et cols de cygne : au bord haut du plateau, flous
def tube(nom, P, r, mat, n=16):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.cross(T, (1, .013, .02)); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); t = np.arange(n + 1) * math.tau / n; r = np.broadcast_to(r, len(P)); V = np.concatenate([P[i] + r[i] * (np.outer(np.cos(t), a[i]) + np.outer(np.sin(t), b[i])) for i in range(len(P))]); return maille(nom, V, grille(len(P), n + 1), [mat])
def courbe(pts, n=40): C = np.asarray(pts, float); t = np.linspace(0, 1, n)[:, None]; m = len(C) - 1; return sum(math.comb(m, i) * (1 - t) ** (m - i) * t ** i * C[i] for i in range(m + 1))
def tour(nom, prof, mat, n=48): pr = np.asarray(prof, float); t = np.arange(n + 1) * math.tau / n; V = np.concatenate([np.stack([r * np.cos(t), r * np.sin(t), np.full(n + 1, z)], -1) for r, z in pr]); return maille(nom, V, grille(len(pr), n + 1), [mat])
NOIR = material("tige", (.022, .022, .024), .34, .5); EMAIL = material("email", (.86, .84, .78), .35)
TETE, VISE = Vector((E_("LX", .300), E_("LY", .130), E_("LZ", .300))), Vector((E_("VX", .150), .0, 0)); PIED = Vector((.196, YH + .006, .005))
LP = [tour("socle", [(0, .012), (.015, .012), (.020, .010), (.0215, .005), (.0215, 0)], LAITON), tube("bras", courbe([PIED, PIED + Vector((-.012, .006, .20)), PIED + Vector((-.01, .03, .42)), TETE + Vector((.01, .03, .12)), TETE + (TETE - VISE).normalized() * .050]), .0042, LAITON)]; LP[0].location = PIED
AB = tour("abat_jour", [(.004, .058), (.016, .056), (.026, .046), (.036, .022), (.044, 0), (.0452, 0), (.0372, .023), (.027, .048), (.016, .0585), (.004, .0605)], LAITON); AI = tour("email", [(.0435, .0005), (.0354, .0222), (.0254, .0455), (.015, .0552), (0, .0555)], EMAIL)
for o in (AB, AI): o.location = TETE; o.rotation_euler = (TETE - VISE).to_track_quat("Z", "Y").to_euler()
MI = [tube("col_de_cygne", courbe([(x, YH + .010, 0), (x, YH + .012, .16), (x - .02, YH - .01, .28), (x - .06, YH - .10, .34)]), .0045, NOIR) for x in (.034, -.215)] + [tour("embase", [(0, .014), (.010, .014), (.0125, .011), (.0135, 0)], NOIR) for _ in range(2)]
for o, x in zip(MI[2:], (.034, -.215)): o.location = (x, YH + .010, .006)
for o in LP + [AB, AI] + MI: o.parent = PUPITRE
bpy.context.view_layer.update(); MP = PUPITRE.matrix_world.copy(); ici = lambda *v: MP @ Vector(v)

# ================================================================ lumière : la lampe (seule vraie source), la pénombre bleue de la salle
LAMPE = area(ici(*(TETE + (TETE - VISE).normalized() * .026)), ici(*VISE), .034, 1., (1., .80, .56), "ampoule", E_("CONE", 96.)); LAMPE.data.shape = "DISK"; PW = E_("LAMPE", 1.0)
w = bpy.data.worlds.new("salle"); S.world = w; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); bg.inputs["Color"].default_value = (.055, .105, .22, 1); bg.inputs["Strength"].default_value = E_("NUIT", .22)
def lum(o, diffuse=True, glossy=True): o.visible_camera = False; o.visible_diffuse, o.visible_glossy = diffuse, glossy; return o
lum(area(ici(.35, 1.6, 1.3), ici(0, 0, 0), 2.2, E_("SALLE", 9.), (.34, .55, 1.), "salle_bleue", size_y=.9)); lum(area(ici(-1.2, -1.5, .85), ici(-.05, -.05, 0), .9, E_("COTE", 11.), (.40, .58, 1.), "cote_bleu"))
CAM = camera(lens=75, fstop=E_("OUV", 4.5)); S.render.film_transparent = True


def animate(f):
    p, c, ro, e = K.vue(f); aim(CAM, ici(*p), ici(*c), focus=ici(.13, lerp(.010, -.012, K.smooth((f - 14) / 12)), .001), roll=math.radians(ro), shake=.35, f=f); k = K.smooth((f - K.F_LAMPE[0]) / (K.F_LAMPE[1] - K.F_LAMPE[0])); LAMPE.data.energy = PW * (1 + .20 * k); LAMPE.data.color = (1., lerp(.80, .765, k), lerp(.56, .49, k)); LAMPE.data.keyframe_insert("color", frame=f)


def obturateur():
    """ouverture en trapèze, comme un vrai obturateur : les traînées n'ont pas de bord net"""
    m = S.render.motion_blur_shutter_curve; c = m.curves[0]
    while len(c.points) > 2: c.points.remove(c.points[1])
    c.points[0].location, c.points[1].location = (0, 0), (1, 0); c.points.new(.26, 1); c.points.new(.74, 1)
    for p in c.points: p.handle_type = "VECTOR"
    m.update()
obturateur()
if not os.environ.get("SANS_CALCUL"): run("n9b", LAST, animate, [CAM, LAMPE], blur=.64, bounces=(5, 3, 3, 4, 8), clamp_indirect=6.0)
