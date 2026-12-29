"""f03_commun.py : la salle de réunion habillée, commune aux lots B, C et D (à importer après b3d.reset()). Mètres. Mêmes repères que ch_salle.py :
table le long de y, de y = -2,90 à +2,90, dessus à z = TABLE = 0,745 ; la mer au fond (+y) ; fenêtres à gauche (x = -3,3).
  decor_salle(moment="jour", gens=True, chaises=True, objets=True, plantes=True, rideaux=True, lampes=True, libre=(), places=None, graine=4)
      appelle salle(moment) (« jour », « soir » ou « matin »), puis habille : sol clair poli, mur de tasseaux d'okoumé à droite, poutres, rideaux de lin, plantes, suspensions de raphia,
      chaises toutes différentes, personnes assises (de dos, jamais de visage), papiers, verres, carafe, micros sur la table.
      regard : point (x, y) que tout le monde regarde (par défaut la mer, au fond : on ne voit alors que des dos) ; None : chacun droit devant soi.
      libre : intervalles de y où ne rien poser sur la table ni asseoir personne, par exemple libre=[(-.6, .5)] ; places : liste PLACES à fournir soi-même (voir plus bas).
      → le dictionnaire de salle() plus "gens", "chaises", "objets" (listes de vides, à cacher ou déplacer), "micros" (liste de {"vide", "voyant"}), "lampes" (liste de {"vide", "feu", "prise"}), "rideaux", "plantes".
  assis(nom, loc, rz, …)   une personne assise (hanches pliées, avant-bras sur la table) ; elle regarde vers +y quand rz = 0 ; loc = milieu du siège, au sol
  siege(modele, loc, rz)   pose une chaise de la bibliothèque ; elle regarde vers +y quand rz = 0
  feuille(loc, rz), cahier(loc, rz), stylo(loc, rz), lunettes(loc, rz), pile(loc, rz)   petits objets de réunion
  veste_dossier(loc, rz)   une veste posée sur un dossier de chaise"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_salle import *
import ch_atelier as _A
from f03_assis import assis, coiffe, vivants, balance
H_ = math.pi / 2; X_, Y0_, HT = 3.3, -6.4, 3.1


# ------------------------------------------------------------------ matières du décor
def lin(nom="lin", teinte=(.80, .73, .62), passe=.42):
    """lin clair : trame, un peu de lumière au travers"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = material(nom, teinte, .88, 0., Sheen_Weight=.15, Sheen_Roughness=.5, Specular_IOR_Level=.15); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); uv = uvco(m); f1 = noise(m, uv, 1., 3, .6, scl=(260, 9, 1)); f2 = noise(m, uv, 1., 3, .6, scl=(9, 260, 1)); t = math_(m, "ADD", math_(m, "MULTIPLY", f1, .5), math_(m, "MULTIPLY", f2, .5)); g = noise(m, uv, 1.3, 4, .6)
    c = mixc(m, remap(m, t, .36, .64), tuple(.84 * x for x in teinte), tuple(min(1, 1.06 * x) for x in teinte)); c = mixc(m, math_(m, "MULTIPLY", remap(m, g, .40, .75), .25), c, tuple(.80 * x for x in teinte)); wire(m, c, "Base Color"); wire(m, bump(m, t, .0004, .6), "Normal")
    tl = N_(m, "ShaderNodeBsdfTranslucent", {0: c}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: passe, 1: principled(m).outputs[0], 2: tl}).outputs[0], out.inputs["Surface"]); return m


def sol_clair():
    """grands carreaux de pierre claire polie, joints fins, traces de pas"""
    m = material("sol_clair", (.42, .36, .29), .22, 0., Specular_IOR_Level=.5); po = monde_(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: po}).outputs; pas = .80; nz = noise(m, po, 1.1, 6, .62); gr = noise(m, po, 46, 5, .68); gr2 = noise(m, po, 190, 3, .6)
    u, v = (math_(m, "DIVIDE", math_(m, "ADD", x, d), pas) for x, d in ((q[0], .31), (q[1], .17))); a = N_(m, "ShaderNodeTexWhiteNoise", {0: N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "FLOOR", u), 1: math_(m, "FLOOR", v)}).outputs[0]}, noise_dimensions="2D").outputs[0]
    j = math_(m, "MAXIMUM", *(math_(m, "GREATER_THAN", math_(m, "ABSOLUTE", math_(m, "SUBTRACT", math_(m, "FRACT", x), .5)), .5 - .0022 / pas) for x in (u, v)))
    c = mixc(m, remap(m, nz, .30, .72), (.50, .435, .35), (.37, .305, .235)); c = mixc(m, remap(m, gr, .52, .72), c, (.60, .54, .45)); c = mixc(m, math_(m, "MULTIPLY", remap(m, gr2, .60, .74), .55), c, (.17, .13, .10)); k = math_(m, "MULTIPLY_ADD", a, .22, .89); c = mixc(m, 1., c, N_(m, "ShaderNodeCombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY"); c = mixc(m, j, c, (.12, .10, .08)); wire(m, c, "Base Color")
    tr = noise(m, etire(m, po, (1.6, .9, 1)), 2.2, 5, .6); ro = math_(m, "ADD", remap(m, tr, .35, .72, .10, .30), math_(m, "MULTIPLY", j, .5), clamp_=True); wire(m, ro, "Roughness"); wire(m, bump(m, math_(m, "MULTIPLY", j, -1.), .0008, .6, bump(m, nz, .0009, .35)), "Normal"); return m


def table_matiere(nom="table_belle"):
    """okoumé huilé de la grande table : dessin du bois lisible, reflets tendus, usage"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = bois_(nom, "okoume_veneer", 1.35, (.50, .225, .098), (.13, .30), .55, .30, .28, .20, .24, 2.7)
    for n in m.node_tree.nodes:
        if n.type == "BUMP" and n.inputs["Distance"].default_value < 1e-4: n.inputs["Strength"].default_value *= .35
    return m


def fonce_table(k=(.64, .70, .72), veine=1.15, nom="table_belle"):
    """pour un plan serré ou vu d'en haut : bois plus profond (couleur multipliée par k, dessin plus marqué) ; à appeler après decor_salle()"""
    m = table_matiere(nom); p = principled(m); c = p.inputs["Base Color"].links[0].from_socket; g = m.node_tree.nodes.new("ShaderNodeGamma"); m.node_tree.links.new(c, g.inputs[0]); g.inputs[1].default_value = veine; wire(m, mixc(m, 1., g.outputs[0], tuple(k), "MULTIPLY"), "Base Color"); return m


def fil_table(force=1., nom="table_belle"):
    """pour un plan au ras du bois : fil long, pores fins et creux, et la peau d'orange du vernis atténuée ; à appeler après fonce_table()"""
    m = table_matiere(nom); p = principled(m); uv = uvco(m); c = p.inputs["Base Color"].links[0].from_socket
    for n in m.node_tree.nodes:
        if n.type == "BUMP": n.inputs["Strength"].default_value *= .30
    f1 = noise(m, uv, 1., 4, .58, scl=(7, 330, 1)); f2 = noise(m, uv, 1., 3, .6, scl=(60, 1900, 1)); z = noise(m, uv, 1., 3, .55, scl=(3, 40, 1)); po = math_(m, "MULTIPLY", remap(m, f2, .585, .66), remap(m, z, .38, .60))
    c = mixc(m, math_(m, "MULTIPLY", remap(m, f1, .36, .64), .55 * force), c, (.60, .52, .44), "MULTIPLY"); c = mixc(m, math_(m, "MULTIPLY", po, .70 * force), c, (.30, .20, .14), "MULTIPLY"); wire(m, c, "Base Color")
    n_ = p.inputs["Normal"].links[0].from_socket if p.inputs["Normal"].links else None; h = math_(m, "ADD", math_(m, "MULTIPLY", po, -1.), math_(m, "MULTIPLY", f1, .5)); wire(m, bump(m, h, .00007, .55, n_) if n_ else bump(m, h, .00007, .55), "Normal")
    r = p.inputs["Roughness"].links; wire(m, math_(m, "ADD", r[0].from_socket if r else p.inputs["Roughness"].default_value, math_(m, "MULTIPLY", po, .25), clamp_=True), "Roughness"); return m


def allege(limite=1024):
    """beaucoup de sièges et d'objets : textures ramenées à cette taille au calcul (la mémoire passe de 5 à 2 Go) ; à garder pour les plans larges"""
    c = bpy.context.scene; c.render.use_simplify = True; c.cycles.texture_limit_render = str(limite)


def raphia(nom="raphia"):
    """fibres tressées, dorées, un peu translucides"""
    m = material(nom, (.52, .34, .16), .75, 0., Specular_IOR_Level=.25); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); a, ra, z = polaire(m); f = math_(m, "SINE", math_(m, "MULTIPLY", a, 54.)); h = math_(m, "SINE", math_(m, "MULTIPLY", math_(m, "ADD", z, math_(m, "MULTIPLY", ra, .6)), 520.)); t = math_(m, "MULTIPLY", f, h); g = noise(m, objco(m), 30, 4, .6)
    c = mixc(m, remap(m, t, -.9, .9), (.30, .175, .070), (.66, .46, .24)); c = mixc(m, remap(m, g, .4, .7, 0., .35), c, (.26, .15, .06)); wire(m, c, "Base Color"); wire(m, bump(m, t, .0025, .8), "Normal"); tl = N_(m, "ShaderNodeBsdfTranslucent", {0: c}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: .30, 1: principled(m).outputs[0], 2: tl}).outputs[0], out.inputs["Surface"]); return m


# ------------------------------------------------------------------ le dehors et la lumière
DEHORS = {  # ciel, azimut du ciel mis dans l'axe de la salle, force vue (caméra, reflets), force qui éclaire ; panneau des baies (énergie, couleur) ; fenêtres de gauche ; soleil (hauteur, azimut depuis la gauche vers la mer, énergie, couleur, diamètre) ; mer près, mer loin, brume de l'horizon (couleur, force)
    "jour": ("kloofendal_48d_partly_cloudy_puresky", 108., 1.95, .60, (34, (.90, .95, 1.)), (15, (.88, .94, 1.)), (19., 36., 26., (1., .78, .54), .8), (.012, .105, .105), (.006, .040, .062), ((.62, .70, .78), .62)),
    "matin": ("rustig_koppie_puresky", 52., 1.15, .80, (52, (.93, .97, 1.)), (24, (.92, .96, 1.)), (25., 42., 24., (1., .87, .70), .8), (.010, .110, .130), (.006, .050, .095), ((.66, .75, .84), .62)),
    "soir": ("belfast_sunset_puresky", -49., .16, .16, (13, (1., .60, .30)), (3.5, (.55, .66, 1.)), (4.6, 82., 2.2, (1., .50, .20), 1.4), (.010, .018, .024), (.008, .014, .022), ((1., .52, .24), .30))}


def mer_vivante(pres, loin, brume):
    """houle, risées et traînées de vent ; l'horizon se perd un peu dans la brume ; les vaguelettes trop fines pour l'image deviennent du flou de reflet (rien ne scintille)"""
    o = bpy.data.objects.get("mer"); m = material("mer_vivante", loin, .15, 0., IOR=1.33, Specular_IOR_Level=.5); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); po = monde_(m); y = N_(m, "ShaderNodeSeparateXYZ", {0: po}).outputs[1]; ly = math_(m, "LOGARITHM", math_(m, "MAXIMUM", y, 8.), 10.)
    r1 = noise(m, etire(m, po, (.0016, .0085, 1)), 1., 5, .62); r2 = noise(m, etire(m, po, (.012, .060, 1)), 1., 4, .6); c = mixc(m, remap(m, ly, 1.9, 3.1), pres, loin); c = mixc(m, math_(m, "MULTIPLY", remap(m, r1, .40, .66), .60), c, tuple(.42 * x for x in loin)); c = mixc(m, math_(m, "MULTIPLY", remap(m, r2, .52, .74), .40), c, tuple(min(1, 1.9 * x + .004) for x in pres))
    ec = noise(m, etire(m, po, (.22, .75, 1)), 1., 3, .55); c = mixc(m, math_(m, "MULTIPLY", math_(m, "MULTIPLY", remap(m, ec, .70, .76), remap(m, r2, .45, .60)), remap(m, ly, 2.7, 2.1, 0., .75)), c, (.62, .68, .70)); wire(m, c, "Base Color"); wire(m, remap(m, ly, 1.7, 3.2, .10, .42), "Roughness")
    n = None
    for e, d, det, a, b in ((.035, .60, 3, 3.6, 2.9), (.16, .17, 3, 2.9, 2.3), (.60, .045, 2, 2.4, 1.9)): h = math_(m, "MULTIPLY", noise(m, etire(m, po, (1, 2.4, 1)), e, det, .55), remap(m, ly, a, b)); n = bump(m, h, d, .9, n)
    wire(m, n, "Normal"); em = N_(m, "ShaderNodeEmission", {0: brume[0], 1: brume[1]}).outputs[0]; k = remap(m, ly, 2.75, 3.95, 0., .85); m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: k, 1: principled(m).outputs[0], 2: em}).outputs[0], out.inputs["Surface"])
    if o: o.data.materials.clear(); o.data.materials.append(m)
    return m


def eclaire(R, moment, ciel=None):
    """remplace le ciel, la mer et les forces de lumière de salle() par celles de ce décor"""
    c, az, vue, force, pb, pg, so, m1, m2, br = DEHORS[moment]; w = bpy.context.scene.world; R["monde"] = hdri(c, az - 90. if moment != "soir" else -139., force, tint={"jour": (.84, 1., 1.02), "matin": (.95, 1., .99)}.get(moment)); R["ciel"] = deux_forces(vue, force); bpy.data.worlds.remove(w); mer_vivante(m1, m2, br); J = R["jour"]; J[0].data.energy, J[0].data.color = pb
    for l in J[1:]: l.data.energy, l.data.color = pg
    h, a = math.radians(so[0]), math.radians(so[1]); S = R["soleil"]; S.rotation_euler = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))).to_track_quat("Z", "Y").to_euler(); S.data.energy, S.data.color, S.data.angle = so[2], so[3], math.radians(so[4])


# ------------------------------------------------------------------ rideaux, mur, plafond, plantes, lampes
def rideau(nom, p0, p1, z0, z1, mat=None, plis=.125, amp=.050, graine=1):
    """pan de tissu froncé entre deux points du sol (x, y) ; plis serrés en haut, plus larges en bas ; un ourlet"""
    g = np.random.default_rng(graine); p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; n_ = np.array([-d[1], d[0]]); k = max(2, int(round(L / plis))); n, m = k * 14 + 1, 26; u = np.linspace(0, 1, n); v = np.linspace(0, 1, m)[:, None]
    ph = np.interp(u, np.linspace(0, 1, k + 1), np.r_[0, np.cumsum(g.uniform(.72, 1.30, k))]); ph = ph / ph[-1] * k * TAU; am = amp * np.interp(u, np.linspace(0, 1, k + 1), g.uniform(.65, 1.25, k + 1)); w = np.sin(ph + .55 * np.sin(v * 2.1 + ph * .11)); o = am * (.42 + .58 * v ** .7) * (np.sign(w) * np.abs(w) ** .80) + .018 * np.sin(v * 3.1 + u * 9 + graine) * v
    s = u * L + .32 * am * np.sin(2 * ph) * (.4 + .6 * v); s = s + v * .02 * np.sin(u * 5 + graine); z = z1 + (z0 - z1) * v + .004 * np.sin(ph * .5) * (v > .97); V = np.stack([p0[0] + d[0] * s + n_[0] * o, p0[1] + d[1] * s + n_[1] * o, np.broadcast_to(z, o.shape)], -1); N = normales(V); U = np.stack(np.broadcast_arrays(u * L * 1.9, v * (z1 - z0)), -1)
    return npmesh(nom, V.reshape(-1, 3), grille(m, n, False), mat or lin(), N.reshape(-1, 3), U.reshape(-1, 2))


def tasseaux(y0=Y0_, y1=BAIE, x=X_, pas=.108, large=.072, prof=.042, haut=HT, mat=None):
    """mur de tasseaux d'okoumé sur fond sombre"""
    b = Bois(91); g = np.random.default_rng(12); y = y0 + pas / 2
    while y < y1 - .03: b.piece((prof, large, haut - .10), (x - prof / 2 - .012, y + g.uniform(-.0015, .0015), .10 + (haut - .10) / 2), 2, .0035, 1); y += pas
    o = b.objet("tasseaux", mat or bois_("okoume_mur", "okoume_veneer", 1.6, (.44, .205, .095), (.28, .40), .12, .25, .8, .25, .38, 2.0)); f = material("fond_tasseaux", (.028, .018, .012), .8); link(quads("fond_tasseaux", [[(x - .010, y1, 0), (x - .010, y0, 0), (x - .010, y0, haut), (x - .010, y1, haut)]], f)); q = Bois(92); q.piece((.03, y1 - y0, .10), (x - .030, (y0 + y1) / 2, .05), 1, .003); q.objet("plinthe", f); return o


def poutres(mat):
    b = Bois(93)
    for y in np.arange(-5.6, 5.2, 1.35): b.piece((2 * X_ - .02, .085, .17), (0, y, HT - .083), 0, .004)
    return b.objet("poutres", mat)


def pot(loc, r=.19, h=.30, teinte=(.50, .20, .095), nom="pot"):
    """pot de terre ou d'émail, et sa terre"""
    m = material(nom, teinte, .55, 0., Specular_IOR_Level=.35); co = objco(m); wire(m, mixc(m, remap(m, noise(m, co, 9, 5, .6), .35, .7), teinte, tuple(.62 * x for x in teinte)), "Base Color"); wire(m, bump(m, noise(m, co, 60, 4, .6), .0012, .5), "Normal"); R, Z = r * 1e3, h * 1e3
    o = tour(nom, [(0, 0), (R * .66, 0, 8), (R * .92, Z * .55, 120), (R, Z * .90, 40), (R * 1.03, Z, 6), (R * .93, Z, 5), (R * .90, Z * .86, 20)], m, 72); o.location = loc; t = material(nom + "_terre", (.030, .018, .011), .95); q = tour(nom + "_terre", [(0, Z * .91), (R * .93, Z * .89)], t, 48); q.location = loc; return o


def plante(loc, quoi="pachira_d", rz=0., ech=1., teinte=(.50, .20, .095), r=.20, h=.32):
    """pachira_a (0,8 m), pachira_c (1,1 m), pachira_d (1,9 m), calathea (0,42 m), philodendron (pot compris)"""
    if quoi == "philodendron": return [_A._ajoute("potted_plant_02", loc, rz, ech=ech)]
    aid, noms, cx, cy, pos = {"pachira_a": ("pachira_aquatica_01", ["pachira_aquatica_01_leaves_a", "pachira_aquatica_01_bark_a"], -1.975, .01, .02), "pachira_c": ("pachira_aquatica_01", ["pachira_aquatica_01_leaves_c", "pachira_aquatica_01_bark_c"], 2.05, .12, .01), "pachira_d": ("pachira_aquatica_01", ["pachira_aquatica_01_leaves_d", "pachira_aquatica_01_bark_d"], 4.06, .09, .02), "calathea": ("calathea_orbifolia_01", ["calathea_orbifolia_01_a"], -.99, .05, .01)}[quoi]
    pot(loc, r, h, teinte, "pot_" + quoi); c, s = math.cos(rz), math.sin(rz); x, y = cx * ech, cy * ech; return [_A._ajoute(aid, (loc[0] - c * x + s * y, loc[1] - s * x - c * y, loc[2] + h * .88 - pos * ech), rz, ech=ech, noms=noms)]


def suspension(loc, r=.27, h=.24, haut=HT, feu=0., nom="suspension"):
    """abat-jour de raphia tressé au bout d'un fil → {"vide", "feu" (lumière), "prise" (ampoule)}"""
    e = vide(nom, loc); R, Z = r * 1e3, h * 1e3; a = tour(nom + "_abat", [(R, 0, 2), (R * .97, Z * .30, 80), (R * .74, Z * .72, 120), (R * .22, Z, 30), (R * .10, Z * 1.02)], bpy.data.materials.get("raphia") or raphia(), 96, parent=e); m = a.modifiers.new("ep", "SOLIDIFY"); m.thickness = .004; n = bpy.data.materials.get("fil_noir") or material("fil_noir", (.015, .014, .013), .5); f = tige(nom + "_fil", [(0, 0, Z * 1.0), (0, 0, (haut - loc[2]) * 500), (0, 0, (haut - loc[2]) * 1e3)], 2.2, n, e, 10)
    mt, sf = nu(nom + "_amp"); em = N_(mt, "ShaderNodeEmission", {0: (1., .64, .32), 1: 14. if feu else .0}); mt.node_tree.links.new(em.outputs[0], sf); b = tour(nom + "_ampoule", [(0, Z * .40), (22, Z * .44, 14), (30, Z * .58, 16), (12, Z * .80, 5), (12, Z * .95)], mt, 32, parent=e); b.visible_shadow = False
    l = bpy.data.lights.new(nom + "_feu", "POINT"); l.energy, l.color, l.shadow_soft_size = feu, (1., .66, .36), .035; q = link(bpy.data.objects.new(nom + "_feu", l)); q.parent = e; q.location = (0, 0, h * .45); return {"vide": e, "feu": q, "prise": em.inputs[1]}


# ------------------------------------------------------------------ sièges
SIEGES = {  # modèle : (noms à garder, hauteur de l'assise, recul du milieu de l'assise, tour en plus)
    "dining_chair_02": (None, .48, 0., 0.), "painted_wooden_chair_01": (None, .45, 0., 0.), "painted_wooden_chair_02": (["painted_wooden_chair_02"], .46, 0., 0.), "SchoolChair_01": (None, .47, 0., 0.), "GreenChair_01": (None, .47, 0., 0.), "gallinera_chair": (None, .47, 0., 0.), "plastic_monobloc_chair_01": (None, .44, 0., 0.),
    "modern_arm_chair_01": (None, .45, 0., 0.), "ArmChair_01": (None, .45, 0., 0.), "mid_century_lounge_chair": (None, .44, 0., 0.), "wheelchair_01": (None, .50, 0., 0.), "BarberShopChair_01": (None, .60, 0., 0.), "folding_wooden_stool": (None, .44, 0., 0.), "wooden_stool_01": (None, .44, 0., 0.), "painted_wooden_stool": (None, .58, 0., 0.), "metal_stool_01": (None, .88, 0., 0.), "metal_stool_02": (None, .46, 0., 0.), "metal_stool_03": (None, .70, 0., 0.), "bar_chair_round_01": (None, .75, 0., 0.)}
def siege(modele, loc=(0, 0, 0), rz=0.):
    """chaise de la bibliothèque, ou « okoume » (la chaise simple, dossier plein) ; regarde vers +y quand rz = 0"""
    if modele == "okoume":
        c = bpy.data.collections.get("chaise_simple") or chaise_sans_trou(); return instance(c, loc, rz + math.pi, 1., "chaise_okoume")
    noms, _, _, t = SIEGES[modele]; return _A._ajoute(modele, loc, rz + math.pi + t, noms=noms)


# ------------------------------------------------------------------ ce qui traîne sur la table
def feuille(loc=(0, 0, 0), rz=0., l=.297, p=.21, graine=0, ecrit=True, nom="feuille"):
    """feuille de papier un peu gondolée ; lignes grises illisibles"""
    g = np.random.default_rng(graine + int(abs(loc[0]) * 991 + abs(loc[1]) * 577)); n = 13; u, v = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n), indexing="ij"); z = .0004 + .0016 * (np.sin(u * 3 + g.uniform(0, 6)) * np.sin(v * 2.5 + g.uniform(0, 6)) + 1) * .5 + .006 * np.clip(u + v - .72, 0, 1) * g.uniform(.3, 3.); V = np.stack([u * p, v * l, z], -1); N = normales(V); N *= np.sign(N[..., 2:3]); U = np.stack([u + .5, v + .5], -1); m = bpy.data.materials.get("papier_lignes") or papier_lignes(); F = grille(n, n, False)[:, ::-1]
    W = V.reshape(-1, 3); q = F[0]; F = F if np.cross(W[q[1]] - W[q[0]], W[q[2]] - W[q[0]])[2] > 0 else F[:, ::-1]; o = npmesh(nom, W, F, m if ecrit else papier(), N.reshape(-1, 3), U.reshape(-1, 2)); o.location = loc; o.rotation_euler = (0, 0, rz); return o
def papier_lignes():
    """papier tapé : lignes de texte réduites à des traits gris inégaux (rien à lire)"""
    m = material("papier_lignes", (.80, .78, .73), .62, 0., Specular_IOR_Level=.3); q = N_(m, "ShaderNodeSeparateXYZ", {0: uvco(m)}).outputs; al = N_(m, "ShaderNodeObjectInfo").outputs["Random"]; li = math_(m, "MULTIPLY", q[1], 38.); r = math_(m, "FLOOR", li); f = math_(m, "FRACT", li); w = N_(m, "ShaderNodeTexWhiteNoise", {0: N_(m, "ShaderNodeCombineXYZ", {0: r, 1: math_(m, "MULTIPLY", al, 77.)}).outputs[0]}, noise_dimensions="2D").outputs[0]; mots = noise(m, N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", q[0], 34.), 1: math_(m, "MULTIPLY", r, 7.3), 2: math_(m, "MULTIPLY", al, 31.)}).outputs[0], 1., 1, .5)
    k = math_(m, "MULTIPLY", math_(m, "GREATER_THAN", f, .62), math_(m, "GREATER_THAN", mots, .43)); k = math_(m, "MULTIPLY", k, math_(m, "GREATER_THAN", q[0], .11)); k = math_(m, "MULTIPLY", k, math_(m, "LESS_THAN", q[0], math_(m, "MULTIPLY_ADD", math_(m, "POWER", w, 3.), -.55, .89))); k = math_(m, "MULTIPLY", k, math_(m, "GREATER_THAN", q[1], .10)); k = math_(m, "MULTIPLY", k, math_(m, "LESS_THAN", q[1], .90)); k = math_(m, "MULTIPLY", k, math_(m, "GREATER_THAN", w, .10)); wire(m, mixc(m, math_(m, "MULTIPLY", k, .62), (.80, .78, .73), (.10, .10, .11)), "Base Color"); wire(m, bump(m, noise(m, objco(m), 420, 4, .6), .000035, .5), "Normal"); return m
def cahier(loc=(0, 0, 0), rz=0., ouvert=False): return _A._ajoute("binder_notebook", (loc[0] - (math.cos(rz) * (.342 if not ouvert else .025)), loc[1] - math.sin(rz) * (.342 if not ouvert else .025), loc[2] + .002), rz, noms=["binder_notebook" if ouvert else "binder_notebook_closed"])
STYLOS = {"bleu": ("stationery_supplies_pen_blue", -.065, .034, .005), "rouge": ("stationery_supplies_pen_red", -.066, .008, .004), "beau": ("stationery_supplies_pen_fancy", -.071, .065, .005), "crayon": ("stationery_supplies_pencil_used", -.065, -.062, .004), "crayon_neuf": ("stationery_supplies_pencil_new_a", -.066, -.017, .004)}
def stylo(loc=(0, 0, 0), rz=0., quoi="bleu"):
    """stylo couché ; couché le long de x quand rz = 0"""
    n, cx, cz, r = STYLOS[quoi]; e = _A._ajoute("stationery_supplies", (loc[0] - math.cos(rz) * cx, loc[1] - math.sin(rz) * cx, loc[2] - cz + r), rz, noms=[n]); return e
def eau_claire():
    """l'eau et le verre de ch_salle, avec des bords moins noirs (reflets rasants atténués)"""
    from ch_salle import _verre
    v, e = _verre(); t = e.node_tree; mx = next(n for n in t.nodes if n.type == "MIX_SHADER"); src = mx.inputs[0].links[0].from_socket if mx.inputs[0].links else None
    if src is not None and src.node.type != "MATH": k = t.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .42; t.links.new(src, k.inputs[0]); t.links.new(k.outputs[0], mx.inputs[0])
def lunettes(loc=(0, 0, 0), rz=0.): return _A._ajoute("round_spectacles", (loc[0], loc[1], loc[2] + .024), rz)
def pile(loc=(0, 0, 0), rz=0., n=4, graine=1):
    """quelques feuilles, pas tout à fait alignées"""
    g = np.random.default_rng(graine); return [feuille((loc[0] + g.normal(0, .006), loc[1] + g.normal(0, .006), loc[2] + i * .0011), rz + g.normal(0, .05), graine=graine * 10 + i, ecrit=i == n - 1 or i % 2 == 0) for i in range(n)]


# ------------------------------------------------------------------ micro dont le voyant se voit de loin
def micro_feg(loc=(0, 0, 0), rz=0., nom="micro", allume=False, lampe=True):
    """micro() de ch_salle, bague un peu plus grande, et un anneau lumineux au pied (il se reflète dans la table) → {"vide", "prises", "lampe"} ; allumer(M, v, f) règle le tout"""
    M = micro(loc, rz, False, nom); b = bpy.data.objects[nom + "_bague"]; b.scale = (1.3, 1.3, 2.1); b.data.materials[0].cycles.emission_sampling = "NONE"; m, sf = nu(nom + "_anneau"); em = N_(m, "ShaderNodeEmission", {0: (.10, 1., .32), 1: .02}); m.node_tree.links.new(em.outputs[0], sf); m.cycles.emission_sampling = "NONE"; a = tour(nom + "_anneau", [(50.4, 2.2), (52.2, 2.8), (52.4, 6.2), (50.4, 7.0)], m, 72, parent=M["vide"]); a.visible_shadow = False
    R = {"vide": M["vide"], "prises": [(M["voyant"], 40.), (em.inputs[1], 9.)], "lampe": None}
    if lampe: l = bpy.data.lights.new(nom + "_vert", "POINT"); l.energy, l.color, l.shadow_soft_size = 0., (.12, 1., .36), .02; q = link(bpy.data.objects.new(nom + "_vert", l)); q.parent = M["vide"]; q.location = (0, -.09, .05); R["lampe"] = q
    if allume: allumer(R, 1.)
    return R
def allumer(M, v, f=None):
    """v : 0 éteint, 1 allumé (plus de 1 : éclat) ; f : pose les clés des matières (la lampe est à donner à run())"""
    for p, k in M["prises"]:
        p.default_value = .02 + k * v
        if f is not None: p.keyframe_insert("default_value", frame=f)
    if M["lampe"]: M["lampe"].data.energy = .05 * v


# ------------------------------------------------------------------ le grand copeau blond (même famille que celui de l'atelier, plan f02b)
def copeau_blond(nom="copeau_blond", trans=.46, clair=(.90, .67, .41)):
    m = material(nom, clair, .58, 0., Specular_IOR_Level=.35); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); uv = uvco(m); a = noise(m, etire(m, uv, (16, 460, 1)), 1., 4, .62); b_ = noise(m, etire(m, uv, (40, 1500, 1)), 1., 2, .55); c = mixc(m, remap(m, a, .30, .72), tuple(.72 * x for x in clair), tuple(min(1., 1.10 * x) for x in clair)); c = mixc(m, math_(m, "MULTIPLY", remap(m, b_, .60, .74), .40), c, (.42, .21, .10))
    wire(m, c, "Base Color"); wire(m, bump(m, math_(m, "ADD", a, math_(m, "MULTIPLY", b_, .5)), .00016, .7), "Normal"); t = N_(m, "ShaderNodeBsdfTranslucent", {0: c}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: trans, 1: principled(m).outputs[0], 2: t}).outputs[0], out.inputs["Surface"]); return m


def grand_copeau(nom="grand_copeau", mat=None, tours=2.7, r0=.0075, r1=.0265, large=.030, pas=.0095, graine=12):
    """long ruban de bois enroulé, axe y, centré ; bords un peu inégaux, bout effilé → objet"""
    g = np.random.default_rng(graine); n, k = 220, 9; t = np.linspace(0, 1, n); th = t * tours * TAU; r = r0 + (r1 - r0) * t ** .92 * (1 + .035 * np.sin(th * 1.3 + 1.) + .02 * np.sin(th * 2.9)); L = np.cumsum(np.r_[0, np.hypot(np.diff(r), r[1:] * np.diff(th))]); ax = pas * th / TAU * (1 + .15 * np.sin(th * .7)); C = np.stack([r * np.cos(th), ax, r * np.sin(th)], 1)
    w = large * np.clip(np.minimum(.35 + t / .10, (1 - t) / .10), .05, 1) ** .8 * (1 + .05 * np.sin(L * 310) + .03 * np.sin(L * 790 + 2)); v = np.linspace(-.5, .5, k); pente = .16 + .08 * np.sin(th * .55); V = C[:, None] + np.stack([np.cos(th)[:, None] * pente[:, None] * w[:, None] * v * .35, w[:, None] * v, np.sin(th)[:, None] * pente[:, None] * w[:, None] * v * .35], -1) + (np.stack([np.cos(th), 0 * th, np.sin(th)], 1) * (.00022 * np.sin(L * 190 + 2 * np.sin(L * 61)))[:, None])[:, None] * np.abs(v)[None, :, None] * 2; N = normales(V); U = np.stack(np.broadcast_arrays(L[:, None], w[:, None] * v), -1); W = V.reshape(-1, 3); W = W - (W.min(0) + W.max(0)) / 2
    return npmesh(nom, W, grille(n, k, False), mat or copeau_blond(), N.reshape(-1, 3), U.reshape(-1, 2))


GRAND = dict(graine=9, longueur=.150, large=.0092, r0=.0056, r1=.0122, pas=.0095)      # le grand copeau du plan f02b (mêmes nombres) : ruban ouvert en tire-bouchon
def copeau_raccord(nom="grand_copeau", mat=None, n=360, **k):
    """le copeau qui s'envole à la fin de f02b, exactement la même forme (celle de ch_atelier.copeau, plus finement découpée), centré ; axe y → objet"""
    k = {**GRAND, **k}; h = np.random.default_rng(k["graine"]); L = k["longueur"] * h.uniform(.6, 1.35); q = np.linspace(0, L, n); r = np.linspace(k["r0"], k["r1"], n) * (1 + .10 * np.sin(q * h.uniform(60, 120) + h.uniform(0, 6))); th = np.cumsum(np.r_[0, np.diff(q)] / r); ax = k["pas"] * th / TAU * h.uniform(.4, 1.6); C = np.stack([r * np.cos(th), ax, r * np.sin(th)], 1); w = k["large"] * h.uniform(.7, 1.15) * np.clip(np.minimum(q / .012, (L - q) / .02), .12, 1) * (1 + .06 * np.sin(q * 900)); v = np.linspace(-.5, .5, 7)
    V = C[:, None] + np.stack([np.zeros((n, 7)), w[:, None] * v, .0012 * np.sin(v * 9 + q[:, None] * 160)], -1); N = normales(V); U = np.stack(np.broadcast_arrays(q[:, None], w[:, None] * v), -1); W = V.reshape(-1, 3); return npmesh(nom, W - (W.min(0) + W.max(0)) / 2, grille(n, 7, False), mat or copeau_blond("copeau_raccord", .48, (.88, .63, .41)), N.reshape(-1, 3), U.reshape(-1, 2))


def veste_dossier(loc=(0, 0, 0), rz=0., h=.95, l=.42, teinte=(.055, .065, .095), recul=.24, graine=1):
    """une veste posée sur un dossier de chaise : loc = milieu du siège au sol, rz comme le siège (il regarde vers +y quand rz = 0) ; h : hauteur du dossier ; recul : distance du milieu du siège au dossier → vide"""
    g = np.random.default_rng(graine); e = vide("veste", loc); e.rotation_euler = (0, 0, rz); m = material("veste_%d" % len(bpy.data.materials), teinte, .85, 0., Sheen_Weight=.25, Specular_IOR_Level=.2); co = objco(m); t = noise(m, etire(m, co, (1100, 1100, 1100)), 1., 2, .5); wire(m, mixc(m, remap(m, t, .35, .65), tuple(.75 * x for x in teinte), tuple(1.2 * x for x in teinte)), "Base Color"); wire(m, bump(m, t, .0003, .6), "Normal")
    n, k = 61, 58; u = np.linspace(-1, 1, n)[None]; v = np.linspace(0, 1, k)[:, None]; L = np.array([(.055, h - .30), (.050, h - .15), (.040, h - .03), (.020, h + .010), (-.004, h + .016), (-.028, h - .004), (-.040, h - .07), (-.048, h - .22), (-.056, h - .40), (-.066, h - .60)]); q = np.linspace(0, 1, len(L)); yy, zz = np.interp(v, q, L[:, 0]), np.interp(v, q, L[:, 1]); ar = np.clip((v - .45) / .55, 0, 1); av = np.clip((.40 - v) / .4, 0, 1)
    w = l / 2 * (1.02 + .20 * ar - .05 * av); p1, p2 = g.uniform(0, 6, 2); pli = (.010 + .020 * ar) * np.sin(u * 5.2 + p1 + ar * .8) * (ar + .25 * av) + .008 * np.sin(u * 11 + p2 + v * 3) * ar; bom = -.022 * (1 - u ** 2) * (v > .5); z = zz - .055 * np.abs(u) ** 2.6 + .012 * np.sin(u * 3 + p2) * ar; V = np.stack(np.broadcast_arrays(u * w, -recul + yy - pli + bom + .03 * np.abs(u) ** 3 * ar, z), -1); N = normales(V); o = npmesh("veste_corps", V.reshape(-1, 3), grille(k, n, False), m, N.reshape(-1, 3), np.stack(np.broadcast_arrays(u, v), -1).reshape(-1, 2)); o.parent = e; q_ = o.modifiers.new("ep", "SOLIDIFY"); q_.thickness = .006
    c = np.linspace(-1, 1, 25); C = np.stack([c * .085, -recul - .038 + .030 * np.abs(c) ** 1.5 * 2, h + .030 - .030 * np.abs(c) ** 2], 1); col = tige("veste_col", C * 1e3, 11., m, e, 10); col.scale = (1, .7, 1.0)
    for sg in (-1, 1):
        t_ = np.linspace(0, 1, 40); C = np.stack([sg * (l * .50 + .030 * np.sin(t_ * 2.2) + .012 * np.sin(t_ * 9 + p1)), -recul - .020 - .050 * t_ + .018 * np.sin(t_ * 5 + sg), h - .055 - .56 * t_], 1); r = (.052 - .014 * t_) * (1 + .10 * np.sin(t_ * 17 + p2 * sg)); a = np.arange(24) * TAU / 24; W = C[:, None] + np.stack([np.cos(a) * r[:, None] * .82, np.sin(a) * r[:, None] * .52, 0 * a * r[:, None]], -1); o = npmesh("veste_manche", W.reshape(-1, 3), grille(40, 24), m, None); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.parent = e
    return e


# ------------------------------------------------------------------ la pièce
# côté (-1 gauche, +1 droite), y, siège, personne (ou None), recul du siège, tour en plus, teinte du vêtement
PLACES = [(-1, -2.15, "painted_wooden_chair_02", None, .36, .30, None), (-1, -1.28, "okoume", "homme_chemise", .32, .22, None), (-1, -.38, "dining_chair_02", "conseillere", .32, .16, None), (-1, .52, "SchoolChair_01", "ancien", .34, .20, None), (-1, 1.42, "modern_arm_chair_01", "etudiante", .38, .10, None), (-1, 2.30, "plastic_monobloc_chair_01", "conseiller", .35, .06, None),
          (1, -2.05, "GreenChair_01", None, .40, -.34, None), (1, -1.15, "plastic_monobloc_chair_01", "maman", .34, -.20, None), (1, -.25, "okoume", "conseiller", .32, -.24, None), (1, .66, "painted_wooden_chair_01", "marchande", .33, -.12, None), (1, 1.55, "gallinera_chair", "jeune", .36, -.16, None), (1, 2.38, "dining_chair_02", "conseillere", .33, -.06, None)]


def decor_salle(moment="jour", gens=True, chaises=True, objets=True, plantes=True, rideaux=True, lampes=True, libre=(), places=None, graine=4, regard=(0., 5.5)):
    R = salle("jour" if moment == "matin" else moment); R["moment"] = moment; eclaire(R, moment); g = np.random.default_rng(graine); R.update(gens=[], chaises=[], objets=[], micros=[], lampes=[], rideaux=[], plantes=[]); occupe = lambda y, m=.0: any(a - m <= y <= b + m for a, b in libre)
    # ---- sol, murs, plafond
    s = bpy.data.objects["sol"]; s.data.materials.clear(); s.data.materials.append(sol_clair())
    mu = bpy.data.materials["mur_salle"]; mx = next(n for n in mu.node_tree.nodes if n.type == "MIX"); mx.inputs[7].default_value = (1.72, 1.66, 1.50, 1)
    if R.get("table"): tm = table_matiere(); R["table"].data.materials.clear(); R["table"].data.materials.append(tm); R["plateau"] = tm
    okm = bois_("okoume_mur", "okoume_veneer", 1.6, (.44, .205, .095), (.28, .40), .12, .25, .8, .25, .38, 2.0); R["mur_bois"] = tasseaux(mat=okm); R["poutres"] = poutres(okm)
    # ---- rideaux de lin : un pan à chaque bout de la grande baie, un pan entre les fenêtres de gauche
    if rideaux:
        l = lin(); t = bpy.data.materials.get("fil_noir") or material("fil_noir", (.015, .014, .013), .5); tige("tringle_fond", [(-X_ * 1e3, (BAIE - .16) * 1e3, 2860), (0, (BAIE - .16) * 1e3, 2860), (X_ * 1e3, (BAIE - .16) * 1e3, 2860)], 11, t, n=12); tige("tringle_gauche", [((-X_ + .11) * 1e3, -4200, 2740), ((-X_ + .11) * 1e3, 0, 2740), ((-X_ + .11) * 1e3, 4800, 2740)], 9, t, n=12)
        R["rideaux"] += [rideau("rideau_g", (-X_ + .12, BAIE - .16), (-X_ + .92, BAIE - .16), .02, 2.85, l, graine=1), rideau("rideau_d", (X_ - .80, BAIE - .16), (X_ - .07, BAIE - .16), .02, 2.85, l, graine=2)]
        for i, (a, b) in enumerate(((-2.44, -1.93), (-.26, .30), (1.93, 2.44), (4.10, 4.62))): R["rideaux"].append(rideau("rideau_%d" % i, (-X_ + .11, a), (-X_ + .11, b), .02, 2.73, l, plis=.105, amp=.042, graine=5 + i))
    if plantes: R["plantes"] += plante((2.72, 4.30, 0), "pachira_d", .6, .98, r=.21, h=.34) + plante((-2.78, 3.55, 0), "pachira_c", 2.1, 1.0, (.36, .33, .28), .19, .36) + plante((2.80, -3.4, 0), "philodendron", .4, 1.15)
    if lampes:
        for i, (y, z) in enumerate(((-1.95, 2.10), (.05, 2.13), (2.0, 2.09))): R["lampes"].append(suspension((.0, y, z), feu=26. if moment == "soir" else 0., nom="suspension%d" % i))
    # ---- sièges et personnes
    P = PLACES if places is None else places
    for sx, y, ch, qui, rec, t, te, *xm in P:                                 # un 8e élément facultatif fixe la pose des mains, par exemple ("croise", "croise")
        rz = (-H_ if sx < 0 else H_) + t; x = sx * (TW / 2 + rec)
        if chaises and ch: R["chaises"].append(siege(ch, (x, y, 0), rz))
        if gens and qui and not occupe(y, .25): R["gens"].append(assis(qui, (x - sx * .02, y, 0), rz + g.uniform(-.06, .06), regard=(regard[0] + sx * 1.9 + g.uniform(-.5, .5), regard[1]) if regard else None, buste=g.uniform(4, 13), mains=(lambda k: xm[0] if xm else (("table", "bloc"), ("croise", "croise"), ("bloc", "table"), ("table", "loin"), ("bloc", "menton"), ("loin", "table"))[k])(int(g.integers(6))), h=.45, teinte=te))
    # ---- la table : devant chacun, de quoi travailler
    eau_claire()
    if objets:
        z = TABLE + .0002; O = R["objets"]
        for i, (sx, y, ch, qui, rec, t, te, *_x) in enumerate(P):
            if occupe(y, .16): continue
            rz = (-H_ if sx < 0 else H_); av = lambda d, l: (sx * (TW / 2 - d), y + l * -sx, z)
            if qui is None and i % 2: continue
            k = i % 4
            if k in (0, 2): O += [feuille(av(.20, .02), rz + g.normal(0, .10), graine=i)]
            if k == 0: O += [feuille(av(.24, .17), rz + g.normal(0, .3), graine=i + 40)]
            if k == 1: O += [cahier(av(.19, .0), rz + H_ + g.normal(0, .12), True)]
            if k == 3: O += pile(av(.19, .0), rz + g.normal(0, .12), 4, i + 1)
            O += [stylo(av(.17 + g.uniform(-.02, .02), .15), g.uniform(0, 6.3), ("bleu", "beau", "crayon", "rouge")[k])]
            if i % 3 != 2: O += [verre_eau(av(.30 + g.uniform(-.03, .03), -.20 + g.uniform(-.02, .02)), g.uniform(.25, .7), nom="verre%d" % i)]
            if i in (3, 9): O += [lunettes(av(.33, .02), rz + g.uniform(-.4, .4))]
            if i % 2: mi = micro(av(.36, .10), rz + math.pi, False, "micro%d" % i); R["micros"].append(mi); O.append(mi["vide"])
        for q, yy in (((.06, .20), .20), ((-.05, -1.75), -1.75)):
            if not occupe(yy, .1): O.append(carafe((q[0], q[1], z), "carafe%d" % len(O)))
    return R
