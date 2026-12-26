"""n7_gens.py : fabrique les hommes et les femmes du plan n7 (à lancer une fois) → lib/n7/gens.npz
Corps et vêtements CC0 de MakeHuman posés avec MPFB (outil seulement) ; gilets, casques, coiffures et objets tenus : création originale.
Chaque variante = un maillage unique + des formes clés (tête à gauche, à droite, baissée ; buste ; transfert de poids ; souffle ; geste).
Lancement : BLENDER_USER_RESOURCES=out/n7_tmp/blender_user blender -b --disable-autoexec --offline-mode --python plans/n7_gens.py [-- numéros]"""
import bpy, sys, os, math, time, json, numpy as np
from mathutils import Vector, Matrix, Quaternion
B3D = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); SYS = B3D + "/dl/sysassets"; OUT = B3D + "/lib/n7"; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, B3D + "/work_human/scripts"); sys.dont_write_bytecode = True
from poselib import upd, head, rot, rotw, ik2, palm_to, hand_dir, fingers
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
ARGS = [int(x) for x in sys.argv[sys.argv.index("--") + 1].split(",")] if "--" in sys.argv else None
Q = lambda ax, d: Quaternion(Vector(ax), math.radians(d))

# ------------------------------------------------------------------ morphologies : genre, âge, muscle, poids, taille, proportions, cibles
CORPS = {
    "h1": (1, .55, .70, .55, .55, .60, {}), "h2": (1, .62, .78, .80, .50, .55, {"measure-shoulder-dist-incr": .35, "stomach-pregnant-incr": .15}),
    "h3": (1, .50, .55, .42, .66, .62, {}), "h4": (1, .70, .62, .88, .46, .50, {"stomach-pregnant-incr": .45, "measure-waist-circ-incr": .3}),
    "h5": (1, .52, .85, .62, .60, .60, {"measure-shoulder-dist-incr": .5}),
    "f1": (0, .55, .55, .52, .52, .55, {}), "f2": (0, .60, .60, .78, .46, .50, {"measure-hips-circ-incr": .4}), "f3": (0, .50, .55, .42, .60, .60, {}),
}
VET = {"salopette": "male_worksuit01", "chemise": "male_casualsuit01", "veste": "male_casualsuit05", "tshirt": "male_casualsuit06", "polo": "male_casualsuit04", "manches": "male_casualsuit02", "femme": "female_casualsuit01"}

# ------------------------------------------------------------------ poses. Repère MPFB : visage vers -Y, gauche vers +X, mètres pour 1,75 m
REL = {2: (14, 20, 12), 3: (20, 26, 14), 4: (24, 28, 16), 5: (27, 26, 16)}; POING = {2: (62, 70, 40), 3: (66, 74, 42), 4: (68, 74, 42), 5: (70, 72, 40)}; PLAT = {2: (6, 8, 6), 3: (8, 10, 6), 4: (9, 11, 7), 5: (10, 12, 8)}
ABD = {2: 3., 3: .8, 4: -1.5, 5: -5.}; POUCE = ((.80, .50, .30), (.93, .18, .28), (.98, .02, .18))
# bras : (poignet x, y, z ; pôle du coude ; paume ; direction de la main ; doigts), x compté vers l'extérieur du corps
BRAS = {
    "long": ((.270, -.055, .905), (.55, 1, 0), (-.86, .40, 0), (-.02, -.12, -1), REL), "long2": ((.285, .010, .915), (.6, 1, 0), (-.9, .1, 0), (.0, -.05, -1), REL),
    "dos": ((-.035, .205, .985), (1, .55, 0), (0, 1, 0), (-.8, .15, -.35), REL), "dos2": ((-.060, .235, .955), (1, .55, 0), (0, 1, 0), (-.8, .15, -.45), POING),
    "croise": ((-.030, -.225, 1.180), (.9, .05, -1), (0, 1, -.1), (-.86, .30, .28), REL), "croise2": ((-.010, -.262, 1.120), (.9, .05, -1), (0, 1, -.1), (-.90, .22, .10), REL),
    "hanche": ((.232, -.030, 1.035), (1, .50, .1), (-.9, .2, 0), (-.55, -.62, -.55), PLAT), "poche": ((.232, -.060, .945), (1, .8, 0), (-1, 0, 0), (-.15, -.25, -1), POING),
    "devant": ((-.010, -.235, .925), (1, .45, 0), (0, 1, 0), (-.6, -.15, -.75), REL), "devant2": ((.015, -.265, .905), (1, .45, 0), (0, 1, 0), (-.6, -.15, -.75), POING),
    "casque": ((.150, -.150, 1.700), (1, -.15, -.25), (-.5, .2, -.8), (-.62, -.25, .72), PLAT), "planche": ((.085, -.265, 1.115), (1, .2, -.6), (0, .15, 1), (-.75, -.62, .05), PLAT),
    "ecrit": ((.070, -.300, 1.215), (1, .2, -.5), (0, .3, -1), (-.75, -.55, -.35), POING), "tendu": ((.300, -.500, 1.300), (.8, .1, -1), (-.4, .2, -1), (.15, -1, .10), PLAT),
    "parle": ((.165, -.335, 1.135), (.8, .3, -1), (-.6, .3, .9), (-.05, -1, .22), REL), "parle2": ((.215, -.300, 1.075), (.8, .3, -1), (-.8, .3, .5), (.05, -1, .02), REL),
    "sous_bras": ((.215, -.225, 1.085), (.8, .5, -1), (-1, 0, 0), (-.05, -1, .02), POING), "bretelle": ((.105, -.175, 1.300), (1, -.1, -.8), (0, 1, 0), (-.55, .1, .8), POING),
}
# (corps, habit, gilet, bras gauche, bras droit, bassin dx (vers la jambe d'appui, + = gauche), pied droit (x,y,angle), pied gauche, buste (avant, côté, torsion), tête (lacet, tangage, roulis), coiffe, objet)
V = [
    ("h1", "chemise", 1, "long", "long2", -.022, (.110, .010, 10), (.150, -.040, 17), (2, 1, -2), (8, 8, 1), 0, None),
    ("h2", "salopette", 0, "dos", "dos2", .018, (.150, -.020, 16), (.125, .020, 12), (0, -1, 2), (-6, 6, 0), 0, None),
    ("h3", "veste", 1, "croise", "croise2", -.026, (.120, .015, 12), (.155, -.060, 20), (-1, 1, 4), (10, 9, -1), 0, None),
    ("h4", "chemise", 1, "hanche", "hanche", .010, (.165, .000, 20), (.160, -.020, 18), (-2, 0, -3), (4, 7, 0), 0, None),
    ("h5", "tshirt", 1, "long2", "hanche", .024, (.150, -.070, 18), (.115, .010, 10), (1, -1, 5), (-14, 8, 1), 0, None),
    ("h1", "salopette", 0, "poche", "poche", -.020, (.115, .010, 9), (.150, -.030, 16), (3, 1, 0), (-10, 12, 0), 0, None),
    ("h3", "tshirt", 1, "devant", "devant2", .004, (.125, .000, 12), (.125, .000, 13), (3, 0, 1), (2, 14, 0), 0, None),
    ("h5", "chemise", 1, "long", "casque", -.020, (.115, .010, 10), (.150, -.030, 18), (0, 1, 3), (5, 8, -2), 0, None),
    ("h2", "polo", 1, "planche", "ecrit", .010, (.140, .000, 14), (.140, -.050, 14), (5, 0, 0), (3, 20, 0), 0, "planche"),
    ("h1", "manches", 1, "long2", "long", .000, (.105, .170, 6), (.110, -.190, 6), (5, 0, -6), (0, 8, 0), 0, None),
    ("h4", "veste", 0, "poche", "long2", -.024, (.120, .010, 12), (.165, -.045, 22), (0, 1, 3), (16, 7, 1), 0, None),
    ("h3", "salopette", 0, "parle2", "tendu", .010, (.140, -.090, 10), (.130, .070, 16), (4, 0, -8), (-18, 8, 0), 0, None),
    ("h5", "veste", 1, "sous_bras", "long", .018, (.150, -.040, 16), (.120, .010, 12), (1, -1, 0), (-4, 8, 0), 0, "plans"),
    ("h2", "chemise", 1, "parle", "parle2", -.010, (.140, -.030, 12), (.140, .010, 16), (3, 0, 4), (12, 9, 0), 0, None),
    ("h4", "salopette", 1, "dos2", "dos", -.022, (.125, .010, 14), (.165, -.040, 20), (-2, 1, 0), (0, 6, 0), 0, None),
    ("h1", "tshirt", 0, "croise2", "croise", .024, (.150, -.050, 20), (.120, .010, 12), (0, -1, -4), (-12, 8, 1), 0, None),
    ("f1", "femme", 1, "long", "long2", .024, (.125, -.045, 14), (.090, .010, 8), (1, -2, 2), (10, 8, 1), 1, None),
    ("f2", "chemise", 1, "hanche", "long", -.028, (.100, .010, 8), (.140, -.050, 18), (0, 2, -3), (-8, 8, -1), 2, None),
    ("f3", "manches", 1, "croise", "croise2", .022, (.130, -.050, 16), (.090, .010, 9), (0, -1, 3), (6, 10, 1), 3, None),
    ("f1", "salopette", 0, "poche", "poche", -.024, (.090, .010, 8), (.130, -.050, 16), (2, 1, 0), (14, 8, 0), 2, None),
    ("f3", "femme", 1, "planche", "long2", .010, (.115, .000, 12), (.115, -.040, 12), (2, 0, 0), (-4, 16, 0), 1, "planche"),
    ("f2", "tshirt", 0, "devant", "devant2", .020, (.130, -.040, 16), (.095, .010, 10), (2, -1, 0), (-6, 9, 1), 3, None),
    ("f1", "veste", 1, "dos", "dos2", -.018, (.095, .010, 10), (.130, -.040, 16), (-1, 1, 0), (5, 7, 0), 2, None),
    ("f3", "chemise", 0, "long2", "bretelle", .006, (.100, .150, 5), (.100, -.170, 7), (4, 0, 5), (-10, 8, 0), 1, None),
]
CLES = ["tete_g", "tete_d", "tete_b", "buste_g", "buste_d", "poids", "souffle", "geste"]


def matrice_os(r, b): return r.pose.bones[b].matrix @ r.data.bones[b].matrix_local.inverted()


def poser(r, sp, H, cle=None):
    """remet le squelette au repos puis applique la pose (et une variation pour une forme clé)."""
    corps, hab, gil, bg, bd, dx, pd, pg, buste, tete, coiffe, objet = sp
    for pb in r.pose.bones: pb.rotation_mode = "QUATERNION"; pb.matrix_basis = Matrix()
    upd(); k = H / 1.75; f = corps[0] == "f"
    zc = r.data.bones["foot.L"].head_local.z                                         # hauteur de la cheville
    p = dx * k; roulis = -dx * 90; souf = 0.0
    if cle == "poids": p = -dx * k * 1.15 - .012 * k; roulis = dx * 90 + 1.0
    rot(r, "root", (0, 1, 0), roulis); ro = r.pose.bones["root"]; ro.matrix = Matrix.Translation((p, -.02 * k if abs(pd[1] - pg[1]) > .2 else 0, -.007 * k)) @ ro.matrix; upd()
    av, co, to = buste
    if cle == "buste_g": to += 11
    if cle == "buste_d": to -= 11
    if cle == "souffle": av -= 1.6
    if cle == "poids": co = -co
    for b, w in (("spine05", .2), ("spine03", .4), ("spine02", .4)): rot(r, b, (0, 1, 0), (-roulis * .95 + co) * w); rot(r, b, (1, 0, 0), av * w); rot(r, b, (0, 0, 1), to * w)
    rot(r, "spine01", (1, 0, 0), 3.0)
    for s, (x, y, a) in (("R", pd), ("L", pg)):
        g = 1 if s == "L" else -1; ik2(r, "upperleg01." + s, "lowerleg01." + s, "foot." + s, (g * x * k, y * k, zc), (.16 * g, -1, 0))
        q = r.pose.bones["foot." + s].matrix.to_quaternion(); rotw(r, "foot." + s, r.data.bones["foot." + s].matrix_local.to_quaternion() @ q.inverted())
        d = head(r, "toe3-1." + s) - head(r, "foot." + s); rot(r, "foot." + s, (0, 0, 1), g * a - math.degrees(math.atan2(d.x, -d.y)))
    Mb = matrice_os(r, "spine01")                                                    # les poignets suivent le buste
    for s, nom in (("L", bg), ("R", bd)):
        g = 1 if s == "L" else -1; (x, y, z), pole, paume, dirm, doigts = BRAS[nom]
        if cle == "souffle": rot(r, "clavicle." + s, (0, 1, 0), -g * 2.6)
        else: rot(r, "clavicle." + s, (0, 1, 0), g * (3.0 if nom not in ("casque", "croise", "croise2") else -2))
        if f: x -= .012 * (x > .1)
        P = Vector((g * x, y, z)) * k
        if cle == "geste":
            dd = {"long": (.02, -.10, .05), "long2": (.03, -.13, .09), "dos": (.01, .015, .035), "dos2": (.01, .015, .03), "croise": (.02, -.01, .025), "croise2": (.02, -.015, .03), "hanche": (.03, -.05, -.02), "poche": (.02, -.05, .04), "devant": (0, -.03, .05), "devant2": (0, -.03, .05),
                  "casque": (.05, -.03, -.035), "planche": (.0, -.02, .03), "ecrit": (.03, -.01, .012), "tendu": (.10, .05, .06), "parle": (.05, -.03, .10), "parle2": (-.05, -.03, .13), "sous_bras": (0, -.02, .02), "bretelle": (.0, -.03, -.05)}[nom]
            P += Vector((g * dd[0], dd[1], dd[2])) * k
        P = Mb @ P; R3 = Mb.to_3x3(); w = lambda v: R3 @ Vector((g * v[0], v[1], v[2]))
        ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, P, w(pole)); palm_to(r, s, w(paume)); hand_dir(r, s, w(dirm), .9); palm_to(r, s, w(paume), (0, 0, 1)); fingers(r, s, doigts, ABD, POUCE)
    la, ta, rr = tete; la = la * (1 if cle is None or not cle.startswith("tete") else 1)
    if cle == "tete_g": la += 36
    if cle == "tete_d": la -= 36
    if cle == "tete_b": ta += 16
    for b, w in (("neck01", .22), ("neck02", .18), ("neck03", .20), ("head", .40)): rot(r, b, (0, 0, 1), la * w);
    ax = Q((0, 0, 1), la * .8) @ Vector((1, 0, 0))
    for b, w in (("neck01", .25), ("neck03", .25), ("head", .5)): rotw(r, b, Quaternion(ax, math.radians(ta * w))); rotw(r, b, Quaternion(Q((0, 0, 1), la) @ Vector((0, 1, 0)), math.radians(rr * w)))
    upd()


def lire(o, dg, faces=False):
    e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    if not faces: e.to_mesh_clear(); return v.astype(np.float32)
    ls = np.empty(len(me.polygons), np.int32); lt = ls.copy(); me.polygons.foreach_get("loop_start", ls); me.polygons.foreach_get("loop_total", lt); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li)
    uv = np.zeros((len(li), 2), np.float32)
    if me.uv_layers: a = np.empty(len(li) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", a); uv = a.reshape(-1, 2)
    e.to_mesh_clear(); return v.astype(np.float32), ls, lt, li, uv


def composantes(n, ls, lt, li):
    p = np.arange(n)
    def t(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for s, k in zip(ls, lt):
        a = t(li[s])
        for j in range(1, k):
            b = t(li[s + j])
            if a != b: p[b] = a
    return np.array([t(i) for i in range(n)])


def normales(v, F):
    """normales de sommets ; F : (M, 4) quadrilatères (triangle : dernier répété)"""
    a = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]]); n = np.zeros_like(v)
    for j in range(4): np.add.at(n, F[:, j], a)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def quads_de(ls, lt, li): return np.stack([li[ls], li[ls + 1], li[ls + 2], li[ls + np.minimum(lt - 1, 3)]], 1)


# ------------------------------------------------------------------ casque de chantier (repère : centre du crâne, avant = -Y)
def casque():
    n, m = 56, 20; V_, F_ = [], []; ph = np.arange(n) / n * math.tau
    def anneau(u, ep=0.0):
        r = math.sin(u * math.pi / 2) ** .86; h = max(0, math.cos(u * math.pi / 2)) ** .80; x = (.114 - ep) * r * np.sin(ph); y = -(.139 - ep) * r * np.cos(ph); z = (.150 - ep) * h * np.ones(n)
        if ep == 0:
            c = np.clip((r - .02) / .1, 0, 1) if r < .12 else 1.0; bosse = lambda d, w: np.clip(1 - np.abs(np.abs(x) - d) / w, 0, 1) ** .7
            fen = np.clip((.093 - np.abs(y)) / .03, 0, 1) * (h > .22); z = z + (.0065 * bosse(0, .020) + .0035 * bosse(.040, .008) + .003 * bosse(.060, .007)) * fen * (1 if r > .10 else .9)
        return np.c_[x, y, z]
    for i in range(m + 1): V_.append(anneau(max(.03, i / m)))
    av = np.clip(np.cos(ph), 0, 1) ** 1.6; ar = np.clip(-np.cos(ph), 0, 1) ** 2
    for d, dz, vis in ((.0035, -.004, .10), (.010, -.0065, .45), (.012, -.011, .98), (.012, -.0145, 1.0), (.006, -.0150, .92), (-.002, -.010, .4), (-.004, -.004, .0)):     # gouttière, bord, visière puis retour intérieur
        e = d + vis * (.047 * av + .010 * ar); V_.append(np.c_[(.114 + e * (1 - .25 * av)) * np.sin(ph), -(.139 + e) * np.cos(ph), dz - vis * .012 * av])
    for i in range(6): V_.append(anneau(1 - i / 6 * .9, .0045))
    V_ = np.concatenate(V_); k = len(V_) // n
    for i in range(k - 1):
        j = np.arange(n); F_.append(np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n], 1))
    F_ = np.concatenate(F_); V_ = np.r_[V_, [[0, 0, .1505 + .0062]]]; j = np.arange(n); t = np.stack([np.full(n, len(V_) - 1), j, (j + 1) % n, (j + 1) % n], 1); F_ = np.r_[F_, t]
    return V_.astype(np.float32), F_.astype(np.int32)


def tubes(chemins, cotes=6):
    V_, F_ = [], []
    for P, R in chemins:
        P = np.asarray(P, float); R = np.asarray(R, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); a = np.cross(T, [.31, .92, .24]); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9); b = np.cross(T, a); i0 = sum(len(x) for x in V_)
        q = np.arange(cotes) / cotes * math.tau; V_.append((P[:, None] + R[:, None, None] * (np.cos(q)[None, :, None] * a[:, None] + np.sin(q)[None, :, None] * b[:, None])).reshape(-1, 3))
        for i in range(len(P) - 1): j = np.arange(cotes); F_.append(i0 + np.stack([i * cotes + j, i * cotes + (j + 1) % cotes, (i + 1) * cotes + (j + 1) % cotes, (i + 1) * cotes + j], 1))
    return np.concatenate(V_).astype(np.float32), np.concatenate(F_).astype(np.int32)


def coiffure(kind, rng):
    """chignon (1), tresses (2), queue de cheval basse (3), sous le bord arrière du casque ; repère du casque"""
    if kind == 1:
        n, m = 16, 10; P = []
        for i in range(m + 1):
            t = i / m * math.pi
            for j in range(n): f = j / n * math.tau; r = .040 * (1 + .10 * math.sin(3 * f + 5 * t)); P.append((r * math.sin(t) * math.cos(f), .142 + .036 * math.cos(t) * 1.0, -.048 + r * math.sin(t) * math.sin(f)))
        F = np.concatenate([np.stack([i * n + np.arange(n), i * n + (np.arange(n) + 1) % n, (i + 1) * n + (np.arange(n) + 1) % n, (i + 1) * n + np.arange(n)], 1) for i in range(m)]); return np.array(P, np.float32), F.astype(np.int32)
    ch = []
    if kind == 2:
        for q in range(11):
            x = (q - 5) * .0165; t = np.linspace(0, 1, 9); y = .108 + .030 * np.sin(t * 2.2) + rng.normal(0, .003); L = rng.uniform(.17, .23)
            ch.append((np.c_[x * (1 + .55 * t) + rng.normal(0, .003) * t, y - .012 * t + .012 * (1 - abs(x) / .09), -.028 - L * t], .0068 * (1 - .35 * t) * (1 + .15 * np.sin(t * 40))))
    else:
        t = np.linspace(0, 1, 10); ch.append((np.c_[.004 * np.sin(5 * t), .128 + .050 * np.sin(t * 2.6), -.045 - .17 * t], .030 * np.array([.35, .8, 1, 1.05, 1.05, 1, .92, .8, .55, .15])))
    return tubes(ch, 7 if kind == 2 else 12)


def fabriquer(i, sp):
    t0 = time.time(); corps, hab, gil = sp[:3]; rng = np.random.default_rng(100 + i)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
        for x in list(c):
            if x.users == 0: c.remove(x)
    ge, ag, mu, po, ta, pr, cib = CORPS[corps]
    bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict={"gender": float(ge), "age": ag, "muscle": mu, "weight": po, "proportions": pr, "height": ta, "cupsize": .45, "firmness": .6, "race": {"asian": 0., "caucasian": 0., "african": 1.}})
    for n, w in cib.items(): TargetService.load_target(bm, TargetService.target_full_path(n), weight=w, name=n)
    r = HumanService.add_builtin_rig(bm, "default"); hb = VET[hab]
    vt = HumanService.add_mhclo_asset("%s/clothes/%s/%s.mhclo" % (SYS, hb, hb), bm, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
    sh = HumanService.add_mhclo_asset(SYS + "/clothes/shoes03/shoes03.mhclo", bm, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
    for o in (bm, vt, sh):
        for m in o.modifiers:
            if m.type == "SUBSURF": m.show_viewport = m.show_render = False
    upd(); dg = bpy.context.evaluated_depsgraph_get
    # repos
    for pb in r.pose.bones: pb.rotation_mode = "QUATERNION"; pb.matrix_basis = Matrix()
    upd(); P0 = []; TOP = []; dec = 0; B0 = []
    for nom, o in (("corps", bm), ("habit", vt), ("souliers", sh)):
        v, ls, lt, li, uv = lire(o, dg(), True); B0.append((v, ls, lt, li, uv))
    H = float(B0[0][0][:, 2].max()); k = H / 1.75; print("INFO variante", i, corps, hab, "taille %.3f" % H, [len(b[0]) for b in B0])
    # matières : 0 peau 1 haut 2 bas 3 gilet 4 souliers 5 casque 6 cheveux 7 papier 8 noir
    v, ls, lt, li, uv = B0[1]; comp = composantes(len(v), ls, lt, li); zmax = {c: v[comp == c][:, 2].max() for c in np.unique(comp)}; zmin = {c: v[comp == c][:, 2].min() for c in np.unique(comp)}
    if hab == "salopette": haut = {c for c in zmax if zmax[c] > 1.30 * k and zmin[c] > .95 * k and np.abs(v[comp == c][:, 0]).max() > .24 * k}
    else: haut = {c for c in zmax if zmin[c] > .62 * k and zmax[c] > 1.02 * k}
    print("INFO parties", [(round(zmin[c], 2), round(zmax[c], 2), int((comp == c).sum()), c in haut) for c in zmax][:14])
    c4 = v[quads_de(ls, lt, li)].mean(1) / k; seul = len([c for c in zmax if (comp == c).sum() > 1200]) == 1 and hab != "salopette"
    if seul: haut = set(zmax); mh = np.where((c4[:, 2] > 1.035) | (np.abs(c4[:, 0]) > .25), 1, 2).astype(np.int32)        # chemise et pantalon d'un seul tenant : limite à la ceinture
    else: mh = np.array([1 if comp[li[s]] in haut else 2 for s in ls], np.int32)
    # vêtements de travail : plus amples que ceux de MakeHuman, avec de vrais plis (chevilles, genoux, coudes, taille)
    from mathutils import noise
    rp = v / k; rx, ry, rz = np.abs(rp[:, 0]), rp[:, 1], rp[:, 2]; gr = Vector((3.7 * i, 1.3 * i, 7.1 * i)); nz = lambda e, dec=0: np.array([noise.noise(Vector(q) * e + gr + Vector((dec, 0, 0))) for q in rp]); n1, n2, n3 = nz(7.), nz(16., 9.), nz(3.2, 4.)
    bv = np.zeros(len(v), bool); bv[li[np.isin(np.repeat(np.arange(len(ls)), lt), np.nonzero(mh == 2)[0])]] = True
    fen = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
    jambe = np.where(bv & (rz < .86), .020 - .006 * np.clip((rz - .45) / .4, 0, 1) + .010 * fen(rz, .10, .12), 0) + np.where(bv & (rz >= .86), .007, 0)
    plis = np.where(bv, (.011 * fen(rz, .16, .13) + .006 * fen(rz, .52, .09) + .005 * fen(rz, .86, .07)) * np.sin(rz * 2 * math.pi / .062 + 5.0 * n1 + 3 * n3) + .008 * n1 + .004 * n2, 0)
    bras_ = np.clip((rx - .20) / .10, 0, 1); aa = np.hypot(rx - .17, rz - 1.42); amp_ = .006 + .010 * bras_ + .006 * fen(rz, 1.06, .10)
    plis = np.where(~bv, amp_ * .75 + (.008 * bras_ * fen(aa, .30, .12) + .004 * bras_ + .005 * fen(rz, 1.05, .08) * (1 - bras_)) * np.sin(aa * 2 * math.pi / .055 + 4.5 * n1) + .007 * n1 + .003 * n2, plis)
    enf = jambe + plis; Fh = quads_de(ls, lt, li); souple = hab not in ("veste",)
    if not souple: enf = enf * .8
    zh = np.clip((rz - .035) / .03, 0, 1); enf = (enf * zh * k).astype(np.float32)
    def ampleur(vp): return (vp + normales(vp, Fh) * enf[:, None]).astype(np.float32)
    # gilet : torse du vêtement (tiré du repos), lissé, décollé, avec retour d'épaisseur
    if gil:
        Fq = quads_de(ls, lt, li); ce = v[Fq].mean(1) / k; ax = np.abs(ce[:, 0]); sel = (ax < .178) & (ce[:, 2] > .86) & (ce[:, 2] < 1.52) & np.array([comp[a] in haut for a in Fq[:, 0]])
        if hab == "salopette": sel = (ax < .178) & (ce[:, 2] > .90) & (ce[:, 2] < 1.52)
        sel &= ~((ce[:, 1] < 0) & (ax < np.clip((ce[:, 2] - 1.16) * .30, 0, 1)) & (ce[:, 2] > 1.17)); sel &= ~((ax < .070) & (ce[:, 2] > 1.455))
        nn = normales(v, Fq); fn = np.cross(v[Fq[:, 2]] - v[Fq[:, 0]], v[Fq[:, 3]] - v[Fq[:, 1]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); cc = (v[Fq].mean(1) - np.array([0, .01, 0])); cc[:, 2] = 0; dehors = (fn * cc).sum(1) + np.maximum(fn[:, 2], 0) * .08 > 0; sel &= dehors      # pas les faces intérieures (cols, doublures)
        Fg = Fq[sel]; idg, inv = np.unique(Fg, return_inverse=True); Fg = inv.reshape(-1, 4); E = np.concatenate([Fg[:, [0, 1]], Fg[:, [1, 2]], Fg[:, [2, 3]], Fg[:, [3, 0]]]); E = E[E[:, 0] != E[:, 1]]; Es = np.sort(E, 1); u, ix, cnt = np.unique(Es, axis=0, return_index=True, return_counts=True); bord = E[ix[cnt == 1]]; deg = np.zeros(len(idg)); np.add.at(deg, u[:, 0], 1); np.add.at(deg, u[:, 1], 1); surb = np.zeros(len(idg), bool); surb[bord.ravel()] = True
        def gilet(vp):
            p = vp[idg].astype(np.float64); vb = p.copy()
            for it in range(12):
                s = np.zeros_like(p); np.add.at(s, u[:, 0], p[u[:, 1]]); np.add.at(s, u[:, 1], p[u[:, 0]]); q = s / np.maximum(deg, 1)[:, None]
                sb = np.zeros_like(p); db = np.zeros(len(p)); np.add.at(sb, bord[:, 0], p[bord[:, 1]]); np.add.at(sb, bord[:, 1], p[bord[:, 0]]); np.add.at(db, bord.ravel(), 1); q = np.where(surb[:, None], sb / np.maximum(db, 1)[:, None], q); w = np.where(surb, .62, .50)[:, None]; p = p * (1 - w) + q * w      # le bord se lisse le long du bord
            n_ = normales(p, Fg); ex = p + n_ * (.016 * k); d = ((vb + n_ * .009 * k - ex) * n_).sum(1); ex = ex + n_ * np.maximum(d, 0)[:, None]
            return np.concatenate([ex, ex[bord].reshape(-1, 3) - n_[bord].reshape(-1, 3) * .013 * k]).astype(np.float32)
        nb = len(bord); a0 = len(idg); Fb = np.stack([bord[:, 1], bord[:, 0], a0 + 2 * np.arange(nb), a0 + 2 * np.arange(nb) + 1], 1); Fgil = np.r_[Fg, Fb]; rep_g = np.concatenate([v[idg], v[idg][bord].reshape(-1, 3)])
    # casque, cheveux, objets
    hd = B0[0][0]; crane = hd[hd[:, 2] > H - .10 * k]; cx, cy = 0.0, float((crane[:, 1].min() + crane[:, 1].max()) / 2); Cv, Cf = casque(); inc = Q((1, 0, 0), rng.normal(-3, 2)) @ Q((0, 0, 1), rng.normal(0, 3)); sc = 1.0 + .02 * (ge - .5)
    Cv = (np.array([inc @ Vector(p) for p in Cv]) * sc + np.array([cx, cy - .004, H - .112])).astype(np.float32); attache = [("casque", "head", Cv, Cf, 5)]
    if sp[10]: Hv, Hf = coiffure(sp[10], rng); attache.append(("cheveux", "head", (Hv + np.array([cx, cy - .004, H - .112])).astype(np.float32), Hf, 6))
    def boite(a, b):
        x0, y0, z0 = a; x1, y1, z1 = b; return np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], np.float32), np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], np.int32)
    def monde_objet(nom):
        """objets posés dans la pose de base, puis suivis par l'os du poignet gauche"""
        w = head(r, "wrist.L"); m = head(r, "finger3-1.L"); Mi = matrice_os(r, "wrist.L").inverted()
        if nom == "planche":
            c = np.array(m) * .55 + np.array([.0, -.30 * k, 1.150 * k]) * .45; pcs = [(boite((-.120, -.165, 0), (.120, .165, .004)), 8), (boite((-.110, -.150, .0045), (.104, .140, .009)), 7), (boite((-.035, .138, .005), (.035, .162, .016)), 8)]; R_ = (Q((0, 0, 1), 12) @ Q((1, 0, 0), 14)).to_matrix()
        else:
            c = np.array(m) * .5 + np.array(w) * .5 + np.array([0, -.05, .01]); t = np.linspace(-.42, .30, 6); pcs = [(tubes([(np.c_[np.zeros(6) + dx, -t, np.zeros(6) + dz], np.full(6, .021))], 12), 7) for dx, dz in ((-.012, .0), (.026, .012), (.004, .036))]; R_ = (Q((0, 0, 1), -4) @ Q((1, 0, 0), 8)).to_matrix()
        R_ = np.array(R_); Mi = np.array(Mi); L = []
        for (pv, pf), mt in pcs: q = pv @ R_.T + c; L.append((nom, "wrist.L", (q @ Mi[:3, :3].T + Mi[:3, 3]).astype(np.float32), pf, mt))
        return L
    poser(r, sp, H)
    if sp[11]: attache += monde_objet(sp[11])
    def tout():
        """tous les sommets de la variante dans la pose courante"""
        L = [lire(o, dg()) for o in (bm, vt, sh)]
        L[1] = ampleur(L[1])
        if gil: L.append(gilet(L[1]))
        for _, os_, pv, _, _ in attache: M = np.array(matrice_os(r, os_)); L.append((pv @ M[:3, :3].T + M[:3, 3]).astype(np.float32))
        return np.concatenate(L)
    base = tout(); D = []
    for c in CLES: poser(r, sp, H, c); D.append((tout() - base).astype(np.float16))
    # assemblage
    LS, LT, LI, UV, MT, RP = [], [], [], [], [], []; dv = dl = 0
    def ajoute(ls, lt, li, uv, mt, rp):
        nonlocal dv, dl
        LS.append(ls + dl); LT.append(lt); LI.append(li + dv); UV.append(uv); MT.append(mt); RP.append(rp); dl += len(li); dv += len(rp)
    for j, (b, mt) in enumerate(zip(B0, (0, mh, 4))): ajoute(b[1], b[2], b[3], b[4], np.full(len(b[1]), mt, np.int32) if isinstance(mt, int) else mt, b[0] / k)
    def ajoute_q(F, rp, mt, uv=None):
        F = np.asarray(F); tri = F[:, 2] == F[:, 3]; n_ = np.where(tri, 3, 4); s_ = np.r_[0, np.cumsum(n_)[:-1]]; li_ = np.concatenate([f[:m] for f, m in zip(F, n_)]) if tri.any() else F.ravel(); ajoute(s_.astype(np.int32), n_.astype(np.int32), li_.astype(np.int32), np.zeros((len(li_), 2), np.float32), np.full(len(F), mt, np.int32), rp)
    if gil: ajoute_q(Fgil, rep_g / k, 3)
    for nom, _, pv, pf, mt in attache: ajoute_q(pf, (pv - np.array([cx, cy - .004, H - .112])) if nom in ("casque", "cheveux") else pv, mt)
    d = {"v": base, "d": np.stack(D), "ls": np.concatenate(LS), "lt": np.concatenate(LT), "li": np.concatenate(LI), "uv": np.concatenate(UV).astype(np.float32), "mt": np.concatenate(MT).astype(np.int8), "rp": np.concatenate(RP).astype(np.float32), "h": np.float32(H)}
    np.savez_compressed(OUT + "/gens_%02d.npz" % i, habit=hb, **d); print("INFO variante %d : %d sommets, %d faces, %.1f s" % (i, len(base), len(d["ls"]), time.time() - t0), flush=True)


if "N7_MODULE" not in os.environ:
    for i, sp in enumerate(V):
        if ARGS is None or i in ARGS: fabriquer(i, sp)
    print("INFO GENS TERMINE")
