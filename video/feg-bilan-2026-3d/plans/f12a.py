"""f12a : « En juin, avec l'État, elle a coprésidé le Haut Conseil pour l'Investissement. » (0 à 4,6 s du plan f12 : images 1 à 110, + 8)
Le bout de la table, deux fauteuils identiques côte à côte, vus de dos ; deux micros entre eux ; sur « coprésidé » (image TV = 46) les deux voyants s'allument ensemble."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f03_commun import *; import ch_atelier as _A
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; LAST = 118; TV = 46; Z = TABLE + .0002; g = np.random.default_rng(31)
P = [(-1, -1.95, "okoume", "maman", .33, .16, None), (-1, -1.15, "dining_chair_02", "homme_chemise", .33, .16, None), (-1, -.35, "SchoolChair_01", "ancien", .34, .16, None), (-1, .45, "painted_wooden_chair_01", "etudiante", .33, .14, None), (-1, 1.25, "modern_arm_chair_01", "conseiller", .37, .10, None), (-1, 2.05, "okoume", "marchande", .33, .08, None),
     (1, -1.90, "plastic_monobloc_chair_01", "jeune", .34, -.16, None), (1, -1.10, "gallinera_chair", "marchande", .35, -.16, None), (1, -.30, "dining_chair_02", "conseillere", .33, -.16, None), (1, .50, "painted_wooden_chair_02", "homme_chemise", .34, -.14, None), (1, 1.30, "okoume", "maman", .33, -.10, None), (1, 2.10, "dining_chair_02", "ancien", .33, -.08, None)]
R = decor_salle("jour", places=P, objets=False); fonce_table((.72, .76, .78), 1.12)
SO = (E_("SH", 20.), E_("SAZ", 25.), E_("SE", 25.)); h, a = RAD(SO[0]), RAD(SO[1]); SD = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); R["soleil"].rotation_euler = SD.to_track_quat("Z", "Y").to_euler(); R["soleil"].data.energy = SO[2]
# ------------------------------------------------------------------ les deux fauteuils jumeaux
XF, YF = E_("XF", .50), -TL / 2 - .40
for sx in (-1, 1): siege("GreenChair_01", (sx * XF, YF, 0), 0.)
A1 = assis("conseillere", (-XF, YF + .04, 0), 0., regard=(-.1, 5.5), buste=6, mains=("table", "table"), h=.47); A2 = assis("conseiller", (XF, YF + .04, 0), 0., regard=(.1, 5.5), buste=6, mains=("table", "table"), h=.47); GENS = vivants(R["gens"] + [A1, A2])
MIC = [micro_feg((sx * E_("XM", .125), -TL / 2 + .34, Z), RAD(sx * 10), "co%d" % sx) for sx in (-1, 1)]
# ------------------------------------------------------------------ la table
for x, y, r, n, q in ((-.30, -2.56, RAD(3), 3, 31), (.30, -2.55, RAD(-4), 3, 32), (-.42, -1.95, 1.5, 3, 1), (.43, -1.88, -1.4, 4, 2), (-.42, -1.12, 1.7, 2, 3), (.42, -1.10, -1.6, 3, 4), (-.42, -.30, 1.5, 3, 5), (.42, -.28, -1.5, 3, 6)): pile((x, y, Z), r, n, q)
for x, y, p in ((-.50, -2.48, .6), (.50, -2.48, .6), (-.28, -1.72, .6), (.28, -1.60, .5), (.30, -.72, .7), (-.30, -.62, .5), (.28, .24, .6)): verre_eau((x, y, Z), p)
for x, y, r in ((-.31, -1.34, -1.3), (.30, -1.38, 1.3), (-.30, -.52, -1.3), (.30, -.50, 1.3)): porte_nom("", (x, y, Z), r, blanc=True)
carafe((.0, -1.45, Z)); carafe((-.03, .55, Z)); eau_claire()
q = area((-1.2, -6.2, 2.5), (.1, -3.1, .8), 1.8, E_("FI", 18.), (.80, .88, 1.), "rempli", 120); q.visible_camera = q.visible_glossy = False
allege(); cam = camera(42, E_("FST", 2.2))
def animate(f):
    v = ease(f, TV - 1, TV + 2, "out"); [allumer(m, v * (1 + 1.4 * math.exp(-max(0, f - TV - 1) / 6.)), f) for m in MIC]; balance(GENS, f); k = ease(f, -30, LAST + 30); pos = Vector((lerp(-.16, .02, k), lerp(E_("Y0", -6.02), E_("Y1", -5.55), k), lerp(1.40, 1.34, k))); tg = Vector((lerp(-.02, .0, k), -1.6, E_("ZT", 1.02))); aim(cam, pos, tg, lens=E_("LENS", 44), focus=Vector((0, -TL / 2 + .30, 1.05)), shake=.10, f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
def avant(out): sun_map(SD, (0, -.5, 1.4), 7.5, os.path.join(out, "carte"), 1600)
run("f12a", LAST, animate, [cam] + [m["lampe"] for m in MIC] + [e for e, *_ in GENS], bounces=(6, 3, 3, 5, 16), before=avant)
