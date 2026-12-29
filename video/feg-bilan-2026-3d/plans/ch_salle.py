"""ch_salle.py : la salle de réunion et sa longue table d'okoumé, face à la mer (à importer après b3d.reset()). Mètres.
Table : axe y, de y = -2,90 à +2,90, plateau à TABLE = 0,745. Baies vitrées au fond (y = +5,2), la mer derrière. Fenêtres hautes à gauche (x = -3,3).
  salle(ciel=…, force=…, baies=True)  → dict : "monde", "jour" (panneaux de lumière), "plateau" (matière)
  porte_nom(texte, loc, rz, taille=.024, blanc=False)  cale d'okoumé fendue et sa carte ; la carte regarde vers -y quand rz = 0 → vide
  micro(loc, rz, allume=False)   col de cygne ; → dict avec "voyant" (prise de lumière)
  verre_eau(loc) ; carafe(loc) ; sous_main(loc, rz)
  chaise_sans_trou()   collection à poser avec instance(...)
  dos(nom, loc, rz)    personne assise vue de dos, floue, jambes cachées (corps descendu dans le sol)"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_outils import *
TABLE, TL, TW = .745, 5.80, 1.30; BAIE = 5.20
POLICE = "/home/user/lafeg/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"


def mer(z=-15., loin=9000., teinte=(.010, .035, .045)):
    """la mer, vue d'un étage : plan d'eau à petites vagues, brillant"""
    m = material("mer", teinte, .16, 0., Specular_IOR_Level=.55, IOR=1.33); po = monde_(m); n = None
    for e, d, det in ((.030, .55, 3), (.13, .16, 4), (.55, .040, 4)): n = bump(m, noise(m, etire(m, po, (1, 2.2, 1)), e, det, .55), d, .9, n)
    wire(m, n, "Normal"); return link(quads("mer", [[(-loin, 6, z), (loin, 6, z), (loin, loin, z), (-loin, loin, z)]], m))


def plateau_mat(nom="table"): return bois_(nom, "okoume_veneer", 1.35, (.46, .205, .090), (.10, .34), .75, .30, .8, .22, .20, 2.4)


def grande_table(mat=None):
    m = mat or plateau_mat(); b = Bois(71); g = np.random.default_rng(8); n = 5; w = TW / n
    for i in range(n): b.piece((w - .0012, TL - .30, .046), (-TW / 2 + w * (i + .5), 0, TABLE - .023), 1, .0016)
    for sy in (-1, 1): b.piece((TW + .004, .148, .046), (0, sy * (TL / 2 - .074), TABLE - .023), 0, .003)
    for sx in (-1, 1): b.piece((.045, TL - .9, .095), (sx * (TW / 2 - .17), 0, TABLE - .094), 1, .003)
    for y in (-2.25, 0, 2.25):
        for sx in (-1, 1): b.piece((.095, .095, TABLE - .05), (sx * (TW / 2 - .17), y, (TABLE - .05) / 2), 2, .006)
        b.piece((TW - .34, .05, .10), (0, y, .14), 0, .003); b.piece((TW - .34, .05, .09), (0, y, TABLE - .094), 0, .003)
    return b.objet("grande_table", m), m


AMBIANCES = {  # ciel : nom, rotation, force pour éclairer, force vue (caméra et reflets) ; panneau des baies (énergie, couleur) ; fenêtres de gauche ; soleil (hauteur, azimut depuis la gauche vers la mer, énergie, couleur, diamètre) ; teinte de la mer
    "jour": (("qwantani_mid_morning_puresky", 60., .55, .55), (16, (.90, .95, 1.)), (9, (.86, .93, 1.)), (20., 38., 15., (1., .80, .58), .7), (.006, .040, .052)),
    "soir": (("belfast_sunset_puresky", -139., .16, .16), (13, (1., .60, .30)), (3, (.55, .66, 1.)), (4.6, 82., 2.2, (1., .50, .20), 1.4), (.006, .014, .022))}
def deux_forces(vue, force):
    """le ciel éclaire avec une force et se voit (caméra, reflets) avec une autre"""
    t = bpy.context.scene.world.node_tree; b = next(x for x in t.nodes if x.type == "BACKGROUND"); l = t.nodes.new("ShaderNodeLightPath"); m = t.nodes.new("ShaderNodeMix"); m.data_type = "FLOAT"; t.links.new(l.outputs["Is Diffuse Ray"], m.inputs[0]); m.inputs[2].default_value, m.inputs[3].default_value = vue, force; t.links.new(m.outputs[0], b.inputs[1]); return m.inputs[2], m.inputs[3]
def salle(moment="jour", baies=True, mer_=True, table=True, jour=1.):
    (ciel, rot, force, vue), pb, pg, so, tm = AMBIANCES[moment]; R = {"jour": [], "moment": moment}; mur = pbr("mur_salle", "painted_plaster_wall", 2.6, normal=.5, rough=(.30, .6), tint=(1.02, .98, .90), blend=.1); sol = pbr("parquet", "concrete_floor_worn_001", 3.2, normal=.5, rough=(-.10, .75), tint=(.62, .55, .47)); H = 3.1; X = 3.3; Y0 = -6.4
    R["monde"] = hdri(ciel, rot, force); R["ciel"] = deux_forces(vue, force); link(quads("sol", [[(-X, Y0, 0), (X, Y0, 0), (X, BAIE + .3, 0), (-X, BAIE + .3, 0)]], sol))
    V = [[(X, BAIE, 0), (X, Y0, 0), (X, Y0, H), (X, BAIE, H)], [(X, Y0, 0), (-X, Y0, 0), (-X, Y0, H), (X, Y0, H)], [(-X, BAIE, H), (X, BAIE, H), (X, Y0, H), (-X, Y0, H)]]
    zb, zh = 1.05, 2.55; ys = [(-3.6, -2.2), (-1.4, 0.), (.8, 2.2), (3.0, 4.4)]; y = Y0          # fenêtres hautes à gauche
    for a, b in ys: V += [[(-X, y, 0), (-X, a, 0), (-X, a, H), (-X, y, H)], [(-X, a, 0), (-X, b, 0), (-X, b, zb), (-X, a, zb)], [(-X, a, zh), (-X, b, zh), (-X, b, H), (-X, a, H)]]; y = b
    V += [[(-X, y, 0), (-X, BAIE, 0), (-X, BAIE, H), (-X, y, H)]]; e = .22
    for a, b in ys: V += [[(-X, a, zb), (-X, b, zb), (-X - e, b, zb), (-X - e, a, zb)], [(-X, a, zh), (-X, b, zh), (-X - e, b, zh), (-X - e, a, zh)], [(-X, a, zb), (-X, a, zh), (-X - e, a, zh), (-X - e, a, zb)], [(-X, b, zb), (-X, b, zh), (-X - e, b, zh), (-X - e, b, zb)]]
    link(quads("murs", V, mur)); m = material("huisserie", (.030, .028, .026), .38, .3); b = Bois(81); zt = 2.72                           # baies du fond : montants fins
    for x in (-X + .03, -1.12, 1.12, X - .03): b.piece((.06, .10, zt), (x, BAIE + .02, zt / 2), 2, .004)
    b.piece((2 * X, .094, .07), (0, BAIE + .019, .035), 0, .004); b.piece((2 * X, .094, .07), (0, BAIE + .019, zt - .035), 0, .004)
    for a, b2 in ys:
        for y in (a + .02, (a + b2) / 2, b2 - .02): b.piece((.05, .04, zh - zb), (-X - .10, y, (zb + zh) / 2), 2, .002)
        for z in (zb + .02, zh - .02): b.piece((.046, b2 - a, .04), (-X - .101, (a + b2) / 2, z), 1, .002)
    b.objet("huisseries", m); link(quads("linteau", [[(-X, BAIE, zt), (X, BAIE, zt), (X, BAIE, H), (-X, BAIE, H)]], mur))
    if mer_: R["mer"] = mer(teinte=tm)
    if so: h, a_ = math.radians(so[0]), math.radians(so[1]); R["soleil"] = sun((-math.cos(h) * math.cos(a_), math.cos(h) * math.sin(a_), math.sin(h)), so[2], so[3], so[4])
    R["jour"].append(area((0, BAIE - .06, 1.45), (0, 0, .9), 6.2, pb[0] * jour, pb[1], "jour_baies", 140, 2.4)); R["jour"][-1].visible_camera = False
    for a, b2 in ys: R["jour"].append(area((-X - .30, (a + b2) / 2, 1.95), (0, (a + b2) / 2 - .2, .75), b2 - a, pg[0] * jour, pg[1], "jour_gauche", 130, 1.4)); R["jour"][-1].visible_camera = False
    if table: R["table"], R["plateau"] = grande_table()
    return R


# ------------------------------------------------------------------ objets de réunion
def texte(txt, taille, mat, gras="Medium", nom="texte", espace=1.06, relief=0.):
    """texte plat dans le plan xz, tourné vers -y, centré ; taille = hauteur des capitales (m) → objet"""
    c = bpy.data.curves.new(nom, "FONT"); c.body = txt; c.font = bpy.data.fonts.load(POLICE % gras, check_existing=True); c.align_x, c.align_y = "CENTER", "CENTER"; c.size = taille / .72; c.space_character = espace; c.space_line = 1.02; c.fill_mode = "FRONT" if not relief else "BOTH"; c.extrude = relief; c.resolution_u = 6
    o = link(bpy.data.objects.new(nom, c)); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(mat); return o


def papier(nom="carte", teinte=(.80, .78, .73)):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = material(nom, teinte, .62, 0., Specular_IOR_Level=.3); wire(m, bump(m, noise(m, objco(m), 420, 4, .6), .000035, .5), "Normal"); return m


def porte_nom(txt, loc=(0, 0, 0), rz=0., taille=.020, blanc=False, l=.215, h=.074, nom="porte_nom", encre=(.012, .055, .026), mat=None):
    """cale d'okoumé fendue, comme celle du téléphone de Charles, et sa carte"""
    e = vide(nom, loc); e.rotation_euler = (0, 0, rz); c = cale(nom + "_cale", mat, l + .012, .046, .026); c.parent = e; s = Solide(); s.bloc(rect(l, h, .0025, 4, 0, h / 2), .0004, -.0004, .0001, 0, 1); k = s.objet(nom + "_carte", [papier()]); k.parent = e; k.location = (0, -.0046, .0135); k.rotation_euler = (math.radians(-6), 0, 0)
    if not blanc: t = texte(txt, taille, material(nom + "_encre", encre, .55), "Bold"); t.parent = k; t.location = (0, -.00055, h * .56)
    return e


def micro(loc=(0, 0, 0), rz=0., allume=False, nom="micro"):
    """micro de table à col de cygne, tourné vers -y"""
    e = vide(nom, loc); e.rotation_euler = (0, 0, rz); n = material("micro_noir", (.014, .014, .015), .42, .2); g = material("micro_gomme", (.012, .012, .012), .8); tour(nom + "_pied", [(0, 0), (48, 0, 1), (50, 6, 3), (45, 20, 6), (14, 25, 5), (6, 34, 2), (0, 34)], n, 72, parent=e)
    P = [(0, 0, 30), (0, 1, 90), (0, 0, 160), (0, -12, 225), (0, -38, 275), (0, -66, 300)]; Q = affine(np.array(P, float), 10); o = tige(nom + "_col", Q, 3.1, n, e, 16); o.parent = e
    a = Vector(Q[-1]) - Vector(Q[-4]); a.normalize(); q = a.to_track_quat("Z", "Y"); t = tour(nom + "_tete", [(0, -2), (5.6, -2, 1), (6.6, 3, 1), (6.6, 12, .5), (8.2, 13, 1), (9.4, 24, 5), (8.6, 46, 6), (0, 52, 6)], g, 48, parent=e); t.rotation_mode = "QUATERNION"; t.rotation_quaternion = q; t.location = Vector(Q[-1]) * 1e-3
    m, sf = nu(nom + "_voyant"); em = N_(m, "ShaderNodeEmission", {0: (.10, 1., .32), 1: 14. if allume else .02}); m.node_tree.links.new(em.outputs[0], sf); v = tour(nom + "_bague", [(6.7, 8.4), (7.1, 8.4, .2), (7.1, 11.2, .2), (6.7, 11.2)], m, 48, parent=e); v.rotation_mode = "QUATERNION"; v.rotation_quaternion = q; v.location = Vector(Q[-1]) * 1e-3
    return {"vide": e, "voyant": em.inputs[1]}


def _verre():
    v = bpy.data.materials.get("verre_table") or verre_mince("verre_table", voile=.25, refl=1.5); e = bpy.data.materials.get("eau")
    if e is None:                                                        # eau : transparente, à peine teintée, sa surface brille
        e, sf = nu("eau"); f = N_(e, "ShaderNodeFresnel", {0: 1.33}).outputs[0]; t = N_(e, "ShaderNodeBsdfTransparent", {0: (.90, .945, .95, 1)}).outputs[0]; g = N_(e, "ShaderNodeBsdfGlossy", {0: (1, 1, 1, 1), 1: .02}).outputs[0]; e.node_tree.links.new(N_(e, "ShaderNodeMixShader", {0: f, 1: t, 2: g}).outputs[0], sf)
    return v, e
def verre_eau(loc=(0, 0, 0), plein=.62, h=92, r=34, nom="verre"):
    v, e = _verre(); o = vide(nom, loc); a = tour(nom + "_v", [(0, 0), (r - 5, 0, 2), (r, h, .5), (r - 1.7, h, .5), (r - 6.4, 7, 3), (0, 6)], v, 72, parent=o); z = 6.4 + (h - 8) * plein; k = (z - 7) / (h - 7); rr = (r - 6.4) + 4.7 * k - .3; b = tour(nom + "_e", [(0, 6.6), (r - 6.9, 7.4, 3), (rr, z, .4), (0, z)], e, 72, parent=o); a.visible_shadow = False; return o
def carafe(loc=(0, 0, 0), nom="carafe"):
    v, e = _verre(); o = vide(nom, loc); a = tour(nom + "_v", [(0, 0), (46, 0, 6), (50, 95, 40), (30, 178, 30), (27, 214, 10), (33, 246, 2), (31, 246, .5), (25, 214, 10), (28, 178, 30), (47.6, 95, 40), (43, 6, 5), (0, 6)], v, 96, parent=o); tour(nom + "_e", [(0, 6.6), (42.3, 6.9, 5), (46.9, 95, 40), (38, 138, 20), (0, 138)], e, 96, parent=o); a.visible_shadow = False; return o
def sous_main(loc=(0, 0, 0), rz=0., l=.30, p=.215, nom="bloc_notes"):
    """bloc de papier blanc, bien droit sauf une feuille"""
    b = Bois(int(abs(loc[0]) * 97 + abs(loc[1]) * 131) + 1); b.piece((p, l, .006), (0, 0, .003), 1, .0006); b.piece((p, l, .0006), (.002, -.003, .0064), 1, .0002, 1, Matrix.Rotation(.018, 3, "Z")); o = b.objet(nom, papier()); o.location = loc; o.rotation_euler = (0, 0, rz); return o


def chaise_sans_trou(mat=None, nom="chaise_simple"):
    c = collection(nom); chaise(4, [], mat or okoume("okoume_chaise"), c); return c


def dos(nom="conseiller", loc=(0, 0, 0), rz=0., descend=.40):
    """personne assise vue de dos (corps debout descendu dans le sol) : seulement floue, derrière un dossier"""
    from bl_gens import personne
    return personne(nom, (loc[0], loc[1], -descend), rz=rz, lampe=0)
