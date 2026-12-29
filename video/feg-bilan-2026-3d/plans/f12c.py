"""f12c : « Puis son forum : quarante recommandations. » (9,5 à 12,5 s du plan f12 : images 1 à 72 = images 229 à 300 du plan, + 8)
Les huit micros du forum, sur deux rangs ; cinq vagues de gauche à droite, un éclat par image : 8 x 5 = 40 éclats, images 20 à 59 (images 248 à 287 du plan f12, 10,29 à 11,92 s). La liste est écrite dans plans/f12_eclats.json."""
import sys, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f03_commun import *; import ch_atelier as _A
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; LAST = 80; F0, DEC = 20, 228; Z = TABLE + .0002; g = np.random.default_rng(51)
P = [(-1, 1.30, "okoume", "conseillere", .33, .16, None), (-1, 2.10, "dining_chair_02", "ancien", .33, .10, None),
     (1, .55, "plastic_monobloc_chair_01", "maman", .36, -.16, None), (1, 1.35, "gallinera_chair", "homme_chemise", .36, -.16, None), (1, 2.15, "okoume", "marchande", .34, -.10, None)]
R = decor_salle("jour", places=P, objets=False); fonce_table(); GENS = vivants(R["gens"])
SO = (E_("SH", 17.), E_("SAZ", 26.), E_("SE", 22.)); h, a = RAD(SO[0]), RAD(SO[1]); SD = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); R["soleil"].rotation_euler = SD.to_track_quat("Z", "Y").to_euler(); R["soleil"].data.energy = SO[2]
POS = Vector((E_("PX", -1.62), E_("PY", -2.76), E_("PZ", 1.405))); TG = Vector((E_("TX", .045), E_("TY", -.115), E_("TZ", .80)))
L = [(-.36, -.673 + .532 * i) for i in range(4)] + [(.358, -.793 + .532 * i) for i in range(4)]; v_ = (TG - POS); v_.z = 0; v_.normalize(); dr = Vector((v_.y, -v_.x, 0)); L.sort(key=lambda q: (Vector((q[0], q[1], 0)) - POS).dot(dr) / (Vector((q[0], q[1], 0)) - POS).dot(v_)); MIC = [micro_feg((x, y, Z), math.atan2(POS.y - y, POS.x - x) + H_ + g.uniform(-.25, .25) if E_("FACE", 1) else 0., "f%d" % i, False, False) for i, (x, y) in enumerate(L)]
ECL = [dict(n=8 * v + i + 1, vague=v + 1, micro=i + 1, image_f12c=F0 + 8 * v + i, image_f12=F0 + 8 * v + i + DEC, t_plan=round((F0 + 8 * v + i + DEC - 1) / 24, 4)) for v in range(5) for i in range(8)]; json.dump(dict(plan="f12c", images_par_seconde=24, decalage="image du plan f12 = image de f12c + %d" % DEC, micros="1 a 8, de gauche a droite dans l'image", nombre=len(ECL), eclats=ECL), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "f12_eclats.json"), "w"), indent=1)
for x, y, r, n, q in ((-.02, -.90, .5, 3, 2), (.04, -.12, 1.9, 3, 5), (-.03, .62, 1.2, 3, 7)): pile((x, y, Z), r, n, q)
for x, y, p in ((-.52, -.44, .6), (.50, .02, .5), (-.50, .66, .6), (.16, -.52, .7)): verre_eau((x, y, Z), p)
stylo((.02, -.62, Z), -.62, "beau"); eau_claire(); allege(); cam = camera(40, E_("FST", 4.))
def animate(f):
    for i, m in enumerate(MIC): allumer(m, max([math.exp(-(f - k) / 1.9) * 2.0 for k in (F0 + 8 * v + i for v in range(5)) if f >= k] + [0.]), f)
    balance(GENS, f); k = ease(f, -20, LAST + 20); d = Vector((lerp(-.05, .07, k), lerp(-.04, .03, k), 0)); aim(cam, POS + d, TG + d * .4, lens=E_("LENS", 52), focus=Vector((E_("FX", -.1), E_("FY", -.10), 1.0)), shake=.08, f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
def avant(out): sun_map(SD, (0, -.5, 1.4), 7.5, os.path.join(out, "carte"), 1600)
run("f12c", LAST, animate, [cam] + [e for e, *_ in GENS], bounces=(6, 3, 3, 5, 16), before=avant)
