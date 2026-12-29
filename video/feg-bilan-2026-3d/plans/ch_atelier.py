"""ch_atelier.py : l'atelier du menuisier (à importer après b3d.reset()). Mètres, z = 0 au sol, +y vers le mur du fond, +x vers la droite.
Murs : fond y = 2,40 ; gauche x = -3,00 (fenêtre) ; droite x = +3,00 (mur d'outils) ; devant, ouvert vers la rue (y = -3,2). Plafond vers 3 m.
La chaise se pose en CHAISE = (0, .55, 0), tournée vers nous (-y) : son dossier est à 1,6 m du mur du fond, où un téléphone posé sur l'assise projette la carte.
  atelier(etabli=True, outils=True, copeaux=1., planches=True) → dict : "ampoule" (lumière), "filament" (matière), "fenetre" (panneau de lumière), "col" (collections)
  copeau(nom, graine) → objet : un copeau d'okoumé enroulé"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_chaise import *
FOND, GAU, DRO, DEV, HAUT = 2.40, -3.00, 3.00, -3.2, 3.02
CHAISE = Vector((0, .55, 0)); AMP = Vector((-.35, -.05, 2.12)); ETABLI = (-2.52, .10)          # centre de l'établi (long. selon y)


def _sale(m, bas=.55, force=.75, teinte=(.42, .17, .075), haut=.35):
    """poussière de latérite au pied des murs, voile plus sombre en haut, coulures"""
    p = principled(m); src = p.inputs["Base Color"].links[0].from_socket; po = monde_(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: po}).outputs; n = noise(m, po, 1.7, 6, .62); n2 = noise(m, etire(m, po, (6, 6, .7)), 1.6, 4, .6)
    z = math_(m, "ADD", q[2], math_(m, "MULTIPLY_ADD", n, -.75, .37)); b = math_(m, "MULTIPLY", remap(m, z, bas, 0.), force); c = mixc(m, b, src, teinte); c = mixc(m, math_(m, "MULTIPLY", remap(m, n2, .55, .78), .22), c, (.25, .19, .13)); c = mixc(m, math_(m, "MULTIPLY", remap(m, q[2], 2.2, 3.1), haut), c, (.10, .075, .055)); wire(m, c, "Base Color"); return m


def _ajoute(aid, loc, rz=0., rx=0., ry=0., ech=1., noms=None, cache={}):
    """pose un modèle de la bibliothèque (collection partagée)"""
    k = (aid, tuple(noms) if noms else None)
    if k not in cache or cache[k].name not in bpy.data.collections: O = ph_model(aid, names=noms); cache[k] = collection("m_" + aid + str(len(cache)), [o for o in O.values() if o.type == "MESH" and not o.name.startswith(("wdg", "old", "06_old")) and "_old" not in o.name[-5:]])
    e = instance(cache[k], loc, 0, ech, aid); e.rotation_euler = (rx, ry, rz); return e


def copeau(nom, graine, mat=None, longueur=.16, large=.030, r0=.0085, r1=.021, pas=.010):
    """ruban de bois enroulé en ressort irrégulier, bords un peu déchirés"""
    g = np.random.default_rng(graine); L = longueur * g.uniform(.6, 1.35); n = 90; s = np.linspace(0, L, n); r = np.linspace(r0, r1, n) * (1 + .10 * np.sin(s * g.uniform(60, 120) + g.uniform(0, 6))); th = np.cumsum(np.r_[0, np.diff(s)] / r); ax = pas * th / TAU * g.uniform(.4, 1.6); C = np.stack([r * np.cos(th), ax, r * np.sin(th)], 1)
    w = large * g.uniform(.7, 1.15) * np.clip(np.minimum(s / .012, (L - s) / .02), .12, 1) * (1 + .06 * np.sin(s * 900)); v = np.linspace(-.5, .5, 7); V = C[:, None] + np.stack([np.zeros((n, 7)), w[:, None] * v, .0012 * np.sin(v * 9 + s[:, None] * 160)], -1); N = normales(V); U = np.stack(np.broadcast_arrays(s[:, None] + graine * .37, w[:, None] * v + graine * .11), -1)
    o = npmesh(nom, V.reshape(-1, 3), grille(n, 7, False), mat, N.reshape(-1, 3), U.reshape(-1, 2))
    for a in ("bord", "bout"): attribut(o, a, np.zeros(n * 7))
    attribut(o, "al", np.full(n * 7, g.random())); return o


def mat_copeau(nom="copeau"):
    m = okoume(nom, True); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); c = principled(m).inputs["Base Color"].links[0].from_socket; t = N_(m, "ShaderNodeBsdfTranslucent", {0: c}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: .42, 1: principled(m).outputs[0], 2: t}).outputs[0], out.inputs["Surface"]); return m


def etabli(mat, loc=ETABLI):
    """établi massif, long de 2,30 m le long du mur de gauche, plateau à 0,88 m"""
    b = Bois(11); x, y = loc; H = .88; g = np.random.default_rng(5)
    for i, dx in enumerate((-.27, 0, .27)): b.piece((.262, 2.30 + g.uniform(-.02, .02), .072), (x + dx, y + g.uniform(-.01, .01), H - .036 + g.uniform(-.0015, .0015)), 1, .005)
    for sy in (-1, 1):
        for sx in (-1, 1): b.piece((.092, .092, H - .072), (x + sx * .31, y + sy * .92, (H - .072) / 2), 2, .004)
        b.piece((.60, .045, .11), (x, y + sy * .92, H - .14), 0, .003); b.piece((.60, .045, .09), (x, y + sy * .92, .20), 0, .003)
    for sx in (-1, 1): b.piece((.040, 1.80, .12), (x + sx * .31, y, H - .14), 1, .003); b.piece((.040, 1.80, .08), (x + sx * .31, y, .20), 1, .003)
    for i in range(4): b.piece((.155, 1.86, .022), (x - .24 + i * .16, y, .252), 1, .002)
    return b.objet("etabli", mat)


def atelier(avec_etabli=True, outils=True, copeaux=1., planches=True, toit=True, ampoule=True, graine=3):
    R = {"col": {}}; g = np.random.default_rng(graine); mur = _sale(pbr("enduit", "painted_plaster_wall", 2.2, normal=1., rough=(.35, .6), tint=(1.10, 1.00, .80), blend=.15)); sol = pbr("sol", "garage_floor", 2.6, normal=1., rough=(.05, .95), tint=(.82, .74, .66), blend=.0)
    # ---- murs, sol, toit
    fx0, fx1, fz0, fz1 = -.55, .75, 1.02, 2.06                          # fenêtre du mur de gauche (y0, y1, z0, z1)
    Q = [[(GAU - .02, FOND, 0), (DRO + .02, FOND, 0), (DRO + .02, FOND, HAUT + .4), (GAU - .02, FOND, HAUT + .4)], [(DRO, FOND, 0), (DRO, DEV, 0), (DRO, DEV, HAUT + .4), (DRO, FOND, HAUT + .4)]]
    for y0, y1, z0, z1 in ((DEV, fx0, 0, HAUT + .4), (fx1, FOND, 0, HAUT + .4), (fx0, fx1, 0, fz0), (fx0, fx1, fz1, HAUT + .4)): Q.append([(GAU, y0, z0), (GAU, y1, z0), (GAU, y1, z1), (GAU, y0, z1)])
    e = .17                                                              # épaisseur du mur autour de la fenêtre
    for a, b in (((fx0, fz0), (fx1, fz0)), ((fx1, fz0), (fx1, fz1)), ((fx1, fz1), (fx0, fz1)), ((fx0, fz1), (fx0, fz0))): Q.append([(GAU, a[0], a[1]), (GAU, b[0], b[1]), (GAU - e, b[0], b[1]), (GAU - e, a[0], a[1])])
    link(quads("murs", Q, mur)); link(quads("sol", [[(-6, -7, 0), (6, -7, 0), (6, FOND, 0), (-6, FOND, 0)]], sol))
    vieux = bois_("vieux_bois", "smoked_walnut_veneer", 1.1, (.30, .19, .115), (.45, .45), 0., .5, 1., .8, .30, 1.5); R["vieux"] = vieux
    if toit:
        b = Bois(21)
        for x in np.arange(-2.7, 2.9, .9): b.piece((.07, 6.2, .14), (x, -.5, HAUT - .02), 1, .003)
        for y in (-2.6, -.9, .8, 2.3): b.piece((6.2, .06, .06), (0, y, HAUT + .08), 0, .003)
        b.objet("charpente", vieux); link(quads("tole", [[(-3.6, -4, HAUT + .12), (3.6, -4, HAUT + .12), (3.6, 3, HAUT + .12), (-3.6, 3, HAUT + .12)]], pbr("tole", "worn_corrugated_iron", 1.6, normal=1.6, tint=(.55, .50, .45))))
    # ---- fenêtre : cadre et volets de bois à lames
    b = Bois(31); xc = GAU - .06
    for y in (fx0 + .03, fx1 - .03, (fx0 + fx1) / 2): b.piece((.055, .055, fz1 - fz0), (xc, y, (fz0 + fz1) / 2), 2, .002)
    for z in (fz0 + .025, fz1 - .025): b.piece((.047, fx1 - fx0 - .002, .05), (xc - .001, (fx0 + fx1) / 2, z), 1, .002)
    b.piece((.24, fx1 - fx0 + .08, .035), (GAU + .035, (fx0 + fx1) / 2, fz0 - .012), 1, .003); b.objet("cadre", vieux); R["fenetre_yz"] = (fx0, fx1, fz0, fz1)
    f = area((GAU - .75, (fx0 + fx1) / 2, 1.95), (GAU + 1.6, .25, .95), 1.35, 30, (.55, .72, 1.), "fenetre", 150, 1.05); R["fenetre"] = f
    # ---- ampoule nue au bout de son fil
    if ampoule:
        noir = material("noir_fil", (.012, .012, .013), .5); tige("fil", [Vector((AMP.x, AMP.y, HAUT)), Vector((AMP.x + .004, AMP.y, (HAUT + AMP.z) / 2)), AMP + Vector((0, 0, .062))], .0028, noir); tour("douille", [(0, 100), (9, 99, 2), (17, 86, 3), (18, 62, 2), (16.5, 58), (15, 58)], noir, 40).location = AMP + Vector((0, 0, -.005))
        O = ph_model("lightbulb_01"); o = link(O["lightbulb_01"]); o.rotation_euler = (math.pi, 0, 0); o.location = AMP + Vector((0, 0, .055)); o.visible_shadow = False; l = bpy.data.lights.new("ampoule", "POINT"); l.energy, l.color, l.shadow_soft_size = 62, (1., .70, .40), .022; L = link(bpy.data.objects.new("ampoule", l)); L.location = AMP + Vector((0, 0, -.004)); R["ampoule"] = L; R["bulbe"] = o
        m, sf = nu("filament"); em = N_(m, "ShaderNodeEmission", {0: (1., .62, .28), 1: 60.}); m.node_tree.links.new(em.outputs[0], sf); R["filament"] = em.inputs[1]; F = [AMP + Vector((.009 * math.cos(a), .009 * math.sin(a), .006 + .004 * math.sin(3 * a))) for a in np.linspace(0, 5.2, 26)]; fi = tige("filament", F, .0007, m, n=8); fi.visible_shadow = False
    # ---- établi et ce qui traîne dessus
    if avec_etabli:
        etabli(vieux); x, y = ETABLI; H = .88; _ajoute("bench_vice_01", (x + .20, y - .98, H), math.radians(200)); _ajoute("metal_toolbox", (x - .18, y + .86, H), math.radians(80)); _ajoute("can_rusted", (x - .28, y + .46, H), .7); _ajoute("measuring_tape_01", (x + .05, y + .62, H), 2.1); _ajoute("clipboard", (x - .22, y - .52, H + .004), math.radians(112)); _ajoute("cross_pein_hammer", (x + .16, y - .52, H + .013), .4, math.pi / 2); _ajoute("wooden_crate_01", (x, y - .35, .265), math.pi / 2); _ajoute("oil_tin", (x - .05, y + .35, .265), .3); _ajoute("metal_jerrycan", (x + .02, y + .68, .265), 1.2)
    # ---- mur d'outils (à droite) : panneau de planches, crochets, outils
    if outils:
        b = Bois(41); px, py, pz, pw, ph = DRO - .02, .20, 1.62, 2.10, 1.16
        for i in range(8): b.piece((.020, pw + g.uniform(-.02, .02), ph / 8 - .004), (px, py + g.uniform(-.006, .006), pz - ph / 2 + ph / 8 * (i + .5)), 1, .0015)
        b.objet("panneau", vieux); R["panneau"] = (px - .010, py, pz, pw, ph)
    # ---- planches d'okoumé brut, posées contre le mur du fond à droite, et piles
    brut = okoume("okoume_brut", True); R["brut"] = brut
    if planches:
        b = Bois(51)
        for i in range(7):
            w, h, t = g.uniform(.16, .27), g.uniform(1.9, 2.55), .027; a = math.radians(g.uniform(6, 10)); M = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); r = math.radians(g.uniform(-2.5, 2.5)); M = np.array([[math.cos(r), 0, math.sin(r)], [0, 1, 0], [-math.sin(r), 0, math.cos(r)]]) @ M; b.piece((w, t, h), (1.62 + i * .19 + g.uniform(-.02, .02), FOND - .05 - math.sin(a) * h / 2 - .034 * (i % 2), math.cos(a) * h / 2 + .002), 2, .002, 2, M)
        for i in range(5): b.piece((.24, 2.1, .030), (2.55 + g.uniform(-.03, .03), -1.35 + g.uniform(-.05, .05), .10 + .034 * i), 1, .002)
        for y in (-2.1, -.6): b.piece((.5, .07, .085), (2.55, y, .043), 0, .003)
        b.objet("planches", brut); _ajoute("wooden_broom", (-2.72, FOND - .13, .12), .5, math.radians(-7))
    # ---- copeaux et sciure
    if copeaux:
        mc = mat_copeau(); V = [copeau("cop%d" % i, i + 1, mc) for i in range(9)]; n = int(420 * copeaux); d = g.gamma(1.6, .42, n); a = g.uniform(-1.9, 1.7, n); P = np.stack([ETABLI[0] + .55 + d * np.cos(a) * 1.0, ETABLI[1] + d * np.sin(a) * 1.25, np.full(n, .012)], 1); P = P[(P[:, 0] > GAU + .05) & (P[:, 0] < DRO - .1) & (P[:, 1] < FOND - .05)]; n = len(P); rot = np.stack([g.uniform(-.5, .5, n), g.uniform(-.4, .4, n), g.uniform(0, TAU, n)], 1); scatter("copeaux", V, P, rot, g.uniform(.65, 1.25, n)); R["copeaux"] = V
        src = principled(sol).inputs["Base Color"].links[0].from_socket; po = monde_(sol); q = N_(sol, "ShaderNodeVectorMath", {0: po, 1: (ETABLI[0] + .6, ETABLI[1], 0)}, operation="DISTANCE").outputs[1]; k = math_(sol, "ADD", q, math_(sol, "MULTIPLY_ADD", noise(sol, po, 2.3, 6, .65), 2.2, -1.1)); grain = noise(sol, po, 190, 3, .7); f_ = math_(sol, "MULTIPLY", remap(sol, k, 1.55 * copeaux, .25), remap(sol, grain, .30, .52)); wire(sol, mixc(sol, math_(sol, "MULTIPLY", f_, .85), src, (.56, .34, .20)), "Base Color")
    w = bpy.data.worlds.new("dehors"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.055, .095, .19, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .10; R["monde"] = w.node_tree.nodes["Background"]
    return R
