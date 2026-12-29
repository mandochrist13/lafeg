"""f10_cv (images 1-113, + 8 → 121) : « Une CVthèque, réservée aux membres : du stagiaire à l'ingénieur. »
La tablette appuyée contre l'étau montre l'aperçu des CV déposés ; l'ardoise dit « CVthèque » ; au fond, flou, le menuisier rabote ; sur « du stagiaire… » un jeune au sac à dos entre et se met au travail à côté de lui."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f09_commun import *
from bl_gens import personne
from f09_gens_noms import tablier, au_rabot
LAST = 121; A = atelier(outils=True); rad = math.radians; mur_outils(A)


def decale_mur(dy):
    """glisse le mur d'outils et sa peinture (dessinée d'après la position dans le monde) : tricherie de cadre"""
    m = bpy.data.materials["panneau_peint"]; nt = m.node_tree
    for n in [n for n in nt.nodes if n.type == "NEW_GEOMETRY"]:
        L = [l for l in nt.links if l.from_socket == n.outputs["Position"]]
        if not L: continue
        v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "ADD"; v.inputs[1].default_value = (0, -dy, 0); dest = [l.to_socket for l in L]
        for t in dest: nt.links.new(v.outputs[0], t)
        nt.links.new(n.outputs["Position"], v.inputs[0])
    for o in bpy.data.objects:
        if o.parent is None and (o.name.startswith(("mur_", "panneau", "rateau", "ciseau", "equerre")) or any(o == q for q in A.get("poses", []))): o.location.y += dy


decale_mur(.52)
bpy.data.objects["cross_pein_hammer"].location = (-2.62, .42, H0 + .013)

# ---------------------------------------------------------------- la tablette contre l'étau
XT, YT, INC = -2.250, -.800, 15.; RZ = rad(-90 - 3); et = bpy.data.objects["bench_vice_01"]
T = tablette(ECRANS + "film_cv.png", None, 0., couchee=True); eteint(T)
M = Matrix.Translation((XT, YT, H0)) @ Matrix.Rotation(RZ, 4, "Z") @ Matrix.Translation((0, 0, .0012)) @ Matrix.Rotation(rad(-INC), 4, "X") @ Matrix.Translation((0, 0, T["H"] / 2)); T["vide"].matrix_world = M; bpy.context.view_layer.update(); C = M.translation.copy()
P_ = [et.matrix_world @ o.matrix_world @ Vector(c) for o in et.instance_collection.objects for c in o.bound_box]; print("INFO etau", [round(min(p[i] for p in P_), 3) for i in range(3)], [round(max(p[i] for p in P_), 3) for i in range(3)])
et.location = (XT + .185, YT + .055, H0); et.rotation_euler = (0, 0, rad(200))
ra = rad(-90 + 10); AR = (XT + .030, YT + .240); ar = ardoise("cvtheque", (*AR, H0), ra, 15, .135)
sciure_eclats((XT + .02, YT + .16), .38, [(XT, YT, .135), (*AR, .085), (XT - .06, YT + .1, .09), (XT - .06, YT - .1, .09), (XT + .17, YT + .085, .11)], 5, bornes=(-2.90, -2.13, -1.02, 1.2))
for i, (x, y, cap, r0, r1, tours, queue, lg) in enumerate(((-.055, .152, -76, .0180, .0115, 1.45, .080, .0170), (.060, .350, -112, .0205, .0130, 1.30, .070, .0190), (.085, .150, 95, .0150, .0100, 1.25, .060, .0140))): ruban_pose(XT + x, YT + y, cap, 60 + i, r0=r0, r1=r1, tours=tours, queue=queue, larg=lg)      # les mêmes copeaux fins que f09 : trois, pas davantage

# ---------------------------------------------------------------- au fond : le menuisier, puis le jeune
HX, HA = (1.12, .63), -math.pi / 2 - .30; h = personne("menuisier_rabot", (*HX, 0), HA, 0, "2k"); tablier(h, large=.205); au_rabot(h); treteaux((1.78, .42), rad(-8), L=1.8, l=.52)
JX, J0, J1 = 1.60, 2.25, 1.46; j = personne("jeune", (JX, J0, 0), math.pi, 0, "2k")                                            # il entre par la gauche de l'image et vient à côté du menuisier
b = Bois(58); gn = np.random.default_rng(4)                                 # une pile de planches sciées, devant leurs jambes
for i in range(17):
    for k in range(3): b.piece((.185, 2.0 + gn.uniform(-.06, .06), .030), (-.19 + k * .19 + gn.uniform(-.006, .006), gn.uniform(-.04, .04), .10 + i * .040), 1, .002)
for i in range(18):
    for y in (-.8, 0, .8): b.piece((.56, .030, .0095), (0, y, .0805 + i * .040), 0, .0006)
pi_ = b.objet("pile", A["brut"]); pi_.location = (.32, .55, 0); pi_.rotation_euler = (0, 0, rad(-4))

# ---------------------------------------------------------------- lumière
ampoule_en(A, (2.06, .93, 1.74)); A["ampoule"].data.energy = 58; A["fenetre"].data.energy = 12
PJ, PD = (bpy.data.collections.new(n_) for n_ in ("peau_sans_ampoule", "peau_lampe_douce"))      # l'ampoule passe à 40 cm du visage du jeune : sa peau, brûlée, devenait rose pâle ; elle reçoit la même lumière, trois fois moins forte
for o_ in j["vide"].instance_collection.all_objects:
    if o_.data and o_.data.name.split(".")[0] == "corps": PJ.objects.link(o_); PD.objects.link(o_)
A["ampoule"].light_linking.receiver_collection = PJ
for q_ in PJ.collection_objects: q_.light_linking.link_state = "EXCLUDE"
ad = A["ampoule"].copy(); ad.data = ad.data.copy(); ad.name = "ampoule_visage"; ad.data.energy = 58 * float(os.environ.get("PV", .30)); link(ad); ad.light_linking.receiver_collection = PD; print("INFO peau du jeune", len(PJ.objects), flush=True)
l1 = area(tuple(M @ Vector((0, -.012, 0))), tuple(M @ Vector((0, -1, 0))), .16, .45, (.95, .97, 1.), "lueur", 170, .12); l1.visible_camera = False
r1 = area((-2.96, YT + .62, 1.42), (*AR, .93), .50, .80, (1., .80, .58), "rebond", 160); r1.visible_camera = r1.visible_glossy = False      # ce que le mur de gauche renvoie de l'ampoule : la craie se lit
k1 = area((XT + 1.0, YT + .42, 1.60), (XT, YT + .15, .95), .10, 8., (1., .66, .34), "contre", 60); k1.visible_camera = False; k1.visible_glossy = False
cam = camera(40, 2.8)
P0, P1 = Vector((XT - .590, YT + .040, .985)), Vector((XT - .520, YT + .030, .978)); T0, T1 = Vector((XT, YT + .112, .9640)), Vector((XT, YT + .090, .9630))


def coup(f, T_=33., A_=.20):
    u = (f / T_) % 1.; return A_ * (smooth(u / .60) if u < .60 else 1 - smooth((u - .60) / .40))


def animate(f):
    t = .90 * smooth(clamp((f - 1) / 100)) + .10 * (f - 1) / (LAST - 1); p, q = P0.lerp(P1, t), T0.lerp(T1, t); aim(cam, p, q, focus=tuple(C), shake=.35, f=f)
    v = coup(f + 8); h["vide"].location.x = HX[0] - math.sin(HA) * v; h["vide"].location.y = HX[1] + math.cos(HA) * v
    u = clamp((f - 43) / 36); u = 1 - (1 - u) ** 1.9; pas = clamp((81 - f) / 14) * clamp((f - 39) / 6); k = smooth(clamp((f - 70) / 15)); w = math.sin(f / 24 * math.pi * 1.9); e = j["vide"]
    rz = math.pi + (math.pi / 2 - .30) * k + .05 * pas * w; q = coup(f + 3, 27., 1.) * smooth(clamp((f - 84) / 8)); av = .02 * k + .075 * q; e.location = (JX - math.sin(rz) * av, J0 + (J1 - J0) * u + math.cos(rz) * av, z0 + .016 * pas * abs(w)); e.rotation_euler = (-rad(6.5) * k - rad(5.) * q, 0, rz)      # il marche vers la droite de l'image, se tourne vers l'ouvrage, se penche et s'y met à son tour


z0 = j["vide"].location.z
run("f10_cv", LAST, animate, [cam, h["vide"], j["vide"]], bounces=(5, 3, 3, 3, 8), before=lambda d: (note_ecrans(d, {"tab": T}, LAST), note_point(d, cam, LAST)))
