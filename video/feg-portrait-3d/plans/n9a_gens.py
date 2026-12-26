"""n9a_gens.py : fabrique le public du plan n9a (à lancer une fois par plans/n9a_gens.sh) → lib/n9a/gens.npz
Corps MakeHuman, costumes et tailleurs CC0 posés avec MPFB (outil seulement), assis, avant-bras sur la table. Visages effacés : la tête est ramenée à une forme lisse.
Coiffures et couleurs : création originale. Chaque variante = un seul maillage, coupé sous la table, couleurs par sommet."""
import bpy, sys, os, math, time, numpy as np
from mathutils import Vector, Matrix, Quaternion
B3D = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); SYS = B3D + "/dl/sysassets/clothes/"; SUI = B3D + "/dl/suits01/clothes/"; OUT = B3D + "/lib/n9a"; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, B3D + "/work_human/scripts"); sys.dont_write_bytecode = True
from poselib import upd, head, rot, rotw, ik2, palm_to, hand_dir, fingers
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
ARGS = [int(x) for x in sys.argv[sys.argv.index("--") + 1].split(",")] if "--" in sys.argv else None
Q = lambda ax, d: Quaternion(Vector(ax), math.radians(d))
TABLE, BORD = .74, -.19                                                              # dessus de table et bord de table, vus de la personne (elle regarde vers -Y)
# genre, âge, muscle, poids, taille, proportions, cibles
CORPS = {
    "h1": (1, .60, .62, .60, .55, .55, {}), "h2": (1, .68, .66, .92, .50, .50, {"measure-shoulder-dist-incr": .35, "stomach-pregnant-incr": .3}), "h3": (1, .50, .55, .45, .62, .60, {}),
    "h4": (1, .76, .60, .80, .52, .50, {"measure-waist-circ-incr": .3}), "h5": (1, .56, .80, .66, .58, .60, {"measure-shoulder-dist-incr": .5}),
    "f1": (0, .55, .52, .55, .52, .55, {}), "f2": (0, .64, .55, .82, .46, .50, {"measure-hips-circ-incr": .3}), "f3": (0, .50, .52, .45, .58, .60, {}),
}
VET = {"croise": SUI + "toigo_male_double-breasted_suit", "cravate": SUI + "toigo_male_suit_3", "gris": SUI + "toigo_male_suit_tie_and_jacket", "elegant": SYS + "male_elegantsuit01", "chemise": SYS + "male_casualsuit01", "raye": SYS + "male_casualsuit03",
       "f_croise": SUI + "toigo_female_double-breasted_suit", "f_tailleur": SUI + "toigo_female_suit", "f_long": SUI + "toigo_female_suit_2", "f_blouse": SYS + "female_elegantsuit01"}
REL = {2: (14, 20, 12), 3: (20, 26, 14), 4: (24, 28, 16), 5: (27, 26, 16)}; POING = {2: (62, 70, 40), 3: (66, 74, 42), 4: (68, 74, 42), 5: (70, 72, 40)}; PLAT = {2: (6, 8, 6), 3: (8, 10, 6), 4: (9, 11, 7), 5: (10, 12, 8)}
ABD = {2: 3., 3: .8, 4: -1.5, 5: -5.}; POUCE = ((.80, .50, .30), (.93, .18, .28), (.98, .02, .18))
# bras : poignet (x vers l'extérieur, y, z au-dessus de la table), pôle du coude, paume, direction de la main, doigts
BRAS = {
    "joint": ((.055, -.350, .050), (1, .25, -.5), (-1, 0, .2), (-.75, -.62, .05), REL), "joint2": ((.060, -.365, .060), (1, .25, -.5), (-1, 0, .1), (-.75, -.60, .05), POING), "plat": ((.170, -.360, .040), (1, .3, -.4), (0, 0, -1), (-.25, -.95, -.05), PLAT), "plat2": ((.210, -.330, .042), (1, .3, -.4), (0, 0, -1), (-.45, -.88, -.05), REL),
    "croise": ((-.080, -.290, .050), (1, .1, -.3), (0, .3, -1), (-.95, -.20, 0), PLAT), "croise2": ((-.060, -.345, .075), (1, .1, -.3), (0, .3, -1), (-.95, .10, 0), PLAT), "ecrit": ((.070, -.370, .060), (1, .3, -.4), (-.3, .2, -1), (-.55, -.80, -.15), POING), "feuille": ((.150, -.390, .045), (1, .3, -.4), (0, 0, -1), (-.2, -.97, 0), PLAT),
    "menton": ((.055, -.185, .345), (.8, -.2, -1), (-.3, .9, .2), (-.25, .10, .95), POING), "joue": ((.105, -.150, .360), (.9, -.2, -1), (-.8, .5, .1), (-.15, .12, .97), REL), "dessous": ((.150, -.180, -.130), (1, .3, 0), (0, 0, -1), (-.1, -1, 0), REL),
    "bras_c": ((-.095, -.215, .330), (.9, -.05, -1), (0, 1, -.1), (-1, .14, .10), PLAT), "bras_c2": ((-.080, -.255, .275), (.9, -.05, -1), (0, 1, -.1), (-1, .10, .30), PLAT), "carnet": ((.030, -.330, .055), (1, .3, -.4), (0, .1, -1), (-.8, -.6, 0), PLAT),
}
# (corps, habit, bras gauche, bras droit, buste (avant, côté, torsion), tête (lacet, tangage, roulis), coiffure, hauteur du sommet du crâne)
V = [
    ("h1", "cravate", "joint", "joint2", (7, 1, 0), (4, 2, 0), "ras", 1.335), ("h2", "croise", "plat", "plat2", (4, -1, 2), (-6, 1, 1), "chauve", 1.340), ("h3", "gris", "croise", "croise2", (12, 0, -2), (8, -2, 0), "court", 1.315), ("h4", "elegant", "ecrit", "plat2", (10, 1, 3), (-10, 10, 0), "ras", 1.310),
    ("h5", "cravate", "plat2", "dessous", (-7, 0, 2), (10, 3, -1), "ras", 1.360), ("h1", "croise", "menton", "croise", (11, 2, -3), (-4, 1, 3), "court", 1.305), ("h3", "chemise", "plat", "ecrit", (9, -1, 2), (3, 9, 0), "ras", 1.330), ("h2", "elegant", "dessous", "dessous", (-6, 1, 0), (-12, 3, 0), "chauve", 1.345),
    ("h4", "gris", "joint", "joint2", (5, 0, -4), (14, 1, 0), "degarni", 1.330), ("h5", "raye", "croise", "croise2", (8, -2, 3), (-3, 0, -2), "court", 1.345),
    ("f1", "f_tailleur", "joint", "joint2", (6, 1, 2), (-5, 1, 2), "chignon", 1.275), ("f2", "f_croise", "plat", "carnet", (8, 0, -2), (6, 6, 0), "tresses", 1.270), ("f3", "f_long", "croise", "croise2", (10, 1, 3), (-9, -1, -2), "afro", 1.285), ("f1", "f_blouse", "croise2", "carnet", (9, -2, 2), (7, 2, 4), "carre", 1.262),
    ("f2", "f_long", "dessous", "plat2", (-4, 0, -2), (12, 2, 0), "foulard", 1.290), ("f3", "f_tailleur", "ecrit", "plat", (9, 0, 1), (-2, 8, 0), "queue", 1.270),
]
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def lire(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    ls = np.empty(len(me.polygons), np.int32); lt = ls.copy(); me.polygons.foreach_get("loop_start", ls); me.polygons.foreach_get("loop_total", lt); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); uv = np.zeros((len(li), 2), np.float32)
    if me.uv_layers: a = np.empty(len(li) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", a); uv = a.reshape(-1, 2)
    e.to_mesh_clear(); F = np.stack([li[ls], li[ls + 1], li[ls + 2], li[ls + np.minimum(lt - 1, 3)]], 1); return v.astype(np.float64), F, li, uv


def couleurs(dossier, li, uv, n):
    """couleur moyenne de la texture autour de chaque sommet"""
    L = [f for f in os.listdir(dossier) if f.endswith(".png") and not any(t in f.lower() for t in ("norm", "spec", "bump", "_ao"))]; im = bpy.data.images.load(os.path.join(dossier, sorted(L, key=len)[0])); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]; q = max(1, w // 512); a = a[:h // q * q, :w // q * q].reshape(h // q, q, w // q, q, 3).mean((1, 3)); bpy.data.images.remove(im)
    H, W = a.shape[:2]; c = lin(a[np.clip((uv[:, 1] % 1 * H).astype(int), 0, H - 1), np.clip((uv[:, 0] % 1 * W).astype(int), 0, W - 1)]); s = np.zeros((n, 3)); k = np.zeros(n); np.add.at(s, li, c); np.add.at(k, li, 1); return s / np.maximum(k, 1)[:, None]


def harm(d, L=5):
    """polynômes en (x, y, z) sur la sphère, degré ≤ L : base lisse pour refaire la forme de la tête"""
    x, y, z = d.T; return np.stack([x ** i * y ** j * z ** k for i in range(L + 1) for j in range(L + 1 - i) for k in range(L + 1 - i - j)], 1)


def boule(c, r, n=14, m=9, g=None):
    t = np.linspace(0, math.pi, m); p = np.arange(n) / n * math.tau; v = np.stack([np.sin(t)[:, None] * np.cos(p), np.sin(t)[:, None] * np.sin(p), np.broadcast_to(np.cos(t)[:, None], (m, n))], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); i, j = i.ravel(), j.ravel()
    if g is not None: v = v * (1 + .07 * np.sin(v[:, :1] * 5 + g) * np.cos(v[:, 1:2] * 6 + g))
    return v * r + c, np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n], 1)


def meche(P, R, n=7):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); a = np.cross(T, [.31, .92, .24]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); q = np.arange(n) / n * math.tau
    V_ = (P[:, None] + np.asarray(R)[:, None, None] * (np.cos(q)[None, :, None] * a[:, None] + np.sin(q)[None, :, None] * b[:, None])).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(n), indexing="ij"); i, j = i.ravel(), j.ravel(); return V_, np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], 1)


def fabriquer(i, sp):
    t0 = time.time(); corps, hab, bg, bd, buste, tete, coif, HT = sp; g = np.random.default_rng(300 + i)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
        for x in list(c):
            if x.users == 0: c.remove(x)
    ge, ag, mu, po, ta, pr, cib = CORPS[corps]
    bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict={"gender": float(ge), "age": ag, "muscle": mu, "weight": po, "proportions": pr, "height": ta, "cupsize": .45, "firmness": .6, "race": {"asian": 0., "caucasian": 0., "african": 1.}})
    for n, w in cib.items(): TargetService.load_target(bm, TargetService.target_full_path(n), weight=w, name=n)
    r = HumanService.add_builtin_rig(bm, "default"); d = VET[hab]; mh = next(f for f in os.listdir(d) if f.endswith(".mhclo")); vt = HumanService.add_mhclo_asset(d + "/" + mh, bm, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
    for o in (bm, vt):
        for m in o.modifiers:
            if m.type == "SUBSURF": m.show_viewport = m.show_render = False
    for pb in r.pose.bones: pb.rotation_mode = "QUATERNION"; pb.matrix_basis = Matrix()
    upd(); dg = bpy.context.evaluated_depsgraph_get; v0 = lire(bm, dg())[0]; H = float(v0[:, 2].max()); k = H / 1.75
    # buste et tête
    av, co, to = buste
    for b, w in (("spine05", .25), ("spine03", .4), ("spine02", .35)): rot(r, b, (1, 0, 0), av * w); rot(r, b, (0, 1, 0), co * w); rot(r, b, (0, 0, 1), to * w)
    la, tg, rr = tete; tg = tg - av * .55                                             # la tête se redresse quand le buste penche
    for b, w in (("neck01", .25), ("neck02", .15), ("neck03", .20), ("head", .40)): rot(r, b, (0, 0, 1), la * w); rot(r, b, (1, 0, 0), tg * w); rot(r, b, (0, 1, 0), rr * w)
    vb = lire(bm, dg())[0]; dz = HT - float(vb[:, 2].max()); cr = vb[vb[:, 2] > vb[:, 2].max() - .10]; dy = -float((cr[:, 1].min() + cr[:, 1].max()) / 2) * .6
    for s, nom in (("L", bg), ("R", bd)):
        q = 1 if s == "L" else -1; (x, y, z), pole, paume, dm, doigts = BRAS[nom]; rot(r, "clavicle." + s, (0, 1, 0), q * (2.0 if nom != "menton" else -5)); w = lambda a: Vector((q * a[0], a[1], a[2]))
        P = Vector((q * x, y - dy, TABLE + z - dz)); ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, P, w(pole)); palm_to(r, s, w(paume)); hand_dir(r, s, w(dm), .9); palm_to(r, s, w(paume), (0, 0, 1)); fingers(r, s, doigts, ABD, POUCE)
    VC, FC, li, uv = lire(bm, dg()); VV, FV, li2, uv2 = lire(vt, dg()); T_ = np.array([0, dy, dz]); VC += T_; VV += T_
    cv = couleurs(d, li2, uv2, len(VV)); z = VV[:, 2]; ax = np.abs(VV[:, 0]); m = (z > .80) & (z < 1.0) & (ax > .13); dom = np.median(cv[m], 0) if m.sum() > 20 else np.median(cv, 0); e = np.linalg.norm(np.sqrt(np.maximum(cv, 0)) - np.sqrt(dom), axis=1); tissu = np.exp(-(e / .17) ** 2)       # part de la veste (à reteinter)
    lum = (cv @ [.2126, .7152, .0722]) / max(1e-4, float(dom @ [.2126, .7152, .0722]))
    # tête : visage effacé (forme lisse), puis cheveux
    top = HT; cx, cy = 0.0, float(np.mean([(q := VC[(VC[:, 2] > top - .16)])[:, 1].min(), q[:, 1].max()])); cx = float(np.median(VC[VC[:, 2] > top - .12][:, 0])); c0 = np.array([cx, cy, top - .125]); D = VC - c0; R_ = np.linalg.norm(D, axis=1); U = D / np.maximum(R_, 1e-6)[:, None]; tr = (VC[:, 2] > top - .30) & (R_ < .19)
    lace = math.radians(la * .9); av_ = np.array([math.sin(lace), -math.cos(lace), 0.0]); devant = U @ av_                                                   # vers l'avant du visage
    ext = tr & (R_ > .055) & (U[:, 2] > -.80); B = harm(U[ext]); y_ = R_[ext]; w = np.ones(len(y_))
    for _ in range(3): c_, *_r = np.linalg.lstsq(B * w[:, None], y_ * w, rcond=None); res = y_ - B @ c_; w = np.exp(-np.clip(-res / .012, 0, 4) ** 2)
    rf = harm(U) @ c_; mv = np.clip((devant - .18) / .30, 0, 1) * np.clip((U[:, 2] + .86) / .16, 0, 1) * tr; mv = mv * mv * (3 - 2 * mv); Rn = R_ * (1 - mv) + rf * mv; VC = c0 + U * Rn[:, None]; VC[~tr] = (c0 + D)[~tr]
    ligne = .30 + .34 * np.clip(devant, -1, 1) ** 1 + np.where(devant < 0, .42 * devant, 0); ligne = np.where(devant > 0, .34 + .30 * devant, .34 + .95 * devant); ch = np.clip((U[:, 2] - ligne) / .16, 0, 1) * tr; ch = ch * ch * (3 - 2 * ch)        # cheveux : au-dessus d'une ligne qui descend vers la nuque
    ep = {"chauve": 0, "ras": .004, "court": .010, "degarni": .004, "afro": .040, "carre": .016, "chignon": .010, "tresses": .009, "queue": .010, "foulard": .020}[coif]
    if coif == "degarni": ch *= np.clip((.80 - U[:, 2]) / .2, 0, 1)
    bosse = 1 + (.12 if coif == "afro" else .05) * np.sin(U[:, 0] * 11 + i) * np.cos(U[:, 1] * 13 + 2 * i); N_ = U * np.array([1, 1, .9]); VC = VC + N_ * (ep * ch * bosse)[:, None]; extra = []
    ar = -av_; lat = np.array([av_[1], -av_[0], 0.0]); hz = np.array([0, 0, 1.0])
    if coif == "chignon": extra.append((*boule(c0 + ar * .105 + hz * .060, np.array([.044, .044, .042]), g=i), 1))
    if coif == "foulard": extra.append((*boule(c0 + ar * .060 + hz * .128, np.array([.060, .050, .040]), g=i), 2)); extra.append((*boule(c0 + ar * .02 + lat * .045 + hz * .150, np.array([.038, .030, .030]), g=i + 1), 2))
    if coif in ("tresses", "carre"):
        long = .19 if coif == "tresses" else .115; n = 13 if coif == "tresses" else 21
        for q in range(n):
            f = (q / (n - 1) - .5) * math.radians(205 if coif == "carre" else 190); dir_ = ar * math.cos(f) + lat * math.sin(f); t = np.linspace(0, 1, 7)[:, None]; P = c0 + dir_ * (.086 + .012 * np.sin(t * 2.6)) + hz * (.030 - (long + .05) * t) + g.normal(0, .002, (7, 3)); extra.append((*meche(P, (.0085 if coif == "tresses" else .0125) * (1 - .30 * t[:, 0] ** 2)), 1))
    if coif == "queue": t = np.linspace(0, 1, 9)[:, None]; P = c0 + ar * (.100 + .045 * np.sin(t * 2.8)) + hz * (.035 - .20 * t); extra.append((*meche(P, .026 * np.array([.4, .85, 1, 1.05, 1, .95, .8, .55, .2]), 10), 1))
    # assemblage : 0 peau, 1 cheveux, 2 foulard, 3 vêtement ; coupé sous la table
    c_peau = np.stack([1 - ch, ch, np.zeros(len(VC))], 1)
    if coif == "foulard": c_peau = np.stack([1 - ch, 0 * ch, ch], 1)
    Vs, Fs, As, Cs, k0 = [VC, VV], [FC, FV + len(VC)], [np.c_[c_peau, np.zeros(len(VC))], np.c_[np.zeros((len(VV), 3)), tissu]], [np.ones((len(VC), 3)), np.where(tissu[:, None] > .5, lum[:, None], cv)], len(VC) + len(VV)
    for v_, f_, ty in extra: Vs.append(v_); Fs.append(f_ + k0); a = np.zeros((len(v_), 4)); a[:, ty] = 1; As.append(a); Cs.append(np.ones((len(v_), 3))); k0 += len(v_)
    Va, Fa, Aa, Ca = np.concatenate(Vs), np.concatenate(Fs), np.concatenate(As), np.concatenate(Cs); hab_ = np.zeros(len(Va), bool); hab_[len(VC):len(VC) + len(VV)] = True
    ok = (Va[Fa][..., 2].max(1) > .66); Fa = Fa[ok]; idx, inv = np.unique(Fa, return_inverse=True); Fa = inv.reshape(-1, 4)
    np.savez_compressed(OUT + "/g_%02d.npz" % i, v=Va[idx].astype(np.float32), f=Fa.astype(np.int32), a=Aa[idx].astype(np.float32), c=Ca[idx].astype(np.float32), h=hab_[idx], femme=corps[0] == "f"); print("INFO variante %d (%s, %s) : %d sommets, tissu %.2f, dom %s, %.1f s" % (i, corps, hab, len(idx), tissu.mean(), np.round(dom, 3), time.time() - t0), flush=True)


for i, sp in enumerate(V):
    if ARGS is None or i in ARGS: fabriquer(i, sp)
print("INFO GENS TERMINE")
