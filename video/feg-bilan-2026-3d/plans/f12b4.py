"""f12b4 : « Son président a remis le rapport au Gouvernement ; trois jours après, le Conseil des ministres approuvait la feuille de route. » (images 1 à 182 au montage)
La vraie page de garde du rapport du HCI, vue d'au-dessus (50°) : le rapport entre en glissant depuis la droite et s'arrête dans la lumière (TR) ; trois nuits passent (J0 à J1) ; la lumière du 25 juin se pose dessus (TP).
La couverture est calculée en carte blanche ; la page de garde est posée nette à la finition (f12b4_page.encre), avec la lumière et les ombres du calcul."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f12_commun import *; import ch_atelier as _A; import f12b4_page as PG
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; LAST = 196; TR, J0, J1, TP, NJ = 25, 74, 102, 131, 2; Z = PG.Z; YB = PG.YB
R = decor_salle("jour", gens=False, chaises=False, objets=False, plantes=False, rideaux=False, lampes=False, places=[]); fonce_table(tuple(E_("BOIS", .80) * q for q in (.64, .70, .72))); fil_table()
if E_("LEGER", 1):                                                                     # vus d'aussi haut, les creux de moins d'un dixième de millimètre ne se voient pas et coûtent un tiers du calcul : le bois garde sa photo de relief, sans les bruits ajoutés
    m_ = table_matiere(); p_ = principled(m_); t_ = m_.node_tree; nm_ = next(n for n in t_.nodes if n.type == "NORMAL_MAP"); t_.links.new(nm_.outputs[0], p_.inputs["Normal"]); [t_.links.remove(l) for l in list(p_.inputs["Coat Normal"].links)]
rideau("rideau_ombre", (-X_ + .11, E_("RID", -.28)), (-X_ + .11, .30), .02, 2.73, lin(), plis=.105, amp=.042, graine=6)
# ------------------------------------------------------------------ le rapport : A4, dos carré collé, couverture de carte blanche satinée
def carte_(nom="carte_satinee", c=(.600, .630, .675)):
    m = material(nom, c, .40, 0., Specular_IOR_Level=.42); co = objco(m); a = noise(m, co, 900, 3, .6); g = noise(m, co, 26, 4, .55); wire(m, mixc(m, remap(m, g, .30, .70), tuple(.965 * x for x in c), c), "Base Color"); wire(m, remap(m, g, .3, .7, .36, .46), "Roughness"); wire(m, bump(m, a, .000012, .5, bump(m, g, .00020, .35)), "Normal"); return m
def rapport_hci(nom="rapport"):
    e = vide(nom); l, h, ep = PG.L, PG.H, PG.EP; ca = carte_(); cd = carte_("carte_dos", (.215, .225, .240)); tr = tranche(); g = np.random.default_rng(5); t = .00032
    k = 40; zz = np.linspace(t, ep - t, k); V, F = [], []; jeu = g.normal(0, .00010, k); jeu2 = g.normal(0, .00008, (k, 2))                                              # bloc de pages : cahiers à peine décalés
    for j, z in enumerate(zz): x1 = l / 2 - .0004 + jeu[j]; a, b = -h / 2 + .0003 + jeu2[j, 0], h / 2 - .0003 + jeu2[j, 1]; V += [(-l / 2 + .0006, a, z), (x1, a, z), (x1, b, z), (-l / 2 + .0006, b, z)]
    for j in range(k - 1):
        for i in range(4): F.append((4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i))
    F.append(tuple(4 * (k - 1) + i for i in range(4))); o = mesh(nom + "_pages", V, F, tr); o.parent = e
    n, m = 85, 71; u = np.unique(np.r_[np.linspace(0, .06, 22), np.linspace(.06, 1, n - 22)]); X, Y = np.meshgrid(-l / 2 + .0009 + u * (l - .0009), np.linspace(-h / 2, h / 2, m), indexing="ij"); V = np.stack([X, Y, PG.hauteur(X, Y) - t / 2], -1); N = normales(V); N *= np.sign(N[..., 2:3]); W = V.reshape(-1, 3); F = grille(len(u), m, False); q = F[0]; F = F if np.cross(W[q[1]] - W[q[0]], W[q[2]] - W[q[0]])[2] > 0 else F[:, ::-1]
    o = npmesh(nom + "_plat", W, F, ca, N.reshape(-1, 3)); o.parent = e; q = o.modifiers.new("ep", "SOLIDIFY"); q.thickness, q.offset = t, 0.
    # dos : bande plate, arêtes arrondies (.9 mm), et le plat du dessous
    r = .0009; a = np.linspace(0, math.pi / 2, 8); P = [(-l / 2 + r - r * math.sin(b), ep - r + r * math.cos(b)) for b in a] + [(-l / 2 + r - r * math.cos(b), r - r * math.sin(b)) for b in a] + [(l / 2, 0.)]; yy = np.linspace(-h / 2, h / 2, 9); V = np.array([[(x, y, z) for y in yy] for x, z in P]); W = V.reshape(-1, 3); F = grille(len(P), 9, False); q = F[0]; F = F if np.cross(W[q[1]] - W[q[0]], W[q[2]] - W[q[0]])[2] > 0 else F[:, ::-1]
    o = npmesh(nom + "_dos", W, F, cd, None); o.parent = e; q = o.modifiers.new("ep", "SOLIDIFY"); q.thickness, q.offset = t, -1.; o.data.set_sharp_from_angle(angle=RAD(50)); return e
RA = rapport_hci()
if E_("VIDE", 0):
    for o in RA.children_recursive: o.hide_render = True
# ------------------------------------------------------------------ autour : peu de choses
if E_("OBJ", 1):
    pile((-.345, YB + .33, Z), .42, 3, 2); stylo((-.265, YB + .118, Z), 1.02, "beau"); MI = micro_feg((E_("MX", .345), YB + E_("MY", .222), Z), RAD(-30), "micro_r", False, False)
if E_("VERRE", 0): verre_eau((E_("VX", -.12), YB + E_("VY", .315), Z), .55); eau_claire()
if E_("OMB", 1):                                                                       # hors champ à gauche, quelqu'un est assis : on ne voit que son ombre (tête, épaule), qui couvre le bas gauche de l'image (la zone des dates) et s'arrête sous le titre
    xs, yc, k_ = E_("OX", -.95), YB + E_("OY", -.14), E_("OK", 1.); PR = [(.235, -.30), (.240, 0.), (.238, .16), (.224, .25), (.196, .315), (.150, .355), (.095, .380), (.062, .405), (.054, .45), (.080, .485), (.098, .54), (.100, .59), (.085, .645), (.050, .682), (0., .692)]
    P_ = affine(np.array(PR, float), 6); C_ = np.concatenate([P_, (P_ * (-1, 1))[::-1][1:]]); n_ = len(C_); V = [(xs + .05 * math.cos(3 * i / n_), yc + k_ * a, TABLE + k_ * b) for i, (a, b) in enumerate(C_)]; o = mesh("voisin_ombre", V, [tuple(range(n_))], material("ombre", (.02, .02, .02), .9)); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
# ------------------------------------------------------------------ le soleil des jours : azimut (0 : pile de la gauche), hauteur, énergie, couleur, part de jour
S = R["soleil"]; J = R["jour"]; EJ = [E_("FILL", 1.9) * l.data.energy for l in J]; C0, C1 = R["ciel"][0].default_value, R["ciel"][1].default_value; AZP = E_("AZP", 8.)
JD, AZ0, AZ1 = 67, E_("AZ0", -14.), E_("AZ1", 18.)                      # le premier soir commence à JD ; chaque jour la tache de soleil d'une fenêtre traverse le rapport (azimut AZ0 à AZ1)
pas_ = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., (x - a) / (b - a))))
def ciel(f):
    """→ azimut, hauteur, énergie, couleur du soleil, part de jour (0 : nuit). Trois jours entiers entre J0 et J1 : nuit, matin, midi, soir, nuit (midis à J0 + (J1 - J0) (k + ½) / 3 : le son y pose ses trois notes)"""
    if f <= JD: return AZP, 19., 25., (1., .78, .54), 1.
    if f < J0: u = (f - JD) / (J0 - JD); v = 1 - pas_(u, .1, 1.); return lerp(AZP, AZ1, u ** 1.4), lerp(19., 9., u), 25. * v, (1., lerp(.48, .78, v), lerp(.22, .54, v)), v
    if f < J1: u = ((f - J0) / (J1 - J0) * NJ) % 1.; d = math.sin(math.pi * u); v = pas_(d, .28, .90); return lerp(AZ0, AZ1, u), 8. + 15. * d, 32. * v, (1., lerp(.48, .84, d), lerp(.20, .64, d)), v
    u = ease(f, J1, TP, "out"); v = ease(f, J1, TP - 6, "smooth"); return lerp(AZ0, AZP, u), lerp(9., 19., u), 31. * v, (1., lerp(.50, .67, v), lerp(.22, .38, v)), .52 * v
NUIT, JC = (.30, .46, 1.), [tuple(l.data.color) for l in J]; NU = E_("NU", .55)
# ------------------------------------------------------------------ la caméra : à 50° au-dessus de la table, une avance lente et lourde (même loi que f12b3)
cam = camera(50, E_("FST", 6.3)); EL, DI, LENS = E_("EL", 50), E_("DI", 1.20), E_("LENS", 58); TX, TY = E_("TX", -.119), E_("TY", -.012)
K34 = ease(34, -20, 146); T34 = 2 * (1 - K34) / (ease(34.5, -20, 146) - ease(33.5, -20, 146))      # après l'image 34, la caméra garde sa vitesse puis s'arrête tout doucement
def animate(f):
    az, h, en, co, d = ciel(f); az, h = RAD(az), RAD(h); S.rotation_euler = Vector((-math.cos(h) * math.cos(az), math.cos(h) * math.sin(az), math.sin(h))).to_track_quat("Z", "Y").to_euler(); S.data.energy = en; S.data.color = co; S.data.keyframe_insert("color", frame=f); S.data.angle = RAD(lerp(.8, E_("ANG", 2.6), ease(f, JD, J0) * (1 - ease(f, J1 + 4, TP - 6)))); S.data.keyframe_insert("angle", frame=f)
    for l, e, c in zip(J, EJ, JC): l.data.energy = e * (NU + (1 - NU) * d); l.data.color = tuple(lerp(x, y, d ** .6) for x, y in zip(NUIT, c)); l.data.keyframe_insert("color", frame=f)
    cle(R["ciel"][0], C0 * (.17 + .83 * d), f); cle(R["ciel"][1], C1 * (.24 + .76 * d), f)
    x, y, z, rz = PG.pose(f); RA.location = (x, y, z); RA.rotation_euler = (0, 0, rz)
    k = ease(f, -20, 146) if f <= 34 else K34 + (1 - K34) * (1 - (1 - min(1., (f - 34) / T34)) ** 2); el = RAD(lerp(EL - 1.6, EL, k)); D = DI * lerp(E_("LOIN", 1.115), 1., k); tg = Vector((TX + lerp(E_("GL", .024), 0., k), YB + TY, TABLE + .020)); pos = tg + Vector((lerp(.03, 0., k), -D * math.cos(el), D * math.sin(el))); aim(cam, pos, tg, lens=LENS, focus=Vector((PG.XR, YB + .02, TABLE + .030)), shake=.06, f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
if E_("PLAT", 0): bpy.data.objects["grande_table"].data.materials.clear(); bpy.data.objects["grande_table"].data.materials.append(material("plat", (.2, .08, .03), .3))      # essai de vitesse
BO = tuple(int(q) for q in os.environ.get("BO", "3,1,1,2,4").split(","))
def avant(d):
    c = bpy.context.scene.cycles; q = os.environ.get("DN", "FAST")
    if q == "off": c.use_denoising = False
    else: c.denoising_prefilter = q
t1 = os.times(); run("f12b4", LAST, animate, [cam, S, RA] + J, blur=E_("FLOU", 0.), bounces=BO, before=avant); t2 = os.times(); print("INFO processeur %.1f s (décor compris %.1f)" % (t2.user + t2.system - t1.user - t1.system, t2.user + t2.system), flush=True)
