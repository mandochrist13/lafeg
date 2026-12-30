"""f12b : « Son président a remis le rapport ; trois jours après, le Conseil des ministres approuvait la feuille de route. » (images 1 à 124 au montage)
Au ras du bois : un rapport épais, toile vert foncé, sans texte, glisse sur la table et s'arrête dans la lumière (TR) ; trois jours passent en une seconde, les taches de soleil des fenêtres traversent la table trois fois (J0 à J1) ; puis une lumière chaude se pose sur la couverture (TL_)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f12_commun import *; import ch_atelier as _A
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; LAST = 196; TR, J0, J1, TP, NJ = 25, 74, 102, 131, 2; Z = TABLE + .0002; g = np.random.default_rng(41); YB = E_("YB", -.95)
P = [(-1, .10, "okoume", "homme_chemise", .33, .16, None), (-1, .95, "dining_chair_02", "maman", .33, .16, None), (-1, 1.80, "painted_wooden_chair_01", "conseiller", .34, .10, None),
     (1, -.05, "plastic_monobloc_chair_01", "marchande", .34, -.16, None), (1, .80, "gallinera_chair", "conseillere", .35, -.16, None), (1, 1.65, "okoume", "ancien", .33, -.10, None)]
R = decor_salle("jour", places=P, objets=False); fonce_table(); fil_table(); GENS = vivants(R["gens"])
RA = rapport((0, YB, Z), RAD(-10))
for x, y, r, n, q in ((.40, YB + .50, -1.35, 3, 2), (-.42, YB + .72, 1.5, 3, 5), (.42, YB + 1.5, -1.6, 3, 7)): pile((x, y, Z), r, n, q)
verre_eau((-.27, YB + .30, Z), .6); verre_eau((.36, YB + .86, Z), .5); carafe((.10, YB + .95, Z)); stylo((-.31, YB + .06, Z), 1.05, "beau"); porte_nom("", (-.38, YB + .44, Z), -1.25, blanc=True); eau_claire()
MI = micro_feg((E_("MX", .29), YB + .36, Z), RAD(-30), "micro_r", False, False)
# ------------------------------------------------------------------ le soleil des jours : azimut (0 : pile de la gauche), hauteur, énergie, couleur, part de jour
S = R["soleil"]; J = R["jour"]; EJ = [l.data.energy for l in J]; C0, C1 = R["ciel"][0].default_value, R["ciel"][1].default_value; AZP = E_("AZP", 8.)
JD, AZ0, AZ1 = 67, E_("AZ0", -14.), E_("AZ1", 18.)                      # le premier soir commence à JD ; chaque jour la tache de soleil d'une fenêtre traverse le rapport (azimut AZ0 à AZ1)
pas_ = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., (x - a) / (b - a))))
def ciel(f):
    """→ azimut, hauteur, énergie, couleur du soleil, part de jour (0 : nuit). Trois jours entiers entre J0 et J1 : nuit, matin, midi, soir, nuit (midis à J0 + (J1 - J0) (k + ½) / 3 : le son y pose ses trois notes)"""
    if f <= JD: return AZP, 19., 25., (1., .78, .54), 1.
    if f < J0: u = (f - JD) / (J0 - JD); v = 1 - pas_(u, .1, 1.); return lerp(AZP, AZ1, u ** 1.4), lerp(19., 9., u), 25. * v, (1., lerp(.48, .78, v), lerp(.22, .54, v)), v
    if f < J1: u = ((f - J0) / (J1 - J0) * NJ) % 1.; d = math.sin(math.pi * u); v = pas_(d, .28, .90); return lerp(AZ0, AZ1, u), 8. + 15. * d, 32. * v, (1., lerp(.48, .84, d), lerp(.20, .64, d)), v
    u = ease(f, J1, TP, "out"); v = ease(f, J1, TP - 6, "smooth"); return lerp(AZ0, AZP, u), lerp(9., 19., u), 31. * v, (1., lerp(.50, .67, v), lerp(.22, .38, v)), .52 * v
NUIT, JC = (.30, .46, 1.), [tuple(l.data.color) for l in J]; NU = E_("NU", .34)
cam = camera(50, E_("FST", 2.8))
K34 = ease(34, -20, 146); T34 = 2 * (1 - K34) / (ease(34.5, -20, 146) - ease(33.5, -20, 146))      # après l'image 34, la caméra garde sa vitesse puis s'arrête tout doucement
def animate(f):
    az, h, en, co, d = ciel(f); az, h = RAD(az), RAD(h); S.rotation_euler = Vector((-math.cos(h) * math.cos(az), math.cos(h) * math.sin(az), math.sin(h))).to_track_quat("Z", "Y").to_euler(); S.data.energy = en; S.data.color = co; S.data.keyframe_insert("color", frame=f); S.data.angle = RAD(lerp(.8, E_("ANG", 2.6), ease(f, JD, J0) * (1 - ease(f, J1 + 4, TP - 6)))); S.data.keyframe_insert("angle", frame=f)
    for l, e, c in zip(J, EJ, JC): l.data.energy = e * (NU + (1 - NU) * d); l.data.color = tuple(lerp(x, y, d ** .6) for x, y in zip(NUIT, c)); l.data.keyframe_insert("color", frame=f)
    cle(R["ciel"][0], C0 * (.17 + .83 * d), f); cle(R["ciel"][1], C1 * (.24 + .76 * d), f); balance(GENS, f)
    u = min(1., max(0., (f + 7) / (TR + 7))); u = 1 - (1 - u) ** 2; RA.location = (lerp(E_("XD", .98), .0, u), lerp(YB - .10, YB, u), Z); RA.rotation_euler = (0, 0, RAD(lerp(17., E_("RZ", -13.), u)))
    k = ease(f, -20, 146) if f <= 34 else K34 + (1 - K34) * (1 - (1 - min(1., (f - 34) / T34)) ** 2); pos = Vector((lerp(.10, -.04, k), YB - lerp(.90, .83, k), TABLE + lerp(.300, .285, k))); tg = Vector((lerp(.02, .0, k), YB + .03, TABLE + .030)); aim(cam, pos, tg, lens=E_("LENS", 38), focus=Vector((0, YB - .06, TABLE + .04)), shake=.08, f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
run("f12b3", LAST, animate, [cam, S, RA] + J + [e for e, *_ in GENS], bounces=(6, 3, 3, 5, 16))
