"""bl_gens_fab.py <nom> [<nom> …] : fabrique les autres personnages du film BGFIBourse → lib/bl/gens_<nom>.npz (à lancer par plans/bl_gens_fab.sh)
Corps MakeHuman (CC0) posé avec MPFB ; vêtements : patrons originaux tirés du corps, puis simulation de tissu Blender, bras qui descendent pendant la simulation ; visages effacés.
Un personnage = une liste de pièces (maillage, dépliage, matière, attributs), lue par plans/bl_gens.py."""
import bpy, bmesh, sys, os, math, time, numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
B3D = "/tmp/claude-0/s/484716051818/scratchpad/b3d"; OUT = B3D + "/lib/bl"; SYS = B3D + "/dl/sysassets"; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, B3D + "/work_human/scripts"); sys.path.insert(0, B3D + "/plans"); sys.dont_write_bytecode = True
from poselib import upd, head, rot, rotw, ik2, palm_to, hand_dir, fingers
from bl_gens_noms import GENS
import bl_gens_coiffes as coiffes
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
t0 = time.time(); K = 8
dit = lambda *a: print("INFO", "%4.0f s" % (time.time() - t0), *a, flush=True)
lisse = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
REL = {2: (14, 20, 12), 3: (20, 26, 14), 4: (24, 28, 16), 5: (27, 26, 16)}; POING = {2: (62, 70, 40), 3: (66, 74, 42), 4: (68, 74, 42), 5: (70, 72, 40)}
ABD = {2: 3., 3: .8, 4: -1.5, 5: -5.}; POUCE = ((.80, .50, .30), (.93, .18, .28), (.98, .02, .18)); POUCE_P = ((.72, .52, .46), (.80, .02, .60), (.70, -.25, .66))
# bras : poignet (x vers l'extérieur, y, z pour 1,75 m), pôle du coude, paume, direction de la main, doigts, pouce
BRAS = {
    "lampe": ((.288, -.050, .840), (.7, 1, 0), (-.95, .1, 0), (0, -.10, -1), POING, POUCE_P), "lampe2": ((.300, -.075, .850), (.75, 1, 0), (-.92, .2, 0), (.02, -.12, -1), POING, POUCE_P), "long": ((.268, -.030, .885), (.6, 1, 0), (-.9, .25, 0), (-.02, -.10, -1), REL, POUCE),
    "long2": ((.280, .005, .890), (.6, 1, 0), (-.9, .15, 0), (0, -.05, -1), REL, POUCE), "devant": ((-.020, -.245, .930), (1, .45, 0), (0, 1, 0), (-.6, -.15, -.75), REL, POUCE), "panier": ((.150, -.262, 1.075), (1, .35, -.5), (-.55, .1, .8), (-.45, -.86, .12), POING, POUCE),
    "bretelle": ((.118, -.178, 1.290), (1, -.1, -.8), (-.1, 1, 0), (-.55, .1, .8), POING, POUCE), "dossier": ((.200, -.215, 1.050), (.8, .5, -1), (-1, 0, .1), (-.12, -1, .05), POING, POUCE),
}


def lire(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    ls = np.empty(len(me.polygons), np.int32); lt = ls.copy(); me.polygons.foreach_get("loop_start", ls); me.polygons.foreach_get("loop_total", lt); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); F = np.stack([li[ls], li[ls + 1], li[ls + 2], li[ls + np.minimum(lt - 1, 3)]], 1)
    uv = np.zeros((len(F), 4, 2), np.float32)
    if me.uv_layers: a = np.empty(len(li) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", a); a = a.reshape(-1, 2); uv = np.stack([a[ls], a[ls + 1], a[ls + 2], a[ls + np.minimum(lt - 1, 3)]], 1)
    g = {x.index: x.name for x in o.vertex_groups}; W = {}
    for i, q in enumerate(me.vertices):
        for y in q.groups: W.setdefault(g.get(y.group, "?"), []).append((i, y.weight))
    e.to_mesh_clear(); return v.astype(np.float64), F, uv, W


def norm(v, F):
    a = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]]); n = np.zeros_like(v)
    for j in range(4): np.add.at(n, F[:, j], a)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def aretes(F): E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); E = E[E[:, 0] != E[:, 1]]; return np.unique(np.sort(E, 1), axis=0)


def adoucir(V, F, n=1, f=.35, poids=None):
    E = aretes(F); nb = np.bincount(E.ravel(), minlength=len(V))[:, None]; V = V.copy(); w = 1. if poids is None else poids[:, None]
    for _ in range(n): m = np.zeros_like(V); np.add.at(m, E[:, 0], V[E[:, 1]]); np.add.at(m, E[:, 1], V[E[:, 0]]); V += (m / np.maximum(nb, 1) - V) * f * w * (nb > 0)
    return V


def flou(w, F, n):
    return adoucir(np.repeat(w[:, None], 1, 1), F, n, .5)[:, 0]


class P: pass


# ------------------------------------------------------------------ corps et pose
def creer(c):
    p = P(); p.c = c
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for col in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
        for x in list(col):
            if x.users == 0: col.remove(x)
    b = c["corps"]; ta = .55; essais = []
    for essai in range(7):                                                           # taille voulue, en mètres
        p.bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict={"gender": b["genre"], "age": b["age"], "muscle": b["muscle"], "weight": b["poids"], "proportions": b.get("prop", .55), "height": ta, "cupsize": b.get("buste", .5), "firmness": .5, "race": {"asian": 0., "caucasian": 0., "african": 1.}})
        upd(); z = lire(p.bm)[0][:, 2]; h = z.max() - z.min()
        essais.append((ta, h))
        if abs(h - b["H"]) < .004 or essai == 6: break
        ta = ta + (b["H"] - h) / (3.2 if len(essais) < 2 or abs(essais[-1][0] - essais[-2][0]) < 1e-6 else max(.4, (essais[-1][1] - essais[-2][1]) / (essais[-1][0] - essais[-2][0]))); bpy.data.objects.remove(p.bm, do_unlink=True)
    dit("taille %.3f, réglage %.3f" % (h, ta))
    for n, w in b.get("cib", {}).items(): TargetService.load_target(p.bm, TargetService.target_full_path(n), weight=w, name=n)
    p.r = r = HumanService.add_builtin_rig(p.bm, "default"); p.sh = None
    if c.get("souliers"): p.sh = HumanService.add_mhclo_asset(SYS + "/clothes/%s/%s.mhclo" % (c["souliers"], c["souliers"]), p.bm, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
    for o in [p.bm] + ([p.sh] if p.sh else []):
        for m in o.modifiers:
            if m.type == "SUBSURF": m.show_viewport = m.show_render = False
    for pb in r.pose.bones: pb.rotation_mode = "QUATERNION"; pb.matrix_basis = Matrix()
    upd(); p.V0, p.F, p.uv, p.W = lire(p.bm); p.H = p.V0[:, 2].max(); p.k = p.H / 1.75; p.B0 = {b.name: np.array(r.matrix_world @ b.head_local) for b in r.data.bones}; p.n = len(p.V0)
    dit("corps", p.V0.shape, "taille %.3f" % p.H); return p


def groupe(p, *noms):
    w = np.zeros(p.n)
    for n in noms:
        for g in p.W:
            if g == n or (n.endswith("*") and g.startswith(n[:-1])):
                q = p.W[g]; np.add.at(w, [i for i, _ in q], [x for _, x in q])
    return w


def poser(p):
    """pose finale, puis étapes : bras écartés (0) → bras en place (K) ; jambes et buste ne bougent plus"""
    r, k, c = p.r, p.k, p.c; ps = c["pose"]; dx = ps.get("dx", .02); zc = r.data.bones["foot.L"].head_local.z; roulis = -dx * 90
    rot(r, "root", (0, 1, 0), roulis); ro = r.pose.bones["root"]; ro.matrix = Matrix.Translation((dx * k, 0, -.006 * k)) @ ro.matrix; upd(); av, co, to = ps.get("buste", (0, 0, 0))
    for b, w in (("spine05", .2), ("spine03", .4), ("spine02", .4)): rot(r, b, (0, 1, 0), (-roulis * .95 + co) * w); rot(r, b, (1, 0, 0), av * w); rot(r, b, (0, 0, 1), to * w)
    for s, (x, y, a) in (("R", ps["pd"]), ("L", ps["pg"])):
        g = 1 if s == "L" else -1; ik2(r, "upperleg01." + s, "lowerleg01." + s, "foot." + s, (g * x * k, y * k, zc), (.16 * g, -1, 0)); q = r.pose.bones["foot." + s].matrix.to_quaternion(); rotw(r, "foot." + s, r.data.bones["foot." + s].matrix_local.to_quaternion() @ q.inverted())
        d = head(r, "toe3-1." + s) - head(r, "foot." + s); rot(r, "foot." + s, (0, 0, 1), g * a - math.degrees(math.atan2(d.x, -d.y)))
    la, ta, rr = ps.get("tete", (0, -4, 0))
    for b, w in (("neck01", .22), ("neck02", .18), ("neck03", .20), ("head", .40)): rot(r, b, (0, 0, 1), la * w); rot(r, b, (1, 0, 0), ta * w); rot(r, b, (0, 1, 0), rr * w)
    bras = [b.name for b in r.pose.bones if any(b.name.startswith(t) for t in ("clavicle", "shoulder", "upperarm", "lowerarm", "wrist", "metacarpal", "finger"))]; ouvert = {}
    for s in "LR":
        g = 1 if s == "L" else -1; o_ = ps.get("ouvre", 0)
        if o_: rot(r, "upperarm01." + s, (0, 1, 0), -g * o_)
    upd()
    for b in bras: ouvert[b] = r.pose.bones[b].matrix_basis.copy(); r.pose.bones[b].matrix_basis = Matrix()
    upd()
    for s, nom in (("L", ps["bg"]), ("R", ps["bd"])):
        g = 1 if s == "L" else -1; (x, y, z), pole, paume, dirm, doigts, pouce = BRAS[nom]; x += ps.get("ecart", 0); rot(r, "clavicle." + s, (0, 1, 0), g * 3.); w = lambda v: Vector((g * v[0], v[1], v[2]))
        ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, Vector((g * x, y, z)) * k, w(pole)); palm_to(r, s, w(paume)); hand_dir(r, s, w(dirm), .9); palm_to(r, s, w(paume), (0, 0, 1)); fingers(r, s, doigts, ABD, pouce)
    upd(); final = {b: r.pose.bones[b].matrix_basis.copy() for b in bras}; p.E = []
    for j in range(K + 1):
        f = j / K
        for b in bras: la_, qa, _ = ouvert[b].decompose(); lb, qb, _ = final[b].decompose(); r.pose.bones[b].matrix_basis = Matrix.LocRotScale(la_.lerp(lb, f), qa.slerp(qb, f), None)
        upd(); p.E.append(lire(p.bm)[0])
        if j == 0: p.Ba = {b.name: np.array(r.matrix_world @ b.head) for b in r.pose.bones}
    p.Bf = {b.name: np.array(r.matrix_world @ b.head) for b in r.pose.bones}; p.Va, p.Vf = p.E[0], p.E[-1]; p.Na = norm(p.Va, p.F); p.Mt = np.array(r.pose.bones["head"].matrix @ r.data.bones["head"].matrix_local.inverted()); p.shoes = lire(p.sh)[:3] if p.sh else None
    p.sol = min(p.Vf[:, 2].min(), p.shoes[0][:, 2].min() if p.sh else 9)
    # le long du bras (au repos) : 0 à l'épaule, 1 au coude, 2 au poignet
    ep, cu, po = p.B0["upperarm01.L"], p.B0["lowerarm01.L"], p.B0["wrist.L"]; Q = p.V0 * np.array([1, 1, 1.]); Q[:, 0] = np.abs(Q[:, 0]); p.L1, p.L2 = np.linalg.norm(cu - ep), np.linalg.norm(po - cu)
    u1, u2 = (cu - ep) / p.L1, (po - cu) / p.L2; a1, a2 = (Q - ep) @ u1, (Q - cu) @ u2; p.bras = groupe(p, "upperarm*", "lowerarm*", "wrist*", "finger*", "metacarpal*"); p.t = np.where(a1 < p.L1, a1, p.L1 + np.maximum(a2, 0)); p.main = groupe(p, "wrist*", "finger*", "metacarpal*") > .5
    p.long = p.L1 + p.L2; dit("pose", "sol %.3f" % p.sol, "bras %.3f + %.3f" % (p.L1, p.L2))


# ------------------------------------------------------------------ patrons
def boucles(b_):
    vo = {}
    for e in b_.edges:
        if len(e.link_faces) == 1: a, c = e.verts; vo.setdefault(a, []).append(c); vo.setdefault(c, []).append(a)
    B_, vus = [], set()
    for v in vo:
        if v in vus: continue
        L = [v]; vus.add(v)
        while True:
            s_ = [w for w in vo[L[-1]] if w not in vus]
            if not s_: break
            L.append(s_[0]); vus.add(s_[0])
        B_.append(L)
    return B_, vo


def morceau(p, garder, aise, V=None, N=None, cuts=1, doux=6, bords=14):
    """pièce de tissu : les faces du corps gardées, décollées de la peau, resserrées et lissées. Calques : rep (position au repos), ax (long du bras), zo (zone), an (rang), bo (distance au bord)"""
    V = p.Va if V is None else V; N = p.Na if N is None else N; q = garder[p.F].all(1); idx, inv = np.unique(p.F[q], return_inverse=True); FR = inv.reshape(-1, 4); VR = V[idx] + N[idx] * aise[idx, None]
    me = bpy.data.meshes.new("patron"); me.from_pydata(VR.tolist(), [], [tuple(dict.fromkeys(f)) for f in FR.tolist()]); b_ = bmesh.new(); b_.from_mesh(me); bpy.data.meshes.remove(me); lr = b_.verts.layers.float_vector.new("rep"); la = b_.verts.layers.float.new("ax"); b_.verts.layers.float.new("zo"); b_.verts.layers.float.new("an"); lb = b_.verts.layers.float.new("bo"); b_.verts.ensure_lookup_table()
    for i, vv in enumerate(b_.verts): vv[lr] = Vector(p.V0[idx[i]]); vv[la] = p.t[idx[i]] if p.bras[idx[i]] > .35 else -.1; vv[lb] = 1.
    for _ in range(2):
        seuls = [f for f in b_.faces if sum(len(e.link_faces) == 1 for e in f.edges) >= 3]; bmesh.ops.delete(b_, geom=seuls, context="FACES"); bmesh.ops.delete(b_, geom=[v for v in b_.verts if not v.link_faces], context="VERTS")
    bmesh.ops.subdivide_edges(b_, edges=list(b_.edges), cuts=cuts, use_grid_fill=True, smooth=.6)
    for _ in range(doux): bmesh.ops.smooth_vert(b_, verts=list(b_.verts), factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    _, vo = boucles(b_)
    for _ in range(bords):
        N_ = {v: v.co.lerp((q[0].co + q[1].co) / 2, .5) for v, q in vo.items() if len(q) == 2}
        for v, c in N_.items(): v.co = c
    return b_


def enveloppe(Q, th):
    """rayon de l'enveloppe convexe des points Q (n, 2) dans les directions th"""
    if len(Q) < 6: return np.zeros(len(th))
    D = np.stack([np.cos(th), np.sin(th)], 1); a = np.linspace(0, math.tau, 180, endpoint=False); S = np.stack([np.cos(a), np.sin(a)], 1); s_ = (Q @ S.T).max(0); c = D @ S.T; return np.where(c > .05, s_ / np.maximum(c, .05), 9).min(1)


def anneaux(b_, boucle, m, repere, rayon, zone, pas, double=0):
    """prolonge un bord par m rangs. repere(j) → (centre, e1, e2) ; rayon(j, th, r) → rayon par direction ; double : rang où le nombre de colonnes double"""
    ly = b_.verts.layers; lr, la, lz, ln, lb = ly.float_vector["rep"], ly.float["ax"], ly.float["zo"], ly.float["an"], ly.float["bo"]; c, e1, e2 = repere(0); X = np.array([v.co for v in boucle]) - c; th = np.arctan2(X @ e2, X @ e1); r = np.hypot(X @ e1, X @ e2); prec = list(boucle); r0 = r.copy()
    if np.sum(np.sign((np.roll(th, -1) - th + math.pi) % math.tau - math.pi)) < 0: prec = prec[::-1]; th = th[::-1]; r = r[::-1]; r0 = r0[::-1]
    TH = [th]; an0 = np.mean([v[ln] for v in boucle])
    for j in range(1, m + 1):
        c, e1, e2 = repere(j)
        if j == double:
            th2 = np.empty(2 * len(th)); th2[::2] = th; th2[1::2] = th + ((np.roll(th, -1) - th + math.pi) % math.tau - math.pi) / 2; r2 = np.empty(2 * len(r)); r2[::2] = r; r2[1::2] = (r + np.roll(r, -1)) / 2; q2 = np.empty(2 * len(r)); q2[::2] = r0; q2[1::2] = (r0 + np.roll(r0, -1)) / 2; th, r, r0 = th2, r2, q2
        r = rayon(j, th, r, r0); n = len(th); L = [b_.verts.new(tuple(c + e1 * (r[i] * math.cos(th[i])) + e2 * (r[i] * math.sin(th[i])))) for i in range(n)]
        for i, v in enumerate(L): v[lr] = Vector((th[i], j * pas, 0)); v[la] = -.1; v[lz] = zone; v[ln] = j; v[lb] = (m - j) * pas
        if j == double:
            for i in range(n // 2): a, b, u, w, x = prec[i], prec[(i + 1) % (n // 2)], L[2 * i], L[2 * i + 1], L[(2 * i + 2) % n]; b_.faces.new((a, w, u)); b_.faces.new((a, b, w)); b_.faces.new((b, x, w))
        else:
            for i in range(n): b_.faces.new((prec[i], prec[(i + 1) % n], L[(i + 1) % n], L[i]))
        prec = L; TH.append(th)
    return prec, th, r


def en_maillage(b_, nom):
    bmesh.ops.recalc_face_normals(b_, faces=b_.faces); me = bpy.data.meshes.new(nom); b_.to_mesh(me); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); n = len(me.vertices); A = {}
    for a, d in (("rep", 3), ("ax", 1), ("zo", 1), ("an", 1), ("bo", 1)): q = np.empty(n * d, np.float32); me.attributes[a].data.foreach_get("vector" if d == 3 else "value", q); A[a] = q.reshape(-1, 3) if d == 3 else q
    b_.free(); q = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", q); A["v0"] = q.reshape(-1, 3).astype(np.float64); return o, A


# ------------------------------------------------------------------ tissu
def collision(nom, V, F, etapes=None, f0=1, f1=1, ep=.004, frot=12):
    me = bpy.data.meshes.new(nom); me.from_pydata(np.asarray(V).tolist(), [], [tuple(dict.fromkeys(f)) for f in np.asarray(F).tolist()]); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    if etapes is not None and len(etapes) > 1:
        o.shape_key_add(name="base"); n = len(etapes) - 1
        for j in range(1, n + 1):
            kb = o.shape_key_add(name="e%d" % j); kb.data.foreach_set("co", np.asarray(etapes[j], np.float32).ravel()); g = lambda i: f0 + (f1 - f0) * i / n
            for f, v in ((g(j - 1), 0.), (g(j), 1.)) + (((g(j + 1), 0.),) if j < n else ()): kb.value = v; kb.keyframe_insert("value", frame=f)
        from bpy_extras import anim_utils
        for f in anim_utils.animdata_get_channelbag_for_assigned_slot(me.shape_keys.animation_data).fcurves:
            for q in f.keyframe_points: q.interpolation = "LINEAR"
    o.modifiers.new("collision", "COLLISION"); o.collision.thickness_outer = ep; o.collision.thickness_inner = .02; o.collision.cloth_friction = frot; o.collision.damping = .4; return o


def simuler(o, pin, NF=70, raide=1.2, tension=22, cis=9, masse=.30, qualite=6, auto=False, air=1.2, repos=None, retrait=0.):
    n = len(o.data.vertices); gp = o.vertex_groups.new(name="pin")
    for i in np.nonzero(pin > 0)[0]: gp.add([int(i)], float(pin[i]), "REPLACE")
    cl = o.modifiers.new("tissu", "CLOTH"); s_ = cl.settings; s_.quality = qualite; s_.mass = masse; s_.tension_stiffness = s_.compression_stiffness = tension; s_.shear_stiffness = cis; s_.bending_stiffness = raide; s_.tension_damping = s_.compression_damping = 8; s_.shear_damping = 6; s_.air_damping = air; s_.vertex_group_mass = "pin"; s_.pin_stiffness = 1.
    if repos is not None: o.shape_key_add(name="base"); kb = o.shape_key_add(name="repos"); kb.data.foreach_set("co", np.asarray(repos, np.float32).ravel()); kb.value = 0; s_.rest_shape_key = kb
    if retrait: s_.shrink_min = retrait
    c_ = cl.collision_settings; c_.collision_quality = 3; c_.distance_min = .004; c_.use_self_collision = auto; c_.self_distance_min = .004; c_.self_friction = 5; sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF; cl.point_cache.frame_start, cl.point_cache.frame_end = 1, NF
    for f in range(1, NF + 1):
        sc.frame_set(f)
        if f % 20 == 0: dit(o.name, "image", f, "%d sommets" % n)
    V, F, _, _ = lire(o); return V, F


def degager(V, corps, F, d=.003):
    """aucun sommet du vêtement sous la peau : ceux qui sont trop près sont ramenés à d mètres de la surface"""
    T = BVHTree.FromPolygons([tuple(q) for q in corps.tolist()], [tuple(dict.fromkeys(f)) for f in F.tolist()]); V = V.copy(); m = 0
    for i, q in enumerate(V.tolist()):
        c, n, _, dist = T.find_nearest(q, .05)
        if c is None: continue
        s = (Vector(q) - c).dot(n)
        if s < d: V[i] = np.array(c + n * d); m += 1
    return V, m


def nettoyer(*obs):
    for o in obs: me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)


# ------------------------------------------------------------------ vêtements du haut (chemise, tee-shirt, tunique, boubou, robe)
def haut(p, g):
    """g : manche (0 épaule … 2 poignet), z0 (coupe sous la poitrine), bas (hauteur du bas), tour (m, au bas), aise, ... → pièce simulée"""
    k, V0 = p.k, p.V0; x, y, z = V0.T; ax = np.abs(x); ep = p.B0["upperarm01.L"]; cou = p.B0["neck01"]; zc = g.get("zc", 1.215) * k; souche = g.get("souche", .42) * p.L1; est = p.bras > .35
    L_m = g["manche"] * p.L1 if g["manche"] <= 1 else p.L1 + (g["manche"] - 1) * p.L2; souche = min(souche, L_m); ec = g.get("encolure", (.080, .076, -.018))
    trou = ((x / (ec[0] * k)) ** 2 + ((y - cou[1] - ec[2]) / (ec[1] * k)) ** 2 < 1) & (z > np.where(y > cou[1], cou[2] - g.get("dos", .062) * k, 1.30 * k)) | (y < -.050 * k) & (z > 1.438 * k) & (ax < .11 * k); garder = (z > zc - .012) & ~trou & (z < cou[2] + .03 * k) & ~(est & (p.t > souche)); a = g.get("aise", .014); aise = np.full(p.n, a)
    aise += g.get("aise_bras", .012) * lisse(p.t, 0, souche) * est; aise += g.get("aise_aisselle", .008) * np.exp(-((ax - ep[0]) / .05) ** 2 - ((z - (ep[2] - .10)) / .06) ** 2); aise -= g.get("pres_du_cou", .006) * lisse(z, 1.38 * k, 1.44 * k); b_ = morceau(p, garder, aise); B_, _ = boucles(b_); lr = b_.verts.layers.float_vector["rep"]
    moy = lambda L: np.mean([v[lr] for v in L], 0); B_ = [L for L in B_ if len(L) > 16]; bas = min(B_, key=lambda L: moy(L)[2] if abs(moy(L)[0]) < .05 else 9); bras_ = [L for L in B_ if abs(moy(L)[0]) > .12]; dit("bords", [(len(L), np.round(moy(L), 3).tolist()) for L in B_])
    # manches : rangs le long du bras écarté
    pm = g.get("pas", .0125)
    for L in bras_:
        s = "L" if moy(L)[0] > 0 else "R"; A, C, D = p.Ba["upperarm01." + s], p.Ba["lowerarm01." + s], p.Ba["wrist." + s]; d1, d2 = (C - A) / np.linalg.norm(C - A), (D - C) / np.linalg.norm(D - C); X = np.array([v.co for v in L]); t_ = float(((X - A) @ d1).mean())
        for v in L: v.co += Vector(d1 * (t_ - (np.array(v.co) - A) @ d1)) * .8
        m = max(1, int(round((L_m - t_) / pm))); long = L_m - t_; r1 = g.get("bout", .075); f1 = np.array([0, 1., 0]); f1 -= d1 * (f1 @ d1); f1 /= np.linalg.norm(f1)
        def rep(j, A=A, C=C, d1=d1, d2=d2, t_=t_, m=m, long=long, f1=f1):
            t = t_ + long * j / m; q = lisse(t, p.L1 - .06, p.L1 + .06); d = d1 * (1 - q) + d2 * q; d /= np.linalg.norm(d); P0 = A + d1 * min(t, p.L1) + d2 * max(0, t - p.L1); e = f1 - d * (f1 @ d); e /= np.linalg.norm(e); return P0, e, np.cross(d, e)
        def ray(j, th, r, r0, m=m): f = j / m; w = lisse(f, 0, .8); return r0 * (1 - w) + (r1 * (1 + g.get("vague", 0) * np.sin(5 * th + 1))) * w
        anneaux(b_, L, m, rep, ray, 2 if s == "L" else 3, long / m)
    # corps du vêtement
    Zb = np.mean([v.co.z for v in bas])
    for v in bas: v.co.z = Zb
    X = np.array([v.co for v in bas]); c0 = np.array([X[:, 0].mean(), X[:, 1].mean()]); tr = p.Va[(p.bras < .3) & (p.Va[:, 2] < 1.35 * k)] if p.pant is None else np.concatenate([p.Va[(p.bras < .3) & (p.Va[:, 2] < 1.35 * k)], p.pant[0]]); zb = g["bas"] * k; m = int((Zb - zb) / pm); rf = g["tour"] / math.tau; serre = g.get("taille", 0.); pente = g.get("pente", .006); pl, na = g.get("plis", (0., 9)); pieds = np.array([.5 * (p.Bf["foot.L"][0] + p.Bf["foot.R"][0]), c0[1] + g.get("recul", .0)])
    env = {}
    def rep2(j): f = j / m; q = c0 + (pieds - c0) * f * .6 * min(1, (Zb - zb) / 1.0); return np.array([q[0], q[1], Zb - j * (Zb - zb) / m]), np.array([1., 0, 0]), np.array([0, 1., 0])
    def ray2(j, th, r, r0):
        f = j / m; zz = Zb - j * (Zb - zb) / m; c = rep2(j)[0][:2]; e = enveloppe(tr[np.abs(tr[:, 2] - zz) < .022][:, :2] - c, th) + g.get("aise_corps", .016); ov = 1 - g.get("ovale", .10) * np.cos(2 * th); q = lisse(f, 0, g.get("ouvert", 1.)); cible = r0 * (1 - q) + rf * ov * q
        if serre: e_t = e + .002; w = np.exp(-((zz - 1.05 * k) / .09) ** 2) * serre; cible = cible * (1 - w) + e_t * w
        cible = np.maximum(cible, e); cible = cible * (1 + pl * min(1, f * 1.8) * np.sin(na * th + .8 * np.sin(2 * th) + 1)); return np.maximum(np.maximum(r - pente, np.minimum(cible, r + pente)), e if serre else 0)
    anneaux(b_, bas, m, rep2, ray2, 1, (Zb - zb) / m, g.get("double", 0)); o, A = en_maillage(b_, g["nom"]); A["m"] = m; A["Zb"] = Zb; A["r"] = (np.hypot(*(X[:, :2] - c0).T).mean(), rf, Zb - zb)
    # épingles : le tour du cou seulement ; le reste repose sur les épaules
    v = A["v0"]; zn = p.Ba["neck01"]; d = np.hypot(v[:, 0], (v[:, 1] - zn[1]) * 1.05); R_ = g.get("tenue", (.100, .150)); pin = (1 - lisse(d, R_[0] * k, R_[1] * k)) * lisse(v[:, 2], 1.33 * k, 1.36 * k); NF = g.get("NF", 78)
    if g.get("ceint"): zt, f_ = g["ceint"]; pin = np.maximum(pin, f_ * np.clip(1 - np.abs(v[:, 2] - zt * k) / .02, 0, 1) * (A["zo"] < 2))
    oc = collision("corps", p.Va, p.F, p.E, 4, 34); ob = [oc]
    if p.pant is not None: ob.append(collision("dessous", p.pant[0], p.pant[1]))
    if p.sac is not None: ob.append(collision("sac", p.sac[0], p.sac[1]))
    V, F = simuler(o, pin, NF, g.get("raide", 1.2), g.get("tension", 22), g.get("cis", 9), g.get("masse", .30), g.get("qualite", 6), g.get("auto", False), g.get("air", 1.2)); nettoyer(o, *ob)
    V = adoucir(V, F, g.get("doux", 2), .35, (1 - pin * .7)); V, nb = degager(V, p.Vf, p.F, .0035); V = adoucir(V, F, 1, .25); dit(g["nom"], "%d sommets, %d ramenés hors de la peau" % (len(V), nb)); A["f"], A["v"], A["pin"] = F, V, pin; return A


def tour_cou(A):
    L = [q for q in coiffes.cycles_bord(A["f"]) if len(q) > 16]; q = max(L, key=lambda q: A["v0"][q][:, 2].mean() - 3 * abs(A["v0"][q][:, 0].mean())); return A["v0"][q]


def uv_haut(p, A, evase=False):
    """dépliage en mètres : buste et bas autour du corps (couture devant), manches autour du bras (couture dessous)"""
    F, v, rep, zo, ax = A["f"], A["v0"], A["rep"].astype(np.float64), A["zo"], A["ax"]; n = len(v); cA = p.Ba; ep = p.B0["upperarm01.L"]; k = p.k; U = np.zeros((len(F), 4, 2)); patch = zo < .5
    dem = np.where(patch, np.abs(rep[:, 0]) - (ep[0] + .012 * k + .020 * np.clip((rep[:, 2] - (ep[2] - .09 * k)) / (.13 * k), -.5, 1.2)), np.where(zo > 1.5, .15, -.15)); man = dem[F].mean(1) > 0
    c0 = v[patch & (dem < -.02)][:, :2].mean(0); th = np.arctan2(v[:, 0] - c0[0], v[:, 1] - c0[1]); tf = th[F]; ref = tf[:, :1]; tf = ref + (tf - ref + math.pi) % math.tau - math.pi; r0, rf, L = A["r"]; zc = A["Zb"]
    h = np.where(patch, v[:, 2], zc - rep[:, 1]); U[..., 0] = tf * .175; U[..., 1] = h[F]
    if evase:
        ka = max((rf - r0) / L, .05); jupe = (zo[F] == 1).any(1); s = np.where(patch, 0, rep[:, 1]); pan = np.floor((tf.mean(1) + math.pi) / (math.tau / 6)); tp = -math.pi + (pan + .5) * math.tau / 6; ph = (tf - tp[:, None]) * ka; ro = r0 / ka + s[F]; U[jupe, :, 0] = (ro * np.sin(ph) + pan[:, None] * .31)[jupe]; U[jupe, :, 1] = (-ro * np.cos(ph) + r0 / ka + pan[:, None] * .17 + zc)[jupe]
    for sg, s in ((1, "L"), (-1, "R")):
        q = man & (v[F][..., 0].mean(1) * sg > 0); A_, C = cA["upperarm01." + s], cA["lowerarm01." + s]; d1 = (C - A_) / np.linalg.norm(C - A_); f1 = np.array([0, 0, 1.]); f1 -= d1 * (f1 @ d1); f1 /= np.linalg.norm(f1); f2 = np.cross(d1, f1); X = v - A_; X = X - (X @ d1)[:, None] * d1; a = np.arctan2(X @ f2, X @ f1); af = a[F]; ref = af[:, :1]; af = ref + (af - ref + math.pi) % math.tau - math.pi; tt = np.where(patch, (v - A_) @ d1, 0); m_ = zo == (2 if sg > 0 else 3); base = float(tt[patch & (dem > 0) & (v[:, 0] * sg > 0)].max()) if (patch & (dem > 0) & (v[:, 0] * sg > 0)).any() else 0; tt = np.where(m_, base + rep[:, 1], tt)
        U[q, :, 0] = (af * .080 + 1.3 * sg)[q]; U[q, :, 1] = (-tt[F])[q]
    A["dem"] = dem; b = tour_cou(A); zn = b[:, 2].max(); A["enc"] = np.where(patch, np.sqrt(((v[:, None, :2] - b[None, ::3, :2]) ** 2).sum(-1).min(1)) + np.maximum(0, zn - .15 - v[:, 2]) * 2., 1.); return U.astype(np.float32)


# ------------------------------------------------------------------ pantalon
def pantalon(p, g):
    k, V0 = p.k, p.V0; x, y, z = V0.T; zt = g.get("ceinture", 1.045) * k; en = float(p.B0["upperleg01.L"][2]); zf = en - g.get("fourche", .115) * k; corps = p.bras < .3; V = p.Va; N = p.Na; garder = corps & (z < zt + .012) & (z > zf); aise = np.full(p.n, g.get("aise", .010)); aise += .006 * lisse(-z, -(en + .02), -zf)
    b_ = morceau(p, garder, aise, doux=5); B_, _ = boucles(b_); B_ = [L for L in B_ if len(L) > 16]; lr = b_.verts.layers.float_vector["rep"]; moy = lambda L: np.mean([v[lr] for v in L], 0); dit("bords pantalon", [(len(L), np.round(moy(L), 3).tolist()) for L in B_]); jambes = [L for L in B_ if abs(moy(L)[0]) > .03]; pm = .0125; mil = .5 * (p.Bf["upperleg01.L"][0] + p.Bf["upperleg01.R"][0]); vj = {}
    for L in jambes:
        s = "L" if moy(L)[0] > 0 else "R"; sg = 1 if s == "L" else -1; Zb = np.mean([v.co.z for v in L]); X = np.array([v.co for v in L]); c0 = X.mean(0); ge, ch = p.Bf["lowerleg01." + s], p.Bf["foot." + s]; zb = p.sol + g.get("bas", .030); m = int((Zb - zb) / pm)
        for v in L: v.co.z += (Zb - v.co.z) * .8
        Vj = p.Va[(p.Va[:, 0] - mil) * sg > 0]; Vj = Vj[Vj[:, 2] < Zb + .03]
        if p.sh: q = p.shoes[0]; Vj = np.concatenate([Vj, q[(q[:, 0] - mil) * sg > 0]])
        def axe(zz, c0=c0, ge=ge, ch=ch, Zb=Zb): f = np.clip((Zb - zz) / (Zb - ge[2]), 0, 1); h = np.clip((ge[2] - zz) / (ge[2] - ch[2]), 0, 1); q = c0[:2] * (1 - f) + (ge[:2] + [0, .012]) * f; return q * (1 - h) + (ch[:2] + [0, .010]) * h if h > 0 else q
        def rep(j, Zb=Zb, zb=zb, m=m): zz = Zb - j * (Zb - zb) / m; q = axe(zz); return np.array([q[0], q[1], zz]), np.array([1., 0, 0]), np.array([0, 1., 0])
        rg, rb = g.get("genou", .46) / math.tau, g.get("tour", .43) / math.tau
        def ray(j, th, r, r0, Zb=Zb, zb=zb, m=m, ge=ge, sg=sg):
            zz = Zb - j * (Zb - zb) / m; c = rep(j)[0]; Q = Vj[np.abs(Vj[:, 2] - zz) < .020][:, :2] - c[:2]; e = enveloppe(Q, th) + .007; f = lisse(Zb - zz, 0, Zb - ge[2]); h = lisse(ge[2] - zz, 0, ge[2] - zb); cible = r0 * (1 - f) + (rg * (1 - h) + rb * h) * f; cible = np.maximum(cible, e); cible = np.clip(cible, r - .004, r + .004); cible = np.maximum(cible, e * (e < r + .01)); d = (c[0] - mil) * sg - .004; cs = -np.cos(th) * sg; return np.where(cs > .05, np.minimum(cible, d / np.maximum(cs, .05)), cible)
        anneaux(b_, L, m, rep, ray, 2 if s == "L" else 3, (Zb - zb) / m); vj[s] = (Zb, m)
    o, A = en_maillage(b_, "pantalon"); v = A["v0"]; zz = v[:, 2]; pin = lisse(zz, zt - .10 * k, zt - .045 * k); C = [collision("corps", p.Va, p.F)]
    if p.sh: C.append(collision("souliers", p.shoes[0], p.shoes[1], frot=20))
    rl = v.copy(); al = g.get("ampleur", 1.035); jam = A["zo"] > 1.5; bas_ = v[jam][:, 2].min(); haut_ = v[jam][:, 2].max(); rl[:, 2] = np.where(jam, haut_ - (haut_ - v[:, 2]) * al, v[:, 2])     # un peu trop long : les plis se posent sur le soulier
    V, F = simuler(o, pin, g.get("NF", 46), g.get("raide", 2.0), g.get("tension", 25), g.get("cis", 10), g.get("masse", .35), 6, False, 1.2, rl); nettoyer(o, *C); V = adoucir(V, F, 2, .35, 1 - pin * .6); V, nb = degager(V, p.Va, p.F, .0035)
    if p.sh: V, n2 = degager(V, p.shoes[0], p.shoes[1], .003); nb += n2
    dit("pantalon", len(V), "sommets,", nb, "ramenés"); A["f"], A["v"], A["pin"] = F, V, pin; return A


def uv_pantalon(p, A):
    """u : autour de la jambe depuis la couture extérieure (m), v : hauteur ; attribut : distance signée aux coutures"""
    F, v, zo, rep = A["f"], A["v0"], A["zo"], A["rep"]; U = np.zeros((len(F), 4, 2)); mil = .5 * (p.Bf["upperleg01.L"][0] + p.Bf["upperleg01.R"][0]); cote = np.where(v[F][..., 0].mean(1) > mil, 1, -1); c = np.array([mil, v[zo < .5][:, 1].mean()])
    for sg, s in ((1, "L"), (-1, "R")):
        q = cote == sg; ge, ch, ha = p.Bf["lowerleg01." + s], p.Bf["foot." + s], p.Bf["upperleg01." + s]; z = v[:, 2]; cx = np.where(z > ha[2] - .1, mil + (ha[0] - mil) * .9, np.interp(z, [ch[2], ge[2], ha[2] - .1], [ch[0], ge[0], ha[0]])); cy = np.interp(z, [ch[2], ge[2], ha[2]], [ch[1] + .01, ge[1] + .012, c[1]]); a = np.arctan2(v[:, 1] - cy, (v[:, 0] - cx) * sg); af = a[F]; ref = af[:, :1]; af = ref + (af - ref + math.pi) % math.tau - math.pi; U[q, :, 0] = (af * .080 * sg + sg)[q]; U[q, :, 1] = v[F][q][..., 2]
        A["ang_" + s] = a
    return U.astype(np.float32)


# ------------------------------------------------------------------ jupe droite (étudiante, conseillère) ou pagne noué (marchande) : du creux des reins au bas
def jupe(p, g):
    k, V0 = p.k, p.V0; x, y, z = V0.T; zt = g.get("ceinture", 1.05) * k; zc = g.get("zc", .93) * k; corps = (p.bras < .3); garder = corps & (z < zt + .012) & (z > zc - .012); b_ = morceau(p, garder, np.full(p.n, g.get("aise", .009)), doux=6); B_, _ = boucles(b_); B_ = [L for L in B_ if len(L) > 16]; bas = min(B_, key=lambda L: np.mean([v.co.z for v in L])); Zb = np.mean([v.co.z for v in bas]); X = np.array([v.co for v in bas]); c0 = X.mean(0)[:2]
    for v in bas: v.co.z = Zb
    pm = .0125; zb = g["bas"] * k; m = int((Zb - zb) / pm); tr = p.Va[corps & (p.Va[:, 2] < 1.2 * k)]; rf = g["tour"] / math.tau; pieds = np.array([.5 * (p.Bf["foot.L"][0] + p.Bf["foot.R"][0]), c0[1] + g.get("recul", .0)]); pl, na = g.get("plis", (.0, 9))
    def rep(j): f = j / m; q = c0 + (pieds - c0) * f * .6 * min(1, (Zb - zb) / .8); return np.array([q[0], q[1], Zb - j * (Zb - zb) / m]), np.array([1., 0, 0]), np.array([0, 1., 0])
    def ray(j, th, r, r0): f = j / m; zz = Zb - j * (Zb - zb) / m; c = rep(j)[0][:2]; e = enveloppe(tr[np.abs(tr[:, 2] - zz) < .022][:, :2] - c, th) + g.get("aise_corps", .011); q = lisse(f, 0, 1.); cible = np.maximum(r0 * (1 - q) + rf * (1 - .10 * np.cos(2 * th)) * q, e); cible = cible * (1 + pl * min(1, 2 * f) * np.sin(na * th + .8 * np.sin(2 * th))); return np.maximum(r - g.get("rentre", .003), np.minimum(cible, r + .007))
    anneaux(b_, bas, m, rep, ray, 1, (Zb - zb) / m, g.get("double", 0)); o, A = en_maillage(b_, "jupe"); A["m"], A["Zb"], A["r"] = m, Zb, (np.hypot(*(X[:, :2] - c0).T).mean(), rf, Zb - zb); v = A["v0"]; pin = lisse(v[:, 2], zt - .075 * k, zt - .03 * k); C = [collision("corps", p.Va, p.F)]
    V, F = simuler(o, pin, g.get("NF", 50), g.get("raide", 2.2), g.get("tension", 25), 10, .32, 6, False, 1.2); nettoyer(o, *C); V = adoucir(V, F, 2, .35, 1 - pin * .6); V, nb = degager(V, p.Va, p.F, .0035); dit("jupe", len(V), "sommets,", nb, "ramenés"); A["f"], A["v"], A["pin"] = F, V, pin; return A


def uv_haut_jupe(p, A):
    """jupe et pagne : tour du corps en mètres (couture devant), hauteur"""
    F, v, rep, zo = A["f"], A["v0"], A["rep"], A["zo"]; patch = zo < .5; c0 = v[patch][:, :2].mean(0); th = np.arctan2(v[:, 0] - c0[0], v[:, 1] - c0[1]); tf = th[F]; ref = tf[:, :1]; tf = ref + (tf - ref + math.pi) % math.tau - math.pi; r0, rf, L = A["r"]; h = np.where(patch, v[:, 2], A["Zb"] - rep[:, 1]); return np.stack([tf * .5 * (r0 + rf), h[F]], -1).astype(np.float32)


# ------------------------------------------------------------------ pièces du personnage
def piece(p, nom, V, F, uv, matiere, sous=1, ep=0., **att):
    p.pieces.append(dict(nom=nom, v=np.asarray(V, np.float32), f=np.asarray(F, np.int32), uv=None if uv is None else np.asarray(uv, np.float32), matiere=matiere, sous=sous, ep=ep, att={a: np.asarray(b, np.float32) for a, b in att.items()}))


def tete_lisse(p):
    """efface le visage : l'avant de la tête est ramené à une forme lisse, les oreilles restent ; renvoie les poids utiles à la peau et aux cheveux"""
    V0 = p.V0; top = V0[:, 2].max(); T = V0[(V0[:, 2] > top - .155) & (np.abs(V0[:, 0]) < .078)]; c0 = np.array([0, (T[:, 1].min() + T[:, 1].max()) / 2, top - .118 * p.k]); D = V0 - c0; R = np.linalg.norm(D, axis=1); U = D / np.maximum(R, 1e-6)[:, None]; tr = (V0[:, 2] > top - .30) & (R < .19) & (p.bras < .1); av = -U[:, 1]; ears = groupe(p, "ears") > .5
    harm = lambda d, L=5: np.stack([d[:, 0] ** i * d[:, 1] ** j * d[:, 2] ** q for i in range(L + 1) for j in range(L + 1 - i) for q in range(L + 1 - i - j)], 1); ext = tr & (R > .055) & (U[:, 2] > -.80) & ~ears; B, y_ = harm(U[ext]), R[ext]; w = np.ones(len(y_))
    for _ in range(3): c_, *_r = np.linalg.lstsq(B * w[:, None], y_ * w, rcond=None); res = y_ - B @ c_; w = np.exp(-np.clip(-res / .012, 0, 4) ** 2)
    rf = harm(U) @ c_; mv = lisse(av, .10, .42) * lisse(U[:, 2], -.90, -.66) * tr * (~ears); mv = np.clip(flou(mv, p.F, 2), 0, 1) * (~ears); Rn = R * (1 - mv) + np.minimum(rf, R.max()) * mv; N0 = c0 + U * Rn[:, None]; N0[~tr] = V0[~tr]; p.cible_tete = N0; p.d_tete = N0 - V0; p.c0, p.U, p.R, p.tr = c0, U, Rn, tr; p.vis = np.clip(lisse(av, -.02, .30) * lisse(U[:, 2], -1.02, -.80) * tr, 0, 1)
    sc = groupe(p, "scalp"); sc = np.clip(sc, 0, 1); p.scalp = np.clip(flou(sc, p.F, 2), 0, 1); return N0


def a_la_tete(p, X): return np.asarray(X) @ p.Mt[:3, :3].T + p.Mt[:3, 3]


def corps_visible(p, garder):
    """la peau qui dépasse des vêtements, avec le visage effacé"""
    Vt = a_la_tete(p, p.V0 + p.d_tete); w = groupe(p, "head*", "jaw*", "special*", "oris*", "tongue*", "levator*", "orbicularis*", "temporalis*", "risorius*", "eye*", "neck03") ; w = np.clip(w, 0, 1) * p.tr; V = p.Vf + (a_la_tete(p, p.V0 + p.d_tete) - a_la_tete(p, p.V0)) * 1.0
    q = garder[p.F].any(1); idx, inv = np.unique(p.F[q], return_inverse=True); F = inv.reshape(-1, 4); piece(p, "corps", V[idx], F, p.uv[q], "peau", 1, 0., visage=p.vis[idx], cheveux=p.scalp[idx], rep=p.V0[idx]); p.Vtete = V; return V


def lampe_main(p, s):
    """point d'accroche de l'anse (creux des doigts) et angle de l'anse autour de la verticale"""
    B = p.Bf; a = np.mean([B["finger%d-2.%s" % (j, s)] for j in (2, 3, 4, 5)], 0); b = np.mean([B["finger%d-3.%s" % (j, s)] for j in (2, 3, 4, 5)], 0); ax = B["finger2-2." + s] - B["finger5-2." + s]; p.poing = a * .45 + b * .55; p.axe = math.atan2(ax[1], ax[0]); dit("poing", np.round(p.poing, 3), "axe %.0f°" % math.degrees(p.axe))


def ecrire(p, nom, **plus):
    D = dict(plus, H=p.H, sol=p.sol, tete_m=p.Mt, noms=np.array([q["nom"] for q in p.pieces]), matieres=np.array([q["matiere"] for q in p.pieces]), sous=np.array([q["sous"] for q in p.pieces]), ep=np.array([q["ep"] for q in p.pieces]), os_noms=np.array(list(p.Bf)), os_t=np.array(list(p.Bf.values())))
    if getattr(p, "poing", None) is not None: D["poing"], D["axe"] = p.poing, p.axe
    for q in p.pieces:
        D[q["nom"] + "/v"], D[q["nom"] + "/f"] = q["v"], q["f"]
        if q["uv"] is not None: D[q["nom"] + "/uv"] = q["uv"]
        if "mi" in q: D[q["nom"] + "/mi"] = q["mi"]
        for a, b in q["att"].items(): D[q["nom"] + "/a_" + a] = b
    np.savez_compressed(OUT + "/gens_%s.npz" % nom, **D); dit("ECRIT", nom, [(q["nom"], len(q["v"]), len(q["f"])) for q in p.pieces])


if __name__ == "__main__":
    import bl_gens_tenues as tenues
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        c = GENS[nom]; p = creer(c); p.pieces = []; p.pant = p.sac = None; poser(p); tete_lisse(p); tenues.habiller(sys.modules[__name__], p, nom, c)
