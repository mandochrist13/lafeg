"""f02_nuit : « Toute l'année 2026, à Libreville, mes voisins se sont posé la question. Le jour, les commandes. » Plan large de l'atelier, la nuit : le menuisier de dos sur sa perceuse, deux voisins à la fenêtre ; des phares passent et montrent les commandes finies.
Repère : celui de ch_atelier.py (z = 0 au sol, mur du fond y = 2,40, fenêtre du mur de gauche x = -3, rue côté -y).
Temps (24 i/s) : L0-L1 la voisine se penche vers l'ancien ; H0-H1 passage des phares."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f02_decor import *; from mathutils import Euler
NOM = "f02_nuit"; LAST = 164; L0, L1, H0, H1 = 59, 84, 115, 146; E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians
AMPB = Vector((-1.06, .22, 2.04)); R = atelier_nuit(planches=False, amp=AMPB); R["bulbe"].scale = (1.35,) * 3; R["bulbe"].location.z += .012; sans_boule(R)
bpy.data.objects.remove(bpy.data.objects["fil"]); tige("fil", [(AMPB.x * 1e3, AMPB.y * 1e3, HAUT * 1e3), (AMPB.x * 1e3 + 4, AMPB.y * 1e3, (HAUT + AMPB.z) * 500), (AMPB.x * 1e3, AMPB.y * 1e3, AMPB.z * 1e3 + 62)], 2.8, bpy.data.materials["noir_fil"])      # tige() compte en millimètres : le fil du décor commun est mille fois trop petit
LP = next(o for o in bpy.context.scene.objects if o.instance_type == "COLLECTION" and o.name.startswith("vintage_oil_lamp")); LP.scale = (.88,) * 3; [LP.instance_collection.objects.unlink(o) for o in list(LP.instance_collection.objects) if "flame" in o.name or "glass" in o.name]      # la lampe à pétrole traversait l'étagère du haut par son tube de verre : elle est rangée sans son verre ni sa flamme, et s'arrête 1,6 cm sous la planche
# ---- le menuisier, de dos, sur la vieille perceuse
MEN = Vector((E_("MX", -.72), E_("MY", -.05), 0)); DIR = RAD(E_("DIR", 58)); av = Vector((-math.sin(DIR), math.cos(DIR), 0)); dr = Vector((math.cos(DIR), math.sin(DIR), 0)); BR = MEN + av * E_("AVA", .60) + dr * E_("ADR", .13)     # DIR : lacet du corps ; av : devant lui ; dr : sa droite ; BR : broche (son corps et son bras cachent le plateau)
H = G_.personne("menuisier_perce", tuple(MEN), DIR, lampe=None, res="2k")["vide"]; PC = poste(BR.x, BR.y, DIR); PC["volant"].rotation_euler = (RAD(-18), 0, 0)
# ---- ce qu'il perce : la planche de f02b (même okoumé brut, même épaisseur, même mèche), sur une cale posée sur le plateau ; elle déborde à gauche, sous sa main
ZP, EP, ZT = 1.066, .0098, BILLOT + PLATEAU; b_ = Bois(88); b_.piece((.60, .42, EP), (-.08, -.098, ZP - EP / 2), 1, .0008); PLA = b_.objet("planche_percee", R["brut"]); b_ = Bois(89); b_.piece((.24, .18, ZP - EP - ZT), (-.02, 0, (ZP - EP + ZT) / 2), 0, .002); CAP = b_.objet("cale_percee", R["vieux"])      # ZP : dessus de la planche
for o_ in (PLA, CAP): o_.location = (BR.x, BR.y, 0); o_.rotation_euler = (0, 0, DIR)
ME = meche("meche", 14.5, 110., 30., 40., acier("acier_meche", (.66, .63, .58), (.15, .32), .10)); ME.location = (BR.x, BR.y, ZP - .005)
# sa main gauche, à plat sur la planche : elle y reste posée pendant que le corps oscille (l'avant-bras suit, du coude au poignet ; l'épaule et la manche ne changent pas)
balance = lambda f: (RAD(.55) * math.sin(f * .052 + 1.) * math.cos(DIR), RAD(.55) * math.sin(f * .052 + 1.) * math.sin(DIR), DIR + math.pi + RAD(.5) * math.sin(f * .031)); mat3 = lambda e: np.array(Euler(e).to_matrix())
COR = next(o for o in H.instance_collection.objects if o.name.startswith("corps")); V0 = np.empty(len(COR.data.vertices) * 3, np.float32); COR.data.vertices.foreach_get("co", V0); V0 = V0.reshape(-1, 3).astype(float); BG = np.nonzero((V0[:, 0] > .05) & (V0[:, 2] < 1.29))[0]; T0, M0, B0 = np.array(H.location), mat3((0, 0, DIR + math.pi)), np.array([dr, av, (0, 0, 1)])
def pose_main():                                                         # repère de la broche : x sa droite, y devant lui ; POI le poignet, NOR la normale du dessous de la main (trois points d'appui : talon, pouce, bout des doigts)
    X = (V0[BG] @ M0.T + T0 - np.array(BR)) @ B0.T; POI, NOR = np.array((-.310, -.170, 1.125)), Vector((.0936, .1680, .9813)); s_ = (X[:, 1] + .385) / .215; w = np.clip((s_ + .1) / 1.1, 0, 1) ** 1.3; q = np.clip((s_ - .72) / .34, 0, 1); q = q * q * (3 - 2 * q); Rm = np.array(NOR.rotation_difference(Vector((0, 0, 1))).to_matrix())
    Y = X + q[:, None] * ((X - POI) @ Rm.T + POI - X); m = s_ > 1.02; Y[:, 2] += w * (ZP - .0025 - Y[m, 2].min()); Y[m, 2] = np.maximum(Y[m, 2], ZP + .0003); return Y @ B0 + np.array(BR), w[:, None]      # la chair s'écrase de deux millimètres : ni vide, ni traversée
XR, WR = pose_main(); PR = (XR - T0) @ M0
def bras(f): M = mat3(balance(f)); Y = PR @ M.T + T0; V = V0.copy(); V[BG] = (Y + WR * (XR - Y) - T0) @ M; return V
v_ = Vivant.__new__(Vivant); v_.o, v_.forme, v_.normales, v_.f = COR, bras, None, None; Vivant.tous.append(v_)
# ---- les voisins
VI1, VI2 = Vector((-3.36, .47, .10)), Vector((-3.42, -.14, .02)); V1 = voisin("maman", VI1, -math.pi / 2 + .22); V2 = voisin("ancien", VI2, -math.pi / 2 + .10, coiffe=True); [bpy.data.collections["noir_ancien"].objects.unlink(o) for o in list(bpy.data.collections["noir_ancien"].objects) if o.name.startswith("toque")]; CHA = bpy.data.objects["chapeau_ancien"]; CH0 = CHA.rotation_euler.copy(); dehors(E_("CIEL", 1.))
# ---- les commandes finies, dans le noir à droite : deux portes l'une sur l'autre, un meuble bas emballé, des pieds de table
hu = okoume("okoume_huile"); D1 = porte("porte1", mat=hu, graine=1); D1.location = (-.04, FOND - .19, 0); D1.rotation_euler = (RAD(-4.4), 0, RAD(1)); D2 = porte("porte2", mat=hu, graine=2, l=.76, h=1.93); D2.location = (.60, FOND - .43, 0); D2.rotation_euler = (RAD(-9.), RAD(-2.6), RAD(-13))
PK = paquet("meuble"); PK.location = (.66, FOND - 1.02, .17); PK.rotation_euler = (0, 0, RAD(-11)); FG = fagot("fagot"); FG.location = (-.36, FOND - .60, .004); FG.rotation_euler = (RAD(9), RAD(-5), .3)
b_ = Bois(77); [b_.piece((.09, .62, .17), (sx * .30, 0, .085), 1, .004) for sx in (-1, 1)]; CL = b_.objet("cales_meuble", R["vieux"]); CL.location = (.66, FOND - 1.02, 0); CL.rotation_euler = (0, 0, RAD(-11))
OD = drapeau("ombre_droite", (-.97, 1.06), (.60, .10), fondu=E_("FONDU", .40), force=E_("NOIR", .97))
# ---- lumières : l'ampoule, la nuit, les phares
R["ampoule"].data.energy = E_("WATT", 46.); R["ampoule"].data.color = (1., .66, .34); R["fenetre"].data.energy = E_("NUIT", 34.); R["fenetre"].data.color = (.38, .58, 1.); ignore(R["fenetre"], [OD])
YP = -3.45; FA = cache_ombre("facade", [[(-9, YP, 1.40), (9, YP, 1.40), (9, YP, 6), (-9, YP, 6)]] + [[(x - .055, YP, 0), (x + .055, YP, 0), (x + .055, YP, 2), (x - .055, YP, 2)] for x in (-.62, .95, 2.45)]); PH = []     # linteau et poteaux de la façade ouverte : la lumière des phares passe entre eux
for k in (-1, 1):
    l = bpy.data.lights.new("phare", "SPOT"); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = 0., (1., .90, .74), RAD(24), .85, .07; o = link(bpy.data.objects.new("phare%d" % k, l)); o["k"] = k; PH.append(o); ignore(o, [OD])
cam = camera(E_("LENS", 32), 2.2); CX, CY, CZ = E_("CX", .25), E_("CY", -3.15), E_("CZ", 1.50)
def animate(f):
    u = ease(f, -20, LAST + 20, "smooth"); o = Vector((CX - .16 * (u - .5), CY + .05 * (u - .5), CZ)); c = Vector((E_("TX", -1.51) - .05 * (u - .5), E_("TY", 1.20), E_("TZ", 1.50))); aim(cam, o, c, lens=E_("LENS", 32), focus=MEN + Vector((0, 0, 1.2)), shake=.16, f=f)
    H.rotation_euler = balance(f)
    d = 1 - .55 * ease(f, 126, 152, "smooth"); p = ease(f, L0, L1, "smooth") * d; r = .3 * math.sin(f * .043); V1.rotation_euler = (RAD(5.2 * p + r), 0, RAD(-9 * p)); V1.location = VI1 + Vector((0, -.035 * p, -.010 * p))                      # elle se penche à son oreille…
    q = ease(f, L0 + 14, L1 + 12, "smooth") * d; no = math.exp(-((f - 106) / 9.) ** 2) * math.sin((f - 96) * .62); V2.rotation_euler = (RAD(-1.6 * q + r * .6), 0, RAD(6 * q + 3.2 * no)); c_ = ease(f, L1 - 6, L1 + 3, "out"); CHA.rotation_euler = (CH0.x + RAD(-9. * c_ * (1 + .35 * math.exp(-(f - L1) / 5.) * math.sin((f - L1) * .9) if f > L1 else c_)), CH0.y, CH0.z)          # … bouscule son chapeau ; il fait non de la tête
    R["ampoule"].data.energy = E_("WATT", 46.) * (1 + .012 * math.sin(f * 1.9) * math.sin(f * .37) - .07 * ease(f, 30, 34, "smooth") * (1 - ease(f, 52, 60, "smooth")) - .06 * ease(f, 96, 100, "smooth") * (1 - ease(f, 112, 120, "smooth")))                      # la lampe baisse un peu quand la mèche force
    h = ease(f, H0, H1, "linear"); g_ = math.sin(math.pi * min(1., max(0., h))) ** .8 if 0 < h < 1 else 0.
    for o_ in PH: b = Vector((4.4 - 6.0 * h + .62 * o_["k"], -8.6, .70)); t = Vector((-1.15 + 3.5 * h + .35 * o_["k"], FOND, 1.05)); o_.location = b; o_.rotation_euler = (t - b).to_track_quat("-Z", "Y").to_euler(); o_.data.energy = E_("PHARE", 780.) * g_
vivre(); compteur(); rebonds_simples(); run(NOM, LAST, animate, [cam, H, V1, V2, CHA, R["ampoule"]] + PH, bounces=eval(os.environ.get("REB", "(5, 3, 2, 2, 6)")))
