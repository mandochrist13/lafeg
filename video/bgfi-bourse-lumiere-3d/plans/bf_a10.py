"""A10, « La lentille » (45,00 → 49,50 s, 108 images) : le cœur du phare. L'optique est du vrai verre (bf_lentille.py) ; elle tourne avec l'horloge du film, K.angle(t).
Éclat faible à 45,3 s, FORT à 46,8 s (sur « OPC »), faible à 48,3 s, fort à 49,8 s (il blanchit la fin du plan)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
import numpy as np, bf_commun as K, bf_lentille as Q
E = lambda n, d: float(os.environ.get(n, d)); s = reset(); rng = np.random.default_rng(23)
DC, ZT, FOC, ZCAM = E("DC", 8.4), E("ZT", .82), 35, E("ZCAM", 1.35)   # recul de la caméra (m), dessus du socle (m), focale, hauteur de l'œil (assez bas pour que têtes et épaules se découpent sur le ciel)


# ------------------------------------------------------------------ matières
def _use(m, clair, sombre, r0, r1, ech=7., griffe=.12):
    """métal qui a vécu : couleur et poli varient, fines rayures"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m); tc = N.new("ShaderNodeTexCoord"); n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = ech; n1.inputs["Detail"].default_value = 7; n1.inputs["Roughness"].default_value = .62; L.new(tc.outputs["Object"], n1.inputs["Vector"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mr = N.new("ShaderNodeMapRange"); L.new(n1.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = .36, .66; L.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value, mx.inputs[7].default_value = (*sombre, 1), (*clair, 1); L.new(mx.outputs[2], p.inputs["Base Color"])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = ech * 5.3; n2.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], n2.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); L.new(n2.outputs[0], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, r1, r0; L.new(r.outputs[0], p.inputs["Roughness"])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = griffe; b.inputs["Distance"].default_value = .002; L.new(n2.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); return m


LAITON = _use(material("laiton", (.6, .42, .19), .3, 1.), (.68, .465, .20), (.47, .31, .14), .20, .40); BRONZE = _use(material("bronze", (.1, .06, .03), .4, 1.), (.150, .092, .048), (.060, .038, .024), .34, .58, 4.); DORE = _use(material("dore", (.9, .66, .3), .3, 1.), (1.0, .76, .38), (.86, .60, .26), .26, .40, 18., .05); ACIER = _use(material("acier", (.05, .06, .07), .45, .6), (.055, .066, .080), (.030, .036, .045), .38, .60, 3.)
# ------------------------------------------------------------------ l'optique, sa grappe de lampes, son socle
R = Q.profils(kappa=E("KAPPA", 2.2), bombe=E("BOMBE", .05), L=E("CONJ", 24.), Lp=E("CONJP", DC - 1.0)); O = Q.optique(ZT + 1.3, R, laiton=LAITON); ZC = ZT + .196 + O["zb"]; O["axe"].location.z = ZC             # ZC : hauteur du foyer
G = Q.grappe(O["axe"], int(E("NL", 460)), E("RG", .60), E("RCOEUR", .14), E("LAMPE", 13), E("COEUR", 34), laiton=LAITON, haut=E("HAUT", .097), taille=E("TAILLE", .9)); S = Q.socle(O, ZC, 0., E("RM", 1.50), "OPC", E("HL", .267), K.LATO_G, LAITON, BRONZE, DORE)
print("INFO foyer %.3f, verre de %.3f à %.3f, rayons %.3f %.3f, lampes %d, texte à %.3f" % (ZC, ZC - O["zb"], ZC + O["zh"], O["Rh"], O["Rb"], G["n"], S["z_texte"]))
colonne = Q._objet("colonne", [Q._tour([(.002, 0.), (.050, 0.), (.050, ZC - .62), (.075, ZC - .60), (.075, ZC - .575), (.022, ZC - .56), (.016, ZC - .10), (.002, ZC - .10)], 64)], LAITON); o = link(bpy.data.objects.new("colonne", colonne)); o.visible_shadow = False
fond = Q._objet("fond", [Q._tour([(.04, 0.), (O["Rb"] - .02, 0.), (O["Rb"] - .02, -.012), (.04, -.012)], 160)], LAITON); o = link(bpy.data.objects.new("fond", fond)); o.parent = O["axe"]; o.location.z = -O["zb"] - .02
chap = Q._objet("chapeau", [Q._tour([(.05, O["zh"] + .045), (O["Rh"] + .12, O["zh"] + .045), (O["Rh"] + .12, O["zh"] + .060), (O["Rh"] - .05, O["zh"] + .11), (.30, O["zh"] + .30), (.10, O["zh"] + .34), (.05, O["zh"] + .34)], 200)], LAITON); o = link(bpy.data.objects.new("chapeau", chap)); o.parent = O["axe"]
# ------------------------------------------------------------------ la chambre de veille : ronde, vitrée
RP, NP, ZP, ZH = 4.45, 12, E("ZP", .66), 5.4; cote = 2 * RP * math.tan(math.pi / NP)
MURET = _use(material("muret", (.6, .55, .46), .6, 0), (.66, .60, .50), (.44, .39, .32), .50, .72, 2.2, .10)                 # murette peinte en crème, comme dans les vrais phares : elle garde la lumière des lampes, les corps s'y découpent
for k in range(-4, 5):                                              # montants de la lanterne (le côté de la caméra est ouvert)
    a = math.pi / 2 + k * math.tau / NP; c, d = math.cos(a), math.sin(a); r = RP / math.cos(math.pi / NP)
    if d * RP < -1.2: continue
    for prof, lg, dr in ((.12, .045, 0.), (.022, .075, -.06)): o = box("montant", (prof, lg, ZH - ZP), ((r + dr) * c, (r + dr) * d, (ZH + ZP) / 2), ACIER, .006, 2); o.rotation_euler[2] = a
for k in range(-4, 4):
    a = math.pi / 2 + (k + .5) * math.tau / NP; c, d = math.cos(a), math.sin(a)
    if d < -.3: continue
    for z in (ZP + .02, 2.75): o = box("traverse", (.075, cote, .042), (RP * c, RP * d, z), ACIER, .006, 2); o.rotation_euler[2] = a
    o = box("murette", (.10, cote + .02, ZP), ((RP + .02) * c, (RP + .02) * d, ZP / 2), MURET, .006, 2); o.rotation_euler[2] = a
    for z, h_, e_ in ((.07, .14, .018), (ZP - .06, .07, .014)): o = box("moulure", (e_, cote, h_), ((RP - .03 - e_ / 2) * c, (RP - .03 - e_ / 2) * d, z), MURET, .004, 2); o.rotation_euler[2] = a
    for q in (-.5, 0, .5): o = box("couvre-joint", (.012, .05, ZP - .24), ((RP - .036) * c - q * cote * .66 * d, (RP - .036) * d + q * cote * .66 * c, ZP / 2 + .02), MURET, .004, 2); o.rotation_euler[2] = a
    o = box("tablette", (.24, cote - .02, .030), ((RP - .10) * c, (RP - .10) * d, ZP + .035), LAITON, .008, 3); o.rotation_euler[2] = a
sol = pbr("sol", "weathered_brown_planks", 1.7, normal=.6, rough=(-.12, .75), tint=(.42, .36, .33)); mesh("sol", [(-9, -9, 0), (9, -9, 0), (9, 4.6, 0), (-9, 4.6, 0)], [(0, 1, 2, 3)], sol)
# ------------------------------------------------------------------ dehors : la nuit bleue, plus claire vers l'horizon, et quelques lumières du port
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc, sp, ra = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = K.NUIT_FORCE * E("CIEL", 3.1); el = ra.color_ramp.elements
el[0].position, el[0].color = 0., (.05, .09, .17, 1); el[1].position, el[1].color = 1., (.10, .19, .42, 1); mg = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(sp.outputs[2], mg.inputs[0]); mg.inputs[1].default_value, mg.inputs[2].default_value = -.10, .90; nt.links.new(mg.outputs[0], ra.inputs[0])
for z_, c in ((-.075, (.060, .115, .22, 1)), (-.012, (.16, .27, .46, 1)), (-.0012, (.24, .39, .62, 1)), (.0012, (.50, .74, 1.08, 1)), (.07, (.36, .57, .95, 1)), (.24, (.22, .38, .74, 1))): q = el.new(z_ + .10); q.color = c      # hauteur du regard (sinus) → couleur ; la mer rasante rend la moitié du ciel
# ------------------------------------------------------------------ lumières : les lampes (chaud), les faisceaux qui tournent (blanc), la lune
def lum(typ, nom, loc, e, c, r=.1, **k):
    l = bpy.data.lights.new(nom, typ); l.energy, l.color = e, c
    if typ != "AREA": l.shadow_soft_size = r
    for a, b in k.items(): setattr(l, a, b)
    o = link(bpy.data.objects.new(nom, l)); o.location = loc; o.visible_camera = o.visible_transmission = o.visible_glossy = False; return o
feu = lum("POINT", "feu", (0, 0, ZC), E("FEU", 230), (1., .58, .25), .30); BLANC = tuple(float(x) for x in K.BLANC)
feul = lum("POINT", "reflet des lampes sur le laiton", (0, 0, ZC), E("FEUL", 70), (1., .62, .28), .22); feul.visible_glossy = True; feul.visible_diffuse = False
fais = []
for k in range(8):
    fort = k % 2 == 0; a = -math.pi / 2 + k * math.pi / 4; o = lum("SPOT", "faisceau%d" % k, (1.0 * math.cos(a), 1.0 * math.sin(a), 0), E("FAIS", 420) * (1 if fort else .44), BLANC, .45, spot_size=math.radians(26), spot_blend=.8); o.parent = O["axe"]; o.rotation_euler = Vector((math.cos(a), math.sin(a), 0)).to_track_quat("-Z", "Y").to_euler(); fais.append(o)
lune = area((-7.5, 6.5, 6.5), (0, -.6, 1.2), 3.0, E("LUNE", 620), (.52, .70, 1.0), "lune"); lune2 = area((7.0, 5.5, 5.0), (.6, -.8, 1.2), 3.0, E("LUNE", 620) * .55, (.50, .68, 1.0), "ciel"); face = area((0, -9.5, 5.5), (0, 0, .8), 5.0, E("FACE", 150), (.42, .60, 1.0), "nuit de face")
NHX, NHY, NFX, NFY = E("HX", -1.72), E("HY", -2.55), E("FX", 1.70), E("FY", -2.50)
filets = [lum("POINT", "filet %d" % k, (x * .07, -1.36, ZC + .06), E("FILET", 480), (1., .50, .16), .22) for k, (x, y) in enumerate(((NHX, NHY), (NFX, NFY)))]      # la lumière chaude de la lentille sur eux : visage de profil perdu, épaules, mains
feub = lum("POINT", "éclat dans la pièce", (0, 0, ZC), 1., BLANC, .35)                   # au passage de l'éclat, la pièce blanchit
# le métal ne montre que ce qu'il reflète : deux nappes au ras du sol, sous le cadre, se lisent dans le mot gravé
texte = area((0, -4.4, .16), (0, -1.45, S["z_texte"] + .02), 4.2, E("TEXTE", 26), (1., .70, .38), "lampe du mot", 170, .5); retour = area((0, -4.9, .22), (0, -1.45, S["z_texte"] + .02), 4.2, 1., BLANC, "retour de l’éclat", 170, .7)
trait = area((-4.6, -7.6, 3.0), (0, 0, 2.0), .45, E("TRAIT", 22), (.80, .90, 1.), "trait de lumière sur le verre", 150, 2.6)
LAIT = bpy.data.collections.new("laiton de l'optique"); [LAIT.objects.link(o) for o in bpy.data.objects if o.name.split(".")[0] in ("armature", "chapeau", "fond", "table", "bague_grand_0", "bague_grand_1", "bague_grand_2", "bague_grand_3", "bague_petit_0", "bague_petit_1", "bague_petit_2", "bague_petit_3")]; feul.light_linking.receiver_collection = LAIT
for o in (lune, lune2, face): o.visible_camera = o.visible_glossy = o.visible_transmission = False
for o in (texte, retour, trait): o.visible_camera = o.visible_transmission = False
trait.visible_diffuse = False
# ------------------------------------------------------------------ les deux professionnels, de dos aux trois quarts, vers l'optique
GENS = []
def poser(nom, loc, cap):
    import bl_gens as B
    B.PEAUX.setdefault("gardien", ("middleage_african_male", (.52, .45, .42))); B.PEAUX.setdefault("gardienne", ("young_african_female", (.70, .60, .54))); B.CHEVEUX.setdefault("gardien", (42000, .0050, .06))
    if not os.path.exists(LIB + "/bl/gens_%s.npz" % nom): print("INFO personnage absent :", nom); return
    r = B.personne(nom, loc, cap, None); GENS.append(r); return r
if E("GENS", 1): poser("gardien", (NHX, NHY, 0), -math.radians(E("HC", 42))); poser("gardienne", (NFX, NFY, 0), math.radians(E("FC", 45)))
def main_de(r, cote):
    """centre du poing dans le décor, et direction de la barre qu'il serre"""
    bpy.context.view_layer.update(); D = r["D"]; B = dict(zip([str(x) for x in D["os_noms"]], D["os_t"])); M = r["vide"].matrix_world; a = np.mean([B["finger%d-2.%s" % (j, cote)] for j in (2, 3, 4, 5)], 0); b = np.mean([B["finger%d-3.%s" % (j, cote)] for j in (2, 3, 4, 5)], 0); g = M @ Vector([float(x) for x in a * .45 + b * .55]); x = M.to_3x3() @ Vector([float(v) for v in B["finger2-2." + cote] - B["finger5-2." + cote]]); return g, x.normalized()
def barre(nom, a, b, r, mat, n=20):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat("Z", "Y"); me = Q._objet(nom, [Q._tour([(.0001, 0.), (r - min(.003, r * .3), 0.), (r, min(.003, r * .3)), (r, d.length - min(.003, r * .3)), (r - min(.003, r * .3), d.length), (.0001, d.length)], n)], mat); o = link(bpy.data.objects.new(nom, me)); o.location = a; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; return o
def anneau(nom, c, axe, R_, r_, mat): bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r_, major_segments=72, minor_segments=14, location=c); o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(axe).to_track_quat("Z", "Y"); o.data.materials.append(mat); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def boule(nom, c, r, mat): bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=r, location=c); o = bpy.context.object; o.name = nom; o.data.materials.append(mat); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def pied(x, y, h):
    for prof in ([(.0001, 0.), (.135, 0.), (.135, .014), (.128, .020), (.060, .034), (.042, .060), (.036, .10), (.034, h - .10), (.044, h - .07), (.060, h - .05), (.060, h), (.0001, h)],): o = link(bpy.data.objects.new("pied", Q._objet("pied", [Q._tour(prof, 48)], LAITON))); o.location = (x, y, 0)
def pivot(nom, c, x, objs):
    """ces objets tournent ensemble autour de l'axe x passant par c ; rend le vide à animer (rotation_euler[0]) et la fonction position → angle"""
    x = Vector(x).normalized(); y = Vector((0, 0, 1)).cross(x).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = c; b = link(bpy.data.objects.new(nom + " fixe", None)); b.matrix_world = M; q = link(bpy.data.objects.new(nom, None)); q.parent = b; bpy.context.view_layer.update(); inv = M.inverted()
    for o in objs: o.parent = q; o.matrix_parent_inverse = inv
    return q, lambda g: math.atan2((inv @ g).z, (inv @ g).y)
BOIS = material("bois tourné", (.13, .058, .024), .30, 0, Coat_Weight=.6); GESTES = []
if len(GENS) and GENS[0]["nom"] == "gardien":                        # la manivelle : volant, pied, arbre et pignon jusqu'à la couronne dentée ; la main pousse le haut du volant
    g, x = main_de(GENS[0], "R"); x.z = 0; x.normalize(); av = Vector((-x.y, x.x, 0)); av = av if av.y > 0 else -av; c = g - Vector((0, 0, .205)) + av * .045; rv = (g - c).length; P_ = [anneau("volant", c, x, rv, .0140, LAITON)]; d_ = g - c
    for k in range(5): th = math.atan2(d_.z, d_.dot(av)) + k * math.tau / 5; P_.append(barre("rayon", c, c + (av * math.cos(th) + Vector((0, 0, 1)) * math.sin(th)) * rv, .0085, LAITON, 12))
    P_ += [barre("moyeu", c - x * .035, c + x * .035, .028, LAITON), barre("poignee", g - x * .062, g + x * .070, .0135, BOIS)]; GESTES.append((GENS[0], g.copy(), *pivot("tour de volant", c, x, P_)))
    m_ = -x if (c - x * .2).length < (c + x * .2).length else x; b0 = c + m_ * .13; pied(b0.x, b0.y, c.z - .055); o = box("carter", (.12, .12, .13), b0, BRONZE, .012, 3); o.rotation_euler[2] = math.atan2(m_.y, m_.x); barre("axe", c, b0, .014, LAITON); u = Vector((-b0.x, -b0.y, 0)).normalized(); zq = ZC - O["zb"] - .078; b1 = Vector((0, 0, zq)) - u * (S["Rm"] + .012); b2 = Vector((b0.x, b0.y, zq)); barre("arbre", b2, b1, .015, LAITON); barre("pignon", b1 - u * .035, b1, .036, LAITON, 18); print("INFO manivelle", tuple(round(v, 2) for v in g), "pied", round(b0.x, 2), round(b0.y, 2))
if len(GENS) > 1:                                                      # le grand levier de réglage, du sol à sa main, comme dans une cabine d'aiguillage
    g, x = main_de(GENS[1], "L"); r = GENS[1]["vide"].rotation_euler[2] - math.pi; av = Vector((-math.sin(r), math.cos(r), 0)); la = Vector((av.y, -av.x, 0)); c = Vector((g.x, g.y, .11)) + av * .26; ax_ = (g - c).normalized(); L_ = (g - c).length; q_ = c + ax_ * .68; u_ = Vector((-q_.x, -q_.y, 0)).normalized(); tr_ = Vector((0, 0, q_.z)) - u_ * (S["Rm"] - .06); o = box("manchon", (.09, .11, .15), tr_ - u_ * .05, BRONZE, .012, 3); o.rotation_euler[2] = math.atan2(u_.y, u_.x)      # une tringle va du levier au socle : on voit que c'est la machine qu'elle règle
    GESTES.append((GENS[1], g.copy(), *pivot("course du levier", c, la, [barre("levier", c, c + ax_ * (L_ - .16), .0165, LAITON), barre("levier", c + ax_ * (L_ - .17), g + ax_ * .105, .0125, LAITON), barre("poignee2", g - ax_ * .060, g + ax_ * .060, .0158, BOIS), boule("pomme", g + ax_ * .118, .0215, LAITON), barre("levier", c + ax_ * .68, tr_, .0115, LAITON), boule("pomme", c + ax_ * .68, .024, LAITON), barre("levier", c + ax_ * (L_ - .20) - av * .034, c + ax_ * (L_ - .52) - av * .026, .0050, LAITON, 10), anneau("moyeu2", c, la, .042, .016, LAITON)])))
    o = box("socle du levier", (.16, .46, .11), (c.x, c.y, .055), BRONZE, .012, 3); o.rotation_euler[2] = r; print("INFO levier", tuple(round(v, 2) for v in g))
if GENS:                                                               # les filets de lumière n'éclairent qu'eux et ce qu'ils tiennent
    EUX = bpy.data.collections.new("eux"); [EUX.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in ("volant", "rayon", "moyeu", "poignee", "carter", "levier", "poignee2", "moyeu2", "pomme", "pied")]; [EUX.objects.link(r["vide"]) for r in GENS]; OMB = bpy.data.collections.new("ombres des filets"); [OMB.objects.link(r["vide"]) for r in GENS]
    for o in filets: o.light_linking.receiver_collection = EUX; o.light_linking.blocker_collection = OMB
def groupe(nom, noms): c = bpy.data.collections.new(nom); [c.objects.link(o) for o in bpy.data.objects if o.name.split(".")[0] in noms]; return c
_so = ("mur", "corniche", "plinthe", "paroi", "table", "galet", "cage"); retour.light_linking.receiver_collection = groupe("socle seul", _so); texte.light_linking.receiver_collection = groupe("socle et commandes", _so + ("volant", "rayon", "moyeu", "levier", "pied", "pomme", "arbre"))
def geste(t):
    """ils règlent : lui pousse le volant, elle tire le levier (tout le corps accompagne ; volant et levier suivent la main)"""
    p = (-.7 + 2.5 * smooth((t - 47.35) / 1.75) + .12 * math.sin(2.1 * t), 1.1 - 2.3 * smooth((t - 47.75) / 1.45) + .12 * math.sin(1.8 * t + 1.))
    for (r, g, q, ang), th in zip(GESTES, p):
        v = r["vide"]; B0 = Matrix.Translation(v.location) @ Matrix.Rotation(v.rotation_euler[2], 4, "Z"); v.rotation_euler[0] = math.radians(th); q.rotation_euler[0] = ang(B0 @ Matrix.Rotation(math.radians(th), 4, "X") @ (B0.inverted() @ g)) - ang(g)
# ------------------------------------------------------------------ caméra et mouvement
cam = camera(FOC, E("OUV", 4.0)); cam.data.shift_y = E("SH", .0563)
def cam_x(f): return lerp(-.46, .46, .5 * (f - 1) / 107 + .5 * smooth((f - 1) / 107))
def animate(f):
    t = K.temps("a10", f); x = cam_x(f); aim(cam, (x, -DC, ZCAM), (x * .10, 0, ZCAM), focus=DC - 1.30, shake=.10, f=f); cap = math.atan2(x, DC); a = K.angle(t)
    O["axe"].rotation_euler[2] = -a + cap; S["galets"].rotation_euler[2] = (-a + cap) * .5; fo, fa = K.eclat(t); retour.data.energy = E("RETOUR", 170) * (fo + .40 * fa) + .01; texte.data.energy = E("TEXTE", 26) * (.22 + .78 * smooth((t - 46.70) / .30)); feub.data.energy = E("FEUB", 1050) * (fo + .16 * fa) + .01; geste(t)
def coeur(t): fo, fa = K.eclat(t); return E("COEUR0", 5.0) + (E("COEUR", 34) - E("COEUR0", 5.0)) * fo ** 1.4          # brûlé au seul éclat fort ; ailleurs, on garde les anneaux dans le blanc
class Lot:
    """petites images d'essai : la place commune est prise une fois pour LOT images à la suite (la durée d'une grande image), puis rendue"""
    n, f = 0, None
    def __enter__(s):
        if not Lot.n: Lot.f = open(b3d.LOCK, "a"); b3d.fcntl.flock(Lot.f, b3d.fcntl.LOCK_EX)
        Lot.n += 1
    def __exit__(s, *a):
        if Lot.n >= int(os.environ["LOT"]): b3d.fcntl.flock(Lot.f, b3d.fcntl.LOCK_UN); Lot.f.close(); Lot.n = 0
if __name__ == "__main__":
    import b3d
    if os.environ.get("LOT") and not os.environ.get("SANS_FILE"): b3d.turn = Lot
    for f in range(0, K.images("a10") + 2): G["coeur"].default_value = coeur(K.temps("a10", f)); G["coeur"].keyframe_insert("default_value", frame=f)
    run("bf_a10", K.images("a10"), animate, [cam, O["axe"], S["galets"], retour, texte, feub] + [r["vide"] for r in GENS] + [q[2] for q in GESTES], blur=E("FLOU", .40), bounces=(11, 2, 4, 11, 3), clamp_indirect=E("BORNE", 30))
