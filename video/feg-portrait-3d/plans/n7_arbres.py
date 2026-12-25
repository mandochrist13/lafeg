"""n7_arbres.py : lisière de forêt vue de dessus. Générateur d'arbres repris de plans/p1.py (même film), semé par instances."""
import bpy, math, numpy as np
from b3d import *
rng = np.random.default_rng(77)


def leaf_mat(name, c1, c2, glow):
    m = material(name, c1, .62, Specular_IOR_Level=.22); nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m)
    p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = glow
    oi, geo, mx, a, b = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMix"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    mx.data_type = "RGBA"; a.operation = "MULTIPLY"; a.inputs[1].default_value = .65; b.operation = "MULTIPLY_ADD"; b.inputs[1].default_value = .35
    L.new(oi.outputs["Random"], a.inputs[0]); L.new(geo.outputs["Random Per Island"], b.inputs[0]); L.new(a.outputs[0], b.inputs[2]); L.new(b.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1); L.new(mx.outputs[2], p.inputs["Base Color"]); return m


def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def tubes(paths, sides=6):
    V, F = [], []
    for P, R in paths:
        P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); a = unit(np.cross(T, [.3, .9, .2])); b = np.cross(T, a); i0 = len(V)
        for p, u, v, r in zip(P, a, b, R): V += [p + r * (math.cos(q) * u + math.sin(q) * v) for q in np.arange(sides) * math.tau / sides]
        for k in range(len(P) - 1): F += [(i0 + k * sides + j, i0 + k * sides + (j + 1) % sides, i0 + (k + 1) * sides + (j + 1) % sides, i0 + (k + 1) * sides + j) for j in range(sides)]
    return V, F


def feuilles(P, n, s, mat, name):
    t = unit(np.cross(n, rng.normal(size=n.shape))); b = np.cross(n, t); s = s[:, None]
    return quads(name, np.stack([P - t * s, P + b * s * .46 - n * s * .10, P + t * s - n * s * .22, P - b * s * .46 - n * s * .10], 1), mat)


def tree(name, R, H, leaves, leaf, mat, bark, flat=.6, lobes=(10, 16), open_=.0):
    """arbre de canopée ; R rayon du houppier, H hauteur, leaves nombre de feuilles, leaf demi-longueur d'une feuille (m)."""
    k = rng.integers(*lobes); g = np.arange(k) * 2.39996 + rng.random() * 6; r0 = R * .80 * np.sqrt((np.arange(k) + .35) / k)
    cen = np.c_[r0 * np.cos(g), r0 * np.sin(g), H * (.97 - .05 * rng.random(k)) - R * flat * .55 - (r0 / R) ** 2 * R * flat * (.55 + .5 * rng.random(k))]; rad = R * (.27 + .17 * rng.random(k)) * (1.15 - .35 * (r0 / R))
    k2 = max(3, int(k * .7)); g2 = rng.random(k2) * 6.283; r2 = R * .62 * np.sqrt(rng.random(k2)); cen = np.r_[cen, np.c_[r2 * np.cos(g2), r2 * np.sin(g2), H * .93 - R * flat * (.95 + .55 * rng.random(k2))]]; rad = np.r_[rad, R * (.30 + .12 * rng.random(k2))]; k += k2
    nt = 34; i = np.repeat(np.arange(k), nt); d = unit(rng.normal(size=(k * nt, 3))); d[:, 2] = np.where(d[:, 2] < -.25, -d[:, 2], d[:, 2]); q = cen[i] + d * rad[i][:, None] * np.array([1, 1, flat + .12]) * (.86 + .22 * rng.random(k * nt))[:, None]
    tr = rad[i] * (.20 + .17 * rng.random(k * nt)); keep = rng.random(k * nt) > open_; q, tr, d = q[keep], tr[keep], d[keep]
    j = rng.integers(0, len(q), leaves); e = unit(rng.normal(size=(leaves, 3)) + .9 * d[j]); P = q[j] + e * tr[j][:, None] * (.45 + .62 * rng.random(leaves) ** .6)[:, None] * np.array([1, 1, .72])
    n = unit(.55 * e + np.array([0, 0, .75]) + rng.normal(0, .55, (leaves, 3))); o = feuilles(P, n, leaf * (.55 + .9 * rng.random(leaves)), mat, name)
    paths = [([(0, 0, -.6), (.25, .1, H * .22), (.1, .3, H * .5), (0, .1, H * .8)], (R * .046, R * .036, R * .026, R * .010))]
    for c in cen: h0 = H * rng.uniform(.40, .74); base = np.array([.1, .15, min(h0, c[2] - .12 * R)]); m = base * .55 + c * .45 + np.array([0, 0, -.05 * R]) + rng.normal(0, .07 * R, 3); paths.append(([base, m, c], (R * .017, R * .011, R * .004)))
    V, F = tubes(paths); w = mesh(name + "_bois", V, F, bark); return o, w


def palme(name, H, n, mat, bark):
    """palmier : étoile de palmes arquées, très lisible de dessus"""
    Q = []
    for k in range(n):
        a = k * 2.39996 + rng.normal(0, .1); L = rng.uniform(2.6, 3.6); el = rng.uniform(.15, 1.05); s = np.linspace(0, 1, 26); r = L * (s - .22 * s ** 2 * (1.3 - el)); z = H + L * (math.sin(el) * s - (.62 + .3 * rng.random()) * s ** 2 * 1.05); d = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-math.sin(a), math.cos(a), 0]); C = d * r[:, None] + np.array([0, 0, 1.]) * z[:, None]; T = unit(np.gradient(C, axis=0))
        for sg in (-1, 1):
            w = .78 * np.sin(np.clip(s * 1.04, 0, 1) * math.pi) ** .6 * (1 - .35 * s) + .02; tip = C + (t * sg * .86 + T * .50 + np.array([0, 0, -.28])) * w[:, None] + rng.normal(0, .035, C.shape); b = T * .034
            Q.append(np.stack([C - b, C + b, tip + b * .2, tip - b * .2], 1)[2:])
    o = quads(name, np.concatenate(Q), mat); V, F = tubes([([(0, 0, -.5), (.15, .1, H * .5), (0, 0, H)], (.20, .16, .14))]); return o, mesh(name + "_bois", V, F, bark)


def herbe(name, n, h, r, mat):
    a = rng.random(n) * math.tau; q = r * np.sqrt(rng.random(n)); b = np.c_[q * np.cos(a), q * np.sin(a), np.zeros(n)]; di = unit(np.c_[rng.normal(size=(n, 2)) + b[:, :2] / r, np.zeros(n)]); hh = h * rng.uniform(.5, 1.1, n)[:, None]; w = np.c_[-di[:, 1], di[:, 0], np.zeros(n)] * .012; m = b + di * hh * .28 + np.array([0, 0, 1.]) * hh * .65; t = b + di * hh * .85 + np.array([0, 0, 1.]) * hh * .72
    return quads(name, np.concatenate([np.stack([b - w, b + w, m + w * .9, m - w * .9], 1), np.stack([m - w * .9, m + w * .9, t + w * .1, t - w * .1], 1)]), mat)


def reunis(name, objs):
    """plusieurs objets en un seul maillage (matières conservées)"""
    mats, V, F, M, nv = [], [], [], [], 0
    for o in objs:
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); V.append(v.reshape(-1, 3)); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", ls); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); F.append((ls, li + nv)); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
        ix = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            ix.append(mats.index(m))
        M.append(np.array(ix)[mi]); nv += len(me.vertices)
    me = bpy.data.meshes.new(name); V = np.concatenate(V); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); li = np.concatenate([b for _, b in F]); me.loops.add(len(li)); me.loops.foreach_set("vertex_index", li); of = np.cumsum([0] + [len(b) for _, b in F]); ls = np.concatenate([a + o for (a, _), o in zip(F, of)]); me.polygons.add(len(ls)); me.polygons.foreach_set("loop_start", ls); me.update(calc_edges=True)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", np.concatenate(M).astype(np.int32)); me.update(); o = bpy.data.objects.new(name, me)
    for q in objs:
        if q.name in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.unlink(q)
    return o


def foret(lisiere, y0=-31., y1=31., x1=66., densite=1.0, evite=()):
    G = [leaf_mat("feuille%d" % i, a, b, .45) for i, (a, b) in enumerate([((.020, .050, .012), (.060, .115, .022)), ((.030, .065, .014), (.105, .150, .026)), ((.014, .038, .016), (.040, .085, .026)), ((.055, .075, .016), (.170, .165, .035))])]; bark = material("ecorce", (.062, .052, .042), .95); pal = leaf_mat("palme", (.030, .070, .014), (.085, .135, .024), .35); ble = leaf_mat("herbe", (.060, .072, .018), (.190, .170, .050), .3)
    A = [reunis("arbre%d" % i, tree("a%d" % i, R, H, int(n * densite), lf, G[g], bark, fl, lo, op)) for i, (R, H, n, lf, g, fl, lo, op) in enumerate([(4.6, 13, 34000, .115, 0, .62, (11, 15), .05), (3.7, 11, 26000, .105, 1, .70, (9, 13), .10), (5.6, 16, 42000, .125, 2, .52, (13, 18), .04), (3.0, 9, 20000, .10, 3, .75, (8, 11), .18), (4.2, 14, 30000, .11, 1, .60, (10, 14), .08)])]
    A += [reunis("palme%d" % i, palme("p%d" % i, h, n, pal, bark)) for i, (h, n) in enumerate([(6.5, 21), (4.2, 17)])]; B = [reunis("buisson%d" % i, tree("b%d" % i, R, H, int(n * densite), .075, G[g], bark, .85, (6, 9), .10)) for i, (R, H, n, g) in enumerate([(1.35, 1.9, 7000, 1), (1.0, 1.4, 5200, 3), (1.7, 2.6, 8000, 0)])]; He = [herbe("touffe%d" % i, 90, h, r, ble) for i, (h, r) in enumerate([(.55, .18), (.8, .25), (.38, .16)])]
    r = np.random.default_rng(5); T, k = [], 0                                              # grands arbres : les plus petits devant, les plus hauts au fond
    for _ in range(6000):
        y = r.uniform(y0 - 3, y1 + 3); x = r.uniform(lisiere(y) + 1.6, x1); prof = x - lisiere(y); i = r.choice([1, 3, 5, 6, 3, 1]) if prof < 5 else r.choice([0, 1, 2, 4, 0, 2, 5]); R = (4.6, 3.7, 5.6, 3.0, 4.2, 2.5, 2.2)[i]
        if all((x - a) ** 2 + (y - b) ** 2 > (.68 * (R + c)) ** 2 for a, b, c, _ in T): T.append((x, y, R, i))
        if len(T) > 95: break
    T = np.array(T); n = len(T); s = scatter("arbres", A, np.c_[T[:, :2], np.zeros(n)], scale=r.uniform(.82, 1.12, n), pick=np.array([0, 1, 2, 3, 4, 1, 3])[T[:, 3].astype(int)])                    # les palmiers (5 et 6), vus d'aussi haut, n'étaient que des disques flous : un arbre à leur place
    y = r.uniform(y0 - 2, y1 + 2, 330); x = np.array([lisiere(q) for q in y]) + r.normal(1.4, 1.9, 330) + r.exponential(1.2, 330); scatter("buissons", B, np.c_[x, y, np.zeros(330)], scale=r.uniform(.45, 1.05, 330)); m = 5200; y = r.uniform(y0 - 2, y1 + 2, m); x = np.array([lisiere(q) for q in y]) + r.normal(-.6, 2.1, m); k = (x > 21) & ((x - np.array([lisiere(q) for q in y])) > -7) & np.array([all(math.hypot(a - c, b - d) > e for c, d, e in evite) for a, b in zip(x, y)]); scatter("herbes", He, np.c_[x, y, np.zeros(m)][k], scale=r.uniform(.6, 1.35, m)[k]); return n
