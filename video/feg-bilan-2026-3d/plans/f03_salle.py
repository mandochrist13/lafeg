"""f03_salle : « La Fédération des Entreprises du Gabon, elle, allait d'une table à l'autre. Un point après l'autre. Et moi, je me demandais ce qu'elle fabriquait. »
Le jour. La caméra glisse au ras de la longue table vers la mer, entre des épaules floues ; six voyants de micros s'allument l'un après l'autre, de près en loin ; le grand copeau blond tombe en tournant dans le soleil et se pose devant le carton « FEG ».
Repères (24 i/s) : VOY = images des six voyants ; TC0 le copeau entre par le haut, TC1 il touche la table ; TS plus rien ne bouge."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f03_commun import *; import ch_atelier as _A
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; LAST = 248
VOY = (126, 133, 139, 146, 153, 159); TC0, TC1, TS = 146, 207, 219; YF = E_("YF", -.95); T_ = TABLE
P = [(-1, -2.35, "SchoolChair_01", "conseillere", .30, .10, None), (-1, -1.55, "okoume", "ancien", .34, .22, None), (-1, .30, "dining_chair_02", "homme_chemise", .33, .16, None), (-1, 1.12, "painted_wooden_chair_02", "marchande", .34, .20, None), (-1, 1.95, "modern_arm_chair_01", "conseiller", .36, .10, None),
     (1, -2.10, "painted_wooden_chair_01", "marchande", .33, -.20, None), (1, -1.22, "okoume", "conseiller", .36, -.22, None, ("croise", "croise")), (1, -.38, "plastic_monobloc_chair_01", "maman", .34, -.20, None), (1, .50, "GreenChair_01", "jeune", .36, -.14, None), (1, 1.35, "dining_chair_02", "etudiante", .33, -.12, None), (1, 2.15, "gallinera_chair", "ancien", .35, -.06, None)]
R = decor_salle("jour", places=P, objets=False); fonce_table((.72, .76, .78), 1.12)
SO = (E_("SH", 19.), E_("SAZ", 8.), E_("SE", 25.)); h, a = RAD(SO[0]), RAD(SO[1]); SDIR = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); R["soleil"].rotation_euler = SDIR.to_track_quat("Z", "Y").to_euler(); R["soleil"].data.energy = SO[2]
# ------------------------------------------------------------------ au bout de la table, tout près de nous : une épaule
siege("dining_chair_02", (-.40, -3.42, 0), .10); NOUS = assis("conseiller", (-.40, -3.40, 0), .06, regard=(.2, 5.5), buste=8, mains=("bloc", "table"))
GENS = vivants(R["gens"] + [NOUS])
# ------------------------------------------------------------------ sur la table
z = T_ + .0002; g = np.random.default_rng(11)
for x, y, r, n, q in ((-.30, -2.30, .12, 4, 1), (.36, -2.02, -.2, 3, 2), (-.42, -1.62, .5, 2, 3), (.44, -1.18, -1.4, 4, 4), (.42, -.36, -1.5, 3, 5), (-.44, .32, 1.6, 4, 6), (.44, .52, -1.6, 3, 7), (-.44, 1.14, 1.5, 3, 8), (.44, 1.36, -1.5, 3, 9)): pile((x, y, z), r, n, q)
for x, y, p in ((.17, -2.36, .55), (-.15, -1.90, .35), (.50, -1.52, .70), (-.50, -1.15, .5), (.22, -.52, .6), (-.40, .02, .45), (.30, .92, .62), (-.34, 1.52, .5)): verre_eau((x, y, z), p, nom="verre")
carafe((-.10, -.10, z)); carafe((.06, 1.72, z)); stylo((-.22, -2.27, z + .005), .9, "bleu"); stylo((.30, -1.98, z + .004), 2.4, "beau"); stylo((-.36, -1.60, z + .003), -.5, "crayon"); lunettes((-.36, -1.36, z), 1.2); lunettes((.36, -.10, z), -1.2)
for x, y, r in ((.27, -2.62, 1.9), (-.36, -1.98, -1.25), (.30, -.72, 1.3), (-.30, .62, -1.3), (.28, 1.16, 1.4)): porte_nom("", (x, y, z), r, blanc=True)
MIC = [micro_feg((x, y, z), r, "micro%d" % i) for i, (x, y, r) in enumerate(((-.27, -.10, .35), (.34, .30, -.35), (-.30, .72, .3), (.33, 1.14, -.3), (-.30, 1.62, .25), (.32, 2.12, -.25)))]; FEUX = [m["lampe"] for m in MIC]
# ------------------------------------------------------------------ le carton « FEG » et le grand copeau
CX, RZ = E_("CX", .070), E_("CRZ", -.30); FE = porte_nom("FEG", (CX, YF, z), RZ, taille=.036, nom="feg", encre=(.006, .075, .030))
K_ = E_("KC", 1.65); co = copeau_raccord(mat=copeau_blond("copeau_jour", .46, (.72, .48, .27))); W_ = np.array([v.co for v in co.data.vertices]) * K_; print("INFO copeau", np.round(np.ptp(W_, 0), 4)); co.scale = (K_,) * 3; co.rotation_mode = "QUATERNION"
import mathutils
def couche():
    """le copeau est un cornet : il repose sur sa ligne du dessous, ses deux bouts touchent la table"""
    L_ = np.abs(W_[:, 1]).max(); G_, D_ = W_[W_[:, 1] < -.30 * L_], W_[W_[:, 1] > .30 * L_]; z_ = lambda q, a: (q[:, 1] * math.sin(a) + q[:, 2] * math.cos(a)).min(); return min(np.linspace(-.30, .30, 121), key=lambda a: abs(z_(G_, a) - z_(D_, a)))
Q1 = Matrix.Rotation(RAD(E_("CA", 58)), 3, "Z") @ Matrix.Rotation(couche(), 3, "X"); PX, PY = CX + E_("DX", -.100), YF + E_("DY", -.085)
def appui(M): return -(W_ @ np.array(M).T)[:, 2].min()                       # hauteur du centre quand le copeau touche la table
SPIN = mathutils.Vector((.45, .35, .82)).normalized()
def chute(f):
    if f <= TC1:
        u = max(0., (f - TC0) / (TC1 - TC0)); r = 1 - u; M = Matrix.Rotation(-r * 8.6 * (.75 + .25 * r), 3, SPIN) @ Q1; z_ = T_ + appui(M) + .92 * (r * .62 + .38 * r * r) + .014 * math.sin(u * 15.) * r; x_ = PX + (.115 * math.sin(r * 6.6) + .10 * r) * min(1, r * 3); y_ = PY + (.075 * math.sin(r * 5.1 + .8) - .075 * math.sin(.8) * 0 + .05 * r) * min(1, r * 3)
        return Vector((x_, y_, z_)), M
    t = (f - TC1) / 24.; e = math.exp(-7.5 * t); M = Matrix.Rotation(.26 * e * math.sin(17 * t), 3, Q1 @ Vector((0, 1, 0))) @ Q1; b = .013 * math.exp(-9 * t) * abs(math.sin(14 * t)); return Vector((PX - .010 * (1 - math.exp(-6 * t)) , PY, T_ + appui(M) + b)), M
if E_("CTRL", 0):                                                          # contrôle : le copeau ne traverse ni la table, ni la cale, ni le carton
    I_ = Matrix.Rotation(RZ, 3, "Z").inverted(); pire = [9, 9, 9]
    for f in range(TC0, LAST + 1):
        p, M = chute(f); Q_ = W_ @ np.array(M).T + np.array(p); q = (Q_ - np.array((CX, YF, z))) @ np.array(I_).T; pire[0] = min(pire[0], Q_[:, 2].min() - T_); c_ = (np.abs(q[:, 0]) < .1175) & (q[:, 2] < .028); pire[1] = min(pire[1], (-.023 - q[c_, 1]).min() if c_.any() else 9); c_ = (np.abs(q[:, 0]) < .1095) & (q[:, 2] < .092); pire[2] = min(pire[2], (-.0052 - q[c_, 1]).min() if c_.any() else 9)
    print("INFO copeau : au-dessus de la table %.4f m, devant la cale %.4f m, devant le carton %.4f m" % tuple(pire))
allege(2048)                                                               # mémoire : 2,9 Go sans cela
# ------------------------------------------------------------------ caméra
cam = camera(38, 2.0); L0, L1 = E_("L0", 33), E_("L1", 31.5)
CP = [(1, (.10, -4.05, 1.12)), (70, (.10, -3.36, 1.02)), (140, (.055, -2.36, .950)), (210, (.012, -1.61, .905)), (248, (.012, -1.59, .905))]
CT = [(1, (-.02, -1.2, .90)), (70, (.0, -.9, .875)), (140, (.03, -.62, .850)), (210, (.036, YF + .02, E_("TZ", .800))), (248, (.036, YF + .02, E_("TZ", .800)))]
def animate(f):
    for m, k in zip(MIC, VOY): v = ease(f, k - 1, k + 2, "out"); allumer(m, v * (1 + 1.4 * math.exp(-max(0, f - k - 1) / 6.)), f)
    balance(GENS, f)
    p, M = chute(f); co.location = p; co.rotation_quaternion = M.to_quaternion(); co.hide_render = f < TC0; co.keyframe_insert("hide_render", frame=f)
    pos = Vector(spline(CP, f)); tg = Vector(spline(CT, f)); pf = [(1, 2.0), (60, 1.75), (118, 2.05), (150, 2.5), (178, 1.7), (202, (Vector((CX, YF, .79)) - Vector(CP[3][1])).length - .035), (248, (Vector((CX, YF, .79)) - Vector(CP[4][1])).length - .035)]
    aim(cam, pos, tg, lens=lerp(L0, L1, ease(f, 1, 210)), focus=float(spline(pf, f)), shake=.10 * (1 - ease(f, 200, 222)), f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
def avant(out): sun_map(SDIR, (0, -.5, 1.4), 7.5, os.path.join(out, "carte"), 1600)
run("f03_salle", LAST, animate, [cam, co] + FEUX + [e for e, *_ in GENS], bounces=(6, 3, 3, 5, 16), before=avant)
