"""f17_table : « Une table. Plus de mille entreprises autour, et chacune a apporté sa chaise. »
Le soir, vue d'en haut : la longue table d'okoumé dont on ne voit pas les bouts, le soleil bas qui l'allume, un siège par métier, des gens de tous les métiers, sans visage. La caméra part près du bois, devant la seule place vide (un copeau, un crayon de menuisier), monte en tournant un peu ;
sur « chacune a apporté sa chaise » la chaise d'okoumé percée glisse dans la place et s'arrête, dossier tourné vers nous.
Repères : TC0 la chaise entre par le haut, TC1 elle s'arrête. À l'image, la gauche est la mer (+y), le haut est le côté du mur de bois (+x)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f17_commun import *; import ch_atelier as _A
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; LAST = 190; TC0, TC1 = 119, 150; Z = TABLE + .0002; g = np.random.default_rng(5)
R = decor_salle("soir", gens=False, chaises=False, objets=False, plantes=False, rideaux=False, lampes=False)
fonce_table((E_("BR", .64), E_("BG", .70), E_("BB", .72)), 1.15); fil_table(.8)
# ---- plafond et poutres enlevés (la caméra monte au travers) ; la table se répète au-delà du cadre
m = bpy.data.objects["murs"].data; import bmesh; b = bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[q for q in b.faces if all(v.co.z > 3.05 for v in q.verts)], context="FACES"); b.to_mesh(m); b.free(); bpy.data.objects.remove(R["poutres"])
R["table"].scale.y *= 1.55
# ---- lumière du soir : le soleil entre par la grande baie, dans l'axe (à droite de l'image)
h, a = RAD(E_("SH", 14.)), RAD(E_("SAZ", 90.)); SD = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); L = R["soleil"]; L.rotation_euler = SD.to_track_quat("Z", "Y").to_euler(); L.data.energy, L.data.color, L.data.angle = E_("SE", 25.), (1., .69, .42), RAD(1.2)
R["ciel"][0].default_value = E_("CI", .22); R["ciel"][1].default_value = E_("CI", .22); p_ = area((.2, -.3, 3.6), (0, 0, .7), 7.5, E_("PL", 72.), (1., .88, .78), "plafond_chaud", 170, 3.4); p_.visible_camera = p_.visible_glossy = False
# ------------------------------------------------------------------ objets des métiers (petits, posés devant chacun)
def pose(aid, x, y, rz=0., dz=0., rx=0., ry=0., noms=None, ech=1.): return _A._ajoute(aid, (x, y, Z + dz), rz, rx, ry, ech, noms)
def ciseaux(x, y, rz):
    """ciseaux de coiffeur : deux lames, deux anneaux"""
    e = vide("ciseaux", (x, y, Z + .004)); e.rotation_euler = (0, 0, rz); ac = bpy.data.materials.get("inox") or material("inox", (.62, .61, .60), .24, 1.)
    for sg in (-1, 1):
        an = RAD(13) * sg; M = Matrix.Rotation(an, 4, "Z"); k = Solide(); P = np.array([(-.004, -.010), (.0045, -.010), (.0055, .02), (.004, .07), (.0008, .098), (-.0035, .06)]); k.bloc(P, .0012, -.0012, .0004, 0, 1); q = k.objet("lame", [ac]); q.parent = e; q.matrix_local = M @ Matrix.Rotation(-H_, 4, "X") @ Matrix.Scale(-1, 4, (0, 0, 1)); q.location = (0, 0, sg * .0014)
        t = np.linspace(0, TAU, 25); C = np.stack([sg * .017 + .0125 * np.cos(t), -.062 + .0155 * np.sin(t), 0 * t], 1); w = tige("anneau", C * 1e3, 2.6, ac, n=8); w.parent = e; w.matrix_local = M; w2 = tige("branche", [(0, -6, 0), (sg * 4, -26, 0), (sg * 9, -49, 0)], 3.0, ac, n=8); w2.parent = e; w2.matrix_local = M
    return e
def peigne(x, y, rz):
    n = bpy.data.materials.get("corne") or material("corne", (.05, .028, .016), .35); k = Bois(3); k.piece((.17, .010, .004), (0, .012, 0), 0, .0008)
    for i in range(34): k.piece((.0024, .024, .003), (-.080 + i * .00485, -.004, 0), 1, .0004)
    o = k.objet("peigne", n); o.location = (x, y, Z + .003); o.rotation_euler = (0, 0, rz); return o
def plan_chantier(x, y, rz):
    """grande feuille bleue de plan, lignes blanches"""
    m = material("plan_bleu", (.045, .12, .30), .6); uv = uvco(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: uv}).outputs; br = N_(m, "ShaderNodeTexBrick", {"Vector": etire(m, uv, (5.2, 3.6, 1)), "Color1": (0, 0, 0, 1), "Color2": (0, 0, 0, 1), "Mortar": (1, 1, 1, 1), "Mortar Size": .012, "Brick Width": .83, "Row Height": .46}).outputs[0]; wire(m, mixc(m, br, (.045, .12, .30), (.62, .72, .82)), "Base Color"); o = feuille((x, y, Z), rz, .60, .42, 77, True, "plan"); o.data.materials.clear(); o.data.materials.append(m); return o
def pagne(x, y, rz, c1, c2, l=.36, p=.26):
    m = material("pagne%d" % len(bpy.data.materials), c1, .85, 0., Sheen_Weight=.2); uv = uvco(m); v = N_(m, "ShaderNodeTexVoronoi", {"Vector": etire(m, uv, (7, 5, 1)), "Scale": 1., "Randomness": .25}).outputs[0]; wire(m, mixc(m, remap(m, v, .20, .24), c2, c1), "Base Color"); o = feuille((x, y, Z), rz, l, p, 9, True, "pagne"); o.data.materials.clear(); o.data.materials.append(m); return o
# ------------------------------------------------------------------ les sièges et les gens. côté, y, siège, recul, tour, personne, réglages, coiffe
H1 = dict(baisse=24.)
G_ = [(-1, -3.42, "ArmChair_01", .42, .10, "conseiller", dict(gris=.9, mains=("table", "bloc"), regard=20.), None),
      (-1, -2.56, "SchoolChair_01", .33, -.10, "etudiante", dict(mains=("croise", "table"), regard=-8., baisse=30.), None),
      (-1, -1.72, "metal_stool_02", .29, .2, "jeune", dict(teinte=(.35, .55, 1.1), mains=("table", "loin"), regard=22.), ("casquette", (.03, .07, .20))),
      (-1, -.84, "BarberShopChair_01", .47, -.06, "conseillere", dict(mains=("bloc", "table"), regard=18., teinte=(1.6, .55, .45)), None),
      (-1, .02, "plastic_monobloc_chair_01", .36, .08, "marchande", dict(mains=("loin", "table"), regard=-4.), None),
      (-1, .90, "wheelchair_01", .43, .0, "homme_chemise", dict(mains=("table", "table"), regard=-20., gris=.75), None),
      (-1, 1.76, "folding_wooden_stool", .27, .4, "ancien", dict(mains=("croise", "croise"), regard=-24.), None),
      (-1, 2.60, "dining_chair_02", .32, -.12, "maman", dict(mains=("table", "table"), regard=-14.), None),
      (-1, 3.44, "painted_wooden_chair_02", .34, .1, "conseiller", dict(mains=("bloc", "table"), regard=-30.), None),
      (1, -3.36, "GreenChair_01", .38, .10, "maman", dict(mains=("table", "bloc"), regard=-20., teinte=(.55, .85, 3.4)), None),
      (1, -2.52, "modern_arm_chair_01", .37, -.08, "conseiller", dict(mains=("croise", "table"), regard=-24.), None),
      (1, -1.68, "wooden_stool_01", .28, .1, "jeune", dict(mains=("loin", "loin"), regard=-10.), ("casque", (.86, .55, .03))),
      (1, -.86, "gallinera_chair", .35, .14, "ancien", dict(mains=("table", "bloc"), regard=-30., teinte=(.62, .85, 1.1)), None),
      (1, .92, "painted_wooden_chair_01", .33, -.12, "homme_chemise", dict(mains=("table", "loin"), regard=14., teinte=(.7, .95, .8)), ("chapeau", (.66, .47, .22))),
      (1, 1.80, "mid_century_lounge_chair", .50, .06, "etudiante", dict(mains=("table", "table"), regard=30., teinte=(1., .72, .40)), None),
      (1, 2.60, "bar_chair_round_01", .28, .0, "conseillere", dict(mains=("croise", "croise"), regard=24.), None),
      (1, 3.42, "metal_stool_03", .28, .0, "marchande", dict(mains=("table", "table"), regard=26., teinte=(2.6, 1.15, .22)), None)]
BAS = {"BarberShopChair_01": .14, "bar_chair_round_01": .29, "metal_stool_03": .24, "painted_wooden_stool": .13}; GENS = []
for sx, y, ch, rec, t, qui, k, co in G_:
    rz = (-H_ if sx < 0 else H_) + t; x = sx * (TW / 2 + rec); c = siege(ch, (x, y, -BAS.get(ch, 0.)), rz); k = dict(k); re = k.pop("regard"); e = assis(qui, (x - sx * .015, y, 0), rz - t * .5, regard=re, buste=k.pop("buste", 12.), baisse=k.pop("baisse", 24.) + (24. if sx > 0 else 0.), h=.46, **k); GENS.append(e)
    if co: coiffe(e, *co)
GENS = vivants(GENS)
# ------------------------------------------------------------------ devant chacun, un objet de son métier (x, y : bord du plateau à ±0,65)
pose("classic_laptop", -.40, -3.42, -H_, ech=.62)
cahier((-.42, -2.56, Z), -H_ + .1, True); stylo((-.30, -2.38, Z), .5, "crayon_neuf")
pose("combination_wrench", -.34, -1.80, .5, .012); pose("pliers", -.33, -1.62, 1.0, .012, H_)
ciseaux(-.33, -.98, 1.0).scale = (1.6,) * 3; peigne(-.27, -.72, 1.3).scale = (1.4,) * 3
panier_mangues((-.18, .06, Z), .3)
pose("clipboard", -.40, .90, -H_ + .1); stylo((-.38, .76, Z), 1.7, "beau"); lunettes((-.24, 1.02, Z), -H_ + .3)
pose("carved_wooden_elephant", -.26, 1.70, 1.0, ech=1.3); pose("brass_vase_03", -.34, 1.94, 0.)
pose("wooden_cutting_board", -.36, 2.62, H_ + .1, ech=.9); [baguette((-.36 + dx, 2.62 + dy, Z + .033), H_ + r, .37, .064, i + 1) for i, (dx, dy, r) in enumerate(((-.045, .0, .02), (.035, .01, .22)))]
pile((-.40, 3.42, Z), -H_, 4, 3)
pagne(.38, -3.36, H_ + .1, (.62, .22, .05), (.95, .72, .18)); sous_main((.42, -2.52, Z), H_ + .06); stylo((.36, -2.36, Z + .006), 1.2, "beau"); lunettes((.27, -2.62, Z), H_ - .4)
plan_chantier(.28, -1.66, H_ - .12); pose("measuring_tape_01", .16, -1.42, .8)
pose("oil_tin", .30, -.98, .4, ech=.6); pose("Drill_01", .30, -.74, 2.3, .03, H_) if E_("PERC", 0) else pose("trowel_01", .28, -.78, 1.9, .052)
cahier((.42, 1.82, Z), H_ - .1, True); stylo((.28, 1.68, Z), 2.0, "bleu"); pose("standing_picture_frame_01", .2, 1.12, 2., ech=.6) if E_("CADRE", 0) else None
pose("vintage_hand_drill", .28, 1.80, .7, .03, 0, H_) if E_("MAIN", 0) else ananas((.22, 1.20, Z), 1.35)
pose("vintage_pocket_watch", .30, 2.50, .4, .008, H_) ; pose("screwdrivers_02", .32, 2.70, 1.0, .013); pose("measuring_tape_01", .30, 3.4, .3)
for x, y, r, c in ((-.12, -2.98, .6, 0), (-.10, -1.14, 2.6, 1), (.12, -.44, 5.2, 0), (-.16, .58, 3.6, 0), (.04, 1.46, .9, 1), (-.10, 2.16, 4.2, 0)): tasse((x, y, Z), r, bool(c))   # tasses blanches : elles se reconnaissent de haut (les verres de jus se lisaient comme des taches rouges)
for x, y in ((.10, -2.02), (.10, 2.98)): verre_eau((x, y, Z), .8)
carafe((.02, -1.42, Z)); carafe((-.02, 2.42, Z)); eau_claire()
# ------------------------------------------------------------------ la place vide : un copeau blond, un crayon de menuisier ; puis la chaise
co = copeau_raccord(mat=copeau_blond("copeau_soir", .34, (.60, .36, .175))); co.scale = (1.65,) * 3; co.location = (.40, .16, Z + .0195); co.rotation_euler = (0, 0, .9); stylo((.44, -.02, Z), 1.35, "crayon")
sp = bpy.data.lights.new("place", "SPOT"); sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = E_("SP", 600.), (1., .72, .42), RAD(26), 1., .25; sp = link(bpy.data.objects.new("place", sp)); viser(sp, (-1.0, 1.3, 4.6), (TW / 2 + .40, .02, .62))
C = chaise(4, None, okoume("okoume_huile"))["vide"]; X1, X0 = TW / 2 + E_("XR", .27), 2.60
allege(); cam = camera(30, 4.); cam.data.clip_end = 60
# la montée : hauteur, point visé (x, y), cap (degrés), penchant (degrés depuis la verticale). La caméra est du côté opposé à la place vide : elle voit la face avant du dossier percé
# elle ralentit avant la coupe : la table entière tient l'écran une bonne seconde, presque immobile, chaise en place (relecture du 29 décembre)
CZ = [(1, E_("Z0", 1.27)), (40, 2.05), (80, 3.35), (112, 4.62), (138, 5.50), (158, 5.93), (LAST, E_("Z1", 6.15))]; CX_ = [(1, .36), (80, .31), (112, .24), (138, .13), (158, .05), (LAST, E_("TX", .0))]; CY_ = [(1, .10), (80, .06), (138, .0), (LAST, .0)]; CA = [(1, E_("A0", -15.)), (80, -8.), (138, -2.2), (160, -.6), (LAST, 0.)]; CI = [(1, 27.), (80, 25.), (138, 25.4), (160, 23.6), (LAST, E_("IN", 23.))]
def animate(f):
    u = ease(f, TC0, TC1, "out"); u = u * .985 + .015 * ease(f, TC0, TC1 + 6, "smooth"); C.location = (lerp(X0, X1, u), .06 + .10 * (1 - u) ** 1.5, 0); C.rotation_euler = (0, 0, -H_ + RAD(13) * (1 - u) ** 1.3)
    balance(GENS, f)
    z, tx, ty = (spline(q, f) for q in (CZ, CX_, CY_)); an, in_ = RAD(spline(CA, f)), RAD(spline(CI, f)); tg = Vector((tx, ty, TABLE)); D = z - TABLE; pos = tg + Vector((-math.tan(in_) * D, 0, D)); d = (tg - pos).normalized(); r = Vector((math.sin(an), -math.cos(an), 0)); r = (r - d * r.dot(d)).normalized(); up = r.cross(d); M = Matrix((r, up, -d)).transposed(); cam.location = pos; cam.rotation_quaternion = M.to_quaternion(); cam.data.lens = 30; cam.data.dof.focus_distance = (tg - pos).length
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
def avant(out): sun_map(SD, (0, 0, 1.4), 7.5, os.path.join(out, "carte"), 1600)
run("f17_table", LAST, animate, [cam, C] + [q[0] for q in GENS], bounces=(5, 3, 2, 4, 12), before=avant)
