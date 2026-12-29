"""f11_salles (images 1-156, + 8 → 164) : « Des salles, à réserver en ligne. Le tout sans quitter l'établi. Du temps rendu au métier. »
Le téléphone dans sa cale montre la salle ; le bouton s'enfonce (image 56), l'écran baisse ; la mise au point passe derrière lui, sur le rabot qui sort un long copeau blond, à contre-jour de l'ampoule."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f09_commun import *
from bl_gens import personne
from f09_gens_noms import tablier, poing
from f11_copeau import ruban, XB, LARG
from bisect import bisect_right
LAST = 164; A = atelier(outils=True); rad = math.radians
for n, d in (("measuring_tape_01", (.0, .52, 0)), ("metal_toolbox", (-.10, .10, 0)), ("clipboard", (0, -.35, 0))): bpy.data.objects[n].location = bpy.data.objects[n].location + Vector(d)

# ---------------------------------------------------------------- la planche et la course du rabot (le long de m_, vers nous et vers la droite)
TH = rad(20); m_ = Vector((math.sin(TH), -math.cos(TH), 0)); FIN = Vector((-2.19, .24, 0)); EP = .030; ZP = H0 + EP                                        # FIN : la bouche du rabot à la dernière image
COURSE = .50; RZ = math.atan2(-m_.y, -m_.x); BELLE = 92


def avance(f):
    """chemin de la bouche le long de la planche (m) ; 0 = début de la course"""
    cles = ((-16, 0.), (14, .40), (30, .0), (36, .0), (64, .40), (82, .0), (BELLE, .0))
    if f < BELLE:
        for (a, u), (b, v) in zip(cles, cles[1:]):
            if a <= f <= b: return u + (v - u) * smooth((f - a) / (b - a))
    t = (f - BELLE) / (LAST - BELLE); q = .16; k = 1 / (1 - q / 2); return COURSE * (k * t * t / (2 * q) if t < q else k * (t - q / 2))                       # la belle passe : lente, d'un seul trait


def sorti(f):
    """longueur de copeau déjà sortie"""
    if f < 30: return max(avance(min(f, 14)), .001) + .04
    if f < 82: return max(avance(min(max(f, 36), 64)), .001)
    return max(avance(f), .001)


def bouche(f): return FIN + m_ * (avance(f) - COURSE)


# ---------------------------------------------------------------- planche brute, bande fraîchement rabotée
b = Bois(63); b.piece((.150, 1.24, EP), (0, 0, EP / 2), 1, .0010); mp = okoume("planche_brute", True); p = principled(mp); src = p.inputs["Base Color"].links[0].from_socket; o = objco(mp); q = N_(mp, "ShaderNodeSeparateXYZ", {0: o}).outputs; haut = math_(mp, "GREATER_THAN", q[2], EP - .0007)
front = N_(mp, "ShaderNodeValue").outputs[0]; deja = math_(mp, "LESS_THAN", q[0], -.0212); ici = math_(mp, "MULTIPLY", math_(mp, "LESS_THAN", math_(mp, "ABSOLUTE", q[0]), .0200), math_(mp, "GREATER_THAN", q[1], front)); frais = math_(mp, "MULTIPLY", math_(mp, "MAXIMUM", deja, ici), haut)
sale = noise(mp, etire(mp, o, (30, 2.2, 30)), 1., 5, .62); scie = noise(mp, etire(mp, o, (6, 210, 6)), 1., 3, .6); arc = noise(mp, etire(mp, o, (3, 46, 3)), 1., 2, .5); brute = mixc(mp, remap(mp, sale, .32, .70), (.30, .185, .110), (.47, .30, .185)); brute = mixc(mp, .45, brute, src); brute = mixc(mp, math_(mp, "MULTIPLY", remap(mp, scie, .52, .70), .35), brute, (.20, .125, .075)); net = mixc(mp, .45, src, (.80, .56, .34)); wire(mp, mixc(mp, frais, brute, net), "Base Color"); wire(mp, math_(mp, "MULTIPLY_ADD", frais, -.42, .86), "Roughness"); wire(mp, bump(mp, math_(mp, "MULTIPLY", math_(mp, "ADD", scie, arc), math_(mp, "SUBTRACT", 1., frais)), .0011, .9), "Normal")
P = b.objet("planche", mp); P.rotation_euler = (0, 0, TH); C0 = FIN - m_ * .26; P.location = (C0.x, C0.y, H0 + .0004); P0_ = P.location.copy(); Rp = Matrix.Rotation(-TH, 3, "Z")

# ---------------------------------------------------------------- le rabot et son copeau
rab = link(next(o for o in ph_model("hand_plane_no4").values() if o.type == "MESH")); rab.rotation_mode = "XYZ"; rab.rotation_euler = (0, 0, RZ); BL = Matrix.Rotation(RZ, 3, "Z") @ Vector((XB, 0, 0))
mc = mat_copeau("copeau_blond"); pc = principled(mc); c0 = pc.inputs["Base Color"].links[0].from_socket; uv = uvco(mc); veine = noise(mc, etire(mc, uv, (5, 420, 1)), 1., 4, .6); larges = noise(mc, etire(mc, uv, (14, 60, 1)), 1., 3, .5)
blond = mixc(mc, .55, c0, (.86, .60, .31)); blond = mixc(mc, math_(mc, "MULTIPLY", remap(mc, veine, .46, .68), .55), blond, (.55, .30, .13)); blond = mixc(mc, math_(mc, "MULTIPLY", remap(mc, larges, .50, .72), .30), blond, (.95, .74, .44)); wire(mc, blond, "Base Color"); wire(mc, bump(mc, veine, .0004, .5), "Normal"); t_ = next(n for n in mc.node_tree.nodes if n.type == "BSDF_TRANSLUCENT"); mc.node_tree.links.new(blond, t_.inputs[0]); next(n for n in mc.node_tree.nodes if n.type == "MIX_SHADER").inputs[0].default_value = .56
n_, k_ = 700, 11; V0, ma, va = ruban(.2, COURSE + .02, n_, k_); U = np.stack(np.broadcast_arrays(ma[:, None], va[None] * LARG + .3), -1).reshape(-1, 2)
cop = Vif("copeau_vif", V0, grille(n_, k_, False), mc, lambda f: ruban(sorti(f), COURSE + .02, n_, k_)[0], U, {"bord": 0., "bout": 0., "al": .55}); cop.o.rotation_euler = (0, 0, RZ)
for pl in cop.o.data.polygons: pl.use_smooth = True

# ---------------------------------------------------------------- le menuisier : sa main sur la poignée, son tablier ; coupé par le cadre
HA = rad(172); h = personne("menuisier_pousse", (0, 0, 0), HA, 0, "2k", teinte=(.40, .41, .44)); tab = tablier(h, (.120, .062, .030), large=.315); g = Vector([float(x) for x in poing(h)]); G = Matrix.Rotation(HA + math.pi, 3, "Z") @ g; prise = Matrix.Rotation(RZ, 3, "Z") @ Vector((.125, 0, .095))

# ---------------------------------------------------------------- téléphone, cale, ardoise, copeaux
X, Y = -2.590, -.10; RT = rad(4); T = telephone(ECRANS + "film_salles.png", None, 0.); c = cale(); M = pose_tel(T, c, X, Y, RT); C = M.translation
ra = rad(-7); AR = (X - .120, Y + .070); chute(AR[0], AR[1] + .012, H0, ra); ar = ardoise("salles", (*AR, H0 + .028), ra, 13, .135)
sciure_eclats((-2.42, .12), .46, [(X, Y, .058), (*AR, .085), (X - .05, Y + .05, .05)] + [tuple((FIN - m_ * d)[:2]) + (.092,) for d in (-.30, -.2, -.1, 0, .1, .2, .3, .4, .5, .6)], 5, bornes=(-2.90, -2.13, -.40, 1.2))
for i, (x, y, cap, r0, r1, tours, queue, lg) in enumerate(((-2.470, -.040, 205, .0215, .0130, 1.40, .080, .0190), (-2.385, .078, 165, .0190, .0120, 1.25, .070, .0170), (-2.505, .150, 30, .0200, .0125, 1.45, .070, .0180), (-2.425, .255, 190, .0205, .0125, 1.30, .085, .0190), (-2.330, -.100, 150, .0190, .0120, 1.35, .075, .0170), (-2.262, -.005, 35, .0165, .0105, 1.20, .065, .0150), (-2.335, .162, -15, .0180, .0115, 1.45, .080, .0165), (-2.400, .430, 40, .0210, .0130, 1.30, .070, .0190), (-2.540, .360, 170, .0195, .0125, 1.25, .070, .0180))): ruban_pose(x, y, cap, 20 + i, r0=r0, r1=r1, tours=tours, queue=queue, larg=lg)      # les copeaux des passes d'avant : peu nombreux, fins
b = Bois(57); gn = np.random.default_rng(12)                               # quelques planches debout contre le mur du fond, à droite
for i in range(6): w, ht, a = gn.uniform(.13, .22), gn.uniform(1.7, 2.3), rad(gn.uniform(6, 9)); b.piece((w, .027, ht), (-.05 + i * .24 + gn.uniform(-.03, .03), FOND - .05 - math.sin(a) * ht / 2, math.cos(a) * ht / 2 + .002), 2, .002, 2, np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]))
b.objet("planches_fond", A["brut"])

# ---------------------------------------------------------------- lumière
ampoule_en(A, (-1.02, 1.12, 1.170)); A["ampoule"].data.energy = 42; A["fenetre"].data.energy = 14
l1 = area(tuple(M @ Vector((0, -.012, 0))), tuple(M @ Vector((0, -1, 0))), .06, .30, (.93, .97, 1.), "lueur", 170, .13); l1.visible_camera = False
E_ = lambda n, d: float(os.environ.get(n, d))
k1 = area((E_("KX", -1.62), E_("KY", .98), E_("KZ", 1.42)), (-2.20, .27, .985), .09, E_("KW", 4.8), (1., .68, .37), "contre", 60); k1.visible_camera = False; k1.visible_glossy = False      # la direction de l'ampoule, plus près, presque derrière le copeau : la lumière le traverse
dr = link(quads("drapeau", [[(-1.86, .400, .85), (-1.86, 1.45, .85), (-1.86, 1.45, 2.0), (-1.86, .400, 2.0)]], material("noir_drapeau", (.01, .01, .01), .9)))                                                # drapeau de chef opérateur : l'homme reste dans l'ombre
for a in ("camera", "diffuse", "glossy", "transmission"): setattr(dr, "visible_" + a, False)
KH = bpy.data.collections.new("sans_ampoule")                              # l'homme ne reçoit pas l'ampoule en direct : une masse sombre devant le mur éclairé
for o_ in list(bpy.data.objects):
    r_ = o_
    while r_.parent: r_ = r_.parent
    if r_ == h["vide"] and (o_.type == "MESH" or o_.instance_collection): KH.objects.link(o_)
    if r_ == h["vide"] and o_.instance_collection:
        for i_ in o_.instance_collection.all_objects:
            if i_.name not in KH.objects: KH.objects.link(i_)
A["ampoule"].light_linking.receiver_collection = KH
for q_ in KH.collection_objects: q_.light_linking.link_state = "EXCLUDE"
k1.light_linking.receiver_collection = KH                                    # ni la lampe d'appoint…
SD = bpy.data.collections.new("sans_ombre")                                  # … que ni le drapeau ni l'homme n'arrêtent : le copeau reste à contre-jour toute la passe
for o_ in [dr] + list(KH.objects): SD.objects.link(o_)
for l_ in (k1, A["ampoule"]): l_.light_linking.blocker_collection = SD
for q_ in SD.collection_objects: q_.light_linking.link_state = "EXCLUDE"
print("INFO sans ampoule", len(KH.objects), flush=True)
cam = camera(50, 2.8)
CA = ((1, (X - .025, -.640, 1.006), (X + .0156, -.10, .9605)), (58, (X - .022, -.572, 1.000), (X + .0185, -.10, .9445)), (76, (X - .024, -.562, 1.000), (X + .036, -.06, .9450)), (128, (-2.670, -.470, 1.000), (-2.2637, .3106, .9660)), (164, (-2.676, -.392, 1.000), (-2.180, .260, .9720)))


def cam_en(f):
    """points de passage lissés (Hermite monotone, sans à-coup)"""
    F = [k[0] for k in CA]; Q = np.array([k[1] + k[2] for k in CA]); d = np.diff(Q, axis=0) / np.diff(F)[:, None]; t = np.zeros_like(Q); t[1:-1] = np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / (d[1:] + d[:-1] + 1e-12), 0); t[0] = d[0]; t[-1] = d[-1]; i = min(max(bisect_right(F, f) - 1, 0), len(F) - 2); L = F[i + 1] - F[i]; u = (f - F[i]) / L
    r = (1 + 2 * u) * (1 - u) ** 2 * Q[i] + u * (1 - u) ** 2 * L * t[i] + u * u * (3 - 2 * u) * Q[i + 1] + u * u * (u - 1) * L * t[i + 1]; return Vector(r[:3]), Vector(r[3:])


def animate(f):
    B = bouche(f); o_ = Vector((B.x - BL.x, B.y - BL.y, ZP + .0036)); lev = .006 * (0 if f >= BELLE else max(0., math.sin(math.pi * clamp((f - 14) / 16))) + max(0., math.sin(math.pi * clamp((f - 64) / 18)))); rab.location = o_ + Vector((0, 0, lev)); cop.o.location = (rab.location.x, rab.location.y, rab.location.z + .0006)
    v = o_ + prise - G; h["vide"].location = (v.x, v.y, v.z + lev); dr.location = B - FIN
    y = (Rp @ (Vector((B.x, B.y, 0)) - Vector((P0_.x, P0_.y, 0)))).y; cle(front, y + .002, f)
    p_, q_ = cam_en(f); z1 = Vector((B.x, B.y, 1.0)); k = smooth(clamp((f - 104) / 20)); a = 1 / max((C - p_).length, .01); e = 1 / (z1 - p_).length; foc = p_ + (q_ - p_).normalized() / (a + (e - a) * k); aim(cam, p_, q_, focus=tuple(foc), shake=.35, f=f)
    cam.data.dof.aperture_fstop = 2.8 - .8 * smooth(clamp((f - 84) / 34)); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


vivre()
run("f11_salles", LAST, animate, [cam, rab, cop.o, h["vide"], dr], bounces=(6, 3, 3, 3, 8), before=lambda d: (note_ecrans(d, {"tel": T}, LAST), note_point(d, cam, LAST)))
