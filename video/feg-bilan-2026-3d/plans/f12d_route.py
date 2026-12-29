"""f12d_route : « la feuille de route n'est pas restée sur le papier ». L'établi, la nuit. Un petit camion de bois chargé de planches roule sur une route dessinée au crayon, sort de la feuille (image 62), et la route continue pour de vrai : deux ornières dans la sciure. Il passe « Mouila » (104 à 110) et s'arrête à « Libreville » (149).
Images 1 à 168 (160 + 8). Instants et cotes : f12d_route_commun.py ; dessin et mots : f12d_route_image.py ; sciure : f12d_route_tapis.py (à relancer si l'on change la courbe de la route)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from jouet_camion import *
from f12d_route_commun import *
import f12d_route_commun as T_
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = Vector(ANCRE); LD = os.path.join(LIB, "f12d"); AV_, AR_ = T_.AV, T_.AR; Z = np.load(LD + "/tapis.npz")

# ---------------------------------------------------------------- l'atelier, l'ampoule de travail, l'ampoule basse au fond (le « soleil »)
LP = E("LAMPE", (1.25, .80, .85, 132.)); R = etabli_nuit(O, sciure_n=0, lampe=LP, vise=E("VISE", (-.15, .03, 0.)), cone=E("CONE", (50.,))[0], fen=E("FEN", (3.,))[0], plafond=E("PLAF", (.6,))[0], fond=E("FOND", (14.,))[0], loin=E("LOIN", (1.3,))[0], murs_=E("MURS", (18.,))[0]); R["lampe"].data.shadow_soft_size = .028
l = bpy.data.lights.new("devant", "AREA"); l.energy, l.color, l.shape, l.size, l.size_y = E("DEV", (3.4,))[0], (1., .74, .50), "RECTANGLE", 1.3, .55; dv = link(bpy.data.objects.new("devant", l)); dv.location = O + Vector((-.10, -1.05, .72)); dv.rotation_euler = (Vector((.05, 0, .03)) - Vector((-.10, -1.05, .72))).to_track_quat("-Z", "Y").to_euler(); dv.visible_glossy = False      # la pièce renvoie un peu de lumière chaude sur la face du camion et des panneaux
DRAPEAU = E("DRAP", (-.520,))[0]                                        # hors champ, une plaque coupe la lampe à gauche de cette abscisse : le camion sort de l'ombre pendant la première demi-seconde
if DRAPEAU > -.9: t = .5; L_ = Vector(LP[:3]); c = lambda x, y: L_ + (Vector((x, y, 0)) - L_) * t; q = link(quads("drapeau", [[O + c(DRAPEAU, -.45), O + c(DRAPEAU + .10, .45), O + c(-1.6, .45), O + c(-1.6, -.45)]], bpy.data.materials["enduit"])); q.visible_camera = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False
SOL = Vector(E("SOL", SOLEIL)); R["ampoule_loin"].location = O + SOL; R["ampoule_loin"].scale = E("SOLR", (.95, .95, .72)); bpy.data.objects["lueur_loin"].location = O + SOL + Vector((.03, -.07, .05))
for o in (R["plateau"], bpy.data.objects["dessous"]): bpy.data.objects.remove(o)
b = Bois(19); g = np.random.default_rng(8); J = [-.82, -.662, -.508, -.352, -.205, -.052, .092, .238, .377, .531, .668, .815, .97, 1.13, 1.30]
for a, c in zip(J, J[1:]): b.piece((c - a - .0016, 1.60 + g.uniform(-.02, .02), .065), (O.x + (a + c) / 2, O.y + .35, O.z - .0325 - g.uniform(.0001, .0006)), 1, .0021, 3)
b.objet("plateau", bois_etabli())


# ---------------------------------------------------------------- la feuille
PRES = lambda y, l=.052: np.exp(-(np.asarray(y) / l) ** 4)
def relief(x, y):
    """hauteur de la feuille (m) : un peu gondolée, un pli au milieu, deux coins qui rebiquent ; presque plate sous la route"""
    u, v = (x - FX0) / (FX1 - FX0), (y - FY0) / (FY1 - FY0); q = 1 - .80 * PRES(y); z = .0005 + .0011 * q * (.5 + .5 * np.sin(u * 7.1 + .8) * np.cos(v * 4.3 + .3)); z = z + .0019 * q * np.exp(-np.abs(x + .262 - .004 * v) / .024)
    c = np.clip((x - FX1) / .098 + (y - FY1) / .090 + 1., 0, 1); z = z + .0225 * c ** 1.75; c = np.clip((x - FX1) / .080 + (FY0 - y) / .070 + 1., 0, 1); z = z + .0085 * c ** 1.7; return z + .0011 * q * np.exp((x - FX1) / .016)
def feuille():
    teinte = E("PAPIER", (.665, .530, .355)); m = material("papier_dessin", teinte, .84, 0., Specular_IOR_Level=.20); uv = uvco(m); po = objco(m); t = image(m, LD + "/feuille.png", uv, True, "CLIP", "Cubic"); fi = noise(m, po, 900, 4, .7); fi2 = noise(m, po, 240, 5, .65); gr = noise(m, po, 1500, 2, .6); sa = noise(m, po, 14, 5, .62)
    c = mixc(m, remap(m, fi2, .30, .72), tuple(.92 * a for a in teinte), tuple(min(1, 1.05 * a) for a in teinte)); c = mixc(m, math_(m, "MULTIPLY", remap(m, sa, .52, .74), .30), c, (.56, .46, .32)); c = mixc(m, math_(m, "MULTIPLY", remap(m, noise(m, po, 2600, 2, .6), .70, .78), .25), c, (.45, .36, .25)); k = math_(m, "MULTIPLY", math_(m, "MULTIPLY", t, remap(m, gr, .30, .62, .82, 1.)), 1.10, clamp_=True); wire(m, mixc(m, k, c, (.020, .019, .021)), "Base Color")
    wire(m, math_(m, "SUBTRACT", .20, math_(m, "MULTIPLY", k, .15)), "Specular IOR Level"); wire(m, bump(m, gr, .00009, .6, bump(m, fi, .00007, .5, bump(m, fi2, .00014, .35))), "Normal")
    n = (int((FX1 - FX0) / .0025) + 1, int((FY1 - FY0) / .0025) + 1); x, y = np.meshgrid(np.linspace(FX0, FX1, n[0]), np.linspace(FY0, FY1, n[1]), indexing="ij"); V = np.stack([x, y, relief(x, y)], -1); F = grille(n[0], n[1], False); W = V.reshape(-1, 3); q = F[0]
    if np.cross(W[q[1]] - W[q[0]], W[q[2]] - W[q[0]])[2] < 0: F = F[:, ::-1]
    N = normales(V); N = N * np.sign(N[..., 2:3]); o = npmesh("feuille", W, F, m, N.reshape(-1, 3), np.stack([(x - FX0) / (FX1 - FX0), (y - FY0) / (FY1 - FY0)], -1).reshape(-1, 2)); sd = o.modifiers.new("ep", "SOLIDIFY"); sd.thickness, sd.offset = .00040, -1.; o.location = O
    o.shape_key_add(name="base"); sk = o.shape_key_add(name="tressaille"); D = W.copy(); xx, yy = W[:, 0], W[:, 1]; co = np.clip((xx - FX1) / .11 + (yy - FY1) / .12 + 1., 0, 1); D[:, 2] += .001 * (np.exp((xx - FX1) / .050) * (.25 + .75 * (1 - PRES(yy, .040))) + 3.2 * co ** 1.4); sk.data.foreach_set("co", D.astype(np.float32).ravel()); o.data.update(); return o, sk
FE, TRES = feuille()


# ---------------------------------------------------------------- la sciure
def mat_tapis():
    m = material("tapis_sciure", (.66, .43, .27), .92, 0., Specular_IOR_Level=.12); po = monde_(m); v = N_(m, "ShaderNodeTexVoronoi", {"Vector": etire(m, po, (1, .62, 1), (0, 0, .5)), "Scale": 1150.}); a = N_(m, "ShaderNodeSeparateColor", {0: v.outputs["Color"]}).outputs[0]; n1 = noise(m, po, 700, 3, .7); n2 = noise(m, po, 34, 5, .62); c = mixc(m, a, (.46, .245, .115), (.80, .55, .315)); c = mixc(m, .35, c, mixc(m, n1, (.35, .18, .085), (.87, .62, .37))); c = mixc(m, math_(m, "MULTIPLY", remap(m, n2, .48, .72), .45), c, (.40, .21, .11)); wire(m, c, "Base Color")
    wire(m, bump(m, math_(m, "ADD", math_(m, "MULTIPLY", v.outputs["Distance"], -900. / 1150), n1), .00055, .9), "Normal"); return m
def tapis():
    x, y, h = Z["x"], Z["y"], Z["h"]; X, Y = np.meshgrid(x, y); V = np.stack([X, Y, h], -1).reshape(-1, 3); F = grille(len(y), len(x), False); W = V.reshape(len(y), len(x), 3); vu = (h > -.00030).ravel(); F = F[vu[F].any(1)]; q = F[0]
    if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])[2] < 0: F = F[:, ::-1]
    u = np.unique(F); r = np.zeros(len(V), np.int64); r[u] = np.arange(len(u)); o = npmesh("tapis", V[u], r[F], mat_tapis()); o.location = O; return o
TA = tapis()
def haut(x, y): P = Z["plein"]; c, p = Z["coin"], 2 * float(Z["pas"]); i, j = int(round((y - c[1]) / p)), int(round((x - c[0]) / p)); return max(0., float(P[np.clip(i, 0, P.shape[0] - 1), np.clip(j, 0, P.shape[1] - 1)])) if x > 0 else 0.
G = Z["grains"].astype(float); sur = G[:, 2] < -.5; G[sur, 2] = relief(G[sur, 0], G[sur, 1]) + .00015; G = G[(~sur) | (G[:, 0] > FX0)]; ech = Z["ech"][:len(G)] if len(Z["ech"]) >= len(G) else np.resize(Z["ech"], len(G)); g = np.random.default_rng(3); n = len(G)
scatter("grains", _miettes(mat_sciure()) if "_miettes" in globals() else __import__("f04_commun")._miettes(mat_sciure()), G + np.array(O), np.stack([g.uniform(-.6, .6, n), g.uniform(-.6, .6, n), g.uniform(0, TAU, n)], 1), ech)
def _eclat(k):
    """petit copeau plat, un peu enroulé"""
    g = np.random.default_rng(60 + k); L, l, a = g.uniform(.0045, .0105), g.uniform(.0022, .0048), g.uniform(.5, 2.6); t = np.linspace(-.5, .5, 9); r = L / a; v = np.linspace(-.5, .5, 4); V = np.stack(np.broadcast_arrays((r * np.sin(a * t))[:, None], (l * (1 - .5 * np.abs(2 * t) ** 3))[:, None] * v[None] + .0004 * np.sin(9 * t)[:, None], (r * (1 - np.cos(a * t)))[:, None] + .0002 * v[None] * np.sin(7 * t)[:, None]), -1); o = npmesh("eclat%d" % k, V.reshape(-1, 3), grille(9, 4, False), MC, None, np.stack(np.broadcast_arrays(L * t[:, None] + k, l * v[None] + k * .3), -1).reshape(-1, 2))
    for q, w in (("bord", 0.), ("bout", 0.), ("al", g.random())): attribut(o, q, np.full(36, w))
    return o
def mat_eclat():
    """éclats blonds : chacun a sa teinte"""
    m = material("eclat_blond", (.72, .50, .30), .62, 0., Specular_IOR_Level=.25); al = N_(m, "ShaderNodeObjectInfo").outputs["Random"]; uv = uvco(m); fi = noise(m, etire(m, uv, (90, 1400, 1)), 1., 4, .6); c = mixc(m, al, (.62, .36, .185), (.84, .64, .42)); wire(m, mixc(m, math_(m, "MULTIPLY", remap(m, fi, .35, .7), .45), c, (.46, .25, .12)), "Base Color"); return m
MC = mat_eclat(); C_ = Z["eclats"].astype(float); n = len(C_); dr = np.abs(C_[:, 1] - yc(C_[:, 0])); C_ = C_[(dr > .0385) | (dr < .016)]; n = len(C_); g = np.random.default_rng(4)
scatter("eclats", [_eclat(k) for k in range(8)], C_ + np.array(O) + (0, 0, .0004), np.stack([g.normal(0, .35, n) + np.pi * (g.random(n) < .4), g.normal(0, .3, n), g.uniform(0, TAU, n)], 1), np.clip(np.exp(g.normal(-.25, .40, n)), .30, 1.6))


# ---------------------------------------------------------------- les copeaux de rabot : buissons du bord de la route
COP = [  # x, y, cap, graine, échelle, tours, r0, r1, queue, largeur
    (.115, .120, 25, 1, 1.0, 1.35, .021, .0125, .085, .020), (.190, .205, 160, 2, 1.0, 1.15, .029, .019, .110, .026), (.335, .135, 35, 3, 1.0, 1.45, .018, .0110, .070, .018), (.405, .235, 150, 4, 1.0, 1.10, .031, .021, .120, .027), (.590, .165, 200, 5, 1.0, 1.35, .024, .0145, .090, .022), (.655, .300, 20, 6, 1.0, 1.20, .030, .020, .100, .027), (.040, .290, 10, 7, 1.0, 1.25, .028, .018, .100, .025), (.700, .110, 165, 8, 1.0, 1.40, .019, .0115, .080, .019),
    (.790, .210, 150, 15, 1.0, 1.25, .030, .019, .110, .026),
    (.105, -.208, 200, 9, 1.0, 1.30, .0145, .0095, .060, .015), (.196, -.226, 30, 10, 1.0, 1.45, .0155, .0098, .064, .016), (.275, -.192, 165, 11, 1.0, 1.25, .0125, .0082, .055, .014), (.342, -.216, 20, 12, 1.0, 1.35, .0150, .0096, .062, .016), (.508, -.198, 150, 13, 1.0, 1.35, .0145, .0092, .060, .015), (.640, -.150, 30, 14, 1.0, 1.25, .0130, .0082, .055, .014), (.030, -.235, 10, 16, 1.0, 1.30, .0125, .0080, .050, .013)]
for x, y, cap, gr, ec, to, r0, r1, qu, la in COP: o = un_ruban(O, x, y, cap, gr, ec, tours=to, r0=r0, r1=r1, queue=qu, larg=la); o.location.z += haut(x, y) * .7 - .0002

# ---------------------------------------------------------------- les panneaux
def planchette(nom, l, h, mat_, ep=.0042):
    """planchette sciée à la main, le mot peint sur la face avant ; centrée en (0, 0), face avant vers -y"""
    m = mat_.copy(); m.name = "planchette_" + nom; co = objco(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: co}).outputs; t = image(m, LD + "/%s.png" % nom, N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY_ADD", q[0], 1 / l, .5), 1: math_(m, "MULTIPLY_ADD", q[2], 1 / h, .5)}).outputs[0], True, "CLIP", "Cubic"); k = math_(m, "MULTIPLY", t, math_(m, "LESS_THAN", q[1], 0.)); fib = noise(m, etire(m, co, (60, 60, 900)), 1., 3, .6); k = math_(m, "MULTIPLY", k, remap(m, fib, .24, .42, .72, 1.)); p = principled(m); c0 = p.inputs["Base Color"].links[0].from_socket; r0 = p.inputs["Roughness"].links[0].from_socket; wire(m, mixc(m, k, c0, (.022, .013, .009)), "Base Color"); wire(m, N_(m, "ShaderNodeMix", {0: k, 2: r0, 3: .42}).outputs[0], "Roughness")
    g = np.random.default_rng({"mouila": 4}.get(nom, len(nom))); P = coins([(a * l / 2 + g.normal(0, .0006), b_ * h / 2 + g.normal(0, .0006)) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0030, 5); return profil("planchette_" + nom, P, [], ep, m, .0009, 0, None, g.uniform())
def butte(nom, x, y, r=.0215, h=.0052, graine=1):
    """petit tas de sciure tassé au pied d'un poteau : il est planté, pas posé"""
    g = np.random.default_rng(graine); nr, na = 34, 96; a = np.arange(na) / na * TAU; t = np.linspace(0, 1, nr)[:, None]; lob = 1 + .15 * np.sin(a * 2 + g.uniform(0, 6)) + .09 * np.sin(a * 3 + g.uniform(0, 6)) + .05 * np.sin(a * 7 + g.uniform(0, 6)); X, Y = r * t * lob * np.cos(a), .80 * r * t * lob * np.sin(a); b_ = np.vectorize(haut)(x + X, y + Y); gr = g.normal(0, 1, (nr, na)); gr = (gr + np.roll(gr, 1, 1) + np.roll(gr, -1, 1) + np.roll(gr, 1, 0)) / 2.
    Z_ = b_ + h * (.5 + .5 * np.cos(np.pi * t)) ** 1.25 * (1 + .10 * np.sin(a * 5 + 9 * t)) + .00016 * gr * np.minimum(1, 3 * t) - .0012 * t ** 5; V = np.stack([X, Y, Z_], -1).reshape(-1, 3); F = grille(nr, na, True); F = F[na:] if np.cross(V[F[na][1]] - V[F[na][0]], V[F[na][2]] - V[F[na][0]])[2] > 0 else F[na:][:, ::-1]; o = npmesh("butte_" + nom, V, F, TA.data.materials[0]); o.location = O + Vector((x, y, 0)); return o
def poteau_indicateur(nom, x, y, l, h, zc, rz=0., penche=(0., 0.)):
    e = vide("panneau_" + nom); M = _mat(None) if "_mat" in globals() else __import__("jouet_camion")._mat(None); o = planchette(nom, l, h, M["blond"]); o.parent = e; o.location = (0, -.0052, zc); o.rotation_euler = (0, math.radians(1.1 if nom == "mouila" else -.9), 0); b = Bois({"mouila": 204}.get(nom, 200 + len(nom))); b.piece((.0060, .0056, zc + h / 2 + .016), (0, 0, (zc + h / 2 + .006) / 2 - .003), 2, .0010, 3); q = b.objet("poteau_" + nom, M["sombre"]); q.parent = e
    for z in (-.41, .41): q = tour("clou_" + nom, [(0, -1), (.5, -1), (.5, 0), (1.5, 0, .2), (1.4, .5, .3), (0, .8)], M["laiton"], 24, parent=e); q.matrix_basis = Matrix.Translation((.0004, -.0073, zc + z * h)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    butte(nom, x, y, graine=len(nom)); e.location = O + Vector((x, y, haut(x, y) * .5)); e.rotation_euler = (math.radians(penche[0]), math.radians(penche[1]), math.radians(rz)); return e
poteau_indicateur("mouila", X_MOUILA, float(yc(X_MOUILA)) + MOUILA[3], *MOUILA[:3], 6., (1.5, -1.6)); poteau_indicateur("libreville", X_LIBRE, float(yc(X_LIBRE)) + LIBREVILLE[3], *LIBREVILLE[:3], 4., (-1., 1.2))
cr = crayon(trace=(.030, .029, .031)); cr.rotation_euler = (math.radians(90), math.radians(3), math.radians(155 + 90)); cr.location = O + Vector((-.402, .158, .0062))      # le crayon qui a dessiné la route, posé près du titre

# ---------------------------------------------------------------- au fond, flou : ce qui traîne sur l'établi
outil("hand_plane_no4", O, .86, .80, 15); outil("small_oil_can_01", O, -.10, .78, 40); outil("cross_pein_hammer", O, .20, .62, 72, 90, 0, .013); outil("wooden_hammer_01", O, -.42, .50, 20)

# ---------------------------------------------------------------- le camion
CAM_, roule = camion(); DIST = {f: distance(f) for f in range(0, DERNIERE + 2)}
def ressort(f, f0, amp, per=7.5, tau=5.): u = f - f0; return amp * math.exp(-u / tau) * math.sin(TAU * u / per) if u > 0 else 0.
def sol(x):
    """hauteur sous une roue : la feuille (et son bord, qui fait une petite marche), puis le fond de l'ornière"""
    if x < -.004: return .0011 + .0002 * math.sin(x * 41)
    if x < 0: return .0011 + .0005 * (x + .004) / .004
    c = min(1., x / .0065); return .0016 * (1 - c * c) + .00018 * (1 + math.sin(x * 97) * .7 + math.sin(x * 211 + 1.) * .5) * c + .0006 * max(0., math.sin(math.pi * (x - .0065) / .011)) * (x > .0065) * (x < .0175)
F_ARR = F_BORD + (AV_ - AR_) / VITESSE                                    # les roues arrière quittent la feuille à leur tour
def pose_camion(f):
    X = chemin(f); xa, xr = X + AV_, X + AR_; a, r = np.array([xa, float(yc(xa))]), np.array([xr, float(yc(xr))]); t = (a - r) / np.linalg.norm(a - r); c = a - t * AV_; za, zr = sol(xa), sol(xr); CAM_.location = O + Vector((c[0], c[1], za - (za - zr) * AV_ / (AV_ - AR_))); CAM_.rotation_euler = (math.radians(.16 * math.sin(xa * 63) + .10 * math.sin(xa * 151)) if xa > 0 else 0., -math.asin((za - zr) / (AV_ - AR_)), math.atan2(t[1], t[0]))
    vit = 1. if f <= F_FREIN else max(0., 1 - ((f - F_FREIN) / (F_ARRET - F_FREIN)) ** 1.2) if f < F_ARRET else 0.
    ta = ressort(f, F_BORD, 1.25) + ressort(f, F_ARR, -1.05) + vit * (.10 * math.sin(f * 1.31) + .07 * math.sin(f * 2.23 + 1)) + .55 * ease(f, F_FREIN + 4, F_ARRET, "in") * (1 if f < F_ARRET else math.exp(-(f - F_ARRET) / 3.2) * math.cos(TAU * (f - F_ARRET) / 9.)); ro = vit * (.12 * math.sin(f * .83 + .4) + .08 * math.sin(f * 1.77)) + ressort(f, F_BORD + 1, .35, 9., 6.)
    roule(DIST[min(max(int(f), 0), DERNIERE + 1)] if float(f).is_integer() else distance(f), ta, ro, vit * .00012 * math.sin(f * 1.9) + ressort(f, F_BORD, .0008, 6., 4.))


# ---------------------------------------------------------------- la caméra : elle suit le camion avec un peu de retard et descend d'un seul mouvement
cam = camera(OBJECTIF, 8.)
def animate(f):
    pose_camion(f); loc, vise = cadre(f); X = chemin(f); foc = lerp((X + .10, .085, .010), (X + .040, -.026, .040), ease(f, 14, 50)); foc = lerp(foc, (X + .06, .006, .050), ease(f, F_LIBRE - 14, F_ARRET)); pose(cam, O, loc, vise, OBJECTIF, focus=foc, shake=.22, f=f); cam.data.dof.aperture_fstop = lerp(12., 4.4, ease(f, 20, 96)); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    v = ressort(f, F_BORD, 1.5, 6., 5.) + ressort(f, F_ARR, 2.1, 6.5, 6.) + .8 * ease(f, F_ARR, F_ARR + 3, "out"); TRES.value = v; TRES.keyframe_insert("value", frame=f)
TRES.slider_min, TRES.slider_max = -4., 8.
run("f12d_route", DERNIERE, animate, [cam, CAM_] + roule.objets, blur=E("FLOU", (.5,))[0], before=sans_memoire, bounces=(5, 3, 3, 2, 8))
