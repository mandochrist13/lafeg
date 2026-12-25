"""Formes et matières reprises du plan 2 (même porte, même manière de tailler la pierre) : copie figée des fonctions de plans/p2.py, pour que n1 ne dépende pas de lui.
Constantes de la porte : celles de p2_commun.py."""
import sys, os
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_H, "..", "tools"), _H]
from b3d import *
import numpy as np
from p2_commun import Z0, RV, ZS, EP, CHAN, JEU, AXE, LARG, BAS
rng = np.random.default_rng(29)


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



BOIS = pbr("bois", "medieval_wood", 3.1, coords="UV", normal=1.1, rough=(.05, .95), tint=(1.10, .98, .84))
FER = pbr("fer", "rust_coarse_01", .9, coords="Object", normal=.8, rough=(-.05, .85), tint=(.20, .17, .16), blend=.3); principled(FER).inputs["Metallic"].default_value = .55



def dalles(name, x0, x1, y0, y1, z, mat=None, prof=(.70, 1.02), larg=(.78, 1.50), graine=5, n=(9, 7, 1), incl=.0045, creux=True):
    ys = [y0]
    while ys[-1] < y1 - .001: ys.append(ys[-1] + rng.uniform(*prof))
    k = (y1 - y0) / (ys[-1] - y0); ys = [y0 + (y - y0) * k for y in ys]; C, H = [], []
    for a, b in zip(ys, ys[1:]):
        xs = [x0 - rng.uniform(0, .6)]
        while xs[-1] < x1: xs.append(xs[-1] + rng.uniform(*larg))
        for p, q in zip(xs, xs[1:]):
            j = rng.uniform(.010, .022); C.append(((p + q) / 2, (a + b) / 2, z - .07 + rng.normal(0, .0028) - (.010 * math.exp(-((p + q) / 2 / 1.1)**2) if creux else 0))); H.append(((q - p) / 2 - j / 2, (b - a) / 2 - j / 2, .07))
    C, H = np.array(C), np.array(H); N = len(C); tx, ty, tz = rng.normal(0, incl, N), rng.normal(0, incl, N), rng.normal(0, .0035, N)
    rot = np.zeros((N, 3, 3)); rot[:, 0, 0] = rot[:, 1, 1] = rot[:, 2, 2] = 1; rot[:, 0, 2], rot[:, 2, 0] = ty, -ty; rot[:, 1, 2], rot[:, 2, 1] = -tx, tx; rot[:, 0, 1], rot[:, 1, 0] = -tz, tz
    return blocs(name, C, H, rng.uniform(.010, .022, N), mat, FT, n=n, faces="+z,-x,+x,-y,+y", rot=rot, amp=.0030, freq=2.6, usure=1.0, graine=graine)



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



def feuille(r):
    """feuille morte recroquevillée : limbe pointu, bords ondulés, pétiole"""
    L, l = r.uniform(.045, .085), r.uniform(.50, .72); nu, nv = 9, 6; u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(-1, 1, nv + 1)); w = np.sin(np.pi * np.minimum(u * .94 + .03, 1)**.80)**.85 * (1 + .10 * np.sin(u * 27 + v * 2)) * l / 2
    k1, k2, k3 = r.uniform(.4, 1.3), r.uniform(-.5, .9), r.uniform(-.5, .5); x = (u - .5) * L; y = v * w * L; z = L * (k1 * (np.abs(v) * w)**1.6 * 1.3 + k2 * (u - .5)**2 + k3 * v * w * (u - .5) + .035 * np.sin(u * 19 + 6 * v + k3 * 9)); V = np.stack([x, y, z], -1).reshape(-1, 3); a = lambda i, j: j * (nu + 1) + i
    F = [(a(i, j), a(i + 1, j), a(i + 1, j + 1), a(i, j + 1)) for i in range(nu) for j in range(nv)]; P, Q = cylindre((-L * .5, 0, L * k2 * .25), (-L * .86, r.uniform(-.01, .01), L * r.uniform(.1, .4)), .0011, 5); V, F = solide([(V, F), (P, Q)]); V[:, 2] -= V[:, 2].min(); return V, F

