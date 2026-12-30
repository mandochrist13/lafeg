"""f12g_declaration : « Il en est sorti un texte : la Déclaration de Libreville. » (95 images au montage, calculé jusqu'à 99)
La table de f12c3, le même jour, vue d'en haut : la Déclaration (deux feuilles agrafées) sort de dessous le Rapport général du Gabon Economic Forum et s'arrête au centre. Mouvement, formes et caméra : f12g_declaration_commun.py ;
le texte net des pages est posé en finition (f12g_declaration_pages.py) : ici, les papiers portent leur impression adoucie. Voir f12g_declaration.md"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f12_commun import *; import f12g_declaration_commun as C
E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians; Z = C.TABLE_Z; O = Vector((C.OX, C.OY, Z)); PAP = "/tmp/claude-0/s/484716051818/scratchpad/feg26/v4/papiers/"; P_ = lambda x, y, z=0.: O + Vector((x, y, z))
R = decor_salle("jour", gens=False, chaises=False, objets=False, plantes=False, rideaux=False, lampes=False, places=[]); fonce_table(); fil_table()
R["soleil"].rotation_euler = Vector(C.SD).to_track_quat("Z", "Y").to_euler(); R["soleil"].data.energy = C.SE


# ------------------------------------------------------------------ papiers
def imprime(nom, img, teinte, rug=.60, vernis=0., grain=1.):
    """papier imprimé : fibres à peine visibles ; vernis > 0 : couverture satinée"""
    m = material(nom, teinte, rug, 0., Specular_IOR_Level=.32, Coat_Weight=vernis, Coat_Roughness=.24); po = objco(m); c = image(m, img, uvco(m), False, "EXTEND", "Cubic"); next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE").image.colorspace_settings.name = "sRGB"
    f1, f2 = noise(m, po, 620, 4, .65), noise(m, po, 95, 4, .6); k = math_(m, "ADD", remap(m, f1, .30, .70, .972, 1.012), remap(m, f2, .30, .70, -.012, .012)); c = mixc(m, 1., c, teinte, "MULTIPLY"); c = mixc(m, 1., c, N_(m, "ShaderNodeCombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY"); wire(m, c, "Base Color"); wire(m, bump(m, f1, .00003 * grain, .5, bump(m, f2, .00006 * grain, .4)), "Normal"); return m


def nappe_papier(nom, haut, mat, n=(121, 171), tour_=0., autour=(0., 0.)):
    """feuille A4 dont le dessus suit la hauteur haut(x, y) ; tour_ : tournée (degrés) autour d'un point de la page"""
    u, v = np.meshgrid(np.linspace(-.5, .5, n[0]), np.linspace(-.5, .5, n[1]), indexing="ij"); x, y = u * C.WA, v * C.HA; a = RAD(tour_); dx, dy = x - autour[0], y - autour[1]; x, y = autour[0] + math.cos(a) * dx - math.sin(a) * dy, autour[1] + math.sin(a) * dx + math.cos(a) * dy; V = np.stack([x, y, haut(x, y)], -1); N = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True); F = grille(n[0], n[1], False); W = V.reshape(-1, 3); q = F[0]
    if np.cross(W[q[1]] - W[q[0]], W[q[2]] - W[q[0]])[2] < 0: F = F[:, ::-1]
    o = npmesh(nom, W, F, mat, N.reshape(-1, 3), np.stack([u + .5, v + .5], -1).reshape(-1, 2)); return o      # sans épaisseur : un dixième de millimètre ne se voit pas, et l'épaississement automatique arrondissait les bords


BL = E_("BL", .52)      # blancheur du papier (il ne doit jamais brûler au soleil)
# ---- la Déclaration : deux feuilles et leur agrafe, portées par un vide qui glisse
DECL = vide("declaration", P_(0, 0)); m1 = imprime("papier_p1", PAP + "doux_declaration_p1.png", (BL, BL * .975, BL * .925)); m2 = imprime("papier_p2", PAP + "declaration_p2.png", (BL, BL * .975, BL * .925))
for o in (nappe_papier("page1", C.h1, m1), nappe_papier("page2", C.h2, m2, tour_=C.TOURNE2, autour=C.AGRAFE)): o.parent = DECL
ax, ay = C.AGRAFE; za = float(C.h1(np.float64(ax), np.float64(ay))) * 1e3; c45 = math.sqrt(.5); ag = [((ax * 1e3 + c45 * t), (ay * 1e3 + c45 * t), za + z) for t, z in ((-5.6, -.45), (-5.5, .10), (-5.1, .30), (-2.5, .34), (0., .33), (2.5, .34), (5.1, .30), (5.5, .10), (5.6, -.45))]; tige("agrafe", ag, .27, acier("acier_agrafe", (.60, .59, .57), (.22, .40), .05), DECL, 10)
# ---- le Rapport général du forum : bloc de pages, couverture souple satinée, dos à gauche
RAP = vide("rapport_gef", P_(C.RAPPORT[0], C.RAPPORT[1])); RAP.rotation_euler = (0, 0, RAD(C.RAPPORT[2])); mc = imprime("couverture_gef", PAP + "doux_rapport_gef.png", (E_("BC", .52), E_("BC", .52), E_("BC", .52) * .975), .36, E_("SATIN", .30), .6)
o = nappe_papier("couverture", C.hg, mc); o.parent = RAP; b = Bois(5); b.piece((C.WA - .0009, C.HA - .0009, C.EP - .0011), (0., 0, (C.EP - .0011) / 2 + .0004), 1, .0002, 1); o = b.objet("bloc_pages", tranche()); o.parent = RAP
o = box("dos_couverture", (C.WA, C.HA, .0003), (0, 0, .00022), material("couverture_dos", (.60, .60, .40), .4)); o.parent = RAP
# ------------------------------------------------------------------ à droite : le stylo, le pied d'un micro
micro_feg(P_(E_("MX", .1740), E_("MY", .1600)), RAD(E_("MR", 155.)), "micro_g", False, False); stylo(P_(E_("STX", .1500), E_("STY", .0300)), RAD(E_("STR", 28.)), "beau")


# ------------------------------------------------------------------ l'ombre d'une plante, en bas à droite (hors champ, elle ne se voit que par son ombre) : dessinée à plat sur la table, puis reculée vers le soleil
def ombre(polys, recul=1.5):
    V, F = [], []; d = np.array(C.SD) * recul
    for k, p in enumerate(polys): i = len(V); V += [tuple(np.array(P_(x, y + E_("PLY", .010))) + d * (1 + .02 * k)) for x, y in p]; F.append(tuple(range(i, len(V))))
    o = mesh("ombre_plante", V, F, material("ombre_plante", (.05, .08, .03), .8)); o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; return o
def palme(x, y, a, l, w, n=22):
    """feuille allongée, pointue, un peu courbe : racine (x, y), direction a (degrés), longueur l, largeur w"""
    t = np.linspace(0, 1, n); q = w / 2 * np.sin(np.pi * np.clip(t * .97 + .02, 0, 1) ** .72) ** .9; c, s_ = math.cos(RAD(a)), math.sin(RAD(a)); cr = .10 * l * t * t; g = [(x + c * l * u - s_ * (e + k), y + s_ * l * u + c * (e + k)) for u, e, k in zip(t, q, cr)]; return g + [(x + c * l * u - s_ * (-e + k), y + s_ * l * u + c * (-e + k)) for u, e, k in zip(t[::-1], q[::-1], cr[::-1])]
if E_("PLANTE", 1):
    G_ = [[(.045, -.30), (.062, -.110), (.100, -.062), (.170, -.046), (.260, -.040), (.360, -.020), (.56, -.02), (.56, -.30)]]
    G_ += [palme(.46, -.10, a, l, w) for a, l, w in ((172, .33, .050), (160, .31, .052), (149, .28, .048), (137, .25, .046), (184, .40, .055))]
    ombre(G_, E_("RECUL", 1.5))
cam = camera(C.FOC, E_("FST", 6.3))


def animate(f):
    x, y, a, k = C.decl(f); DECL.location = P_(x, y); DECL.rotation_euler = (0, 0, RAD(a)); DECL.scale = (1., 1., k)
    p, v = C.camera_en(f); aim(cam, P_(*p), P_(*v), lens=C.FOC, focus=P_(.0, E_("FY", .105)), shake=.05, f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
def leger(out):
    """guides du débruitage déjà propres (peu de flou) : une seule passe au lieu de trois"""
    bpy.context.scene.cycles.denoising_prefilter = "FAST"
run("f12g_declaration", C.DERNIERE, animate, [cam, DECL], blur=E_("FLOU", .5), bounces=(4, 2, 2, 1, 4), before=leger)
