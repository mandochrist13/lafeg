"""f19_place : « Alors, suivez l'exemple. En 2027, on parlera encore de vous. Autant que ce soit avec vous. (silence) Apportez votre chaise. »
Le lendemain matin, lumière claire, mer bleue. Le regard du spectateur, à hauteur d'une personne assise : la caméra avance entre deux dos flous jusqu'à la place libre, au bout de la longue table ; carton vierge, crayon, verre d'eau, bloc, micro.
Repères : TV le voyant du micro s'allume (« avec vous »), TA la caméra est arrivée (« Apportez votre chaise »)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f03_commun import *; import ch_atelier as _A
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; LAST = 252; TV, TA = 140, 193; Z = TABLE + .0002; g = np.random.default_rng(21); Y0 = -TL / 2
P = [(-1, -1.51, "okoume", "maman", .33, .16, None), (-1, -.72, "SchoolChair_01", "jeune", .34, .12, None), (-1, .18, "modern_arm_chair_01", "conseiller", .38, .16, None), (-1, 1.08, "painted_wooden_chair_01", "marchande", .33, .12, None), (-1, 1.98, "dining_chair_02", "homme_chemise", .33, .06, None),
     (1, -1.70, "GreenChair_01", "etudiante", .37, -.16, (.74, .46, .30)), (1, -.80, "plastic_monobloc_chair_01", "ancien", .35, -.14, None), (1, .10, "dining_chair_02", "conseillere", .33, -.14, None), (1, 1.00, "gallinera_chair", "conseiller", .36, -.10, None), (1, 1.90, "okoume", "maman", .33, -.08, None)]
R = decor_salle("matin", places=P, objets=False); R["chaises"][0].location.x += .10; fonce_table((.80, .80, .80), 1.08)
SO = (E_("SH", 20.), E_("SAZ", 25.), E_("SE", 26.)); h, a = RAD(SO[0]), RAD(SO[1]); SD = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); R["soleil"].rotation_euler = SD.to_track_quat("Z", "Y").to_euler(); R["soleil"].data.energy = SO[2]
# ------------------------------------------------------------------ nos deux voisins, au bout de la table, de dos
YV, YW = E_("V1Y", -2.80), E_("V2Y", -2.80); siege("painted_wooden_chair_02", (-.98, YV, 0), -1.02); V1 = assis("conseillere", (-.96, YV, 0), -.98, regard=(-.2, 5.5), buste=9, mains=("table", "croise"))
siege("SchoolChair_01", (1.00, YW, 0), 1.00); V2 = assis("homme_chemise", (.98, YW, 0), .96, regard=(.3, 5.5), buste=7, mains=("croise", "croise"), teinte=(.62, .80, 1.10))
GENS = vivants(R["gens"] + [V1, V2]); X1_, X2_, TS_ = V1.location.x, V2.location.x, 78
# ------------------------------------------------------------------ notre place
YP = Y0 + E_("DP", .42); CARD = porte_nom("", (E_("CX", .02), YP + .10, Z), E_("CRZ", .05), blanc=True, l=.235, h=.082, nom="carton"); BL = sous_main((-.02, YP - .13, Z), RAD(-4)); CR = stylo((.215, YP + .035, Z), RAD(14), "crayon_neuf"); VE = verre_eau((E_("VX", .30), YP + .16, Z), .78, 104, 36); MI = micro_feg((E_("MX", -.30), YP + .20, Z), RAD(28), "micro_vous")
q_ = area((E_("REX", .10), YP - .62, Z + .34), (.02, YP + .10, Z + .045), .34, E_("RE", 1.35), (1., .93, .82), "reflet_du_bloc", 70); q_.visible_camera = q_.visible_glossy = False   # ce que le bloc blanc renvoie : le carton vierge est ce que l'on voit d'abord
# ------------------------------------------------------------------ la table des autres
for x, y, r, n, q in ((-.42, -1.60, 1.5, 3, 1), (.43, -1.66, -1.4, 4, 2), (-.42, -.70, 1.7, 2, 3), (.42, -.78, -1.6, 3, 4), (-.42, .20, 1.5, 3, 5), (.42, .12, -1.5, 3, 6), (-.42, 1.10, 1.6, 3, 7), (.42, 1.02, -1.6, 3, 8)): pile((x, y, Z), r, n, q)
for x, y, p in ((-.26, -1.42, .6), (.26, -1.86, .5), (.30, -.52, .7), (-.30, .42, .5), (.28, .34, .6), (-.28, 1.32, .6), (.30, 1.24, .4)): verre_eau((x, y, Z), p)
for x, y, r in ((-.30, -1.86, -1.25), (.31, -1.42, 1.3), (-.31, -.92, -1.3), (.30, -1.0, 1.3), (-.30, -.02, -1.3), (.30, -.12, 1.3)): porte_nom("", (x, y, Z), r, blanc=True)
MIC = [micro_feg((x, y, Z), r, "micro%d" % i, True, False) for i, (x, y, r) in enumerate(((.34, -1.20, -.35), (-.34, -.45, .3), (.33, .55, -.3), (-.33, .85, .3), (.32, 1.55, -.25), (-.32, 2.05, .25)))]
carafe((.02, -1.05, Z)); carafe((-.03, .72, Z)); lunettes((-.36, -1.30, Z), -1.2)
plante((.0, 2.35, TABLE), "calathea", .3, .62, (.80, .76, .68), .105, .12)
# ------------------------------------------------------------------ caméra : le regard de quelqu'un qui vient s'asseoir
allege(); cam = camera(28, E_("FST", 1.9))
CP = [(1, (.16, E_("Y0", -5.55), 1.42)), (70, (.10, -4.72, 1.33)), (140, (.03, -3.90, 1.20)), (TA, (.0, E_("Y1", -3.44), E_("Z1", 1.09))), (LAST, (.0, E_("Y1", -3.44), E_("Z1", 1.09)))]
CT = [(1, (.0, -.6, .98)), (70, (.0, -.9, .93)), (140, (.0, -1.3, .885)), (TA, (.0, -1.5, E_("ZT", .775))), (LAST, (.0, -1.5, E_("ZT", .775)))]
def animate(f):
    v = ease(f, TV - 1, TV + 2, "out"); allumer(MI, v * (1 + 1.4 * math.exp(-max(0, f - TV - 1) / 6.)), f); balance(GENS, f)
    # nos deux voisins se poussent un peu : on nous fait de la place
    w = ease(f, TS_, TS_ + 44); V1.location.x, V2.location.x = X1_ - .075 * w, X2_ + .070 * ease(f, TS_ + 14, TS_ + 56); V1.rotation_euler.z += RAD(6.) * w; V1.rotation_euler.y += RAD(-1.6) * math.sin(math.pi * w); V2.rotation_euler.z -= RAD(5.) * ease(f, TS_ + 14, TS_ + 56); V2.rotation_euler.y += RAD(1.4) * math.sin(math.pi * ease(f, TS_ + 14, TS_ + 56))
    pos, tg = Vector(spline(CP, f)), Vector(spline(CT, f)); pc = Vector((.02, YP + .10, .79)); d = (pc - pos).length; pf = lerp(d + .9, d, ease(f, 30, 120)); aim(cam, pos, tg, lens=lerp(31, E_("L1", 27), ease(f, 1, TA)), focus=pf, shake=.12 * (1 - ease(f, TA - 18, TA + 4)), f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
def avant(out): sun_map(SD, (0, -.5, 1.4), 7.5, os.path.join(out, "carte"), 1600)
run("f19_place", LAST, animate, [cam, MI["lampe"]] + [e for e, *_ in GENS], bounces=(6, 3, 3, 5, 16), before=avant)
