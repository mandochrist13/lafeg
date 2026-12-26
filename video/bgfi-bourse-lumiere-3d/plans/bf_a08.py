"""A08, « Achat, vente » (39,50 → 42,75 s, 78 images) : un transmetteur d'ordres de navire, répétiteur de cloison en laiton, cadran d'émail, verre bombé ; à droite, son timbre et son marteau.
40,00 « transmet » : l'aiguille dorée va sur ACHAT. 40,52 « exécute » : la noire vient se loger dedans, le marteau frappe. 40,8 éclat fort. 42,24 « vente » : les deux passent sur VENTE, deuxième coup. 42,3 éclat faible, dont le reflet s'en va vers la droite (raccord A09).
Repère : cloison dans le plan y = 0, x vers la droite, z vers le haut, caméra du côté y < 0 ; axe du cadran en (0, 0). Émail : bf_a08_textures.py (à lancer une fois). Instants et lois : bf_a08_lois.py (sans Blender, pour le son)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
S = reset()
from bf_objets import *
import bf_commun as K, bf_a08_lois as Q
RT = 122.; ZD = 62.; rg = np.random.default_rng(8); f_ = lambda p: os.path.join(BF, p)

# ================================================================ matières
LAIT = laiton_tourne("laiton_a08", (.88, .61, .25), (.34, .18, .060), (.15, .23), E_("ANISO", .55)); LAITB = laiton_("laiton_brosse_a08", (.86, .60, .25), (.36, .20, .072), (.20, .34), None, .8, .30); OR = laiton_("aiguille_doree", (.94, .56, .150), (.66, .36, .095), (.26, .38), None, 1.6, .10, 1., .4); principled(OR).inputs["Metallic"].default_value = .62; ACIER = material("acier_a08", (.52, .52, .50), .26, 1.)
# aiguille dorée à la feuille (métal à 62 %) : elle prend aussi la lumière de la lampe
TIMBRE = laiton_tourne("timbre", (.92, .65, .28), (.42, .23, .08), (.08, .17), .35, .12, .22, .03, .8, 1.6)
def noire():
    m = material("aiguille_noire", (.010, .012, .017), .26, 0., Coat_Weight=.8, Coat_Roughness=.10); co = objco(m); wire(m, remap(m, noise(m, co, 300, 4), .3, .7, .18, .36), "Roughness"); bo = remap(m, noise(m, co, 90, 4), .66, .74); wire(m, mixc(m, math_(m, "MULTIPLY", bo, .5), (.010, .012, .017), (.10, .075, .045)), "Base Color"); return m
NOIRE = noire()
def email():
    """émail cuit au four : couleurs en légère épaisseur, cloisons de laiton, fêlures, ondes du feu dans le reflet"""
    m = material("email", (.8, .76, .68), .38, Coat_Weight=1., Coat_IOR=1.52); uv = uvco(m); r = sep(m, image(m, f_("a08_relief.png"), uv)); wire(m, image(m, f_("a08_email.png"), uv, False), "Base Color"); co = objco(m); wire(m, bump(m, r[0], .00022, 1.), "Normal")
    wire(m, bump(m, noise(m, co, 60, 2), .000030, .6, bump(m, math_(m, "SUBTRACT", r[0], math_(m, "MULTIPLY", r[1], .20)), .00016, 1.)), "Coat Normal"); wire(m, math_(m, "ADD", remap(m, noise(m, co, 55, 4), .3, .7, .03, .10), math_(m, "MULTIPLY", r[2], .30), clamp_=True), "Coat Roughness"); return m
def tole():
    """cloison d'acier peint, bleu de marine : tôle photoscannée, refroidie, un peu grasse"""
    m = pbr("tole", "blue_metal_plate", .92, "UV", 1., (-.10, .85), (.52, .74, .86)); return m
def peinture(nom, coul):
    m = material(nom, coul, .42, Coat_Weight=.15, Coat_Roughness=.25); co = monde_(m); a = noise(m, co, 60, 5, .6); wire(m, mixc(m, remap(m, a, .3, .72), tuple(.72 * c for c in coul), coul), "Base Color"); wire(m, remap(m, noise(m, co, 140, 4), .3, .7, .34, .58), "Roughness"); wire(m, bump(m, noise(m, co, 420, 3), .00010, .7, bump(m, a, .00035, .5)), "Normal"); return m
EMAIL, TOLE, PEINT = email(), tole(), peinture("peinture", (.013, .040, .062)); FONTE = peinture("caisse", (.024, .030, .034)); NOIR = material("noir", (.004, .004, .005), .7)
VERRE = verre_mince("verre_a08", lambda m: sep(m, image(m, f_("a08_traces.png"), uvco(m)))[:2], voile=.55, refl=1.7, rug=.006)

# ================================================================ l'appareil
T = link(bpy.data.objects.new("cadran", None)); T.rotation_euler[0] = math.radians(90); T.location = (0, 0, 0)      # axe z des pièces tournées → vers la caméra
BANDE = [(139.7 + 8.2 * math.sin(a), 78.4 + 2.6 * (math.cos(a) - math.cos(1.12)) / (1 - math.cos(1.12)), 9.) for a in np.linspace(1.12, -1.12, 11)]      # bandeau bombé de la lunette (81 mm au sommet)
tour("bride", [(169, 0), (169, 6.5, 1.6), (166, 8.5, 1.6), (157, 8.5, .8), (154, 11, 1.5), (152, 14)], FONTE, 256, parent=T); tour("fut", [(150.5, 8), (150.5, 60, .4), (120, 60)], FONTE, 256, parent=T)
tour("lunette", [(150, 57), (157.2, 57.6, 1.2), (158.4, 60, 1.2), (158.4, 71.5, 3.2), (155.2, 77.4, 2.6), (151.0, 78.6, .8), (149.4, 77.2, .5), (148.2, 78.3, .5)] + BANDE + [(131.3, 78.5, .5), (130.0, 77.4, .5), (128.4, 78.4, .9), (124.6, 76.2, 2.0), (121.8, 71.6, 1.2), (121.4, 60.5)], LAIT, 360, parent=T, seg=7)
def disque(nom, r0, r1, z, mat, n=256, m=30, bombe=0.):
    """disque ; UV = position / (2 RT)"""
    r = np.linspace(r0, r1, m); a = np.arange(n) * TAU / n; R0 = (r1 * r1 + bombe * bombe) / (2 * bombe) if bombe else 1e9; dz = (R0 - bombe) if bombe else 0
    zz = z + (np.sqrt(np.maximum(R0 * R0 - r * r, 0)) - dz if bombe else 0 * r); V = np.stack([np.outer(r, np.cos(a)), np.outer(r, np.sin(a)), np.repeat(zz[:, None], n, 1)], -1).reshape(-1, 3); No = np.stack([V[:, 0] / R0, V[:, 1] / R0, np.ones(len(V))], -1) if bombe else np.tile([0, 0, 1.], (len(V), 1)); No /= np.linalg.norm(No, axis=1, keepdims=True)
    o = npmesh(nom, V * 1e-3, grille(m, n)[:, ::-1], mat, No, V[:, :2] / (2 * RT) + .5); o.parent = T; return o
disque("email", 3., 121.9, ZD, EMAIL)
verre = disque("verre", .5, 124., 72.5, VERRE, 200, 40, 11.); verre.visible_shadow = False
s = Solide()                                                                          # huit vis fendues dans la lunette, trois autour du moyeu
for k in range(8): a = (k + .5) / 8 * TAU + math.radians(rg.normal(0, .5)); s.vis(.1397 * math.cos(a), .1397 * math.sin(a), .0050, -.0808, 0, 1, rg.uniform(0, math.pi), .0010)
s.objet("vis_lunette", [LAITB, NOIR])

# ---------------------------------------------------------------- aiguilles : la dorée est un cadre, la noire vient se loger dedans
def suit(P, y): K_ = [(q[1], q[0]) for q in P]; return np.array([spline(K_, float(v)) for v in y])
def bout(y, y0, r): return np.sqrt(np.clip(1 - (np.maximum((y - y0) / r if r > 0 else 0 * y, 0)) ** 2, 1e-4, 1))
def branche(nom, L, l, y, z, e, mat, parent, tip, signes=(-1, 1), arete=1.):
    """une ou deux barres bombées de part et d'autre de l'axe : L contour, l évidement, réunies en pointe"""
    lo, li = suit(L, y), (suit(l, y) if l else 0 * y); k = np.clip((np.abs(y) - tip[0]) / (tip[1] - tip[0]), 0, 1); k = k * k * (3 - 2 * k); c = (1 - k) * (lo + li) / 2 if l else 0 * y; w = ((1 - k) * (lo - li) / 2 + k * lo) if l else lo; w = w * bout(np.abs(y), tip[2], tip[3]); h = e * np.minimum(1, (w / 1.5)) ** .55
    for s_ in signes: jonc("%s_%+d" % (nom, s_), np.c_[s_ * c, y], w, h, z, mat, 19, parent, .22, arete)
def vide(nom): o = link(bpy.data.objects.new(nom, None)); o.rotation_mode = "XYZ"; return o
DOREE, NOIR_A = vide("doree"), vide("noire"); f_y = lambda a, b, n, r: np.r_[np.linspace(a, b, n), b + (b - a) / abs(b - a) * r * np.sin(np.linspace(.12, 1.555, 12))]
branche("doree", [(6.6, 9.), (6.9, 15.), (8.2, 21.), (9.6, 30.), (8.8, 40.), (5.5, 51.), (2.2, 60.), (.95, 64.)], [(2.6, 9.), (2.7, 15.), (3.9, 20.), (5.8, 30.), (5.2, 39.), (2.7, 48.), (.6, 54.), (.3, 64.)], f_y(9., 63.4, 110, 1.), ZD + 3.4, 2.1, OR, DOREE, (49., 58., 63.4, 1.))
branche("doree_queue", [(3.4, -28.), (4.6, -25.), (3.5, -21.5), (2.5, -18.), (3.6, -13.8), (4.4, -8.)], None, f_y(-8., -28., 50, 3.2), ZD + 3.4, 2.1, OR, DOREE, (1e3, 2e3, 28., 3.2), (1,))
tour("anneau_dore", [(8., ZD + 3.4), (12.6, ZD + 3.4), (12.6, ZD + 4.4, .8), (10.4, ZD + 6.1, 2.4), (8.2, ZD + 5.9, .8), (8., ZD + 5.)], OR, 128, parent=T)
branche("noire", [(3.0, 8.), (2.5, 14.), (3.3, 21.), (4.5, 30.), (3.8, 39.), (1.9, 47.), (.65, 52.)], None, f_y(8., 51.6, 90, .8), ZD + 6.3, 1.9, NOIRE, NOIR_A, (1e3, 2e3, 51.6, .8), (1,), 1.7)
branche("noire_queue", [(2.6, -23.), (3.5, -20.8), (2.7, -18.), (2.0, -14.), (3.0, -8.)], None, f_y(-8., -22.4, 40, 2.5), ZD + 6.3, 1.9, NOIRE, NOIR_A, (1e3, 2e3, 22.4, 2.5), (1,), 1.7)
tour("anneau_noir", [(6.6, ZD + 6.3), (9.6, ZD + 6.3), (9.6, ZD + 7.0, .6), (8.6, ZD + 7.9, 1.), (6.6, ZD + 7.9)], NOIRE, 96, parent=T)
tour("moyeu_bas", [(15.5, ZD), (15.5, ZD + 1.6, .6), (13., ZD + 2.8, .8), (8, ZD + 2.8)], LAIT, 96, parent=T); tour("canon", [(7.2, ZD + 2), (7.2, ZD + 9.0, .5), (5, ZD + 9.0)], ACIER, 64, parent=T); tour("ecrou", [(7.8, ZD + 7.9), (7.8, ZD + 9.6, .5), (6.2, ZD + 11.0, 1.2), (3.2, ZD + 11.6, .6), (3.0, ZD + 11.1, .2), (.01, ZD + 11.1)], LAIT, 96, parent=T)

# ---------------------------------------------------------------- le timbre et son marteau
GX, GZ, GR = 200.5, 55., 29.; TB = link(bpy.data.objects.new("timbre_axe", None)); TB.rotation_mode = "XYZ"; TB.rotation_euler[0] = math.radians(90); TB.location = (GX * 1e-3, 0, GZ * 1e-3)
Zt = lambda r, h0=27., R=34.: h0 + math.sqrt(max(R * R - r * r, 0)) - R
gong = [(GR, 14.5), (GR + .9, 15.4, .5), (GR + .7, 17.2, .7)] + [(GR * math.cos(a), 17.2 + 17.5 * math.sin(a), 6.) for a in np.linspace(.12, 1.30, 9)] + [(5.6, 34.9, 1.), (5.6, 34.2)]
tour("gong", gong, TIMBRE, 200, parent=TB, seg=5); tour("gong_dedans", [(.5, 30.), (12, 29.4), (22, 25.), (27.2, 17.), (GR, 14.5)], LAITB, 96, parent=TB); tour("gong_pied", [(9, 0), (9, 3, .8), (5, 5, 1.5), (4.2, 34)], LAITB, 48, parent=TB)
tour("gong_ecrou", [(6.2, 34.2), (6.2, 36.4, .5), (4.6, 38.2, 1.4), (1.2, 38.6, .5), (.01, 38.5)], LAIT, 48, parent=TB)
PX, PZ = 181., -4.; MA = link(bpy.data.objects.new("marteau", None)); MA.rotation_mode = "XYZ"; MA.location = (PX * 1e-3, -.0165, PZ * 1e-3)      # pivot ; le bras monte vers le bord bas-gauche du timbre
da = np.array([GX - PX, GZ - PZ]); da /= np.linalg.norm(da); CONT = np.array([GX, GZ]) - np.array([.62, .785]) * (GR + 5.3); v = CONT - np.array([PX, PZ]); LB, AB = float(np.linalg.norm(v)), math.atan2(v[0], v[1])      # longueur du bras, angle au contact (depuis la verticale)
tige("bras", [(0, 0, 2.), (0, 0, 12.), (0, 0, LB - 9.), (0, 0, LB - 3.)], [2.3, 1.7, 1.45, 1.6], ACIER, MA)
Rz = Matrix.Translation((0, 0, LB)); tour("tete", [(.01, -7.2), (2.6, -6.6, 1.2), (4.5, -3.6, 2.), (5.1, 0, 2.), (4.5, 3.6, 2.), (2.6, 6.6, 1.2), (.01, 7.2)], LAIT, 48, M=Rz, parent=MA)
PV = link(bpy.data.objects.new("pivot", None)); PV.rotation_euler[0] = math.radians(90); PV.location = (PX * 1e-3, 0, PZ * 1e-3); tour("socle_marteau", [(15, 0), (15, 9, 1.5), (12, 11.5, 1.6), (6.4, 11.5, .6), (6.4, 20.5, .8), (4.6, 21.8, .8), (.01, 21.9)], LAITB, 64, parent=PV)

# ================================================================ la cloison
MUR = mesh("cloison", [(-1.6, -1.1, 0), (1.6, -1.1, 0), (1.6, 1.1, 0), (-1.6, 1.1, 0)], [(0, 1, 2, 3)], TOLE); MUR.rotation_euler[0] = math.radians(90); MUR.data.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([[-1.6, -1.1], [1.6, -1.1], [1.6, 1.1], [-1.6, 1.1]], np.float32).ravel()); MUR.location = (0, 0, 0)
bande = box("couvre_joint", (.052, .007, 2.2), (-.207, -.0030, 0), PEINT, .0018, 3)
for k in range(-4, 6): r_ = link(bpy.data.objects.new("rv", None)); r_.rotation_euler[0] = math.radians(90); r_.location = (-.207 + rg.normal(0, .0005), -.0062, .0215 + k * .047); tour("rivet", [(8.4, 0), (8.2, 1.6, .8), (6.4, 4.2, 2.5), (3., 5.6, 2.), (.01, 5.8)], PEINT, 40, parent=r_)
for k in range(8): a = k / 8 * TAU; r_ = link(bpy.data.objects.new("bv", None)); r_.rotation_euler = (math.radians(90), 0, 0); r_.location = (.1625 * math.cos(a), -.0085, .1625 * math.sin(a)); tour("boulon", [(3.4, 0), (3.4, 2.2, .5), (2.2, 3., .8), (.01, 3.1)], ACIER, 6 * 6, parent=r_)
tige("conduit", [(PX, -9., -20.), (PX, -9., -40.), (PX + .5, -9., -90.), (PX, -9., -300.)], 6.5, LAITB, None, 28)      # le fil de commande, dans son tube de laiton
for z in (-.034, -.085): box("collier", (.026, .017, .009), (PX * 1e-3, -.0080, z), LAITB, .0016, 3)

# ================================================================ lumière : une lampe à gauche (chaude), la nuit bleue à droite, l'éclat de l'étoile par la fenêtre
piece_reflets("warm_bar", E_("ROT", 60.), E_("PIECE", .10), E_("SAT", .55), (tuple(K.NUIT), K.NUIT_FORCE * E_("CIEL", 1.0)))
CHAUD, BLANC = tuple(K.CHAUD), tuple(K.BLANC)
lampe = area((-.40, -.52, .30), (0, -.05, .02), .085, E_("LAMPE", 5.2), CHAUD, "lampe"); lampe.data.shape = "DISK"
lune = area((.95, -1.10, .55), (.05, -.05, .02), .8, E_("LUNE", 6.5), (.42, .62, 1.), "lune")
NF, _ = fenetre("fenetre_nuit", (.30, .50, 1.), E_("VITRE", .55), .62, .80, 2, 3); viser(NF, (1.02, -2.3, .62), (0, 0, 0))
RF, K_RF = fenetre("eclat_vitre", BLANC, 0., .50, .74, 2, 3, .05); viser(RF, (0, -3, 1), (0, 0, 0)); RF.rotation_mode = "XYZ"
RL = mesh("reflet_lampe", [(.055 * math.cos(a), .055 * math.sin(a), 0) for a in np.linspace(0, TAU, 33)[:-1]], [tuple(range(32))], emission("reflet_lampe", CHAUD, E_("RLAMPE", 26.), False)[0]); viser(RL, (-.40, -.52, .30), (0, -.05, .02))
for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"): setattr(RL, "visible_" + k, False)
lampe.visible_glossy = False
FA = bpy.data.lights.new("faisceau", "SPOT"); FA.color, FA.shadow_soft_size, FA.spot_size, FA.spot_blend = BLANC, .030, math.radians(24), .75; FAO = link(bpy.data.objects.new("faisceau", FA)); FAO.rotation_mode = "XYZ"; FAO.visible_glossy = False

# ================================================================ mouvement
C = camera(85, E_("OUV", 4.0)); LARG = .436
def animate(f):
    t = K.temps("a08", f); a, b = Q.aiguilles(t); DOREE.rotation_euler = (0, a, 0); NOIR_A.rotation_euler = (0, b, 0)
    m, v = Q.marteau(t); MA.rotation_euler = (0, AB - m, 0); TB.rotation_euler = (math.radians(90) + v * .012, v * .010, 0)
    # caméra : à peine une avancée, un peu à droite et au-dessus de l'axe
    u = smooth((f - 1) / 77) * .6 + .4 * (f - 1) / 77; w_ = LARG * (1.030 - .045 * u); d = w_ * 85 / 36; az, el = math.radians(lerp(7.2, 5.4, u)), math.radians(2.0); ci = Vector((.0135, -ZD * 1e-3, .0325)); aim(C, ci + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d, ci, focus=Vector((0, -(ZD + 3) * 1e-3, .05)), shake=.10, f=f)
    # l'éclat : un faisceau par la fenêtre, qui balaie de gauche à droite ; son reflet dans le verre suit le même chemin
    fo, fa = K.eclat(t); k = fo + .55 * fa; s_ = ((t - K.T_FORT + .75) % 1.5) - .75; x = Q.course(s_); an = math.radians(lerp(-26, 30, x)); FAO.location = (.62 * math.sin(an) * 2.2, -2.2, .72); FAO.rotation_euler = (Vector((lerp(-.10, .12, x), 0, .035)) - FAO.location).to_track_quat("-Z", "Y").to_euler(); FA.energy = E_("ECLAT", 150.) * k
    rx = lerp(-1.62, 1.00, x); viser(RF, (rx, -3.0, .86), (0, 0, .03)); clef(K_RF, E_("REFLET", 6.5) * (min(1., fo * 1.6) + .55 * min(1., fa * 1.6)), f)
if __name__ == "__main__": run("bf_a08", K.images("a08"), animate, [C, DOREE, NOIR_A, MA, TB, FAO, RF], blur=E_("FLOU", .5), bounces=(5, 2, 3, 2, 8))
