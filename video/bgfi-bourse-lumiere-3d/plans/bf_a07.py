"""Plan A07 : « La plaque ». À bord du bateau pilote : la plaque de laiton « Agréée par la COSUMAF / depuis 2006 » vissée à la cloison, notre fanal qui se balance, le pare-brise ; la passe (bf_a07_fond.py) est posée derrière la vitre par la finition. Voir bf_a07.md.
Repère du bord (mètres) : voir bf_a07_commun.py. SANS=numero enlève la petite plaque du numéro."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_objets import *; import bf_commun as K, bf_a07_commun as C, bf_fanal as Fa
s = reset(); ENV = os.environ.get; SANS = ENV("SANS", "").split(","); VEUT = lambda q: q not in SANS; reel = lambda k, d: float(ENV(k, d)); g = np.random.default_rng(6)
prise = piece_reflets("cabin", 200., reel("PIECE", ".05"), .55, (K.NUIT, .05), (1.0, .92, .84)); s.render.film_transparent = True
YB = C.YB


# ---------------------------------------------------------------- matières
def peinture():
    """bois peint au pinceau, bleu de nuit satiné, tenu propre : passes du pinceau, fil du bois qui se devine, quelques éclats aux arêtes, traces de main"""
    b = np.array(K.BLEU_LOGO); m = material("peinture", tuple(b * .5), .36, 0., Coat_Weight=.35, Coat_Roughness=.24, Specular_IOR_Level=.45); po = monde_(m); a, f = noise(m, po, 5.5, 5, .6), noise(m, po, 46, 4, .6); pin = noise(m, po, 1., 4, .62, .25, scl=(7, 60, 330)); fil = noise(m, po, 1., 3, .55, .6, scl=(3.2, 40, 70))
    c = mixc(m, remap(m, a, .34, .70), tuple(b * (1.6, .40, .62)), tuple(b * (.95, .27, .46))); c = mixc(m, math_(m, "MULTIPLY", remap(m, pin, .45, .75), .22), c, tuple(b * (2.4, .54, .95))); c = mixc(m, math_(m, "MULTIPLY", remap(m, f, .60, .76), .20), c, (.05, .045, .040)); ec = remap(m, noise(m, po, 190, 3, .6), .715, .735); zone = remap(m, noise(m, po, 7, 3), .56, .66); c = mixc(m, math_(m, "MULTIPLY", ec, zone), c, (.36, .35, .31)); wire(m, c, "Base Color")
    q = N_(m, "ShaderNodeSeparateXYZ", {0: po}).outputs; uv = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", q[0], 1 / .16), 1: math_(m, "MULTIPLY", q[2], 1 / .16)}).outputs[0]; do = doigts_(m, uv, .8); ro = math_(m, "ADD", remap(m, a, .3, .7, .30, .46), math_(m, "ADD", math_(m, "MULTIPLY", do, .10), math_(m, "MULTIPLY_ADD", pin, .16, -.08)), clamp_=True); wire(m, ro, "Roughness"); wire(m, math_(m, "ADD", remap(m, f, .3, .7, .16, .32), math_(m, "MULTIPLY", do, .14)), "Coat Roughness")
    n = bump(m, pin, .00026, .55); n = bump(m, fil, .00050, .30, n); n = bump(m, math_(m, "MULTIPLY", ec, zone), -.00018, .8, n); wire(m, bump(m, a, .0040, .12, n), "Normal"); wire(m, bump(m, pin, .00022, .5, bump(m, a, .0036, .12)), "Coat Normal"); return m
OK = bois_("okoume_verni", "okoume_veneer", .9, (.46, .240, .098), (.08, .42), .95, .25, .7, .45); PE = peinture(); CAOU = material("caoutchouc", (.014, .014, .015), .62); LV = Fa.laiton("laiton_vis", True)


# ---------------------------------------------------------------- la cloison, le bandeau d'okoumé, le pare-brise
def menuiserie():
    box("cloison", (2.8, .022, .95), (0, YB + .011, -.0235 - .475), PE, .0012, 2); box("couvre_joint", (.034, .0070, .93), (.474, YB - .0034, -.505), PE, .0026, 3); b = Bois(11)
    b.piece((2.9, .058, .0225), (0, YB - .0185, -.0318), 0, .0085, 5); b.piece((2.9, .47, .020), (0, YB + .245, -.0312), 0, .003, 3); appui = b.objet("okoume_appui", OK); b.V, b.N, b.U, b.F, b.B, b.E, b.A, b.n = [], [], [], [], [], [], [], 0                                                     # nez arrondi, tablette : un objet à part, seul à recevoir la lueur des feux du port
    for x in (-.2670, .5060): b.piece((.047, .064, 1.30), (x, 1.992, .628), 2, .0065, 4)
    b.piece((2.9, .072, .11), (0, 1.99, .800), 0, .006, 4); b.objet("okoume", OK); box("joint_vitre", (2.9, .014, .0085), (0, 1.984, -.0185), CAOU, .003, 3)
    for x in (-.2670, .5060):
        for d in (-1, 1): box("joint_montant", (.0055, .012, 1.2), (x + d * .0250, 1.984, .59), CAOU, .002, 2)
    pv = Fa.Piece()
    for i, z in enumerate((-.098, -.222, -.346)): Fa.boule(pv, (.474, YB - .0068, z), .0046, 18, 8, .5, .1, (1, .42, 1))
    link(bpy.data.objects.new("vis_joint", pv.maille("vis_joint", LV))); return appui
def traces(m):
    """sel séché en taches, arcs laissés par l'essuie-glace → (gras, poussière)"""
    q = N_(m, "ShaderNodeSeparateXYZ", {0: monde_(m)}).outputs; x, z = math_(m, "SUBTRACT", q[0], .12), math_(m, "ADD", q[2], .22); r, a = math_(m, "SQRT", math_(m, "ADD", math_(m, "MULTIPLY", x, x), math_(m, "MULTIPLY", z, z))), math_(m, "ARCTAN2", x, z); v = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", r, 1.), 1: math_(m, "MULTIPLY", a, .05)}).outputs[0]; arc = remap(m, noise(m, v, 1., 4, .65, 0., scl=(150, 30, 1)), .50, .78); po = monde_(m); sel = math_(m, "MULTIPLY", remap(m, noise(m, po, 210, 3, .6), .60, .74), remap(m, noise(m, po, 8, 4, .6), .42, .66)); return math_(m, "ADD", math_(m, "MULTIPLY", arc, .6), remap(m, noise(m, po, 5, 4), .45, .75, 0., .35)), math_(m, "ADD", math_(m, "MULTIPLY", sel, .22), math_(m, "MULTIPLY", arc, .035))
def vitres():
    m = verre_mince("pare_brise", traces, voile=reel("VOILE", ".5"), refl=1.7)
    for x0, x1 in ((-1.3, -.29), (-.244, .483), (.529, 1.35)): v = mesh("vitre", [(x0, 1.990, -.024), (x1, 1.990, -.024), (x1, 1.990, .76), (x0, 1.990, .76)], [(0, 1, 2, 3)], m); v.visible_shadow = False
    no = material("essuie", (.012, .012, .013), .45); tige("bras", [(430, 2035, -60), (448, 2032, 90), (470, 2024, 420)], 3.6, no); tige("raclette", [(462, 2014, -5), (468, 2012, 200), (474, 2012, 560)], 2.6, no)


# ---------------------------------------------------------------- les plaques gravées
def image16(nom): i = bpy.data.images.load(BF + "/" + nom, check_existing=True); i.colorspace_settings.name = "Non-Color"; return i
def plaque(nom, cle, L, H, E, x, z, vis, rv, prof):
    m = material("laiton_" + nom, (.80, .53, .20), .3, 1.); q = Fa.N_(m); uv = q.uv(); h, u = (q.n("ShaderNodeTexImage", dict(image=image16("a07_%s_%s.png" % (cle, k)))) for k in "hu"); q.L(uv, h.inputs[0]); q.L(uv, u.inputs[0]); fo, cr, ta = q.n("ShaderNodeSeparateColor", _0=u.outputs[0]).outputs; ob = q.n("ShaderNodeTexCoord").outputs["Object"]; b_ = q.bruit(ob, 34, 5., .62)
    c = q.mel(q.rampe(b_, .26, .80), (.84, .580, .240), (.74, .485, .180)); c = q.mel(q.f("MULTIPLY", ta, .05), c, (.50, .30, .105)); c = q.mel(q.f("MULTIPLY", cr, .85), c, (.085, .045, .020)); c = q.mel(fo, c, (.011, .009, .008)); q.met(q.p.inputs["Base Color"], c); q.met(q.p.inputs["Metallic"], q.f("SUBTRACT", 1., q.f("MAXIMUM", fo, q.f("MULTIPLY", cr, .5)))); q.met(q.p.inputs["Roughness"], q.f("ADD", q.f("ADD", reel("RUG", ".25"), q.f("MULTIPLY", ta, .018)), q.f("ADD", q.f("MULTIPLY", cr, .2), q.f("MULTIPLY", fo, .25)))); q.p.inputs["Anisotropic"].default_value = .70; q.met(q.p.inputs["Tangent"], q.n("ShaderNodeCombineXYZ", _0=0., _1=0., _2=1.).outputs[0])      # brossage horizontal : l'éclat s'étire en hauteur
    b = q.n("ShaderNodeBump", Height=h.outputs[0], Strength=1., Distance=prof); q.L(b.outputs[0], q.p.inputs["Normal"]); pc = Fa.Piece(); C_ = []; bi, ra = .0010, .0045 if H > .05 else .0030
    for cx, cy, a0 in ((L / 2 - ra, H / 2 - ra, 0), (-L / 2 + ra, H / 2 - ra, 90), (-L / 2 + ra, -H / 2 + ra, 180), (L / 2 - ra, -H / 2 + ra, 270)): C_ += [(cx + ra * math.cos(math.radians(a0 + k * 15)), cy + ra * math.sin(math.radians(a0 + k * 15))) for k in range(7)]
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = (1, 0, 0), (0, 0, 1), (0, -1, 0); Fa.plaque(pc, C_, E, bi, M, 4); pc.U = [(U_ / (L, H)) + .5 for U_ in pc.U]; o = link(bpy.data.objects.new(nom, pc.maille(nom, m))); o.location = (x, YB + .0002, z); pv = Fa.Piece()
    for i, (sx, sz) in enumerate(vis):
        a = math.radians((38, -52, 12, 77, 25, -33)[i]); R = np.eye(4); ca, sa = math.cos(a), math.sin(a); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = (ca, 0, sa), (-sa, 0, ca), (0, -1, 0), (sx, -E + .0002, sz); n = 29; w = np.linspace(-rv, rv, n); X, Y = np.meshgrid(w, w, indexing="xy"); k = np.maximum(np.abs(X), np.abs(Y)) / np.maximum(np.hypot(X, Y), 1e-9); X, Y = X * k, Y * k; rr = np.hypot(X, Y); Z = .46 * rv * np.sqrt(np.clip(1 - (rr / rv) ** 2 * .96, 0, 1)); fe = np.abs(Y) < .13 * rv; Z = np.where(fe & (rr < rv * .97), np.minimum(Z, .10 * rv), Z); V = np.stack([X, Y, Z], -1); pv.plus(V, Fa.normales(V), np.stack([X, Y], -1), .25 + .24 * ((rr / rv) > .7).ravel(), (1.1 * fe).ravel(), R)
    v = link(bpy.data.objects.new("vis_" + nom, pv.maille("vis_" + nom, LV))); v.location = o.location; return [o, v]


# ---------------------------------------------------------------- le fanal au nœud bleu, sa chaînette
def suspendre():
    piv = link(bpy.data.objects.new("pivot", None)); piv.location = Vector(C.CROCHET); F = Fa.fanal((0, 0, 0), math.radians(14), reel("W", "4.2"), True, "haut"); F["vide"].parent = piv; za = C.Z_ANSE - C.CROCHET[2]; F["vide"].location = (0, 0, za - Fa.H_ANSE); pc = Fa.Piece(); zb = za + .0010; r = .0088
    S = [(r * math.sin(a), 0, zb + r - r * math.cos(a)) for a in np.radians(np.arange(-150, 91, 15))][::-1] + [(-.0075 * math.sin(a), 0, zb + .046 + .0075 * math.cos(a)) for a in np.radians(np.arange(-90, 166, 15))]; k = np.array(S); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]; w = np.linspace(0, t[-1], 90); P = np.stack([np.interp(w, t, k[:, i]) for i in range(3)], 1)
    for _ in range(5): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
    Fa.tube(pc, P, .0019, 14, ar=.5); z = zb + .046 + .0075 - .0019 * 2; i = 0
    while z < .02:                                                                       # maillons ovales, croisés un sur deux, jamais tout à fait d'équerre
        a = np.linspace(0, math.tau, 33); h, l = .0088, .0046; tw = math.radians(90 * (i % 2) + g.uniform(-14, 14)); x, zz = l * np.sin(a), np.cos(a) * h; Fa.tube(pc, np.stack([x * math.cos(tw), x * math.sin(tw), z + h - .0014 + zz], 1), .0014, 9, ar=.45, bouts=False); z += 2 * h - .0014 * 2.1; i += 1
    o = link(bpy.data.objects.new("chainette", pc.maille("chainette", Fa.laiton("laiton_chaine", False)))); o.parent = piv; return piv, F


APPUI = menuiserie(); vitres(); piv, F = suspendre(); PL = plaque("plaque", "plaque", C.LP, C.HP, .0045, C.XP, C.ZP, [(a, b) for a in (-.208, .208) for b in (-.0455, .0455)], .0039, .00085); PN = plaque("numero", "numero", C.LN, C.HN, .0028, C.XN, C.ZN, [(-.116, 0), (.116, 0)], .0026, .00055) if VEUT("numero") else []
# ---------------------------------------------------------------- lumières : le fanal ; la nuit par les vitres ; l'étoile qui passe derrière nous ; les feux du port, au loin
VISE = Vector((C.XP, YB, C.ZP)); met = [o for o in F["pieces"] if o.name.startswith("laiton")]; plaques = PL + PN
def lie(l, eclaire):
    c = bpy.data.collections.new(l.name + "_recoit")
    for o in eclaire: c.objects.link(o)
    l.light_linking.receiver_collection = c
nuit = area((.5, -1.7, 1.5), VISE, 1.5, reel("FROID", "16"), (.58, .75, 1.0), "nuit_arriere"); nuit.visible_glossy = False; dehors = area((.2, 3.2, .75), (0, 1.5, -.05), 2.4, reel("DEHORS", "5"), (.50, .70, 1.0), "nuit_dehors", size_y=.8)
CA = []
for n_, p_, sx, sy, e_, c_ in (("carton_chaud", (-.62, -1.0, .85), .80, .40, "40", (1., .70, .40)), ("carton_froid", (.70, -1.1, .95), .90, .35, "17", (.62, .78, 1.))): o = area(p_, VISE, sx, reel(n_.upper(), e_), c_, n_, size_y=sy); o.visible_diffuse = o.visible_transmission = False; lie(o, plaques); CA.append(o)
for n_, p_, sx, sy, e_, c_ in (("reflet_froid", (-2.0, -.4, .30), .34, 1.5, 7., (.62, .78, 1.)), ("reflet_chaud", (1.4, -.2, .15), .20, .9, 2.5, (1., .72, .42))): o = area(p_, Vector((C.CROCHET[0], C.CROCHET[1], 0)), sx, e_, c_, n_, size_y=sy); o.visible_diffuse = o.visible_transmission = False; lie(o, met)
et = area((0, -2.9, 1.05), VISE, .22, 1., tuple(K.BLANC), "etoile", size_y=.9); lie(et, [o for o in s.objects if o.type == "MESH" and o not in plaques and not o.name.startswith("vitre")]); ep = area((0, -2.9, 1.05), VISE, .16, 1., tuple(K.BLANC), "etoile_plaque", size_y=1.1); lie(ep, plaques)      # la plaque a sa propre part : une bande de lumière qui la traverse
port = area((.24, 4.2, .52), (0, 1.4, -.02), .14, reel("PORT", ".8"), (1, .02, .01), "feux_du_port", size_y=.42); lie(port, [APPUI])      # sur la tablette seulement : sur le montant et la vitre, il traçait un trait de couleur vif sans cause visible
for l in (nuit, dehors, et, ep, port, *CA): l.visible_camera = False
cam = camera(C.FOC, C.OUV, clip=(.05, 60)); cam.data.dof.focus_distance = C.MISE; W_ET, W_EP = reel("ETOILE", "110"), reel("ETOILE_P", "42"); W_CA = [l.data.energy for l in CA]; RESTE = reel("RESTE", ".28")


def animate(f):
    t = C.T(f); M = Matrix(C.camera_bord(t)["matrix"]); cam.location = M.to_translation(); cam.rotation_quaternion = M.to_quaternion(); a, b = C.balance(t); piv.rotation_euler = (b, a, 0); p = Vector(C.etoile(t)); et.location = p; et.rotation_euler = (p - VISE).to_track_quat("Z", "Y").to_euler(); et.data.energy = W_ET * C.eclat(t); ep.location, ep.rotation_euler = et.location, et.rotation_euler; ep.data.energy = W_EP * C.eclat(t)
    for l, w in zip(CA, W_CA): l.data.energy = w * (1 + RESTE * C.reste(t))
def couleurs(sc, dg=None): port.data.color = tuple(C.B.feu(C.vert(C.T(sc.frame_current)), 1.0, .7))
bpy.app.handlers.frame_change_post.append(couleurs)
if __name__ == "__main__": run("bf_a07", C.N, animate, [cam, piv, et, ep, *CA], bounces=(12, 3, 4, 10, 12))
