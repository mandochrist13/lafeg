"""A09, « Le jeton » (42,75 → 45,00 s, 54 images) : un vestiaire de petits casiers vitrés, en okoumé verni. Dans chacun, un jeton de laiton pendu par un tissu noué, chacun le sien. Au centre, le nôtre : le nœud bleu et blanc du fanal, et le mot TITRE, plus clair que les autres. Linteau gravé et doré : CONSERVATION.
43,05 « conserve » : le linteau se lit. 43,52 « titres » : le jeton se lit. 43,8 éclat fort : la lumière blanche passe par la fenêtre et court sur les vitres. 43,99 « en sécurité » : la petite porte, la seule ouverte du mur, finit de se fermer, sans claquer ; 44,15 le loquet tombe. 44,4 → 45,0 : dans la vitre, une lueur ronde grandit (la lentille de A10).
Repère (mètres) : façade dans le plan y = 0, x vers la droite, z vers le haut (0 = bas du linteau), caméra du côté y < 0. Tissus : bf_a09_textures.py ; nœuds : bf_a09_noeuds.py (à lancer une fois chacun)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
S = reset()
from bf_objets import *
import bf_commun as K
rg = np.random.default_rng(9); f_ = lambda p: os.path.join(BF, p); CHAUD, BLANC = tuple(K.CHAUD), tuple(K.BLANC)

# ================================================================ mesures
PX, PZ, OL, OH = .138, .134, .122, .121; MO, TR = PX - OL, PZ - OH                    # pas des casiers, ouverture, montant, traverse
YB, YF = .014, .105                                                                  # dos de la façade, fond des casiers
COLS, RANGS = range(-5, 6), range(0, 4); xc = lambda i: i * PX; zh = lambda r: -TR - r * PZ; zb = lambda r: zh(r) - OH; NK = .093      # NK : hauteur du nœud au-dessus de la tablette
YK = .047                                                                            # profondeur du jeton

# ================================================================ matières
FACE = bois_("okoume_facade", "okoume_veneer", .62, (.218, .120, .070), vernis=.55, sale=.50, ecart=.34, veine=5.); DEDANS = bois_("okoume_dedans", "okoume_veneer", .62, (.185, .110, .068), vernis=.12, usure=.3, sale=.6, ecart=.30, veine=4.)
FRISE = bois_("okoume_linteau", "okoume_veneer", .62, (.098, .051, .030), vernis=.50, sale=.45, ecart=.30, veine=4.)      # la planche du mot, teintée plus sombre : la dorure s'y lit (contraste visé : 4)
LAIT = laiton_("laiton_porte", (.90, .565, .205), (.42, .23, .078), (.075, .17), None, 1.2, .22, 1., .45, alea=.20); SOURD = E_("SOURD", .55); sourd = lambda *c: tuple(SOURD * a * b for a, b in zip((1.08, .94, .84), c)); JET = laiton_("laiton_jeton", sourd(.92, .57, .20), sourd(.40, .20, .062), (.17, .28), (30, 200, 2600), 1., .26, .8, alea=.35); NOTRE = laiton_("laiton_titre", (.95, .62, .235), (.50, .27, .085), (.17, .26), (30, 200, 2600), 1., .14, .6)
for m_, k_ in ((LAIT, .97), (JET, .90), (NOTRE, .88)): principled(m_).inputs["Metallic"].default_value = k_      # vieux vernis sur le laiton : il prend aussi la lumière de la lampe
OR = laiton_("dorure", (1.0, .74, .31), (.62, .38, .13), (.30, .46), None, 1.6, .25, 1., .5); principled(OR).inputs["Metallic"].default_value = .58; ENCRE = email_creux("encre_jeton", (.020, .016, .013)); NOIR = material("noir", (.004, .004, .005), .7); BRUNI = material("laiton_bruni", (.10, .058, .022), .45, 1.)
def traces(m):
    """doigts et poussière, à un autre endroit sur chaque vitre"""
    al = N_(m, "ShaderNodeObjectInfo").outputs["Random"]; uv = N_(m, "ShaderNodeVectorMath", {0: uvco(m), 1: N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", al, 7.7), 1: math_(m, "MULTIPLY", al, 3.3)}).outputs[0]}, operation="ADD").outputs[0]; return sep(m, image(m, f_("a08_traces.png"), uv))[:2]
VERRE = verre_mince("vitre", traces, voile=.42, refl=1.7, rug=.004, onde=.00022)
TIS = {k: tissu_("tissu_%02d" % k, f_("a09_tissus/t%02d.png" % k)) for k in range(26)}
def bogolan(m, k=2., ecru=(.50, .38, .23)):
    """le tissu brun : motif deux fois plus fin, sans liseré au bord, lignes écrues (grandes et blanches, elles en faisaient un pain d'épices)"""
    n = m.node_tree.nodes; a = next(q for q in n if q.type == "MAPPING"); a.inputs["Scale"].default_value = (k / 2, k, 1); a.inputs["Location"].default_value = (0, .5, 0); i = next(q for q in n if q.type == "TEX_IMAGE").outputs[0]; v = i.links[0].to_socket; m.node_tree.links.new(mixc(m, 1., i, ecru, "DARKEN"), v)
bogolan(TIS[10])
try: import bf_fanal; BLEU_BLANC = bf_fanal.coton()                                    # le même coton que le fanal
except Exception as e: print("INFO coton du fanal indisponible (%s) : image du motif" % e); BLEU_BLANC = tissu_("coton_fanal", f_("ruban.png"), 1.)

# ================================================================ le meuble
B = Bois(3); L = len(COLS) * PX + .06; HT = TR + len(RANGS) * PZ; x0, x1 = xc(COLS[0]) - PX / 2, xc(COLS[-1]) + PX / 2
for i in list(COLS) + [COLS[-1] + 1]: B.piece((MO, YB, HT), (xc(i) - PX / 2 + rg.normal(0, .00015), YB / 2 + rg.normal(0, .00018), -HT / 2), 2, .0013)
for r in range(len(RANGS) + 1):
    for i in COLS: B.piece((OL + .0004, YB - .0012, TR), (xc(i), YB / 2 + rg.normal(0, .00022), -r * PZ - TR / 2 + rg.normal(0, .00015)), 0, .0012)
B.objet("facade", FACE); D = Bois(4)
for i in list(COLS) + [COLS[-1] + 1]: D.piece((.0095, YF - YB, HT), (xc(i) - PX / 2, (YB + YF) / 2, -HT / 2), 2, .0008)
for r in range(len(RANGS) + 1): D.piece((L - .04, YF - YB, .0095), ((x0 + x1) / 2, (YB + YF) / 2, -r * PZ - TR / 2 + (.0012 if r else 0)), 0, .0008)
x = x0
while x < x1: w = rg.uniform(.085, .125); D.piece((w - .0008, .008, HT), (x + w / 2, YF + .004, -HT / 2), 2, .0012); x += w      # fond en planches
D.objet("dedans", DEDANS); C_ = Bois(5)
C_.piece((L + .012, .031, .0062), (0, .0005, .0592), 0, .0028, 3); C_.piece((L + .05, .066, .0165), (0, .003, .0706), 0, .0042, 3); C_.objet("corniche", FACE)
box("mur_du_fond", (4, .02, 2.4), (0, .16, .3), material("mur", (.030, .042, .050), .8))
# le linteau : une planche d'okoumé, le mot creusé puis doré, entre deux filets
s = Solide(); HL, YL = .056, -.0100; P, W = ligne("CONSERVATION", K.LATO_G, .0201, .46); pc = []
for o, t in P: pc += s.grave(o + [0, .0276], [q + [0, .0276] for q in t], YL, .0015, 0, 1, .00055)
fil = s.grave(rect(L - .030, HL - .0125, .003, 5, 0, HL / 2), [rect(L - .030 - .0024, HL - .0125 - .0024, .002, 5, 0, HL / 2)[::-1]], YL, .0007, 0, 2, .0003, pc); s.bloc(rect(L, HL, .001, 3, 0, HL / 2), .012, YL, .0016, 0, 4, True, fil)
LINT = s.objet("linteau", [FRISE, OR, BRUNI], uv=lambda V: np.stack([V[:, 0] + .83, V[:, 2] + V[:, 1] + 1.31], 1)); print("INFO CONSERVATION : largeur %.3f m" % W)

# ================================================================ porte vitrée (origine : axe des charnières, à mi-hauteur)
def cadre():
    l, h, w, e = OL - .0018, OH - .0018, .0064, .0046; s = Solide(); cx = l / 2 + .0009; ext, inn = rect(l, h, .0024, 6, cx), rect(l - 2 * w, h - 2 * w, .0010, 4, cx); Q = inn[::-1]; bi = .0015
    R = s.paroi(Q, [(bi, -e, 80.), (bi * .32, -e + bi * .32, 45.), (0., -e + bi, 8.), (0., 0., 0.)], 0, .9); s.bloc(ext, 0., -e, .0020, 0, 5, False, [(decale(Q, bi), R[0])]); s.plan([ext, Q], [s.anneau(ext, 0.), R[-1]], 1, 0); o = s.objet("porte", [LAIT]); g = mesh("vitre", [(cx + a * (l / 2 - w + .001), -e * .45, b * (h / 2 - w + .001)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], VERRE); g.data.uv_layers.new(name="uv").data.foreach_set("uv", np.array([[0, 0], [.42, 0], [.42, .42], [0, .42]], np.float32).ravel()); g.visible_shadow = False
    return [o, g]
V90 = lambda x, y, z: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")
PORTE = cadre() + [tour("charniere", [(.01, -7.), (2.0, -7., .5), (2.0, -2.45, .2), (1.75, -2.4), (1.75, -2.2), (2.0, -2.15, .2), (2.0, 2.15, .2), (1.75, 2.2), (1.75, 2.4), (2.0, 2.45, .2), (2.0, 7., .5), (.01, 7.)], LAIT, 20, M=Matrix.Translation((0, -3.4, z)), seg=3) for z in (38, -38)]
PORTE.append(tour("bouton", [(3.0, 0), (3.0, .8, .3), (1.7, 1.6, .8), (1.5, 3.4, 1.), (3.4, 5.4, 1.4), (3.5, 7.0, 1.3), (2.2, 8.4, 1.4), (.01, 8.7)], LAIT, 32, M=V90(OL * 1e3 - 5.2, -4.4, -19.), seg=4))
s = Solide(); s.bloc(rect(.0215, .0046, .0021, 6, -.0078, 0), -.0052, -.0076, .0007, 0, 3, True); LEV = [s.objet("loquet", [LAIT]), tour("vis_loquet", [(.01, 7.4), (2.5, 7.4), (3.3, 7.4), (3.3, 8.3, .5), (2.0, 9.0, .8), (.01, 9.1)], LAIT, 24, M=Matrix.Rotation(math.pi / 2, 4, "X"), seg=3)]

# ================================================================ jeton (origine : le cœur du nœud ; bord haut 8,5 mm plus bas)
JL, JH, JE, JZ = .072, .044, .0021, -.0085
def jeton(nom, txt, mats):
    """étiquette de vestiaire : coins arrondis, filet gravé, fente pour le ruban"""
    s = Solide(); cz = JZ - JH / 2; y1 = -JE / 2; pc = s.grave(rect(.0225, .0036, .0017, 6, 0, JZ - .0058), [], y1, JE * .97, 0, 3, .0004)
    if txt:
        P, W = ligne(txt, K.LATO_G, .0163, .31); print("INFO %s : largeur %.4f m" % (txt, W))
        for o, t in P: pc += s.grave(o + [0, cz - .0052], [q + [0, cz - .0052] for q in t], y1, .00055, 0, 1, .00018)
    fil = s.grave(rect(JL - .0052, JH - .0052, .0036, 7, 0, cz), [rect(JL - .0064, JH - .0064, .0030, 7, 0, cz)[::-1]], y1, .00032, 0, 1 if txt else 2, .00014, pc); s.bloc(rect(JL, JH, .0055, 9, 0, cz), JE / 2, y1, .0006, 0, 4, True, fil); return bomber(s.objet(nom, mats), .46 if txt else .40, 0, cz, .00003, 3, 1.6)
JETON, TITRE = jeton("jeton", None, [JET, ENCRE, BRUNI, NOIR]), jeton("jeton_titre", "TITRE", [NOTRE, ENCRE, BRUNI, NOIR])

# ================================================================ tissus noués (simulés), comme celui du fanal : le nœud serré et ses deux pans qui tombent derrière la plaque ; plus la bride qui pend au crochet et le passage dans la fente. Pas de boucles (« b0 », « b1 » des fichiers) : elles faisaient des paquets cadeaux
EY = np.array([0, -1., 0]); EX, EZ = np.array([1., 0, 0]), np.array([0, 0, 1.])
def noeud(num):
    Z = np.load(f_("a09_noeuds/n%d.npz" % num)); LR = float(Z["LR"]); q = LR / .039; T = Toile(LR, .00034, 40 + num); g = np.random.default_rng(70 + num); u0 = 0.
    for k in ("p0", "p1"):
        if k in Z.files: T.pan(Z[k], u0 + g.uniform(0, 2), dechire=.00032); u0 += .37
    for tilt, ry, rz, dx, dy, dz, lar, ph, u in ((42, .0118, .0112, .0014, .0046, -.0030, .0084, 2.2, .10), (-20, .0140, .0130, -.0004, .0050, .0008, .0096, .3, .52)):      # deux tours serrés, froncés
        m, k = 60, 21; a = np.linspace(math.pi - .15, 3 * math.pi + .2, m); v = np.linspace(-1, 1, k); ph = ph + num; r_ = 1 + .07 * np.cos(v[None] * 9.4 + .8 * np.sin(a + ph)[:, None] + ph) + .045 * np.sin(v[None] * 17 + 2.1 * a[:, None] + ph) - .16 * np.abs(v[None]) ** 3 + .06 * np.sin(2 * a + ph)[:, None] + .03 * np.sin(3 * a + 2 * ph)[:, None]
        X = lar * (1 + .16 * np.cos(a + ph))[:, None] * v[None] + .0011 * np.sin(2 * a + ph)[:, None]; Y = ry * np.cos(a)[:, None] * r_; Zz = rz * np.sin(a)[:, None] * r_; ti = math.radians(tilt * (1 if num % 2 == 0 else -1)); T.pan(q * (EX * dx + EY * dy + EZ * dz + (X * math.cos(ti) - Zz * math.sin(ti))[..., None] * EX + Y[..., None] * EY + (X * math.sin(ti) + Zz * math.cos(ti))[..., None] * EZ)[::-1], u, .19, .81, (1, 1))
    def boucle(P, W, ph, n=34, m=15):
        """bande froncée le long d'un trajet (y, z), largeur W"""
        P, W = np.array(P, float), np.array(W, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); K_ = [(a, tuple(p)) for a, p in zip(d, P)]; C = np.array([tuple(spline([(a, Vector((p[0], p[1], 0))) for a, p in K_], float(x)))[:2] for x in t]); w = np.interp(t, d, W); v = np.linspace(-.5, .5, m); tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); no = np.stack([-tg[:, 1], tg[:, 0]], 1); pl = .00055 * np.cos(v * 23 + ph) + .0003 * np.sin(v * 41 + 2 * ph); return np.stack([w[:, None] * v[None] + .0005 * np.sin(t * 300 + ph)[:, None], C[:, :1] + no[:, :1] * pl[None] * (1.6 - w / w.max())[:, None], C[:, 1:] + no[:, 1:] * pl[None] * (1.6 - w / w.max())[:, None]], -1)
    w = min(LR * .80, .0205); T.pan(boucle([(-.0036, -.002), (-.0032, -.008), (-.0021, -.0126), (0, -.0143), (.0021, -.0126), (.0032, -.008), (.0036, -.002)], [w * .5, w * .75, w, w, w, w * .75, w * .5], num), .3, fin=(1, 1)); T.pan(boucle([(-.0030, .001), (-.0024, .009), (-.0017, .0155), (0, .0190), (.0017, .0155), (.0024, .009), (.0030, .001)], [.0105, .0080, .0062, .0056, .0062, .0080, .0105], num + 2), .7, fin=(1, 1)); me = T.maille("noeud_%d" % num); me.materials.append(None); return me
NOEUDS = {k: noeud(k) for k in (0, 1, 2, 4, 5, 6)}                                      # 3 et 7 ont un pan devant la plaque : sans boucles, on y lit une cravate
CROCHET = [tige("crochet", [(0, 4.2, 27.6), (0, 4.2, 22.5), (0, 3.6, 19.), (0, 1.9, 17.), (0, 0, 16.5), (0, -1.9, 17.1), (0, -3.5, 19.), (0, -4.1, 21.6)], [1.15, 1.15, 1.15, 1.15, 1.15, 1.15, 1.1, .8], LAIT, None, 14), tour("platine", [(4.6, 27.9), (4.6, 26.8, .5), (1.5, 26.0, .6), (.01, 26.0)][::-1], LAIT, 24, (0, 4.2), seg=3)]

# ================================================================ remplir les casiers
def pose(o, parent, mat=None):
    c = bpy.data.objects.new(o.name, o.data); link(c); c.parent = parent
    for k in ("visible_shadow",): setattr(c, k, getattr(o, k))
    if mat: c.material_slots[0].link = "OBJECT"; c.material_slots[0].material = mat
    return c
def vide(nom, loc): o = link(bpy.data.objects.new(nom, None)); o.location = loc; o.rotation_mode = "XYZ"; return o
TISSUS = {0: (13, 16, 7, 1, 10, -1, 22, 23, 11, 20, 18), 1: (5, 17, 14, 13, 4, 8, 6, 21, 19, 12, 25), 2: (24, 9, 0, 10, 15, 20, 25, 7, 13, 1, 14), 3: (10, 22, 21, 23, 18, 5, 16, 4, 17, 13, 6)}      # ni le 2 (vichy vert) ni le 3 (rose à pois) : trop « papier cadeau »
FACON = {0: (5, 6, 2, 1, 4, 0, 6, 5, 1, 4, 2), 1: (1, 6, 1, 5, 2, 4, 2, 1, 6, 2, 1), 2: (4, 2, 1, 6, 5, 1, 5, 4, 1, 6, 2), 3: (6, 5, 2, 4, 1, 6, 2, 6, 5, 1, 2)}
INCL = (7.6, 10.8, 14.2, 17.)                                                          # les jetons s'appuient en arrière sur leur nœud : juste assez pour renvoyer les lueurs du haut (essais : out/bf_objets_outils/jetons.py)
ENTR = {}                                                                             # portes entrouvertes, {(colonne, rang): degrés} : aucune. La nôtre est la seule qui se ferme, c'est l'événement du plan
JTS = []
for r in RANGS:
    for n, i in enumerate(COLS):
        nous = (i, r) == (0, 0); k = FACON[r][n]; A = vide("jeton_%d_%d" % (i, r), (xc(i) + (0 if nous else rg.normal(0, .0022)), YK + (0 if nous else rg.normal(0, .003)), zb(r) + NK)); A.rotation_euler = (-math.radians(INCL[r] + (0 if nous else rg.normal(0, .9))), math.radians(-.6 if nous else rg.normal(0, 2.0)), math.radians(1.2 if nous else rg.normal(0, 3.4)))
        JT = pose(TITRE if nous else JETON, A); JTS.append(JT); q = link(bpy.data.objects.new("ruban", NOEUDS[k])); q.parent = A; q.material_slots[0].link = "OBJECT"; q.material_slots[0].material = BLEU_BLANC if nous else TIS[TISSUS[r][n]]; mi = 1 if nous or rg.random() < .6 else -1; q.scale = (mi, 1, .92 if (i, r) == (0, 1) else 1)
        H = vide("crochet_%d_%d" % (i, r), A.location); [pose(o, H) for o in CROCHET]
        G = vide("porte_%d_%d" % (i, r), (xc(i) - OL / 2, .0022 + rg.normal(0, .0003), (zh(r) + zb(r)) / 2)); fi = ENTR.get((i, r), max(0., rg.normal(.25, .35))); G.rotation_euler = (math.radians(rg.normal(0, .30)), 0, -math.radians(fi)); [pose(o, G) for o in PORTE]
        J = vide("loquet_%d_%d" % (i, r), (xc(i) + PX / 2, .0, (zh(r) + zb(r)) / 2 + .013)); J.rotation_euler[1] = math.radians(84 if fi > 3 else rg.normal(0, 1.2)); [pose(o, J) for o in LEV]
        if nous: NJ, NP, NL, NT = A, G, J, JT
for o in PORTE + LEV + CROCHET + [JETON, TITRE]: bpy.data.objects.remove(o)

# ================================================================ lumière : une lampe chaude, haute, à gauche ; la nuit bleue à droite ; l'éclat par la fenêtre
piece_reflets("warm_bar", E_("ROT", 60.), E_("PIECE", .08), E_("SAT", .60), (tuple(K.NUIT), K.NUIT_FORCE * E_("CIEL", 1.2)), (1., .80, .55))
# basse et proche : un rond de lumière autour de notre casier, le reste du mur s'éteint doucement
LA = (-.21, -.68, .15); lampe = area(LA, (.02, 0, -.07), .07, E_("LAMPE", 8.8), CHAUD, "lampe"); lampe.data.shape = "DISK"; lampe.visible_glossy = False
lune = area((1.05, -1.35, .10), (.05, 0, -.15), .7, E_("LUNE", 10.), (.42, .62, 1.), "lune"); lune.visible_glossy = False
RL = reflet_seul(mesh("reflet_lampe", [(.07 * math.cos(a), .07 * math.sin(a), 0) for a in np.linspace(0, TAU, 33)[:-1]], [tuple(range(32))], emission("reflet_lampe", CHAUD, E_("RLAMPE", 18.), False)[0])); viser(RL, LA, (.02, 0, -.07))
def abat_jour():
    """au-dessus de la caméra, une rangée de lueurs douces : seuls les jetons, un peu renversés et bombés, les renvoient en traits brillants ; les vitres, d'aplomb, ne les voient pas"""
    m, out = nu("lueur_haute"); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Generated"]}).outputs; ga = lambda x, c, l: math_(m, "EXPONENT", math_(m, "MULTIPLY", math_(m, "POWER", math_(m, "DIVIDE", math_(m, "SUBTRACT", x, c), l), 2.), -1.))
    si = lambda ph, k: math_(m, "POWER", math_(m, "MULTIPLY_ADD", math_(m, "SINE", math_(m, "MULTIPLY_ADD", q[0], TAU / E_("PAS", .27), E_("PHASE", 3.0) + ph)), .5, .5), k); v = math_(m, "ADD", math_(m, "ADD", si(0., 5.), math_(m, "MULTIPLY", si(1.5, 40.), .5)), .20)
    v = math_(m, "MULTIPLY", v, math_(m, "SUBTRACT", math_(m, "MULTIPLY", ga(q[1], .55, .38), 1.12), .12, clamp_=True)); e = N_(m, "ShaderNodeEmission", {0: (1., .66, .33)}); m.node_tree.links.new(math_(m, "MULTIPLY", v, E_("HAUTE", 2.7)), e.inputs[1]); m.node_tree.links.new(e.outputs[0], out); m.cycles.emission_sampling = "NONE"; o = reflet_seul(mesh("lueur_haute", [(-2., -.5, 0), (2., -.5, 0), (2., .5, 0), (-2., .5, 0)], [(0, 1, 2, 3)], m)); viser(o, (0, -2.6, .80), (0, 0, -.08)); return o
abat_jour()
RF, K_RF = fenetre("eclat_vitre", BLANC, 0., .62, .90, 2, 3, .05); viser(RF, (0, -3, .3), (0, 0, 0)); RF.rotation_mode = "XYZ"      # son reflet, qui court sur les vitres
RG, K_RG = fenetre("eclat_vitre_gauche", BLANC, 0., .9, 1.1, 5, 6, .026, .012); viser(RG, (-2.3, -1.05, -.10), (0, 0, -.07))                # et dans notre porte pendant qu'elle se ferme
FA = bpy.data.lights.new("faisceau", "SPOT"); FA.color, FA.shadow_soft_size, FA.spot_size, FA.spot_blend = BLANC, .010, math.radians(30), .6; FAO = link(bpy.data.objects.new("faisceau", FA)); FAO.rotation_mode = "XYZ"; FAO.visible_glossy = False
CR = Bois(1); [CR.piece((.022, .02, .9), (x, -1.45, .10), 2, .002, 1) for x in (-.62, -.25, .12, .49)]; [CR.piece((1.3, .02, .020), (-.06, -1.45, z), 0, .002, 1) for z in (-.20, .10, .40)]; CR = CR.objet("petits_bois", NOIR)      # les petits bois de la fenêtre dessinent leur ombre dans l'éclat
for k in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"): setattr(CR, "visible_" + k, False)
lampe.data.use_shadow = lune.data.use_shadow = True
def lueur():
    """la lentille de A10, vue dans la vitre"""
    m, out = nu("lueur_ronde"); c = N_(m, "ShaderNodeTexImage", {"Vector": uvco(m)}); c.image = bpy.data.images.load(f_("a09_lueur.png")); c.image.colorspace_settings.name = "Non-Color"; c.extension = "CLIP"; pr = N_(m, "ShaderNodeValue").outputs[0]; pr.default_value = 0.; e = N_(m, "ShaderNodeEmission", {0: c.outputs[0], 1: pr}); s_ = N_(m, "ShaderNodeAddShader", {0: e.outputs[0], 1: N_(m, "ShaderNodeBsdfTransparent").outputs[0]}); m.node_tree.links.new(s_.outputs[0], out); m.cycles.emission_sampling = "NONE"      # la lueur s'ajoute : hors du halo, le carré est transparent (opaque, il cachait à notre plaque et à son cadre les panneaux qui les éclairent)
    o = mesh("lueur_ronde", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m); o.data.uv_layers.new(name="uv").data.foreach_set("uv", np.array([[0, 0], [1, 0], [1, 1], [0, 1]], np.float32).ravel()); return reflet_seul(o), pr
LU, K_LU = lueur(); LU.rotation_mode = "XYZ"
def lien(o, recoit, nom, sauf=False):
    """le panneau o n'est vu que par ces objets (ou par tous, sauf ceux-là)"""
    c = bpy.data.collections.new(nom); [c.objects.link(x) for x in recoit]; o.light_linking.receiver_collection = c
    if sauf: [setattr(q.light_linking, "link_state", "EXCLUDE") for q in c.collection_objects]
    return o
# la lampe vue par les plaques : au-dessus de notre casier (là où notre plaque regarde), pas au-dessus des deux voisines de gauche, qui prenaient toute la lumière
RJ = reflet_seul(mesh("reflet_lampe_jetons", [(.10 * math.cos(a), .10 * math.sin(a), 0) for a in np.linspace(0, TAU, 33)[:-1]], [tuple(range(32))], emission("reflet_lampe_jetons", CHAUD, E_("RJETON", 6.5), False)[0])); viser(RJ, (E_("RJX", .03), -.68, .125), (0, 0, -.07))
lien(RL, JTS, "tout_sauf_jetons", True); lien(RJ, JTS, "jetons")
lien(LU, [o for o in NP.children if o.name.startswith("vitre")], "notre_vitre")
def reflets_cadres():
    """derrière la caméra, des bandes claires aux bords doux, que seuls les cadres et les loquets voient : le laiton poli passe du sombre au clair le long de chaque porte, chaude à gauche, bleu nuit à droite"""
    m, out = nu("reflets_cadres"); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Generated"]}).outputs; x = math_(m, "MULTIPLY_ADD", q[0], -1., 1.); x = math_(m, "MULTIPLY_ADD", q[1], .11, x); v = None
    for c, l, k in ((.115, .030, .75), (.255, .016, .45), (.375, .036, 1.), (.535, .020, .60), (.655, .034, .95), (.790, .018, .45), (.915, .034, .70)): g = math_(m, "MULTIPLY", math_(m, "EXPONENT", math_(m, "MULTIPLY", math_(m, "POWER", math_(m, "DIVIDE", math_(m, "SUBTRACT", x, c), l), 2.), -1.)), k); v = g if v is None else math_(m, "ADD", v, g)
    v = math_(m, "MULTIPLY", math_(m, "ADD", v, .035), remap(m, q[1], .02, .62, .55, 1.)); e = N_(m, "ShaderNodeEmission", {0: mixc(m, remap(m, x, .70, 1.), (1., .80, .55), (.50, .68, 1.))}); m.node_tree.links.new(math_(m, "MULTIPLY", v, E_("CADRES", 1.5)), e.inputs[1]); m.node_tree.links.new(e.outputs[0], out); m.cycles.emission_sampling = "NONE"
    o = reflet_seul(mesh("reflets_cadres", [(-1.8, -.9, 0), (1.8, -.9, 0), (1.8, .9, 0), (-1.8, .9, 0)], [(0, 1, 2, 3)], m)); viser(o, (0, -2.0, -.06), (0, 0, -.06)); return o
def reflet_titre():
    """au-dessus de la caméra, un grand panneau très doux que seul notre jeton voit : il reste le plus lisible du mur, clair à gauche, plus sourd à droite"""
    m, out = nu("reflet_titre"); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Generated"]}).outputs; x = math_(m, "MULTIPLY_ADD", q[0], -1., 1.)
    v = math_(m, "MULTIPLY", remap(m, x, .30, .85, 1., .50), math_(m, "MULTIPLY", remap(m, q[1], .0, .30), remap(m, q[1], 1., .70))); e = N_(m, "ShaderNodeEmission", {0: (1., .80, .56)}); m.node_tree.links.new(math_(m, "MULTIPLY", v, E_("TITRE", 2.0)), e.inputs[1]); m.node_tree.links.new(e.outputs[0], out); m.cycles.emission_sampling = "NONE"
    o = reflet_seul(mesh("reflet_titre", [(-1.1, -.6, 0), (1.1, -.6, 0), (1.1, .6, 0), (-1.1, .6, 0)], [(0, 1, 2, 3)], m)); viser(o, (.10, -2.6, .65), (0, 0, -.07)); return o
lien(reflet_titre(), [NT], "notre_jeton")
lien(reflets_cadres(), [o for o in bpy.data.objects if o.type == "MESH" and any(q.material == LAIT for q in o.material_slots)], "laitons")

# ================================================================ mouvement
C = camera(50, E_("OUV", 4.5)); ZC = (zh(0) + zb(0)) / 2
def porte(t):
    """ouverture de notre porte (degrés) : elle se referme en douceur et touche à 43,99"""
    u = clamp((t - 43.36) / .63); s = u * u * (3 - 2 * u); a = 108. * (1 - s) + 1.6 * math.sin(t * 2.1) * (1 - s); return a + (.7 * math.exp(-(t - 43.99) / .05) * abs(math.sin((t - 43.99) * 34)) if t > 43.99 else 0.)
def loquet(t):
    """angle du loquet au-dessus de l'horizontale (degrés) : il bascule et tombe à 44,15"""
    if t < 44.03: return 82.
    if t < 44.15: u = (t - 44.03) / .12; return 82. * (1 - u ** 2.4)
    s = t - 44.15; return 9. * math.exp(-s / .06) * abs(math.sin(s * math.pi / .075))
def animate(f):
    t = K.temps("a09", f); u = clamp((f - 1) / 53); e = 1 - (1 - u) ** 1.9; w = lerp(E_("W0", .86), E_("W1", .62), e); d = w * 50 / 36; az, el = math.radians(lerp(-6.5, -1.0, e)), math.radians(lerp(1.5, .6, e)); ci = Vector((lerp(-.055, .0, e), 0, lerp(-.120, -.060, e)))
    aim(C, ci + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d, ci, focus=Vector((0, lerp(.010, .028, e), -.05)), shake=.16, f=f)
    NP.rotation_euler[2] = -math.radians(porte(t)); NL.rotation_euler[1] = math.radians(loquet(t)); ba = math.exp(-max(0., t - 43.99) / .35) * math.sin((t - 43.99) * 11) * (t > 43.99); NJ.rotation_euler = (-math.radians(INCL[0] + .5 * ba), math.radians(-.6 + .45 * ba), math.radians(1.2 + .8 * math.sin(t * 2.3)))
    # l'éclat : 43,8. Il entre par la fenêtre, balaie de gauche à droite ; son reflet saute d'une vitre à l'autre
    fo, fa = K.eclat(t); s_ = t - 43.80; x = clamp(.5 + .5 * math.tanh(s_ / .42) + .10 * s_); FAO.location = (lerp(-.95, .15, x), -2.7, .42); FAO.rotation_euler = (Vector((lerp(-.42, .40, x), 0, -.09)) - FAO.location).to_track_quat("-Z", "Y").to_euler(); FA.energy = E_("ECLAT", 260.) * fo
    viser(RF, (lerp(-1.9, 1.7, x), -3.0, .05), (0, 0, -.08)); q = min(1., fo * 1.6); clef(K_RF, E_("REFLET", 4.6) * max(q, .55 * math.exp(-max(0., t - 42.75) / .16)), f); clef(K_RG, E_("REFLETG", 2.6) * q, f)
    if t < 43.05: viser(RF, (lerp(-1.3, -.3, clamp((t - 42.75) / .3)), -3.0, .05), (0, 0, -.08))      # queue de l'éclat faible de A08 : le reflet vient du cadran
    # la lueur ronde : son image grandit dans notre vitre, au-dessus du mot, là où sera l'œil de la lentille de A10 (x 53 %, y 44 % de l'image)  ; son halo ne voile pas le mot
    g = clamp((t - 44.36) / .64); co = C.location; D_ = .10; P = Vector((lerp(.026, .020, g ** 2), 0, ZC + lerp(.032, .027, g ** 2))); q = co + (P - co) * ((-co.y + D_) / -co.y); R = lerp(.004, .046, g ** 1.4) * (-co.y + D_) / -co.y; LU.location = (q.x, -q.y, q.z); LU.scale = (R, R, R); LU.rotation_euler = (math.radians(-90), 0, 0); clef(K_LU, E_("LUEUR", 58.) * smooth(g * 2.2) * (1 + .5 * g), f)
if __name__ == "__main__": run("bf_a09", K.images("a09"), animate, [C, NP, NL, NJ, FAO, RF, LU], blur=E_("FLOU", .5), bounces=(6, 3, 3, 2, 10))
