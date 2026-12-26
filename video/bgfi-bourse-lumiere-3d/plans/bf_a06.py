"""Plan A06 : « L'étoile est un phare ». Le phare, sa maison, le bateau pilote. Voir bf_a06.md."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_phare import *; import bf_a06_commun as C; from bf_mer import mer
s = reset(); ENV = os.environ.get; rng = np.random.default_rng(6); BROUILLON = ENV("BROUILLON")
COUCHE = ENV("COUCHE"); BANDE = not COUCHE and not ENV("ENTIER") and bool(ENV("BANDE") or os.path.exists(os.path.join(C.DECOR, "ligne.npz")))
if not ENV("SANS_MER") and not COUCHE: mer(C.T, force=C.FORCE, vent=.6, rug=C.RUG)
P = phare(K.PHARE, pied=3.0, res="haut", temps=C.T, images=C.N, feu=C.W_FEU, fut=float(ENV("FUT", "2600"))); M = maison(C.MAISON, "haut", C.W_A, C.W_B, (C.N_A, C.N_B), C.LG, H=7.72, zc=7.02)
assert np.abs(M["P_corniche"] - C.P_A).max() < .01 and np.abs(M["P_ligne"] - C.P_B).max() < .01, (M["P_corniche"][0], C.P_A[0], M["P_ligne"][0], C.P_B[0])
# ---------------------------------------------------------------- terrain : la pointe du phare. À gauche et derrière, la mer ; à droite, la terre
COTE = np.array([(-51.6, -53.0), (-54, -46), (-49, -35), (-35, -21), (-22, -4), (-12, 11), (0, 15), (16, 14), (46, 24), (130, 60), (400, 160), (400, -140), (120, -92), (40, -64), (14, -53.0)], float)
def dist_cote(p):
    """distance signée au rivage (positive à terre)"""
    a = COTE; b = np.roll(COTE, -1, 0); d = np.full(len(p), 1e9); ins = np.zeros(len(p), bool)
    for q, r in zip(a, b): e = r - q; t = np.clip(((p - q) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(p - q - t[:, None] * e, axis=1)); c = (q[1] > p[:, 1]) != (r[1] > p[:, 1]); ins ^= c & (p[:, 0] < (r[0] - q[0]) * (p[:, 1] - q[1]) / (r[1] - q[1] + 1e-12) + q[0])
    return np.where(ins, d, -d)
def sol_z(x, y):
    p = np.stack([np.ravel(x), np.ravel(y)], -1).astype(float); d = dist_cote(p); r = np.hypot(p[:, 0], p[:, 1]); h = np.where(d > 0, np.minimum(1.2, .35 + d * .55), .35 + d * .62) + 1.8 * np.exp(-(r / 24.0) ** 2) * (d > 0) + np.clip((d - 20) * .05, 0, 3) + .10 * np.sin(p[:, 0] * .9) * np.sin(p[:, 1] * .7) * (d > 1); return np.maximum(h, -3).reshape(np.shape(x))
gx, gy = np.meshgrid(np.r_[np.arange(-64, 60, 1.6), np.geomspace(62, 400, 24)], np.r_[np.arange(-140, 60, 1.6), np.geomspace(62, 170, 12)]); nx = gx.shape[1]; V = np.stack([gx, gy, sol_z(gx, gy)], -1).reshape(-1, 3); dans = (V[:, 1] > -52.6) | (V[:, 0] > 16)
Q = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(gx.shape[0] - 1) for i in range(nx - 1)]; Q = [q for q in Q if V[list(q), 2].max() > -2.9 and dans[list(q)].all()]; mesh("terrain", V, Q, mat("terre"), True)
# quai : mur, couronnement, défenses, bollards, échelle
yq = -53.4; box("quai", (72, 5.0, 3.2), (-51.4 + 36, yq + 2.5 + .10, C.SOL - 1.6 - .06), mat("quai"), .04)
for i in range(18): box("couronne_%d" % i, (3.96, .62, .34), (-51.4 + 2 + i * 4.0, yq + .28 + rng.normal(0, .006), C.SOL - .15 + rng.normal(0, .006)), mat("quai"), .035)
for i in range(0): o = box("defense_%d" % i, (.26, .20, 1.75), (-50.2 + i * 3.2 + rng.normal(0, .03), yq - .12, .32), material("bois_quai_%d" % i, tuple(np.array((.045, .036, .028)) * rng.uniform(.7, 1.3)), .7), .03)
for i in (1, 3): b = revol("bollard_%d" % i, [(.17, 0), (.17, .05), (.105, .10), (.10, .30), (.19, .36), (.20, .42), (.15, .47), (.01, .49)], mat("sombre"), 24, 40); b.location = (-46.0 + i * 8.3, yq + .42, C.SOL)
S = [((-52.0 + 8.6 + k * .42, yq - .16, -.6), (-52.0 + 8.6 + k * .42, yq - .16, C.SOL + .75), .022) for k in (0, 1)] + [((-52.0 + 8.6, yq - .16, z), (-52.0 + 8.6 + .42, yq - .16, z), .014) for z in np.arange(-.4, 1.3, .30)]; tubes("echelle", S, mat("inox"), 6)
# enrochement : autour de la pointe à gauche, au pied du quai à droite
def semis(n, f): return np.array([f() for _ in range(n)])
def ecarte(P, r, k=.80):
    """retire les blocs trop serrés (les plus gros d'abord)"""
    o = np.argsort(-r); G = []
    for i in o:
        if all(np.linalg.norm((P[i] - P[j]) * (1, 1, .8)) > k * (r[i] + r[j]) for j in G): G.append(i)
    return P[G], r[G]
A = semis(900, lambda: (rng.uniform(-58.5, -51.0), rng.uniform(-56.5, -38), 0)); d = dist_cote(A[:, :2]); A = A[(d > -3.8) & (d < 1.2)]; A[:, 2] = np.clip(.30 + dist_cote(A[:, :2]) * .40, -1.1, .85) + rng.normal(0, .10, len(A))
B_ = semis(1500, lambda: (rng.uniform(-53, 14), yq - abs(rng.normal(0, 1.25)) - .10, 0)); B_[:, 2] = .52 - (yq - B_[:, 1]) * .50 + rng.normal(0, .12, len(B_)) - .22 * (np.sin(B_[:, 0] * .55 + 1) + np.sin(B_[:, 0] * .21 + 2.4)); PT = np.concatenate([A, B_]); TA = np.clip(rng.lognormal(-.72, .42, len(PT)), .20, 1.15); PT, TA = ecarte(PT, TA); print("INFO rochers", len(PT)); rocs("rocs", PT, TA, 3)
# ---------------------------------------------------------------- végétation de la côte (plan n10b)
if not ENV("SANS_VERT"):
    import n10b_arbres as A_
    def pose(o, x, y, rz, e=1.0, dz=0.0): link(o); o.location = (x, y, float(sol_z(np.array([x]), np.array([y]))[0]) + dz); o.rotation_euler[2] = rz; o.scale = (e,) * 3; return o
    CO = [A_.palmier("coco%d" % i, 60 + i, h, n, lg, pe) for i, (h, n, lg, pe) in enumerate([(12.4, 27, (4.3, 5.2), (-1.0, -1.3)), (9.2, 25, (4.0, 4.9), (1.2, -.6)), (13.2, 28, (4.4, 5.3), (-1.8, -.4)), (7.6, 24, (3.8, 4.6), (.8, .5))])]
    for i, (k, x, y, r) in enumerate(((0, -6.2, -37.5, .3), (1, -3.4, -33.0, 1.9), (2, .6, -40.5, 4.0), (3, -9.0, -34.0, 2.6), (1, 7.0, -30.0, .8), (0, 13.0, -38.0, 5.2), (3, 4.6, -36.5, 1.2))): o = CO[k] if CO[k].name not in bpy.context.scene.objects else bpy.data.objects.new("coco_bis%d" % i, CO[k].data); pose(o, x, y, r, 1.0 if i < 4 else .92)
    BU = [A_.arbre("buis%d" % i, 40 + i, 1.5, 2.6, p_, fin=.5, nl=9, nt=18, tr=.42, nf=46, s=.085) for i, p_ in enumerate(("sombre", "okoume", "clair", "bleu"))]; q = []
    for _ in range(90):
        x, y = rng.uniform(-16, 26), rng.uniform(-46, -22)
        if x < -3.6 and y < -39.5: continue                                                      # la maison et son aile
        q.append((x, y, float(sol_z(np.array([x]), np.array([y]))[0]) - .35))
    AR = [A_.arbre("arb%d" % i, 20 + i, r_, h_, p_, fin=.55, **k_) for i, (r_, h_, p_, k_) in enumerate(((4.2, 13.0, "sombre", dict(nl=26, plat=.8)), (3.6, 11.4, "okoume", dict(nl=22, plat=.75)), (4.6, 12.4, "clair", dict(nl=22, ouvert=.6, plat=.6))))]
    for i, (k, x, y, r, e_) in enumerate(((2, 9.0, -27.0, 1.0, 1.05), (0, 17.0, -31.0, 2.2, 1.0))): o = AR[k] if AR[k].name not in bpy.context.scene.objects else bpy.data.objects.new("arb_bis%d" % i, AR[k].data); pose(o, x, y, r, e_)
    PB = [A_.arbre("bas%d" % i, 80 + i, .55, .62, p_, fin=.6, nl=7, nt=16, tr=.42, nf=30, s=.050) for i, p_ in enumerate(("clair", "gris", "okoume"))]; zz = []
    for x in np.arange(C.MAISON[0] + 1.2, C.MAISON[0] + C.LG - .8, .72):
        if rng.random() < .80: zz.append((x + rng.normal(0, .14), C.MAISON[1] - .55 + rng.normal(0, .10), C.SOL - .10))
    zz = np.array(zz); scatter("massif", PB, zz, rng.uniform(0, 6.28, len(zz)), rng.uniform(.62, 1.04, len(zz)))
    q = np.array(q); scatter("buissons", BU, q, rng.uniform(0, 6.28, len(q)), rng.uniform(.55, 1.35, len(q))); LI = [A_.liseron("lis%d" % i, 9 + i, 1.4, 700) for i in range(2)]; q = np.array([(x, y, z + .35) for x, y, z in A[rng.permutation(len(A))[:60]] if z > .55]); scatter("liserons", LI, q, rng.uniform(0, 6.28, len(q)), rng.uniform(.5, .9, len(q)))
# ---------------------------------------------------------------- bateau pilote
PIL = None; FIXES = [o for o in s.objects if o.name != "mer" and o.type in ("MESH", "FONT", "CURVE", "EMPTY")]
if not ENV("SANS_BATEAU") and not COUCHE:
    from bf_pilote import pilote, ecume
    PIL = pilote(); BT = PIL["racine"]; BT.scale = (C.ECH_B,) * 3; EC = ecume(C.VB / C.ECH_B, C.N, lueur=.13); EC.scale = (C.ECH_B,) * 3
# ---------------------------------------------------------------- lumière : voûte de nuit, lune basse à gauche, un peu derrière (détache la tour, le toit, les rochers), et les lampes du film
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); nt = w.node_tree; z = noeud(nt, "ShaderNodeSeparateXYZ", {0: noeud(nt, "ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]; k = M_(nt, "EXPONENT", M_(nt, "DIVIDE", M_(nt, "MAXIMUM", z, 0.0), -C.H_CIEL)); h = noeud(nt, "ShaderNodeVectorMath", {0: tuple(C.HORIZON), 3: k}, operation="SCALE").outputs[0]; nt.links.new(noeud(nt, "ShaderNodeVectorMath", {0: h, 1: tuple(C.ZENITH)}, operation="ADD").outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0; s.render.film_transparent = True
lune = sun((-.88, .14, .42), float(ENV("LUNE", "2.0")), (.58, .75, 1.0), 1.2, "lune"); lune.visible_glossy = False; clair = sun((-.80, -.42, .50), float(ENV("CLAIR", ".24")), (.58, .75, 1.0), 12.0, "clair"); clair.visible_glossy = False
ec = area((C.CAM[0] + 6, -80, 30), (-33, -49, 3.0), 26, C.W_ECLAT, tuple(K.BLANC), "eclat", 180, 14); ec.visible_glossy = False
cam = camera(C.FOC); cam.data.shift_y = C.DECENTRE; LA, LB = M["corniche"], M["ligne"]; LAN = bpy.data.objects["feu_lanterne"]
def animate(f):
    t = C.T(f); e = math.radians(C.bascule(t)); cam.location = tuple(C.CAM); cam.rotation_quaternion = Quaternion((1, 0, 0), math.radians(90) + e); a, b = C.lampes(t); g, c = C.feu(t); P["feu"].data.energy = C.W_FEU * g; LAN.data.energy = C.W_FEU * .035 * g; ec.data.energy = C.W_ECLAT * c
    for l, v in zip(LA, a): l.data.energy = C.W_A * float(v)
    for l, v in zip(LB, b): l.data.energy = C.W_B * float(v)
    if PIL: x, y, cap, tg, rl, dz = C.bateau(t); BT.location = (x, y, dz); BT.rotation_euler = (rl, -tg, math.radians(90 - cap)); EC.location = (x, y, 0); EC.rotation_euler = (0, 0, math.radians(90 - cap))
LAMPES = [cam]
if COUCHE:      # une couche de lumière du décor immobile, sur la toile large (voir bf_a06_decor.sh)
    c = C.toile(); cam.data.lens, cam.data.shift_y = c["fx"] * 36, c["shift"][1]; G = {"feu": [P["feu"], LAN], "eclat": [ec], "corniche": LA, "ligne": LB}; toutes = [o for o in s.objects if o.type == "LIGHT"]; siennes = G.get(COUCHE) or [o for o in toutes if not any(o in g for g in G.values())]
    for o in toutes: o.hide_render = o not in siennes
    for o, v in [(P["feu"], C.W_FEU), (LAN, C.W_FEU * .035), (ec, C.W_ECLAT)] + [(l, C.W_A) for l in LA] + [(l, C.W_B) for l in LB]: o.data.energy = v
    if COUCHE != "nuit":
        bg.inputs[1].default_value = 0.0
        for m in bpy.data.materials:
            for n in (m.node_tree.nodes if m.node_tree else []):
                if n.type == "EMISSION": n.inputs[1].default_value = 0.0
                if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Strength"].default_value = 0.0
    eau_ = link(quads("trou_eau", [((-900, -300, 0), (900, -300, 0), (900, 900, 0), (-900, 900, 0))], material("trou", (0, 0, 0)))); eau_.is_holdout = True
    def animate(f): cam.location = tuple(C.CAM); cam.rotation_quaternion = Quaternion((1, 0, 0), math.radians(90 + C.B1))
elif BANDE:     # film : seulement l'eau et le bateau ; le décor reste visible dans les reflets
    TR = collection("decor_fixe"); s.collection.children.link(TR)
    for o in FIXES: TR.objects.link(o); [q.objects.unlink(o) for q in list(o.users_collection) if q != TR]
    def _trous(l):
        for q in l.children:
            if q.collection == TR: q.holdout = True
            _trous(q)
    _trous(s.view_layers[0].layer_collection)
    def fenetre(sc, *_):
        b = C.bande(C.T(sc.frame_current)); r = sc.render; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x = (0.0, 1.0) if b else (0.0, .004); r.border_min_y, r.border_max_y = (0.0, 1 - b[0]) if b else (0.0, .01)
    if not ENV("BORD"): bpy.app.handlers.frame_change_post.append(fenetre)
run("bf_a06_" + COUCHE if COUCHE else "bf_a06", C.N, animate, LAMPES if COUCHE else [cam, P["feu"], LAN, ec, *LA, *LB] + ([BT, EC] if PIL else []), bounces=(5, 2, 3, 3, 8))
