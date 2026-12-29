"""f21_voeux : la nuit du réveillon, dans l'atelier. La petite lampe du téléphone s'allume derrière une planche percée : 2027 s'écrit en points de lumière sur le mur ; les vœux de la FEG s'écrivent autour (finition).
Repère : celui de ch_atelier.py (z = 0 au sol, mur du fond y = 2,40, fenêtre du mur de gauche x = -3). Instants, cadre, textes, motif des trous, guirlande : f21_voeux_commun.py.
COUCHE (variable d'environnement) : tout (épreuves : toutes les lumières, suivant leurs lois) | nuit | guirA | guirB | lampe | feu : une seule lumière, à sa force nominale, voisins immobiles | voisins : la nuit et la guirlande, voisins vivants (fenêtre seule, avec BORD). f21_voeux_film.py les dose et les additionne."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f02_decor import *; import ch_planche as CP, f21_voeux_commun as K
from f21_voeux_objets import *
NOM = "f21_voeux"; LAST = K.LAST; E_ = K.E_; RAD = math.radians; COUCHE = os.environ.get("COUCHE", "tout"); SANS = os.environ.get("SANS", "").split(","); on = lambda c: 1. if COUCHE in ("tout", c) or (COUCHE == "voisins" and c in ("nuit", "guirA", "guirB")) else 0.; FIGE = COUCHE not in ("tout", "voisins")
R = atelier_nuit(outils=False, planches=False, murs=.55, garni=False)
for n in ("bulbe", "fil", "douille", "filament", "ampoule", "clipboard", "cross_pein_hammer", "measuring_tape_01", "can_rusted", "metal_toolbox", "bench_vice_01"):      # l'ampoule de l'atelier est éteinte, hors champ ; l'établi est rangé pour les fêtes
    for o in [o for o in bpy.data.objects if o.name == n or o.name.startswith(n + ".")]: o.hide_render = True
if R["bulbe"]: R["bulbe"].hide_render = True
R["ampoule"].data.energy = 0; R["filament"].default_value = 0
v = R["vieux"]
# ---- le tableau de la fenêtre doublé de planches, une scie au mur, l'étagère de gauche et ses boîtes, trois planches à droite
b = Bois(140); y0, y1, z0, z1 = R["fenetre_yz"]
for y in (y0 + .007, y1 - .007): b.piece((.165, .013, z1 - z0), (GAU - .086, y, (z0 + z1) / 2), 2, .001)
for z in (z0 + .006, z1 - .007): b.piece((.165, y1 - y0 - .028, .013), (GAU - .086, (y0 + y1) / 2, z), 1, .001)
b.objet("tableau", v)
ZE = 1.700; b = Bois(121); b.piece((.235, 1.06, .028), (GAU + .1215, 1.800, ZE - .014), 1, .003)
for y in (1.42, 2.16): b.piece((.200, .034, .034), (GAU + .105, y, ZE - .046), 0, .003); b.piece((.034, .034, .19), (GAU + .020, y, ZE - .125), 2, .003)
b.objet("etagere_g", v)
for a, y, rz, e in (("oil_tin", 1.42, .5, .92), ("can_rusted", 1.60, 1.1, 1.), ("vintage_oil_lamp", 1.80, .3, .86), ("small_oil_can_01", 2.02, 2.2, 1.), ("oil_tin", 2.20, 2.0, .8)): pose_modele(a, (GAU + .125, y, ZE), rz, e)
LP = next(o for o in bpy.context.scene.objects if o.instance_type == "COLLECTION" and o.name.startswith("vintage_oil_lamp")); [LP.instance_collection.objects.unlink(o) for o in list(LP.instance_collection.objects) if "flame" in o.name or "glass" in o.name]      # la lampe à pétrole est rangée : ni verre, ni flamme
b = Bois(151)
for i, (x, w, h, a) in enumerate(((1.12, .19, 2.22, 7.), (1.33, .23, 2.47, 8.5), (1.55, .21, 2.30, 7.5), (1.77, .24, 2.55, 9.))):
    r_ = RAD((1.6, -1.1, .7, -1.8)[i]); a = RAD(a); M = np.array([[math.cos(r_), 0, math.sin(r_)], [0, 1, 0], [-math.sin(r_), 0, math.cos(r_)]]) @ np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); b.piece((w, .027, h), (x, FOND - .05 - math.sin(a) * h / 2 - .034 * (i % 2), math.cos(a) * h / 2 + .002), 2, .002, 2, M)
b.objet("planches_v", R["brut"])
# ---- la chaise percée, la planche de 2027, le téléphone dans sa cale
bois = okoume("okoume_huile"); C = chaise(4, None, bois); C["vide"].location = (K.XC, K.YC, 0); C["vide"].rotation_euler = (0, 0, RAD(K.RC)); C["dossier"].data.materials[0] = CP._crayon(okoume("okoume_dossier", True), 1.2); H = .452
ZB, HT = H - .0012, K.TROUS[:, 1].max() + E_("MARGE", .034); P = rect(K.PLANCHE[0], HT - ZB, .003, 5, K.XC, (HT + ZB) / 2); P = P if aire2(P) > 0 else P[::-1]
PL = panneau("planche_2027", P, [(x, z, K.RTROU) for x, z in K.TROUS], K.EPB, .00060, planche_brute(), lambda V, N: (V + np.array([0, K.YB, 0]), N), .010, fil="x", al=.37, seg=40)
c = cale(); c.location = (K.XL + .004, K.YL - .025, H); T = telephone(ECRANS + "membre_film.png", (0, 3120), 0.); T["vide"].matrix_world = Matrix.Translation((K.XL + .004, K.YL - .025, H + .012)) @ Matrix.Translation((0, -.0062, 0)) @ Matrix.Rotation(RAD(-9), 4, "X") @ Matrix.Translation((0, 0, .1467 / 2))
bpy.context.view_layer.update(); L1 = Vector(T["vide"].matrix_world @ T["torche"]) + Vector((0, .004, 0)); print("INFO torche", [round(q, 4) for q in L1], "prévue", [round(q, 4) for q in (K.XL, K.YL, K.ZL)], "agrandissement", round(K.GRAND, 3), flush=True)
sciure_2027(K, H)
# ---- la lampe : le mur ne la reçoit qu'à travers le masque (mêmes trous que la planche, sans épaisseur) ; la planche et la chaise ont la leur, plus faible, pour tenir l'exposition (comme f15)
def lampe(nom, demi, blend):
    sp = bpy.data.lights.new(nom, "SPOT"); sp.energy, sp.color, sp.shadow_soft_size, sp.spot_size, sp.spot_blend = 0, (1., .90, .76), E_("FLOU", .0013), RAD(2 * demi), blend; o = link(bpy.data.objects.new(nom, sp)); o.location = (K.XL, K.YL, K.ZL); return o
la, lb = lampe("lampe", 41., .15), lampe("lampe_chaise", 62., .5); la.rotation_euler = (Vector((K.X27, FOND, K.Z27)) - la.location).to_track_quat("-Z", "Y").to_euler(); lb.rotation_euler = Vector((0, 1, .42)).to_track_quat("-Z", "Y").to_euler()
Q = rect(1.5, 1.5, .01, 2, K.XC, .95); Q = Q if aire2(Q) > 0 else Q[::-1]; MA = panneau("masque_2027", Q, [(x, z, K.RTROU) for x, z in K.TROUS], .00012, .00002, material("cache", (0, 0, 0), 1.), lambda V, N: (V + np.array([0, K.YB + K.EPB / 2, 0]), N), .05, fil="x", seg=48)
for q in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"): setattr(MA, "visible_" + q, False)
def lien(nom, objets, etat):
    c_ = bpy.data.collections.new(nom); [c_.objects.link(o) for o in objets]
    for q in c_.collection_objects: q.light_linking.link_state = etat
    return c_
CH_ = C["pieds"] + C["ceinture"] + C["vis"] + [C["assise"], C["dossier"], c, PL] + [o for o in bpy.data.objects if o.name.startswith("sciure2027")]
la.light_linking.blocker_collection = lien("masque_seul", [MA], "INCLUDE"); la.light_linking.receiver_collection = lien("sauf_chaise", CH_, "EXCLUDE"); lb.light_linking.receiver_collection = lien("chaise_seule", CH_, "INCLUDE")
lu = area(tuple(T["vide"].matrix_world @ Vector((0, -.012, 0))), tuple(T["vide"].matrix_world @ Vector((0, -1, 0))), .06, 0., (.9, 1., .95), "lueur", 170, .13); lu.visible_camera = False
re_ = area((K.X27 - .1, .75, 2.75), (K.X27 - .1, FOND, 1.45), 1.3, 0., (1., .80, .58), "rebond", 150, .7); re_.visible_camera = False      # la clarté des points, renvoyée par la pièce sur l'enduit : on voit le mur sur lequel les voeux s'écrivent
# ---- la guirlande : fil noir tendu de clou en clou, petites ampoules chaudes ; une lumière par ampoule
G = pose_guirlande(K)
# ---- l'établi des fêtes : le sapin de lattes et les deux jouets
SAP = sapin(K.SAPIN, K.rayon_sapin, E_("SRZ", -.55)); JOU = jouets(K); AP = area((-1.55, -.75, 1.75), (-2.38, .22, .93), .22, 0., (1., .60, .28), "appoint", 75); AP.visible_camera = False; AP["k"], AP["w"] = 0, E_("APPOINT", 1.6); RL = reflet_laiton(JOU[1], K.CAM, E_("LAITON", .40)); G["lampes"] += [AP, RL]      # la part de la guirlande qui revient de la pièce sur les jouets
# ---- la nuit, la lune ; un feu d'artifice au loin (une seule lumière, dosée par les bouquets)
dehors(E_("CIEL", 1.15) * on("nuit"), (E_("PALY", 1.93), E_("PALZ", 2.06)), (9.0, 1.62), ((1.9, 3.5, 1.02, .26, 2.89), (3.7, 4.75, .86, .22, 4.1), (4.95, 6.6, 1.08, .30, 5.6)))
for q in bpy.data.objects["silhouettes"].data.vertices:      # pas d'antenne de télévision dans ce plan : où qu'on la mette, la caméra qui avance finit par la découvrir derrière la joue de l'ancien (plan x = -6,89, elle seule)
    if abs(q.co.x + 6.89) < .003: q.co.z = -1.
print("INFO antenne retirée", sum(abs(q.co.x + 6.89) < .003 for q in bpy.data.objects["silhouettes"].data.vertices), "sommets", flush=True)
R["monde"].inputs[1].default_value = .16 * on("nuit"); R["fenetre"].data.energy = E_("NUIT", 34.) * on("nuit"); R["fenetre"].data.color = (.36, .57, 1.); LU = sun([-x for x in (.80, -.13, -.265)], E_("LUNE", .85) * on("nuit"), (.50, .70, 1.), 1.1, "lune")
FE = area((GAU - 3.2, 3.1, 3.1), (GAU + .3, .1, 1.35), 1.1, 0., (1., .52, .20), "feu", 60, 1.1); FE.visible_camera = False
# ---- les voisins
VI1, VI2 = Vector((-3.38, E_("V1Y", .80), .10)), Vector((-3.45, E_("V2Y", .16), .02)); V1 = voisin("maman", VI1, -math.pi / 2 + .22); V2 = voisin("ancien", VI2, -math.pi / 2 + .10, coiffe=True); [bpy.data.collections["noir_ancien"].objects.unlink(o) for o in list(bpy.data.collections["noir_ancien"].objects) if o.name.startswith("toque")]; CHA = bpy.data.objects["chapeau_ancien"]; CH0, CP0 = CHA.rotation_euler.copy(), CHA.location.copy(); GE = gestes_ancien(); GV = gestes_voisine()
m_ = principled(bpy.data.materials["contrejour"]); m_.inputs["Base Color"].default_value = (.0014, .0017, .0026, 1); m_.inputs["Sheen Weight"].default_value = E_("BORDV", .05); m_.inputs["Specular IOR Level"].default_value = .05      # la guirlande est tout près d'eux : l'étoffe est encore plus noire que dans f02_nuit
if "voisins" in SANS:
    for n in ("noir_maman", "noir_ancien"): [setattr(o, "hide_render", True) for o in bpy.data.collections[n].objects]
    CHA.hide_render = True
# ---- le masque de la lampe n'existe que pour elle
AUT = lien("sans_masque", [MA], "EXCLUDE")
for o in bpy.context.scene.objects:
    if o.type == "LIGHT" and o is not la and o.light_linking.blocker_collection is None: o.light_linking.blocker_collection = AUT
cam = camera(K.FOCALE, E_("FSTOP", 2.8)); o0 = Vector(K.CAM); vise = Vector((o0.x - (FOND - o0.y) * math.tan(RAD(K.AXE_DEG)), FOND, K.VISE_Z)); WL, WC, WG, WF, WR = E_("WL", 380.), E_("WC", .80), E_("WG", 1.), E_("WF", 260.), E_("WR", 2.2)


def animate(f):
    d = (vise - o0).normalized(); aim(cam, o0 + d * K.avance(f), vise, lens=K.FOCALE, focus=(K.XC, 1.9, 1.3), shake=.07, f=f)
    k = K.lampe(f) if COUCHE == "tout" else on("lampe"); la.data.energy, lb.data.energy, lu.data.energy, re_.data.energy = WL * k, WC * k, .13 * k, WR * k
    for g in (0, 1): G["regle"](g, WG * (K.souffle(f, g) if COUCHE == "tout" else on("guir" + "AB"[g])), f)
    FE.data.energy = WF * (K.feu(f) if COUCHE == "tout" else on("feu"))
    # elle se penche à son oreille ; il hausse les épaules, fait non de la tête ; le reste du temps, ils respirent
    v_ = 0. if FIGE else 1.; p, h, n = K.penche(f) * v_, K.hausse(f) * v_, K.non(f) * v_; r = .30 * math.sin(f * .043) * v_; r2 = .26 * math.sin(f * .037 + 1.7) * v_
    V1.rotation_euler = (RAD(6.6 * p + r + .45 * v_ * K.parle(f)), 0, RAD(-30 * p + .8 * v_ * K.parle(f + 3))); GV(RAD(-K.TETE * K.tourne(f) * v_ + 4.5 * v_ * K.parle(f + 3)), f); V1.location = VI1 + Vector((0, 0, -.012 * p + .0016 * v_ * math.sin(f * .105)))      # elle s'arrête juste avant le montant : sa tête reste entière
    V2.rotation_euler = (RAD(-1.2 * p + r2 - 1.5 * h), 0, RAD(5 * p + 2.2 * n)); V2.location = VI2 + Vector((0, 0, .0016 * v_ * math.sin(f * .092 + .8) + .006 * h)); GE(h, n, f); CHA.rotation_euler = (CH0.x + RAD(1.5 * h), CH0.y + RAD(2.0 * n), CH0.z + RAD(9. * n)); CHA.location = CP0 + Vector((0, 0, -.004 * h))
def avant(d): note_ecrans(d, {"tel": T}, LAST); bpy.context.scene.render.image_settings.color_depth = "16"      # demi-précision : des couches trois fois plus légères, sans différence visible
vivre(); compteur(); rebonds_simples(); run(NOM, LAST, animate, [cam, V1, V2, CHA, la, lb, lu, re_, FE] + G["lampes"], bounces=(5, 3, 2, 2, 8), before=avant)
