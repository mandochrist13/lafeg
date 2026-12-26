"""A11, « Trois routes » (49,50 → 52,00 s, 60 images) : une carte marine dépliée sur une table, la nuit. Trois routes partent du même point ; une règle de laiton gravée CONSEIL ; un compas à pointes sèches.
49,50 le blanc de l'éclat de A10 devient le papier. 49,8 éclat fort. Le rond de lumière chaude éclaire l'arrivée du haut, puis celle du bas ; 51,32 « vos objectifs » : il s'arrête sur celle de la route pleine, qui va vers la terre en descendant un peu. Fin : cette arrivée est en (.563, .656) de l'image utile, là où sera le fanal au début de A12, et le bord de la règle est horizontal (la poutre de A12).
Repère : la table est le plan y = 0, dressée comme un mur : x = (U - 50) / 100, z = (V - 36) / 100 (U, V : centimètres de la carte, voir bf_a11_textures.py, à lancer une fois) ; le dessus de la table regarde vers -y, la caméra est du côté y < 0."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
S = reset()
from bf_objets import *
import bf_commun as K, bf_a11_textures as T
f_ = lambda p: os.path.join(BF, p); CHAUD, BLANC = tuple(K.CHAUD), tuple(K.BLANC); P3 = lambda u, v, h=0.: Vector(((u - 50) / 100, -h, (v - 36) / 100))      # h : hauteur au-dessus de la table (m)
PENTE = 1.6                                                                          # inclinaison de la règle sur la table (degrés) ; la caméra roule d'autant à la fin : sa ligne devient horizontale
RU, RV, RL, RH, RE = 62.0, 42.15, .300, .0272, .0026                                  # règle : centre (cm de carte), longueur, largeur, épaisseur (m)

# ================================================================ matières
def papier():
    """papier de carte ancien : impression mate, fibres, plis blanchis"""
    m = material("papier", (.8, .77, .7), .82, 0., Specular_IOR_Level=.28); uv = uvco(m); r = sep(m, image(m, f_("a11_papier.png"), uv)); c = image(m, f_("a11_carte.png"), uv, False); wire(m, c, "Base Color"); po = monde_(m); g = noise(m, po, 520, 4, .65)
    wire(m, math_(m, "ADD", math_(m, "MULTIPLY_ADD", r[2], -.22, .84), math_(m, "MULTIPLY", g, .06), clamp_=True), "Roughness"); n = bump(m, math_(m, "ADD", r[0], math_(m, "MULTIPLY", g, .5)), .000085, .8); wire(m, bump(m, r[1], -.00009, .7, n), "Normal"); return m
def laiton_regle():
    """laiton brossé en long, graduations creusées et noircies"""
    m = laiton_("laiton_regle", (.92, .67, .30), (.42, .25, .095), (.20, .33), (60, 400, 5200), 1., .22, .9); p = principled(m); t = m.node_tree; gr = N_(m, "ShaderNodeTexImage", {"Vector": uvco(m)}); gr.image = bpy.data.images.load(f_("a11_regle.png")); gr.image.colorspace_settings.name = "Non-Color"; gr.extension = "CLIP"; g = gr.outputs[0]
    c0, r0, n0 = (p.inputs[k].links[0].from_socket for k in ("Base Color", "Roughness", "Normal")); wire(m, mixc(m, g, c0, (.012, .009, .007)), "Base Color"); wire(m, math_(m, "ADD", r0, math_(m, "MULTIPLY", g, .3), clamp_=True), "Roughness"); wire(m, math_(m, "SUBTRACT", 1., g), "Metallic"); wire(m, bump(m, g, -.00012, .8, n0), "Normal"); return m
PAP, REG = papier(), laiton_regle(); LAIT = laiton_("laiton_compas", (.92, .63, .26), (.44, .25, .09), (.15, .27), None, 1.4, .18, .9); ACIER = laiton_("acier_compas", (.56, .55, .53), (.20, .19, .18), (.16, .30), None, 1.6, .35, 1.2); ENCRE = email_creux("encre_regle", (.022, .016, .011)); NOIR = material("noir", (.010, .008, .006), .7); BRUNI = material("bruni", (.10, .058, .022), .42, 1.)

# ================================================================ la carte : une feuille pliée, dépliée, qui garde ses plis
def feuille():
    pres = np.array([1.5, 1.0, .65, .4, .25, .15, .08, .035]); L = lambda a, b, pl, n: np.unique(np.round(np.r_[np.linspace(a, b, n), [p + s * q for p in pl for q in np.r_[pres, 0] for s in (-1, 1)]], 4)); u, v = L(T.U0, T.U1, T.PLIS_U, 221), L(T.V0, T.V1, T.PLIS_V, 149); U, V = np.meshgrid(u, v, indexing="ij"); g = np.random.default_rng(5)
    onde = sum(a * np.sin(U / l * TAU * math.cos(q) + V / l * TAU * math.sin(q) + p) for a, l, q, p in ((.40, 17., .5, 1.), (.30, 11., 2.1, .3), (.18, 7.3, 1.2, 2.), (.10, 4.6, 2.7, 4.), (.06, 3.1, .3, 5.)))      # mm
    h = 1.5 + onde; mol = lambda d, e=.045: np.sqrt(d * d + e * e)
    for k, p in enumerate(T.PLIS_U): d = mol(U - p); a = (1.9, 1.5, 2.0)[k]; h += a * np.exp(-d / 2.6) if k % 2 == 0 else a * (1 - np.exp(-d / 2.4)) - a
    for k, p in enumerate(T.PLIS_V): d = mol(V - p); a = (1.3, 1.7)[k]; h += a * np.exp(-d / 2.2) if k % 2 == 1 else a * (1 - np.exp(-d / 2.2)) - a * .6
    coin = np.clip(1 - np.hypot(U - T.U0, V - T.V0) / 7.5, 0, 1); h += 17 * coin ** 2.2; bd = np.minimum(np.minimum(U - T.U0, T.U1 - U), np.minimum(V - T.V0, T.V1 - V)); h += 1.4 * np.exp(-bd / 1.2) * (1 + np.sin(U * .9 + V * 1.3)); a = math.radians(PENTE); x = (U - RU) * math.cos(a) + (V - RV) * math.sin(a); z = -(U - RU) * math.sin(a) + (V - RV) * math.cos(a)
    q = np.clip(1 - np.maximum(np.abs(x) - RL * 50, 0) / 2.5, 0, 1) * np.clip(1 - np.maximum(np.abs(z) - RH * 50, 0) / 2.0, 0, 1); q = q * q * (3 - 2 * q); h = np.maximum(h, .25); h = h * (1 - q) + .9 * q      # la règle pèse sur la feuille
    # bords fatigués : jamais tout à fait droits, quelques petites déchirures
    j = lambda t, k: .035 * np.sin(t * 2.3 + k) + .025 * np.sin(t * 7.1 + 2 * k) + .018 * np.sin(t * 17.3 + 3 * k); b = lambda d: np.exp(-d / .5); X = U + b(U - T.U0) * (.05 + np.abs(j(V, 1))) - b(T.U1 - U) * (.05 + np.abs(j(V, 2))); Y = V + b(V - T.V0) * (.05 + np.abs(j(U, 3))) - b(T.V1 - V) * (.05 + np.abs(j(U, 4)))
    for t0, l in ((36.8, .22), (66.1, .34)): Y += np.exp(-((U - t0 - .05 * np.sin(V * 9)) / .035) ** 2) * np.clip(1 - (V - T.V0) / l, 0, 1) * l
    hu, hv = np.gradient(h, u, axis=0) / 10, np.gradient(h, v, axis=1) / 10; N = np.stack([-hu, -np.ones_like(h), -hv], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); W = np.stack([(X - 50) / 100, -h * 1e-3, (Y - 36) / 100], -1); uv = np.stack([(U - T.U0) / (T.U1 - T.U0), (V - T.V0) / (T.V1 - T.V0)], -1); n, m = U.shape; i, k = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"); a = (i * m + k).ravel(); return npmesh("carte", W.reshape(-1, 3), np.stack([a, a + m, a + m + 1, a + 1], 1), PAP, N.reshape(-1, 3), uv.reshape(-1, 2))
feuille(); TAB = bois_("table", "smoked_walnut_veneer", .7, (.120, .060, .029), r=(.34, .55), vernis=.12, usure=.6, sale=.6, veine=1.7); B = Bois(12); [B.piece((1.9, .03, .158), (0, .0154 + d, -.52 + k * .160), 0, .0016, 3) for k, d in zip(range(7), (0, .0003, -.0002, .0002, 0, .0003, 0))]; B.objet("table", TAB)

# ================================================================ la règle : laiton, 30 cm, gravée CONSEIL ; un trou pour la pendre
REGLE = link(bpy.data.objects.new("regle", None)); REGLE.location = P3(RU, RV, .00095); REGLE.rotation_euler = (0, -math.radians(PENTE), 0)
def regle():
    s = Solide(); y1 = -RE; P, W = ligne("CONSEIL", K.LATO_G, .0128, .40); dx, dz = -.0475, .0026; pc = []; print("INFO CONSEIL : largeur %.4f m" % W)
    for o, t in P: pc += s.grave(o + [dx, dz], [q + [dx, dz] for q in t], y1, .00075, 0, 1, .00022)
    pc += s.grave(cercle(.0033, 36, -.1385, .001), [], y1, RE * .97, 0, 3, .0005); pc += s.grave(rect(.285, .0005, .0002, 2, 0, -.0060), [], y1, .0002, 0, 1, .0001); s.bloc(rect(RL, RH, .0022, 6), 0., y1, .0007, 0, 4, True, pc); o = s.objet("regle_conseil", [REG, ENCRE, BRUNI, NOIR], uv=lambda V: np.stack([V[:, 0] / RL + .5, V[:, 2] / RH + .5], 1)); o.parent = REGLE; return o
regle()

# ================================================================ le compas à pointes sèches : ouvert de la fin de la route à la côte
HU, HV = 67.0, 34.75; CH = link(bpy.data.objects.new("compas", None)); CH.location = P3(HU, HV, .0021)
def branche(nom, tip, haut):
    """une branche : laiton bombé, puis pointe d'acier (mm, depuis la charnière)"""
    d = np.array([(tip[0] - HU) * 10, (tip[1] - HV) * 10]); L = np.linalg.norm(d); d /= L; s = np.linspace(4., 84., 60); w = np.interp(s, [4, 12, 22, 70, 79, 84], [6.6, 6.2, 5.0, 3.6, 3.9, 3.2]); h = np.interp(s, [4, 12, 70, 84], [4.2, 4.4, 3.6, 3.1]); jonc(nom + "_laiton", s[:, None] * d, w, h, haut, LAIT, 21, CH, .35, 1.25)
    for q, e in ((71., 4.5), (76., 4.6)): jonc(nom + "_bague", np.array([q - .9, q - .5, q, q + .5, q + .9])[:, None] * d, np.array([3.6, 4.2, e, 4.2, 3.6]), np.array([3.6, 4.0, 4.3, 4.0, 3.6]), haut, LAIT, 21, CH, .30, 1.)
    s = np.r_[np.linspace(82., L - 6, 40), np.linspace(L - 5.6, L, 14)]; w = np.interp(s, [82, 88, L - 20, L], [2.9, 2.5, 1.3, .16]); jonc(nom + "_acier", s[:, None] * d, w, w * 1.15, haut * np.clip((L - s[:]) / (L - 82), 0, 1).mean() if False else 0., ACIER, 15, CH, .35, 1.2)
branche("b1", (53.62, 32.40), .0); branche("b2", (54.95, 28.75), 0.); M9 = Matrix.Rotation(math.pi / 2, 4, "X")
tour("charniere", [(8.8, 0), (8.8, 4.6, 1.0), (7.0, 5.8, .8), (5.6, 5.8, .5), (5.2, 6.4, .5), (2.0, 7.0, .6), (.01, 7.0)], LAIT, 72, M=M9, parent=CH); s = Solide(); s.vis(0, 0, .0036, -.0068, 0, 1, .7, .0006); s.objet("vis_compas", [ACIER, NOIR]).parent = CH
jonc("poignee", np.linspace(6, 34, 30)[:, None] * np.array([math.cos(.30), math.sin(.30)]), np.interp(np.linspace(6, 34, 30), [6, 10, 14, 26, 32, 34], [4., 3.2, 5.0, 5.6, 5.0, 3.]), np.interp(np.linspace(6, 34, 30), [6, 10, 14, 26, 32, 34], [4., 4.2, 6., 6.6, 6., 3.]), 0., LAIT, 21, CH, .3, 1.)

# ================================================================ lumière : la nuit. Une fenêtre douce et bleue, basse ; et le rond chaud de la lampe, qui domine
piece_reflets("warm_bar", E_("ROT", 60.), E_("PIECE", .10), .45, ((.50, .66, .90), E_("CIEL", .08)))
FEN = area((-.80, -.86, .78), (.02, 0, 0), .85, E_("FENETRE", 4.5), (.84, .93, 1.), "fenetre", size_y=.60); FEN.data.shape = "RECTANGLE"
def reflet_regle():
    """le ciel clair vu par la règle et par elle seule : une bande douce, plus vive vers le haut ; quand la caméra avance, la clarté glisse sur le laiton"""
    m, out = nu("reflet_regle"); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Generated"]}).outputs; ga = lambda x, c, l: math_(m, "EXPONENT", math_(m, "MULTIPLY", math_(m, "POWER", math_(m, "DIVIDE", math_(m, "SUBTRACT", x, c), l), 2.), -1.)); v = math_(m, "MULTIPLY", math_(m, "ADD", ga(q[0], .22, .26), math_(m, "MULTIPLY", ga(q[0], .78, .16), .55)), remap(m, q[2], .02, .75, .45, 1.)); pr = N_(m, "ShaderNodeValue").outputs[0]; pr.default_value = E_("REGLE", 1.5); e = N_(m, "ShaderNodeEmission", {0: (.90, .95, 1.), 1: math_(m, "MULTIPLY", v, pr)}); m.node_tree.links.new(e.outputs[0], out); m.cycles.emission_sampling = "NONE"
    o = reflet_seul(mesh("reflet_regle", [(-.12, -1.12, .22), (.86, -1.12, .22), (.86, -1.12, .92), (-.12, -1.12, .92)], [(0, 1, 2, 3)], m)); return o, pr
RR, K_RR = reflet_regle()
def rond(nom, w, angle, flou, doux):
    l = bpy.data.lights.new(nom, "SPOT"); l.color, l.energy, l.spot_size, l.spot_blend, l.shadow_soft_size = LAMPE, w, math.radians(angle), flou, doux; o = link(bpy.data.objects.new(nom, l)); o.rotation_mode = "XYZ"; o.visible_glossy = nom == "lampe"; return o
# plus chaude que CHAUD : sur un papier bleu, la lampe doit rester une lampe
LAMPE = (1., .53, .18); LP = Vector((.30, -1.02, .30)); R1, R2 = rond("lampe", E_("LAMPE", 66.), 3.5, .80, .008), rond("halo_lampe", E_("HALO", 10.), 17., 1., .03); R1.location = R2.location = LP

# ================================================================ mouvement
C = camera(50, E_("OUV", 5.6))
# le rond éclaire une arrivée à la fois : celle du haut (jusqu'à 50,2), celle du bas (50,9), puis il remonte et s'arrête (51,32) sur celle de la route pleine
CHEMIN = [(49.20, (41.6, 40.3)), (49.80, (44.6, 40.4)), (50.14, (45.6, 39.9)), (50.50, (46.6, 35.2)), (50.88, (50.0, 29.9)), (51.10, (51.7, 30.7)), (51.34, (52.70, 32.42)), (51.60, (52.77, 32.57)), (52.10, (52.75, 32.55))]
def lampe(t): p = spline([(a, Vector((u, v, 0))) for a, (u, v) in CHEMIN], t); return P3(p[0] + .10 * math.sin(t * 5.1), p[1] + .08 * math.sin(t * 4.3 + 1))
def animate(f):
    t = K.temps("a11", f); u = clamp((f - 1) / 59); e = .30 * u + .70 * smooth(u); w = lerp(.535, .395, e); d = w * 50 / 36; ti, az, ro = math.radians(lerp(24., 13., e)), math.radians(lerp(-7., 0., e)), math.radians(lerp(-1.8, PENTE, e)); ci = P3(lerp(46.0, 50.2, e), lerp(34.2, 35.1, e))
    aim(C, ci + Vector((math.sin(az) * math.cos(ti), -math.cos(az) * math.cos(ti), -math.sin(ti))) * d, ci, focus=P3(lerp(46., 51., e), lerp(35., 34.5, e), .002), roll=ro, shake=.14, f=f)
    q = lampe(t)
    for o in (R1, R2): o.rotation_euler = (q - LP).to_track_quat("-Z", "Y").to_euler()
    a = clamp((t - 49.60) / .35); R1.data.energy = E_("LAMPE", 66.) * a * (1 + .18 * smooth((t - 51.1) / .3)); R2.data.energy = E_("HALO", 10.) * a; fo, fa = K.eclat(t); FEN.data.energy = E_("FENETRE", 4.5) * (1 + 1.1 * fo + .30 * fa); clef(K_RR, E_("REGLE", 1.5) * (1 + .7 * fo + .30 * fa), f)
if __name__ == "__main__": run("bf_a11", K.images("a11"), animate, [C, R1, R2, FEN], blur=E_("FLOU", .5), bounces=(5, 3, 2, 1, 4))
