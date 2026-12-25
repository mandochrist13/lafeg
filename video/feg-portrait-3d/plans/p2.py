"""Plan 2 « La porte » : un homme de dos, minuscule, devant une porte monumentale qui s'ouvre ; le jour entre. (24 i/s, 102 images)
Géométrie et rythme partagés avec la finition : p2_commun.py. Repère : la porte est dans le plan y = 0, la salle du côté y < 0."""
import sys, os
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_H, "..", "tools"), _H]
from b3d import *
from mathutils import Euler
import numpy as np
import p2_commun as G
from p2_commun import Z0, YM, RV, RP, ZS, EP, CHAN, JEU, AXE, LARG, BAS, Y1, HOMME, LAST
S = reset(); rng = np.random.default_rng(29)
SOL_Y0, MUR_X, HAUT = -27.0, 7.2, 11.0                                  # fond de la salle derrière la caméra, murs des bas-côtés, plafond
PIL_X, PIL_C, PIL_Y = 4.30, 1.15, (-3.75, -8.95, -14.15, -19.35, -24.55)  # piliers : entraxe à l'axe, côté, rangées


# ================================================================ outils de forme
def nd(t, typ, ent=None, **props):
    """nœud ; ent : {nom ou rang d'entrée: valeur ou sortie d'un autre nœud}"""
    n = t.nodes.new(typ)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (ent or {}).items():
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n


def maille(name, V, F, mat=None, uv=None, lisse=True, attr=None, lier=True):
    """maillage de quadrilatères écrit d'un bloc ; uv : (N, 4, 2) ; attr : {nom: valeur par sommet}"""
    V = np.asarray(V, np.float32).reshape(-1, 3); F = np.asarray(F, np.int32).reshape(-1, 4); me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.full(len(F), lisse)); me.update(calc_edges=True)
    if uv is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    for k, v in (attr or {}).items(): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32).ravel())
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); return link(o) if lier else o


def bruit(P, graine=0, o=3):
    """bruit de valeur 3D en 0..1, o octaves ; P : (..., 3)"""
    P = np.asarray(P, float); out = 0.0; a = 1.0; tot = 0.0
    for k in range(o):
        q = P * 2.0**k + 17.3 * k; i = np.floor(q); u = q - i; u = u * u * (3 - 2 * u); v = 0.0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    h = (np.sin((i[..., 0] + dx) * 127.1 + (i[..., 1] + dy) * 311.7 + (i[..., 2] + dz) * 74.7 + (graine + k) * 19.19) * 43758.5453) % 1.0
                    v = v + h * (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
        out = out + a * v; tot += a; a *= .5
    return out / tot


_gab = {}


def gabarit(n, faces):
    if (n, faces) in _gab: return _gab[n, faces]
    m = [k + 4 for k in n]; idx, T, Q, A = {}, [], [], []
    for fc in faces.split(","):
        ax = "xyz".index(fc[1]); s = m[ax] if fc[0] == "+" else 0; u, v = ((1, 2), (0, 2), (0, 1))[ax]
        for i in range(m[u]):
            for j in range(m[v]):
                q = []
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    t = [0, 0, 0]; t[ax], t[u], t[v] = s, a, b; t = tuple(t)
                    if t not in idx: idx[t] = len(T); T.append(t)
                    q.append(idx[t])
                Q.append(q if (fc[0] == "+") == (ax != 1) else q[::-1]); A.append(ax)
    _gab[n, faces] = np.array(T), np.array(Q), np.array(A); return _gab[n, faces]


def blocs(name, C, H, R, mat, rects, n=(3, 1, 2), faces="-y,-x,+x,-z,+z", rot=None, base=None, plie=None, amp=.004, freq=4.0, usure=.6, graine=1, creuse=True):
    """pierres taillées aux arêtes usées. C : centres (B, 3), H : demi-dimensions, R : arrondi ; rects : pierres photographiées (UV) ;
    base = (origine, ex, ey, ez) : repère du mur (la face visible regarde -ey) ; plie : déformation finale (arcs)."""
    C, H = np.asarray(C, float), np.asarray(H, float); B = len(C); R = np.minimum(np.broadcast_to(np.asarray(R, float), (B,)), H.min(1) * .9); T, Q, A = gabarit(n, faces); r = np.random.default_rng(graine)
    axes = []
    for a in range(3):
        h, k = H[:, a], n[a]; mid = (-h + R)[:, None] + (2 * (h - R))[:, None] * (np.arange(k + 1) / k)[None]; axes.append(np.c_[-h, -h + .586 * R, mid, h - .586 * R, h][:, T[:, a]])
    q = np.stack(axes, -1); lim = (H - R[:, None])[:, None]; inn = np.clip(q, -lim, lim); d = q - inn; d /= np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9); p = inn + d * R[:, None, None]
    off = r.random((B, 1, 3)) * 50; W = (p + off) * freq; e = bruit(W, graine, 3); p = p + d * ((e - .5) * 2 * amp)[..., None]
    bord = np.clip((1 - np.abs(d).max(-1)) * 3.2, 0, 1); ec = np.clip(bruit(W * 1.7 + 9, graine + 5, 2) - .42, 0, 1) * 2.2; p = p - d * (bord * ec * usure * R[:, None] * 1.6)[..., None]
    if creuse:                                                                                                              # tout ce qui est dans le joint est encrassé
        a0 = "xyz".index(faces[1]); bord = np.maximum(bord, np.clip(((H[:, a0, None] - (1 if faces[0] == "+" else -1) * q[..., a0]) / R[:, None] - .5) * 1.6, 0, 1))
    if rot is not None: p = np.einsum("bij,bvj->bvi", rot, p)
    P = p + C[:, None]
    if plie: P = plie(P)
    if base: o_, ex, ey, ez = (np.array(k, float) for k in base); P = o_ + P[..., :1] * ex + P[..., 1:2] * ey + P[..., 2:] * ez
    # UV : chaque face reçoit une pierre photographiée de proportions voisines
    rc = np.asarray(rects, float); asp = np.log((rc[:, 2] - rc[:, 0]) / (rc[:, 3] - rc[:, 1])); uv = np.zeros((B, len(Q), 4, 2), np.float32)
    for ax in range(3):
        s = np.nonzero(A == ax)[0]
        if not len(s): continue
        u, v = ((1, 2), (0, 2), (0, 1))[ax]; want = np.log(H[:, u] / H[:, v]); cost = np.abs(asp[None] - want[:, None]) + r.random((B, len(rc))) * .55; k = cost.argmin(1); q4 = q[:, Q[s]]
        a = (q4[..., u] / H[:, None, None, u] + 1) / 2; b = (q4[..., v] / H[:, None, None, v] + 1) / 2; fl = r.random(B) < .5; a = np.where(fl[:, None, None], 1 - a, a)
        x0, y0, x1, y1 = (rc[k, i][:, None, None] for i in range(4)); uv[:, s] = np.stack([x0 + a * (x1 - x0), 1 - y1 + b * (y1 - y0)], -1)
    F = Q[None] + (np.arange(B) * len(T))[:, None, None]; t = np.repeat(r.random(B), len(T))
    return maille(name, P, F, mat, uv, True, {"teinte": t, "arete": bord})


def assises(z0, z1, h=(.36, .50)):
    """hauteurs des rangs de pierre entre z0 et z1"""
    zs = [z0]
    while zs[-1] < z1 - .001: zs.append(zs[-1] + rng.uniform(*h))
    k = (z1 - z0) / (zs[-1] - z0); return [z0 + (z - z0) * k for z in zs]


def appareil(zs, u0, u1, trou=None, l=(.55, 1.15), joint=.013):
    """pierres d'un mur appareillé : (centres, demi-dimensions) dans le repère du mur ; trou(z0, z1) → demi-largeur à laisser vide ou 0"""
    C, H = [], []
    for a, b in zip(zs, zs[1:]):
        t = trou(a, b) if trou else 0; seg = [(u0, -t), (t, u1)] if t > 0 else [(u0, u1)]
        for s0, s1 in seg:
            x = [s0]
            while x[-1] < s1 - .001: x.append(x[-1] + rng.uniform(*l) * (1.0 if len(x) > 1 else rng.uniform(.45, 1)))
            k = (s1 - s0) / (x[-1] - s0); x = [s0 + (q - s0) * k for q in x]
            for p, q in zip(x, x[1:]):
                C.append(((p + q) / 2, .10 + rng.normal(0, .007), (a + b) / 2)); H.append(((q - p) / 2 - joint / 2, .10, (b - a) / 2 - joint / 2))
    return np.array(C), np.array(H)


# ================================================================ matières
MB = np.array([[140, 8, 465, 196], [477, 8, 770, 196], [783, 8, 1133, 196], [47, 210, 273, 396], [290, 210, 655, 396], [670, 210, 838, 396], [852, 210, 1036, 396], [22, 408, 370, 598], [383, 408, 567, 598],
               [580, 408, 1010, 600], [316, 616, 745, 798], [757, 616, 942, 798], [955, 616, 1302, 798], [12, 816, 182, 996], [196, 816, 512, 996], [525, 816, 638, 996], [650, 816, 1000, 996]]) / 1000.
FT = np.array([[118, 28, 326, 272], [342, 28, 551, 272], [563, 28, 690, 272], [815, 28, 1020, 272], [157, 288, 368, 515], [602, 285, 806, 517], [825, 285, 1143, 518], [32, 535, 203, 765], [220, 535, 538, 765],
               [554, 535, 682, 765], [698, 535, 906, 765], [160, 788, 368, 1015], [502, 788, 621, 1015], [634, 786, 948, 1015]]) / 1000.


def grimer(m, teinte=(1, 1, 1), var=.30, tache=(.42, 1.0), ech=.45, bas=None, rough=None, coule=0.0, crasse=.75):
    """vieillit une matière photographiée : ton propre à chaque pierre, grandes taches, humidité au pied des murs. bas = (z0, z1, couleur)."""
    t = m.node_tree; p = principled(m); src = p.inputs["Base Color"].links[0].from_socket
    a = nd(t, "ShaderNodeAttribute", attribute_name="teinte").outputs["Fac"]; pos = nd(t, "ShaderNodeNewGeometry").outputs["Position"]
    n1 = nd(t, "ShaderNodeTexNoise", {"Vector": pos, "Scale": ech, "Detail": 6.0, "Roughness": .62}).outputs[0]
    k = nd(t, "ShaderNodeMapRange", {0: a, 1: 0.0, 2: 1.0, 3: 1 - var, 4: 1 + var}).outputs[0]
    s = nd(t, "ShaderNodeMapRange", {0: n1, 1: .34, 2: .66, 3: tache[0], 4: tache[1]}).outputs[0]
    ks = nd(t, "ShaderNodeMath", {0: k, 1: s}, operation="MULTIPLY").outputs[0]; ar = nd(t, "ShaderNodeAttribute", attribute_name="arete").outputs["Fac"]
    ks = nd(t, "ShaderNodeMath", {0: ks, 1: nd(t, "ShaderNodeMapRange", {0: ar, 1: 0.0, 2: 1.0, 3: 1.0, 4: crasse}).outputs[0]}, operation="MULTIPLY").outputs[0]
    if coule:
        co = nd(t, "ShaderNodeTexNoise", {"Vector": nd(t, "ShaderNodeVectorMath", {0: pos, 1: (1.9, 1.9, .11)}, operation="MULTIPLY").outputs[0], "Scale": 1.0, "Detail": 5.0, "Roughness": .7}).outputs[0]
        ks = nd(t, "ShaderNodeMath", {0: ks, 1: nd(t, "ShaderNodeMapRange", {0: co, 1: .40, 2: .60, 3: 1 - coule, 4: 1.12}).outputs[0]}, operation="MULTIPLY").outputs[0]
    c = nd(t, "ShaderNodeVectorMath", {0: src, 1: teinte}, operation="MULTIPLY").outputs[0]
    c = nd(t, "ShaderNodeVectorMath", {0: c, "Scale": ks}, operation="SCALE").outputs[0]
    if bas:
        z = nd(t, "ShaderNodeSeparateXYZ", {0: pos}).outputs[2]; w = nd(t, "ShaderNodeMath", {0: n1, 1: 1.6}, operation="MULTIPLY").outputs[0]
        z = nd(t, "ShaderNodeMath", {0: z, 1: w}, operation="SUBTRACT").outputs[0]
        g = nd(t, "ShaderNodeMapRange", {0: z, 1: bas[0] - .8, 2: bas[1] - .8, 3: 1.0, 4: 0.0}, interpolation_type="SMOOTHSTEP").outputs[0]
        x = nd(t, "ShaderNodeMix", {}, data_type="RGBA"); t.links.new(g, x.inputs[0]); t.links.new(c, x.inputs[6]); cc = nd(t, "ShaderNodeVectorMath", {0: c, 1: bas[2]}, operation="MULTIPLY").outputs[0]; t.links.new(cc, x.inputs[7]); c = x.outputs[2]
        if rough: p.inputs["Specular IOR Level"].default_value = .4
    t.links.new(c, p.inputs["Base Color"]); return m


PIERRE = grimer(pbr("pierre", "p2_mur", 1.0, coords="UV", normal=1.0, rough=(.10, .85), tint=(1.15, 1.13, 1.10)), coule=.55, bas=(0.0, 1.5, (.42, .43, .40)))
MORTIER = material("mortier", (.085, .074, .060), .95)


def sol_mouille(name, tint, sec=(.30, .60), eau=.505):
    """dalles usées : photo de pierre, poli irrégulier, pellicule d'eau par plaques et dans les creux."""
    m = grimer(pbr(name, "floor_tiles_02", 1.0, coords="UV", normal=.9, rough=(.20, .75), tint=tint), var=.26, tache=(.55, 1.05), ech=.6, crasse=.35); t = m.node_tree; p = principled(m)
    pos = nd(t, "ShaderNodeNewGeometry").outputs["Position"]; col = p.inputs["Base Color"].links[0].from_socket; ru = p.inputs["Roughness"].links[0].from_socket
    a = nd(t, "ShaderNodeTexNoise", {"Vector": pos, "Scale": .55, "Detail": 5.0, "Roughness": .55, "Distortion": .4}).outputs[0]
    w = nd(t, "ShaderNodeMapRange", {0: a, 1: eau - .06, 2: eau + .07, 3: 0.0, 4: 1.0}, interpolation_type="SMOOTHSTEP").outputs[0]
    fin = nd(t, "ShaderNodeTexNoise", {"Vector": pos, "Scale": 7.0, "Detail": 4.0}).outputs[0]
    r0 = nd(t, "ShaderNodeMapRange", {0: fin, 1: .3, 2: .7, 3: sec[0], 4: sec[1]}).outputs[0]
    r1 = nd(t, "ShaderNodeMath", {0: ru, 1: r0}, operation="ADD").outputs[0]; r1 = nd(t, "ShaderNodeMath", {0: r1, 1: .62}, operation="MULTIPLY").outputs[0]
    rr = nd(t, "ShaderNodeMapRange", {0: w, 1: 0.0, 2: 1.0, 3: r1, 4: .26}).outputs[0]; rr = nd(t, "ShaderNodeMath", {0: rr, 1: nd(t, "ShaderNodeMath", {0: nd(t, "ShaderNodeAttribute", attribute_name="arete").outputs["Fac"], 1: .7}, operation="MULTIPLY").outputs[0]}, operation="ADD", use_clamp=True).outputs[0]; t.links.new(rr, p.inputs["Roughness"])
    k = nd(t, "ShaderNodeMapRange", {0: w, 1: 0.0, 2: 1.0, 3: 1.0, 4: .52}).outputs[0]
    t.links.new(nd(t, "ShaderNodeVectorMath", {0: col, "Scale": k}, operation="SCALE").outputs[0], p.inputs["Base Color"])
    sec_ = nd(t, "ShaderNodeMapRange", {0: nd(t, "ShaderNodeAttribute", attribute_name="arete").outputs["Fac"], 1: .1, 2: .8, 3: .85, 4: 0.0}).outputs[0]; cw = nd(t, "ShaderNodeMath", {0: w, 1: sec_}, operation="MULTIPLY").outputs[0]; t.links.new(cw, p.inputs["Coat Weight"]); p.inputs["Coat Roughness"].default_value = .11; p.inputs["Coat IOR"].default_value = 1.33
    on = nd(t, "ShaderNodeTexNoise", {"Vector": pos, "Scale": 5.0, "Detail": 2.0}).outputs[0]
    t.links.new(nd(t, "ShaderNodeBump", {"Height": on, "Strength": 1.0, "Distance": .0025}).outputs[0], p.inputs["Coat Normal"]); return m


DALLE = sol_mouille("dalle", (.60, .57, .53))
TERRE = material("terre", (.030, .026, .021), .9)
BOIS = pbr("bois", "medieval_wood", 3.1, coords="UV", normal=1.1, rough=(.05, .95), tint=(1.10, .98, .84))
FER = pbr("fer", "rust_coarse_01", .9, coords="Object", normal=.8, rough=(-.05, .85), tint=(.20, .17, .16), blend=.3); principled(FER).inputs["Metallic"].default_value = .55


# ================================================================ salle : murs, arc de la porte, piliers, arcades
def anneau(a, b, z=None):
    """demi-largeur interdite à un rang de pierres : le rang doit rester caché derrière les claveaux"""
    r = RV + .32
    if a < ZS: return RV + .28 if b <= ZS + .01 else max(RV + .28, 0)
    return math.sqrt(max(r * r - (a - ZS)**2, 0)) if a - ZS < r else 0


zf = assises(0, ZS) + assises(ZS, HAUT)[1:]
C, H = appareil(zf, -MUR_X - .3, MUR_X + .3, anneau)
blocs("mur_porte", C, H, rng.uniform(.012, .026, len(C)), PIERRE, MB, base=((0, .07, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), graine=3)
# fond de mortier du mur, percé : quatre panneaux et un anneau
def panneau(name, pts, mat): return mesh(name, pts, [(0, 1, 2, 3)], mat)
for s in (-1, 1): panneau("mortier", [(s * (RV + .2), .105, 0), (s * (MUR_X + .4), .105, 0), (s * (MUR_X + .4), .105, HAUT + .2), (s * (RV + .2), .105, HAUT + .2)], MORTIER)
panneau("mortier", [(-RV - .3, .105, ZS + RV + .2), (RV + .3, .105, ZS + RV + .2), (RV + .3, .105, HAUT + .2), (-RV - .3, .105, HAUT + .2)], MORTIER)
n = 48; a = np.linspace(0, math.pi, n + 1); ri, re = RV + .2, RV * 1.62; V = np.r_[np.c_[ri * np.cos(a), np.full(n + 1, .106), ZS + ri * np.sin(a)], np.c_[re * np.cos(a), np.full(n + 1, .106), ZS + re * np.sin(a)]]
maille("mortier", V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], MORTIER, lisse=False)


def claveaux(name, r0, r1, y0, y1, N, zc, mat=PIERRE, a0=0.0, a1=math.pi, R=.02, faces="-y,-z,-x,+x,+z", xc=0.0, axe="y", graine=7, creuse=False):
    """arc de pierres taillées : rayon intérieur r0, extérieur r1, de y0 à y1 ; axe : direction de l'épaisseur"""
    rm = (r0 + r1) / 2; w = rng.uniform(.88, 1.12, N); e = np.r_[0, np.cumsum(w)] / w.sum() * (a1 - a0) * rm; C = np.c_[(e[1:] + e[:-1]) / 2, np.full(N, (y0 + y1) / 2) + rng.normal(0, .004, N), rng.normal(0, .004, N)]
    H = np.c_[(e[1:] - e[:-1]) / 2 - .006, np.full(N, (y1 - y0) / 2), np.full(N, (r1 - r0) / 2)]
    def plie(P):
        an = a0 + P[..., 0] / rm; r = rm + P[..., 2]; u, v = -r * np.cos(an), r * np.sin(an)       # parcours de gauche à droite : repère direct
        return np.stack([xc + u, P[..., 1], zc + v], -1) if axe == "y" else np.stack([-P[..., 1], xc + u, zc + v], -1)
    return blocs(name, C, H, R, mat, MB, n=(2, 2, 2), faces=faces, plie=plie, graine=graine, creuse=creuse)


def piedroits(name, x, y0, y1, zs, larg, mat=PIERRE, graine=8, R=.02, faces=("-y,-x,+x,-z,+z",)):
    """montants de l'arc : pierres alternées ; larg = (courte, longue) ; x : face du passage"""
    for s in (-1, 1):
        C, H = [], []
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            w = larg[i % 2]; C.append((s * (x + w / 2), (y0 + y1) / 2 + rng.normal(0, .004), (a + b) / 2)); H.append((w / 2, (y1 - y0) / 2, (b - a) / 2 - .006))
        blocs(name, C, H, R, mat, MB, n=(2, 2, 2), faces=faces[0], graine=graine + s, creuse=False)


zj = [z for z in zf if z <= ZS + .001]
claveaux("arc_porte", RV + .035, RV + .66, 0.0, .30, 19, ZS); piedroits("montants", RV + .035, 0.0, .30, zj, (.56, .86))
for i, (ya, yb) in enumerate(((EP + .02, 1.05), (1.05, 1.90), (1.90, Y1))):                                      # passage dans l'épaisseur de la muraille
    claveaux("voute_passage", RP, RP + .5, ya, yb, 15, ZS, graine=20 + i); piedroits("passage", RP, ya, yb, zj, (.5, .5), graine=30 + 3 * i)
# la muraille elle-même ne laisse rien passer : coque derrière les pierres
def coque(y, r):
    n = 40; a = np.linspace(0, math.pi, n + 1); xs, zs = r * np.cos(a), ZS + r * np.sin(a); L = [(r, 0.0)] + list(zip(xs, zs)) + [(-r, 0.0)]; o = [(12.0, 0.0), (12.0, 14.0), (-12.0, 14.0), (-12.0, 0.0)]
    V, F = [], []
    def q(*p): i = len(V); V.extend([(x, y, z) for x, z in p]); F.append((i, i + 1, i + 2, i + 3))
    q((r, 0), (12, 0), (12, 14), (r, 14)); q((-12, 0), (-r, 0), (-r, 14), (-12, 14))
    for (x0, z0), (x1, z1) in zip(L[1:], L[2:-1]): q((x1, z1), (x0, z0), (x0, 14), (x1, 14))
    mesh("coque", V, F, MORTIER)
coque(EP + .06, RP + .06); coque(Y1 - .02, RP + .06)
# murs des bas-côtés, mur du fond, plafond
for s in (-1, 1):
    C, H = appareil(assises(0, 9.0, (.42, .58)), 0, 24.5, l=(.7, 1.4)); base = ((-MUR_X, -24.5, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1)) if s < 0 else ((MUR_X, 0, 0), (0, -1, 0), (1, 0, 0), (0, 0, 1))
    blocs("mur_cote", C, H, .02, PIERRE, MB, n=(2, 1, 2), base=base, graine=40 + s)
    box("coque", (.4, 34, 16), (s * (MUR_X + .24), -13, 6), MORTIER)
box("coque", (16, .4, 16), (0, SOL_Y0 - .2, 6), MORTIER); box("coque", (16, 33, .4), (0, -11.5, HAUT + .2), MORTIER)
# piliers
for s in (-1, 1):
    for j, yp in enumerate(PIL_Y[:4]):
        zp = [.36] + assises(.36, 5.05, (.42, .56))[1:]; C, H = [], []
        for i, (a, b) in enumerate(zip(zp, zp[1:])):
            h = (b - a) / 2 - .006; q = PIL_C / 2; w = rng.uniform(.40, .60)
            for u0, u1 in ((0, w), (w, 1)):
                c, d = -q + PIL_C * (u0 + u1) / 2, PIL_C * (u1 - u0) / 2 - .006
                C.append((s * PIL_X + (c if i % 2 else 0), yp + (0 if i % 2 else c), (a + b) / 2)); H.append(((d if i % 2 else q), (q if i % 2 else d), h))
        k = len(C); C.append((s * PIL_X, yp, .17)); H.append((PIL_C / 2 + .11, PIL_C / 2 + .11, .185)); C.append((s * PIL_X, yp, 5.17)); H.append((PIL_C / 2 + .10, PIL_C / 2 + .10, .115))
        blocs("pilier", C, H, np.r_[rng.uniform(.014, .030, k), .05, .04], PIERRE, MB, n=(3, 3, 2), faces="-x,+x,-y,+y,-z,+z", amp=.005, usure=.9, graine=60 + 5 * j + s, creuse=False)
        box("noyau", (PIL_C - .06, PIL_C - .06, 5.2), (s * PIL_X, yp, 2.6), MORTIER)
    # arcades entre les piliers, et le mur de la nef au-dessus
    ys = [0.55] + list(PIL_Y[:4]); r = (PIL_Y[0] - PIL_Y[1] - PIL_C) / 2
    for j, (yb, ya) in enumerate(zip(ys, ys[1:])):
        c = (ya + yb) / 2 if j else ya + PIL_C / 2 + r
        claveaux("arcade", r, r + .5, -PIL_C / 2 - s * PIL_X, PIL_C / 2 - s * PIL_X, 13, 5.28, xc=c, axe="x", graine=90 + j, faces="-y,+y,-z,-x,+x", creuse=False)
    zn = assises(5.28, HAUT, (.42, .56)); cen = [((ya + yb) / 2 if j else ya + PIL_C / 2 + r) for j, (yb, ya) in enumerate(zip(ys, ys[1:]))]
    for cote in (-1, 1):                                                                                             # face nef et face bas-côté
        C, H = appareil(zn, -20.5, 0.1); ok = np.ones(len(C), bool)
        for c in cen:
            for sx in (-1, 1): ok &= np.hypot(C[:, 0] + sx * H[:, 0] - c, C[:, 2] - H[:, 2] - 5.28) > r + .06
        fx = s * PIL_X - s * cote * PIL_C / 2 * .97; vis = -s * cote                                                  # la face regarde vis·x
        base = ((fx, 0, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1)) if vis > 0 else ((fx, 0, 0), (0, -1, 0), (1, 0, 0), (0, 0, 1))
        if vis < 0: C = C * np.array([-1, 1, 1])
        blocs("mur_nef", C[ok], H[ok], .02, PIERRE, MB, n=(2, 1, 1), base=base, graine=110 + cote)

# ================================================================ sol : dalles usées, marche, seuil
def dalles(name, x0, x1, y0, y1, z, mat=DALLE, prof=(.70, 1.02), larg=(.78, 1.50), graine=5, n=(9, 7, 1), incl=.0045, creux=True):
    ys = [y0]
    while ys[-1] < y1 - .001: ys.append(ys[-1] + rng.uniform(*prof))
    k = (y1 - y0) / (ys[-1] - y0); ys = [y0 + (y - y0) * k for y in ys]; C, H = [], []
    for a, b in zip(ys, ys[1:]):
        xs = [x0 - rng.uniform(0, .6)]
        while xs[-1] < x1: xs.append(xs[-1] + rng.uniform(*larg))
        for p, q in zip(xs, xs[1:]):
            j = rng.uniform(.010, .022); C.append(((p + q) / 2, (a + b) / 2, z - .07 + rng.normal(0, .0028) - (.010 * math.exp(-((p + q) / 2 / 1.1)**2) if creux else 0))); H.append(((q - p) / 2 - j / 2, (b - a) / 2 - j / 2, .07))
    C, H = np.array(C), np.array(H); N = len(C); tx, ty, tz = rng.normal(0, incl, N), rng.normal(0, incl, N), rng.normal(0, .0035, N)
    pres = np.clip((np.hypot(np.maximum(np.abs(C[:, 0] - HOMME[0]) - H[:, 0], 0), np.maximum(np.abs(C[:, 1] - HOMME[1]) - H[:, 1], 0)) - .30) / .8, 0, 1); tx *= pres; ty *= pres; C[:, 2] = np.where(creux, z - .07 - .010 + (C[:, 2] - z + .08) * pres, C[:, 2])      # sous les pieds de l'homme : dalles d'aplomb
    rot = np.zeros((N, 3, 3)); rot[:, 0, 0] = rot[:, 1, 1] = rot[:, 2, 2] = 1; rot[:, 0, 2], rot[:, 2, 0] = ty, -ty; rot[:, 1, 2], rot[:, 2, 1] = -tx, tx; rot[:, 0, 1], rot[:, 1, 0] = -tz, tz
    return blocs(name, C, H, rng.uniform(.010, .022, N), mat, FT, n=n, faces="+z,-x,+x,-y,+y", rot=rot, amp=.0030, freq=2.6, usure=1.0, graine=graine)


dalles("sol", -MUR_X, MUR_X, -24.5, YM - .42, 0.0); dalles("palier", -MUR_X, MUR_X, YM + .52, EP + .3, Z0, graine=6)
xs = np.r_[-MUR_X, np.cumsum(rng.uniform(1.25, 1.95, 12)) - MUR_X]; xs = xs[xs < MUR_X + 1.5]                      # nez de la marche : longues pierres usées
C = np.c_[(xs[1:] + xs[:-1]) / 2, np.full(len(xs) - 1, YM + .25) + rng.normal(0, .006, len(xs) - 1), np.full(len(xs) - 1, Z0 - .15) + rng.normal(0, .003, len(xs) - 1)]; H = np.c_[(xs[1:] - xs[:-1]) / 2 - .008, np.full(len(xs) - 1, .262), np.full(len(xs) - 1, .15)]
blocs("marche", C, H, .026, DALLE, FT, n=(12, 4, 2), faces="+z,-y,-x,+x", amp=.005, freq=2.2, usure=1.3, graine=12)
dalles("pied_marche", -MUR_X, MUR_X, YM - .42, YM - .02, 0.0, prof=(.5, .6), graine=9)
for y0, y1, z, na, nb in ((-24.5, YM - .02, -.0165, 320, 420), (YM + .45, .30, Z0 - .0165, 260, 70), (.25, 10.6, Z0 - .036, 40, 60)):                    # terre tassée dans les joints, presque à fleur
    X, Y = np.meshgrid(np.linspace(-7.3, 7.3, na), np.linspace(y0, y1, nb)); P = np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3); P[:, 2] = z + (bruit(P * 2.3, 51, 3) - .5) * .008 - .010 * np.exp(-(P[:, 0] / 1.1)**2); i = (np.arange(nb - 1)[:, None] * na + np.arange(na - 1)[None]).ravel(); maille("terre", P, np.stack([i, i + 1, i + na + 1, i + na], 1), TERRE)
C = [(-1.42, .72, Z0 - .1), (.12, .70, Z0 - .1), (1.46, .72, Z0 - .1)]; H = [(.68, .52, .105), (.84, .52, .10), (.48, .52, .106)]
o = blocs("seuil", C, H, .03, DALLE, FT, n=(14, 8, 1), faces="+z,-y,+y,-x,+x", amp=.004, freq=2.0, usure=1.2, graine=13)
co = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co[:, 2] -= .022 * np.exp(-(co[:, 0] / .75)**2) * (co[:, 2] > Z0 - .06); o.data.vertices.foreach_set("co", co.ravel()); o.data.update()     # seuil creusé par les pas
# dehors : chaussée et parapets
dalles("chaussee", -3.4, 3.4, 1.24, 10.5, Z0 - .02, graine=14, n=(3, 3, 1), creux=False)
for s in (-1, 1):
    C, H = appareil([Z0 - .1, .55, .92], 0, 7.8, l=(.8, 1.4)); H[:, 1] = .22; C[:, 1] += .12
    blocs("parapet", C, H, .03, PIERRE, MB, n=(3, 2, 2), base=((-2.45, 2.75, 0), (0, 1, 0), (-1, 0, 0), (0, 0, 1)) if s < 0 else ((2.45, 10.55, 0), (0, -1, 0), (1, 0, 0), (0, 0, 1)), graine=70 + s)


# ================================================================ la porte
def pixels(path):
    im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[..., 0]


RELIEF = pixels(tex_files("medieval_wood")["disp"])
PL = 3.1                                                                                                                  # la photo couvre 2 m ; agrandie pour des planches de 20 à 30 cm
def gauchir(u): return u + .055 * np.sin(u * 5.1 + 1.0) + .035 * np.sin(u * 9.7 + 4.0)                                  # largeurs inégales
def releve(u, v, taille=PL):
    h, w = RELIEF.shape; x, y = (u / taille % 1) * w, (v / taille % 1) * h; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; g = lambda p, q: RELIEF[q % h, p % w]
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def solide(parts):
    """réunit des morceaux (V, F) en un seul maillage"""
    V, F, k = [], [], 0
    for v, f in parts: V.append(np.asarray(v, float)); F.append(np.asarray(f, int) + k); k += len(v)
    return np.concatenate(V), np.concatenate(F)
def boite(c, h, r=.004, n=(1, 1, 1)):
    T, Q, _ = gabarit(n, "-x,+x,-y,+y,-z,+z"); c, h = np.array(c, float), np.array(h, float); r = min(r, h.min() * .9); ax = []
    for a in range(3): mid = (-h[a] + r) + 2 * (h[a] - r) * np.arange(n[a] + 1) / n[a]; ax.append(np.r_[-h[a], -h[a] + .586 * r, mid, h[a] - .586 * r, h[a]][T[:, a]])
    q = np.stack(ax, -1); inn = np.clip(q, -(h - r), h - r); d = q - inn; d /= np.linalg.norm(d, axis=-1, keepdims=True); return c + inn + d * r, Q
def cylindre(p0, p1, r, n=14, r2=None):
    p0, p1 = np.array(p0, float), np.array(p1, float); t = (p1 - p0) / np.linalg.norm(p1 - p0); a = np.cross(t, [.3, .8, .5]); a /= np.linalg.norm(a); b = np.cross(t, a); q = np.arange(n) * math.tau / n; ring = lambda p, k: p + k * (np.cos(q)[:, None] * a + np.sin(q)[:, None] * b); r2 = r if r2 is None else r2; e = min(r, r2) * .18
    R_ = [ring(p0, .001), ring(p0, r - e), ring(p0 + t * e, r), ring(p1 - t * e, r2), ring(p1, r2 - e), ring(p1, .001)]; V = np.concatenate(R_); return V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(R_) - 1) for i in range(n)]
def tore(c, R_, r, ex, ez, n=22, m=8, etire=0.0):
    """anneau dans le plan (ex, ez) ; etire : longueur droite ajoutée selon ez (maillon)"""
    c, ex, ez = (np.array(k, float) for k in (c, ex, ez)); ny = np.cross(ez, ex); a = np.arange(n) * math.tau / n; b = np.arange(m) * math.tau / m; V = []
    for q in a:
        d = math.cos(q) * ex + math.sin(q) * ez; o = c + d * R_ + ez * etire / 2 * np.sign(math.sin(q)) * min(1, abs(math.sin(q)) * 3)
        V += [o + r * (math.cos(k) * d + math.sin(k) * ny) for k in b]
    return np.array(V), [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]
def clou(c, r, ny=(0, -1, 0)):
    """tête de clou bombée, à peine irrégulière"""
    c, k = np.array(c, float), np.array(ny, float); a = np.cross(k, [.2, .1, 1.0]); a /= np.linalg.norm(a); b = np.cross(k, a); q = np.arange(8) * math.tau / 8 + rng.random(); V = []
    for rr, h in ((1.0, -.05), (.92, .30), (.60, .58), (.02, .66)): V += [c + r * (rr * (math.cos(t) * a + math.sin(t) * b) + h * k) for t in q]
    return np.array(V), [(i * 8 + j, (i + 1) * 8 + j, (i + 1) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8) for i in range(3) for j in range(8)][::1]


def vantail(cote):
    """un vantail, origine sur l'axe des gonds, position fermée ; cote = +1 droit, -1 gauche. Renvoie l'objet bois (le fer est son enfant)."""
    n0 = -AXE[1]; du, dv = .0125, .0165; nu = int(LARG / du); us = np.linspace(-.03, LARG, nu + 1); xf = AXE[0] - us; top = ZS + np.sqrt(np.maximum(RV * RV - xf * xf, 0)) - .012 * (rng.random(nu + 1) - .3) * 0
    nv = int((ZS + RV - BAS) / dv); s = np.linspace(0, 1, nv + 1); U, SS = np.meshgrid(us, s); Zt = np.broadcast_to(top, U.shape); Z = BAS + (Zt - BAS) * SS; dec = 1.37 if cote > 0 else .30
    parts, uvs = [], []; k = 0; V, F, UV = [], [], []
    for face in (0, 1):
        GU = gauchir(U * cote + dec + face * .77); r = releve(GU, Z + face * .6 + dec); relief = .036 * (r - .55); uu = np.minimum(U, LARG - (CHAN if face else 0)); bord = np.clip(np.minimum(np.minimum(U + .03, LARG - U), np.minimum(Z - BAS, Zt - Z)) / .02, 0, 1); relief = relief * bord - .008 * (1 - bord)
        n_ = n0 - relief if face == 0 else n0 + EP + relief; P = np.stack([-cote * uu, n_, Z], -1).reshape(-1, 3); i = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]).ravel(); q = np.stack([i, i + 1, i + nu + 2, i + nu + 1], 1)
        if (cote > 0) == (face == 0): q = q[:, ::-1]
        T_ = np.stack([GU, Z + face * .6 + dec], -1).reshape(-1, 2) / 1.0; V.append(P); F.append(q + k); UV.append(T_[q]); k += len(P)
    m = (nu + 1) * (nv + 1); w = nu + 1; ij = lambda i, j: j * w + i                                                    # chants : bas, haut, bout libre, côté gonds
    for a in ([(ij(i, 0), ij(i + 1, 0)) for i in range(nu)], [(ij(i + 1, nv), ij(i, nv)) for i in range(nu)], [(ij(nu, j), ij(nu, j + 1)) for j in range(nv)], [(ij(0, j + 1), ij(0, j)) for j in range(nv)]):
        q = np.array([(p, m + p, m + r_, r_) for p, r_ in a]); q = q[:, ::-1] if cote < 0 else q; F.append(q); VV = np.concatenate(V)[q]; UV.append(np.stack([VV[..., 0] + VV[..., 1] * 1.0, VV[..., 2]], -1))
    bois = maille("vantail_%s" % ("d" if cote > 0 else "g"), np.concatenate(V), np.concatenate(F), BOIS, np.concatenate(UV), True)
    me = bois.data; ang = np.zeros(len(me.polygons), bool); ang[:2 * nu * nv] = True; me.polygons.foreach_set("use_smooth", ang)
    # ferrures de la face intérieure
    x = lambda u: -cote * u; yf = n0 - .006; P = []
    for z, lon, la in ((.55, 1.98, .066), (2.15, 1.90, .064), (3.85, 1.92, .064), (4.72, 1.30, .058)):
        z += BAS; sg = 8
        for i in range(sg):                                                                                                # penture forgée : s'amincit vers le bout, un peu ondulée
            a, b = lon * i / sg, lon * (i + 1) / sg; w = la * (1 - .42 * (i / sg)); P.append(boite((x((a + b) / 2 + .02), yf - .012 + rng.normal(0, .0015), z + rng.normal(0, .003)), ((b - a) / 2 + .004, .009, w), .004))
        P.append(boite((x(lon + .05), yf - .012, z), (.055, .009, .062), .006))
        for i, u in enumerate(np.arange(.16, lon, .235)): P.append(clou((x(u), yf - .020, z + (.026 if i % 2 else -.026)), .025 + rng.normal(0, .0015)))
        P.append(cylindre((0, 0, z - .085), (0, 0, z + .085), .044)); P.append(boite((x(.03), -.012, z), (.045, .016, .060), .006))                    # œil de la penture
    e = LARG - .055                                                                                                       # bande de rive cloutée au bout libre
    for a, b in ((BAS + .02, 2.0), (2.0, 4.0), (4.0, 5.6), (5.6, ZS + RV - .06)): P.append(boite((x(e), yf - .009, (a + b) / 2), (.046, .007, (b - a) / 2 - .003), .004))
    for z in np.arange(BAS + .12, ZS + RV - .1, .24): P.append(clou((x(e + rng.normal(0, .004)), yf - .015, z), .022))
    if cote > 0: P.append(boite((x(LARG - .36), yf - .010, Z0 + 1.38), (.17, .010, .13), .005)); P += [clou((x(LARG - .36 + a), yf - .018, Z0 + 1.38 + b), .014) for a in (-.14, .14) for b in (-.10, .10)]     # platine de serrure
    P.append(boite((x(LARG - .30), yf - .010, Z0 + 1.02), (.065, .010, .085), .006)); P.append(cylindre((x(LARG - .30), yf - .015, Z0 + 1.05), (x(LARG - .30), yf - .075, Z0 + 1.05), .013)); P.append(tore((x(LARG - .30), yf - .060, Z0 + 1.05 - .115), .115, .012, (1, 0, 0), (0, .10, 1)))     # anneau
    for u in (.62, 1.62):                                                                                                 # étriers de la barre (retirée)
        P.append(boite((x(u), yf - .010, Z0 + 1.62), (.05, .010, .20), .005)); P.append(boite((x(u), yf - .12, Z0 + 1.50), (.045, .11, .014), .005)); P.append(boite((x(u), yf - .225, Z0 + 1.60), (.045, .012, .115), .005))
    if cote < 0: P.append(cylindre((x(LARG - .15), yf - .035, BAS + .01), (x(LARG - .15), yf - .035, Z0 + 1.55), .016)); P += [boite((x(LARG - .15), yf - .022, z), (.05, .022, .022), .005) for z in (BAS + .12, .95, 1.55)]     # verrou à tige
    # face du dehors : trois bandes
    for z in (.6, 2.2, 3.9): P.append(boite((x(1.05), n0 + EP + .012, BAS + z), (1.02, .008, .055), .004)); P += [clou((x(u), n0 + EP + .018, BAS + z), .024, (0, 1, 0)) for u in np.arange(.15, 2.05, .23)]
    V, F = solide(P); fer = maille("ferrure", V, F, FER, None, True); fer.parent = bois
    bois.location = (cote * AXE[0], AXE[1], 0); return bois


VD, VG = vantail(1), vantail(-1)
P = []                                                                                                                    # gonds scellés dans les montants
for s in (-1, 1):
    for z in (.55, 2.15, 3.85, 4.72):
        z += BAS; P += [cylindre((s * AXE[0], AXE[1], z - .20), (s * AXE[0], AXE[1], z + .13), .026), boite((s * (AXE[0] + .12), AXE[1] + .01, z - .13), (.13, .024, .030), .005), boite((s * (AXE[0] + .24), AXE[1] + .06, z - .13), (.026, .07, .030), .005)]
V, F = solide(P); maille("gonds", V, F, FER, None, True)

# ================================================================ détails : barre de la porte, chaîne, anneau, gravats, feuilles mortes
def poser(o, loc, rot=(0, 0, 0)): o.location, o.rotation_euler = loc, rot; return o


CHENE = pbr("chene", "medieval_wood", 1.3, coords="Object", normal=0, bump=.8, rough=(.05, .95), tint=(.62, .50, .40), blend=.25)
V, F = solide([boite((0, 0, 2.42), (.115, .10, 2.42), .012, (2, 2, 30))]); V += (bruit(V * 3.1, 41, 3)[:, None] - .5) * .016 * np.array([1, 1, 0]); V[:, 0] += .02 * np.sin(V[:, 2] * 1.1)
poser(maille("barre", V, F, CHENE), (3.42, -1.02, Z0 + .01), (math.atan2(-.80, 4.7), math.radians(2.6), .10)); V, F = solide([boite((0, 0, z), (.123, .108, .028), .005) for z in (.30, 4.52)]); poser(maille("frettes", V, F, FER, None, True), (3.42, -1.02, Z0 + .01), (math.atan2(-.80, 4.7), math.radians(2.6), .10))
P = [boite((0, 0, 0), (.075, .012, .075), .005), cylindre((0, -.01, .02), (0, -.075, .02), .016), tore((0, -.062, -.085), .092, .013, (1, 0, 0), (0, .12, 1))] + [clou((a, -.012, b), .012) for a in (-.052, .052) for b in (-.052, .052)]          # anneau d'attache scellé dans un pilier
V, F = solide(P); ANN = maille("anneau", V, F, FER, None, True); poser(ANN, (PIL_X - .22, PIL_Y[2] - PIL_C / 2 - .004, 1.62)); o = ANN.copy(); link(o); poser(o, (-PIL_X + .1, PIL_Y[1] - PIL_C / 2 - .004, 1.60))
P = []; z = 0.0; k = 0                                                                                                    # chaîne : maillons croisés, crochet au bout
while z > -9.0: P.append(tore((0, 0, z), .021, .0075, *(((1, 0, 0), (0, 0, 1)) if k % 2 else ((0, 1, 0), (0, 0, 1))), n=14, m=6, etire=.052)); z -= .078; k += 1
P += [cylindre((0, 0, z + .02), (0, 0, z - .12), .011), boite((0, 0, z - .13), (.022, .022, .022), .008)]; q = np.linspace(-.5, 3.7, 12)
for a, b in zip(q, q[1:]): P.append(cylindre((.055 * math.sin(a), 0, z - .205 + .055 * math.cos(a)), (.055 * math.sin(b), 0, z - .205 + .055 * math.cos(b)), .0115 - .0022 * a / 3.7))
V, F = solide(P); CHAINE = poser(maille("chaine", V, F, FER, None, True), (-2.32, -13.35, HAUT))

def cailloux(name, n, graine, tirage, t=(.006, .032)):
    r = np.random.default_rng(graine); C = np.array([tirage(r) for _ in range(n)]); h = np.exp(r.uniform(np.log(t[0]), np.log(t[1]), n))[:, None] * r.uniform(.55, 1.2, (n, 3)); a = r.uniform(0, 6.28, n); c, s_ = np.cos(a), np.sin(a); rot = np.zeros((n, 3, 3)); rot[:, 0, 0] = c; rot[:, 0, 1] = -s_; rot[:, 1, 0] = s_; rot[:, 1, 1] = c; rot[:, 2, 2] = 1
    C[:, 2] += h[:, 2] * .8; return blocs(name, C, h, h.min(1) * .55, PIERRE, MB, n=(1, 1, 1), faces="+z,-x,+x,-y,+y", rot=rot, amp=.002, freq=30, usure=.8, graine=graine, creuse=False)


def au_pied(r):
    if r.random() < .55: s = r.choice((-1, 1)); y = r.choice(PIL_Y[:3]); e = PIL_C / 2 + .12 + abs(r.normal(0, .10)); u = r.uniform(-.75, .75); return (s * PIL_X - s * e, y + u, 0) if r.random() < .5 else (s * PIL_X + u, y - e, 0)
    if r.random() < .6: return (r.uniform(-6, 6), YM - .03 - abs(r.normal(0, .08)), 0)
    return (r.choice((-1, 1)) * r.uniform(2.5, 5.5), -.06 - abs(r.normal(0, .10)), Z0)


cailloux("gravats", 420, 81, au_pied); cailloux("poussieres", 260, 82, lambda r: (r.uniform(-3.6, 3.6), r.uniform(-17, -.4), 0.0), (.003, .010))
FEUILLE = material("feuille", (.16, .075, .030), .62, Thin_Wall=True, Subsurface_Weight=.45, Subsurface_Radius=(1.0, .55, .25)); FEUILLE2 = material("feuille2", (.21, .125, .045), .60, Thin_Wall=True, Subsurface_Weight=.45, Subsurface_Radius=(1.0, .6, .3))


def feuille(r):
    """feuille morte recroquevillée : limbe pointu, bords ondulés, pétiole"""
    L, l = r.uniform(.045, .085), r.uniform(.50, .72); nu, nv = 9, 6; u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(-1, 1, nv + 1)); w = np.sin(np.pi * np.minimum(u * .94 + .03, 1)**.80)**.85 * (1 + .10 * np.sin(u * 27 + v * 2)) * l / 2
    k1, k2, k3 = r.uniform(.4, 1.3), r.uniform(-.5, .9), r.uniform(-.5, .5); x = (u - .5) * L; y = v * w * L; z = L * (k1 * (np.abs(v) * w)**1.6 * 1.3 + k2 * (u - .5)**2 + k3 * v * w * (u - .5) + .035 * np.sin(u * 19 + 6 * v + k3 * 9)); V = np.stack([x, y, z], -1).reshape(-1, 3); a = lambda i, j: j * (nu + 1) + i
    F = [(a(i, j), a(i + 1, j), a(i + 1, j + 1), a(i, j + 1)) for i in range(nu) for j in range(nv)]; P, Q = cylindre((-L * .5, 0, L * k2 * .25), (-L * .86, r.uniform(-.01, .01), L * r.uniform(.1, .4)), .0011, 5); V, F = solide([(V, F), (P, Q)]); V[:, 2] -= V[:, 2].min(); return V, F


r_ = np.random.default_rng(57); parts = [[], []]
for i in range(150):                                                                                                      # feuilles poussées là depuis des mois : le long de la marche, au pied des piliers, contre la porte
    x, y, z = au_pied(r_) if i % 4 else (r_.normal(0, 1.5), r_.uniform(-2.9, -.25), Z0) if i % 8 else (r_.normal(-.4, 2.2), r_.uniform(-15, -4), 0.0); V, F = feuille(r_); a, b, c = r_.normal(0, .22), r_.normal(0, .22), r_.uniform(0, 6.28); M = np.array(Euler((a, b, c)).to_matrix()); V = V @ M.T; V[:, 2] -= V[:, 2].min() - .001; parts[i % 2].append((V + (x, y, z), F))
for i in (0, 1): V, F = solide(parts[i]); maille("feuilles", V, F, (FEUILLE, FEUILLE2)[i])
VOL = []                                                                                                                  # celles que l'air de la porte pousse vers nous
for i in range(22):
    V, F = feuille(r_); o = maille("feuille_%d" % i, V, F, (FEUILLE, FEUILLE2)[i % 2]); x = r_.normal(-.1, 1.0); VOL.append((o, x, r_.uniform(-2.4, -.5) if i < 14 else r_.uniform(-8.5, -4), 15 + abs(x) * 5 + r_.uniform(0, 14) + (0 if i < 14 else 12), r_.uniform(1.2, 4.6), r_.uniform(26, 60), r_.uniform(-.35, .25), r_.uniform(0, 6.28), r_.normal(0, 2.4), r_.uniform(0, 6.28)))


def souffle(f):
    for o, x, y, t0, d, tau, der, a, da, ph in VOL:
        t = max(0.0, f - t0); u = 1 - math.exp(-t / tau) if t else 0.0; u *= min(1, t / 8); v = math.exp(-t / tau) * min(1, t / 8); yy = y - d * u - .04 * math.sin(t * .21 + ph) * v; sol_ = Z0 if yy > YM + .02 else Z0 * max(0, 1 - (YM + .02 - yy) / .10) if yy > YM - .08 else 0.0
        h = abs(math.sin(t * .17 + ph)) * .055 * v; o.location = (x + der * d * u + .05 * math.sin(t * .11 + ph) * v, yy, sol_ + .004 + h); o.rotation_euler = (.55 * v * math.sin(t * .23 + ph), .5 * v * math.sin(t * .19 + 2 * ph), a + da * u)


# ================================================================ l'homme
def homme():
    """le personnage livré par l'atelier « human » ; sinon un substitut grossier"""
    f = os.path.join(LIB, "human", "homme.blend"); e = link(bpy.data.objects.new("homme", None))
    if os.path.exists(f) and not os.environ.get("P2_SUBSTITUT"):
        O = [o for o in append(f).values()]
        for o in O:
            link(o)
            if o.parent is None: o.parent = e
            for m in o.modifiers:
                if m.type == "SUBSURF" and o.name != "Tete": m.levels = m.render_levels = 0 if o.name in ("Veste", "Pantalon") else 1              # 190 pixels de haut : inutile de subdiviser
            k = o.data.shape_keys.key_blocks.get("Souffle") if o.type == "MESH" and o.data.shape_keys else None
            if k:
                for f_ in range(0, LAST + 2, 3): k.value = .5 + .5 * math.sin(f_ / 24 * math.tau * .24 + .6); k.keyframe_insert("value", frame=f_)
        for n_ in ("H_Laine", "H_Laine_pantalon"):
            m = bpy.data.materials.get(n_)
            if m: q = principled(m).inputs["Base Color"]; h = nd(m.node_tree, "ShaderNodeHueSaturation", {"Color": q.links[0].from_socket}); h.inputs["Saturation"].default_value = .55; h.inputs["Value"].default_value = .52; m.node_tree.links.new(h.outputs[0], q)
        return e, O
    drap = material("drap", (.012, .016, .032), .8, Sheen_Weight=.3); peau = material("peau", (.10, .055, .035), .5); P = []
    for s in (-1, 1): P += [cylindre((s * .115, 0, .06), (s * .095, 0, .92), .075, 16, .098), boite((s * .125, -.03, .045), (.05, .15, .045), .03), cylindre((s * .215, .01, 1.42), (s * .275, .0, 1.12), .062, 14, .052), cylindre((s * .275, .0, 1.14), (s * .285, -.02, .86), .052, 14, .042)]
    P += [boite((0, 0, 1.02), (.185, .115, .24), .10, (2, 2, 2)), boite((0, 0, 1.30), (.215, .12, .20), .10, (2, 2, 2))]; V, F = solide(P); a = maille("corps", V, F, drap); a.parent = e
    T, Q, _ = gabarit((3, 3, 3), "-x,+x,-y,+y,-z,+z"); q = T / 7. * 2 - 1; q = q / np.linalg.norm(q, axis=1, keepdims=True) * np.array([.077, .098, .118]) + np.array([0, .01, 1.682]); V, F = solide([(q, Q), cylindre((0, .0, 1.46), (0, .01, 1.62), .060)]); b = maille("tete", V, F, peau); b.parent = e
    return e, [a, b]


HOM, HOM_O = homme(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); zs = []
for dx, dy in ((-.17, 0), (-.17, .15), (-.17, -.02), (.145, 0), (.145, .12), (.145, -.05)): zs.append(S.ray_cast(dg, Vector((HOMME[0] + dx, HOMME[1] + dy, .06)), Vector((0, 0, -1)), distance=.12)[1].z)
print("INFO sol sous les pieds :", [round(z, 4) for z in zs]); HOM.location = (*HOMME, max(zs) - .0015)

# ================================================================ lumière
sun(G.SOLEIL, 11.0, (1, .70, .43), math.degrees(G.DISQUE))
def sans(o, **k):
    for a, v in k.items(): setattr(o, "visible_" + a, v)
    return o
sans(area((0, Y1 + .12, 3.75), (0, -10, 3.0), 4.4, 300, (1.0, .90, .80), "ciel_porte", size_y=7.3), camera=False, glossy=False)
sans(area((-2.6, -25.5, 9.6), (.6, -9, .5), 5.0, 340, (.46, .66, 1.0), "jour_arriere", size_y=2.4), camera=False)
for y, e in ((-1.9, 210), (-6.35, 400), (-11.55, 440), (-16.75, 440)): sans(area((MUR_X - .06, y, 6.6), (-1.5, y - 1.2, .8), .55, e, (.46, .66, 1.0), "fenetre", spread=80, size_y=2.2), camera=False, glossy=False)     # hautes fenêtres du bas-côté droit : jour froid et rasant
for x, y, c, e, k in ((-MUR_X + .06, -2.1, (-1.5, -1.5, 2.4), 115, .5), (-MUR_X + .06, -7.1, (-3.0, -8.4, 0), 70, .35)): sans(area((x, y, 5.9), c, k, e, (.44, .64, 1.0), "meurtriere", spread=75, size_y=1.8), camera=False, glossy=False)
w = bpy.data.worlds.new("dehors"); S.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == "BACKGROUND")
z = nd(t, "ShaderNodeSeparateXYZ", {0: nd(t, "ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]; r = nd(t, "ShaderNodeValToRGB", {0: nd(t, "ShaderNodeMapRange", {0: z, 1: -.1, 2: .5}).outputs[0]}); E = r.color_ramp.elements
E[0].position, E[0].color = .10, (.10, .10, .085, 1); E[1].position, E[1].color = 1.0, (.42, .52, .66, 1); q = E.new(.19); q.color = (.55, .47, .38, 1); q = E.new(.30); q.color = (1.0, .83, .62, 1); q = E.new(.55); q.color = (.74, .74, .74, 1)
t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 3.2; w.cycles_visibility.diffuse = False

# ================================================================ mouvement
C_ = camera(lens=G.FOCALE, clip=(.05, 400))
def animate(f):
    p, v = G.chemin(f); aim(C_, p, v, shake=.35, f=f); a, b = G.angles(f)
    VD.rotation_euler = (0, 0, a); VG.rotation_euler = (0, 0, -b)
    souffle(f); g = max(0, f - 16) / 24; CHAINE.rotation_euler = (math.radians(.10 * math.sin(f / 24 * 1.02 + .5) - .55 * (1 - math.exp(-g)) * math.sin(g * 1.02)), math.radians(.12 * math.sin(f / 24 * 1.02)), .3)
    r = math.sin(f / 24 * math.tau * .24 + .6); HOM.scale = (1 + .0016 * r, 1 + .0022 * r, 1 + .0006 * r) if len(HOM_O) < 4 else (1, 1, 1)


def before(out):
    """silhouette de l'homme vue du soleil (coupe l'air derrière lui) : grille de 5 mm dans le plan y = HOMME.y"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); V, F, k = [], [], 0
    for o in HOM_O:
        if o.type != "MESH": continue
        e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world; V += [M @ v.co for v in me.vertices]; me.calc_loop_triangles(); F += [tuple(i + k for i in t.vertices) for t in me.loop_triangles]; k += len(me.vertices); e.to_mesh_clear()
    T = BVHTree.FromPolygons(V, F); d = Vector(G.SOLEIL); p = .005; nx, nz = 240, 440; m = np.zeros((nz, nx), np.uint8)
    for j in range(nz):
        for i in range(nx):
            c = Vector((HOMME[0] + (i + .5 - nx / 2) * p, HOMME[1], (j + .5) * p)) - d * 3
            if T.ray_cast(c, d, 6.0)[0] is not None: m[j, i] = 1
    np.savez(os.path.join(out, "homme_ombre.npz"), m=m, p=p, x0=HOMME[0] - nx / 2 * p)


S.render.film_transparent = True; S.cycles.sample_clamp_direct = 6.0                                    # reflets du soleil dans l'eau : blancs, mais sans escaliers
print("sommets : %d k, polygones : %d k" % (sum(len(o.data.vertices) for o in S.objects if o.type == "MESH") // 1000, sum(len(o.data.polygons) for o in S.objects if o.type == "MESH") // 1000))
run("p2", LAST, animate, [C_, VD, VG, HOM, CHAINE] + [k[0] for k in VOL], bounces=(5, 3, 3, 2, 6), before=before)
