"""fg_meche : le dessous de la planche ; le bois gonfle, craque, la mèche traverse, se retire : un rai de lumière entre.
Repère de la planche (ch_planche) : on regarde le DOS (y = PE) depuis +y ; la chute va vers +y et un peu vers le bas."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from ch_planche import *; from ch_outils import meche, cle, vide
from ch_atelier import copeau, mat_copeau
P = "f01_meche"; LAST = 128; I = 33; C0 = centre(I, PE); g = np.random.default_rng(5)
T0, T1, T2, T3 = 26, 46, 62, 80                                          # la pointe perce ; la mèche est passée ; elle repart ; la lumière entre
planche([I]); mb = matiere()

# ---- la peau de bois qui ferme encore le trou, au dos : lattes le long du fil, cassées en leur milieu
def latte(x0, x1, sens, zs, jag):
    n, m = 9, 5; r = RT + .0004; X = np.linspace(x0, x1, m); h = np.sqrt(np.maximum(r * r - X * X, 1e-9)); j = zs + jag; u = np.linspace(0, 1, n)[:, None]
    Z = sens * h + (j - sens * h) * u; V, N, U = [], [], []
    for y, ny in ((0.00002, 1), (-.0011, -1)):
        for i in range(n): V.append(np.stack([X, np.full(m, y) - (0 if ny > 0 else -.0005 * u[i, 0]), Z[i]], 1)); N.append(np.tile([0., ny, 0.], (m, 1))); U.append(np.stack([Z[i] + TROUS[I][1], X + TROUS[I][0]], 1) + AL * 3.1)
    V, N, U = np.concatenate(V), np.concatenate(N), np.concatenate(U); F = list(map(tuple, grille(n, m, False))); F += [tuple(q[::-1] + n * m) for q in grille(n, m, False)]; k = n * m
    for i in range(n - 1): F += [(i * m, k + i * m, k + (i + 1) * m, (i + 1) * m), (i * m + m - 1, (i + 1) * m + m - 1, k + (i + 1) * m + m - 1, k + i * m + m - 1)]
    for q in range(m - 1): a = (n - 1) * m + q; F.append((a, k + a, k + a + 1, a + 1))
    if sens < 0: F = [tuple(int(k) for k in q[::-1]) for q in F]
    piv = Vector((float(X.mean()), 0, float(sens * h.mean()))); V = V - np.array(piv); o = npmesh("latte", V, np.array(F), mb, N, U); o.location = C0 + piv
    for q, v in (("bord", 0.), ("bout", .25), ("al", AL)): attribut(o, q, np.full(len(V), v))
    return o, piv
b = np.linspace(-RT, RT, 8) + np.r_[0, g.normal(0, .0005, 6), 0]; L = []
for a, c in zip(b, b[1:]):
    zs = g.normal(0, .0022); jag = g.normal(0, .0011, 5) + .0009 * np.sin(np.arange(5) * 2.4 + g.uniform(0, 6))
    for sens in (-1, 1): o, piv = latte(a, c, sens, zs, jag); L.append(dict(o=o, piv=piv, s=sens, x=(a + c) / 2, part=g.random() < .62, t=T0 + 4 + abs((a + c) / 2) / RT * 6 + g.uniform(-2, 3) * .8, v=Vector((g.normal(0, .03) + (a + c) * 4, g.uniform(.10, .24), sens * g.uniform(.01, .08) - .02)), w=Vector((g.normal(0, 5), g.normal(0, 3), g.normal(0, 5))), am=g.uniform(1.0, 1.9)))

# ---- la peau intacte : elle se bombe sous la poussée, se fend le long du fil, puis cède (image TC)
TC = T0 + 5
def peau():
    n = 96; a = np.arange(n) * TAU / n; R = RT + .0030; V, U, H = [], [], []
    for k in np.linspace(0, 1, 15): V.append(np.stack([np.cos(a) * R * k, np.zeros(n), np.sin(a) * R * k], 1)); H.append(np.full(n, .00125 * math.cos(math.pi / 2 * min(1., k * R / RT)) ** 2)); U.append(np.stack([C0.z + np.sin(a) * R * k, C0.x + np.cos(a) * R * k], 1) + AL * 3.1)
    V, U = np.concatenate(V), np.concatenate(U); F = [tuple(int(k) for k in q[::-1]) for q in grille(15, n)]; o = npmesh("peau", V, np.array(F), mb, None, U)
    for q, v in (("bord", 0.), ("bout", 0.), ("al", AL)): attribut(o, q, np.full(len(V), v))
    o.shape_key_add(name="plat"); k = o.shape_key_add(name="bombe"); k.slider_max = 1.5; H = np.concatenate(H)
    for i, d in enumerate(k.data): d.co.y = float(H[i])
    return o, k
pe, bombe = peau(); pe.visible_shadow = False

# ---- les fentes de la peau, aux futures jointures des lattes : deux lèvres de bois qui se relèvent, le noir entre elles
h2 = np.random.default_rng(21); FE = []; noir = material("fente", (.010, .005, .003), 1.)
def fente(x0, zc, demi, large, nom):
    n = 49; s = np.linspace(-1, 1, n); z = zc + demi * s; x = x0 + np.interp(s, np.linspace(-1, 1, 13), np.cumsum(h2.normal(0, .00007, 13))); w = large * (1 - np.abs(s) ** 1.7) * (1 + np.interp(s, np.linspace(-1, 1, 17), h2.uniform(-.45, .45, 17))) / 2
    lv = .00034 * (1 - np.abs(s) ** 1.5) * (1 + np.interp(s, np.linspace(-1, 1, 11), h2.uniform(-.4, .4, 11))); co = .00062 * (.30 + .70 * (1 - s ** 2)); p0 = np.clip((.80 - np.abs(s)) / .35, 0, 1); p0 = p0 * p0 * (3 - 2 * p0); R = []
    for part, rangs in (("levres", ((-1., 0., 0.), (-.5, .45, .5), (0., 1., 1.), None, (0., 1., 1.), (.5, .45, .5), (1., 0., 0.))), ("noir", ((0., 0., 1.), (0., 0., 1.)))):
        V, U, D, F, k = [], [], [], [], 0
        for j, q in enumerate(rangs):
            if q is None: continue
            sg = (-1. if j < 3 else 1.) if part == "levres" else (-1. if j == 0 else 1.); X = x + q[0] * co; V.append(np.stack([X, np.full(n, .00002 if part == "levres" else .00003), z], 1)); U.append(np.stack([C0.z + z, C0.x + X], 1) + AL * 3.1); D.append(np.stack([sg * w * q[2], lv * q[1], np.zeros(n)], 1))
            if k and rangs[j - 1] is not None: F += [((k - 1) * n + i, (k - 1) * n + i + 1, k * n + i + 1, k * n + i) for i in range(n - 1)]
            k += 1
        V, U, D = np.concatenate(V), np.concatenate(U), np.concatenate(D); o = npmesh(nom + "_" + part, V, np.array(F), mb if part == "levres" else noir, None, U)
        for a_, v in (("bord", 0.), ("bout", 0.), ("al", AL)): attribut(o, a_, np.full(len(V), v))
        o.shape_key_add(name="plat"); H = .00125 * np.cos(np.pi / 2 * np.minimum(1., np.hypot(V[:, 0], V[:, 2]) / RT)) ** 2; W = np.tile(p0, len(V) // n); cles = []
        for nk, dep in (("bombe", np.stack([np.zeros(len(V)), H, np.zeros(len(V))], 1)), ("coeur", D * W[:, None]), ("bouts", D * (1 - W[:, None]))):
            q = o.shape_key_add(name=nk); q.slider_max = 1.5; q.data.foreach_set("co", (V + dep).astype(np.float32).ravel()); cles.append(q)
        R.append((o, cles))
    return R
for x0 in b[1:-1]:
    d = abs(x0) / RT; FE.append(dict(x=x0, f=18.4 + 5.5 * d + h2.uniform(0, 1.6), m=fente(x0, h2.normal(0, .0007), RT * (1.02 - .55 * d) * h2.uniform(.80, 1.0), .00062 - .00030 * d, "fente%d" % len(FE))))

# ---- éclats, sciure et copeaux
mc = mat_copeau(); E = []
def eclat(nom, l, w, e):
    V = np.array([(-w, -e, 0), (w, -e, 0), (w, e, 0), (-w, e, 0), (-w * .5, -e * .6, l), (w * .3, -e * .4, l * .93), (w * .3, e * .4, l * .96), (-w * .5, e * .6, l * .9)], float) - (0, 0, l / 2); o = mesh(nom, [tuple(v) for v in V], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mc)
    for q, v in (("bord", .3), ("bout", .3), ("al", g.random())): attribut(o, q, np.full(8, v))
    uv = o.data.uv_layers.get("uv") or o.data.uv_layers.new(name="uv"); uv.data.foreach_set("uv", (g.random(2)[None] + g.random((len(uv.data), 2)) * .004).astype(np.float32).ravel()); return o
for i in range(120):
    f0 = g.uniform(T0 - 12, T2 + 14) if i > 46 else g.uniform(T0 + 2, T1); t = i % 3; o = eclat("eclat%d" % i, *((g.uniform(.004, .011), g.uniform(.00025, .0006), .00016) if t == 0 else (g.uniform(.0008, .0024), g.uniform(.0003, .0008), g.uniform(.0002, .0005)))); a = g.uniform(0, TAU); r = RT * (.35 + .6 * g.random() ** .5) if f0 > T0 else RT * g.random() * .5
    E.append(dict(o=o, f=f0, p=C0 + Vector((r * math.cos(a), .0008, r * math.sin(a))), v=Vector((math.cos(a) * g.gamma(2, .030), g.gamma(3, .050), math.sin(a) * g.gamma(2, .030))), w=Vector(g.normal(0, 9, 3)), k=g.uniform(2.2, 4.5), r=Vector(g.uniform(0, 6, 3))))
for i in range(16):
    o = copeau("cop%d" % i, 40 + i, mc, g.uniform(.018, .045), g.uniform(.0022, .0042), g.uniform(.0010, .0016), g.uniform(.0020, .0032), g.uniform(.0016, .0034)); link(o) if o.name not in bpy.context.scene.collection.objects else None; f0 = g.uniform(T0 + 8, T2 + 6); a = g.uniform(0, TAU)
    E.append(dict(o=o, f=f0, p=C0 + Vector((RT * .6 * math.cos(a), -.006, RT * .6 * math.sin(a))), v=Vector((math.cos(a) * .07, g.uniform(.12, .22), math.sin(a) * .07)), w=Vector(g.normal(0, 5, 3)), k=g.uniform(1.6, 2.6), r=Vector(g.uniform(0, 6, 3))))
G = Vector((0, .55, -.42))                                               # pesanteur ralentie, dans le repère de la planche
def vole(e, f):
    t = max(0., (f - e["f"]) / 24.); k = e["k"]; q = (1 - math.exp(-k * t)) / k; return e["p"] + e["v"] * q * 1.6 + G * (t - q) / k * 1.25, e["r"] + e["w"] * t

M = meche("meche", 14.5, 110., 30., 40.); mv = vide("mandrin", tuple(C0)); M.parent = mv; M.rotation_euler = (math.pi / 2, 0, 0)          # axe +z de la mèche → -y ; pointe vers +y
def mat_rayon():
    m, sf = nu("rayon"); ge = N_(m, "ShaderNodeNewGeometry").outputs; vue = math_(m, "ABSOLUTE", N_(m, "ShaderNodeVectorMath", {0: ge["Normal"], 1: ge["Incoming"]}, operation="DOT_PRODUCT").outputs[1]); q = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs; s = math_(m, "ABSOLUTE", q[1])
    te = N_(m, "ShaderNodeValue"); te.outputs[0].default_value = 0.; T = te.outputs[0]; fil = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", q[0], 620.), 1: math_(m, "MULTIPLY_ADD", q[1], 7., math_(m, "MULTIPLY", T, .22)), 2: math_(m, "MULTIPLY", q[2], 620.)}).outputs[0]; filets = remap(m, noise(m, fil, 1., 3, .6), .30, .72, .30, 1.35)
    dec = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", T, .010), 1: math_(m, "MULTIPLY", T, .006), 2: math_(m, "MULTIPLY", T, -.013)}).outputs[0]; pp = N_(m, "ShaderNodeVectorMath", {0: ge["Position"], 1: dec}, operation="ADD").outputs[0]; volute = remap(m, noise(m, pp, 30, 4, .62), .30, .72, .25, 1.3); gr = math_(m, "POWER", remap(m, noise(m, pp, 900, 2, .5), .60, .80), 2.)
    dens = math_(m, "ADD", math_(m, "MULTIPLY", filets, volute), math_(m, "MULTIPLY", gr, 6.)); k = N_(m, "ShaderNodeValue"); k.outputs[0].default_value = 1.; f = math_(m, "MULTIPLY", math_(m, "MULTIPLY", math_(m, "POWER", vue, 2.2), dens), math_(m, "MULTIPLY", math_(m, "EXPONENT", math_(m, "MULTIPLY", s, -13.)), k.outputs[0]))
    e = N_(m, "ShaderNodeEmission", {0: (1., .47, .13), 1: f}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeAddShader", {0: e, 1: N_(m, "ShaderNodeBsdfTransparent").outputs[0]}).outputs[0], sf); return m, k.outputs[0], T
rai.m, rai.k, rai.t = mat_rayon(); R = rai(I, .55); R.location = C0; D = Vector((.30, .90, -.34)).normalized(); oriente(R, D); R.visible_camera = True; rai.k.default_value = 0
so = sun(tuple(-D), 0., (1., .74, .42), .7); mo, force = emission("ampoule_haut", (1., .56, .22), 9.); q = Vector((.105, -.262, .096)); card = link(quads("clair", [[(-.09, 0, -.09), (.09, 0, -.09), (.09, 0, .09), (-.09, 0, .09)]], mo)); card.location = C0 + q; card.visible_diffuse = card.visible_glossy = card.visible_shadow = False
k1 = area(tuple(C0 + Vector((-.34, .07, .16))), tuple(C0), .10, .50, (1., .70, .42), "rasante"); k2 = area(tuple(C0 + Vector((.26, .30, -.20))), tuple(C0), .22, .07, (.50, .70, 1.), "froid"); k3 = area(tuple(C0 + Vector((.05, .10, .30))), tuple(C0 + Vector((0, .02, 0))), .05, .12, (1., .82, .60), "liseré")
w = bpy.data.worlds.new("nuit"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .07, .12, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .05
cam = camera(70, 6.)

def animate(f):
    a = ease(f, T0 - 6, T1, "smooth"); z = ease(f, T2, T3 + 2, "smooth"); y = -.016 + .0165 * ease(f, 2, T0) + .030 * ease(f, T0, T1 + 4) - .075 * z; mv.location = C0 + Vector((0, y, 0)); mv.rotation_euler = (0, f * TAU / 17., 0)
    pe.location = C0 + Vector((0, .000015, 0)) if f < TC else Vector((0, -5, 0)); bo_ = min(1., max(0., (f - 3) / 16.)) ** 1.7 + .35 * min(1., max(0., (f - 19) / 11.)) ** 1.1; bombe.value = bo_; bombe.keyframe_insert("value", frame=f)
    for c in FE:
        k0 = .55 * ease(f, c["f"], c["f"] + 4, "out") + .45 * ease(f, c["f"] + 3, TC); k1_ = ease(f, c["f"] + 2.5, TC)
        for o, (ka, kb, kc) in c["m"]:
            o.location = C0 + Vector((0, .000015, 0)) if c["f"] < f < TC else Vector((0, -5, 0))
            for q, v in ((ka, bo_), (kb, k0), (kc, k1_)): q.value = v; q.keyframe_insert("value", frame=f)
    for l in L:
        o = l["o"]; u = min(1., max(0., .62 + (f - 19) / 14.)); bo = .0011 * u ** 2 * (1 - (l["x"] / RT) ** 2); th = .10 * u ** 2; p = max(0., (f - l["t"]) / 24.); ouvre = l["am"] * (1 - math.exp(-p * 9)); th += .10 * math.exp(-p * 9); base = C0 + l["piv"]
        if f < TC: o.location = Vector((0, -5, 0)); o.rotation_euler = (0, 0, 0)
        elif l["part"] and p > .16: q = p - .16; o.location = base + l["v"] * (1 - math.exp(-3 * q)) / 3 * 1.8 + G * q * q * .5; o.rotation_euler = (l["s"] * (th + ouvre) + l["w"].x * q, l["w"].y * q, l["w"].z * q)
        else: o.location = base; o.rotation_euler = (l["s"] * (th + ouvre), 0, 0)
    for e in E:
        p, r = vole(e, f); e["o"].location = p; e["o"].rotation_euler = tuple(r); e["o"].scale = (1e-4,) * 3 if f < e["f"] else (1, 1, 1)
    li = ease(f, T2 + 8, T3 + 6); so.data.energy = 13. * li; cle(rai.k, .62 * li, f); cle(rai.t, f / 24., f); cle(force, 14. * ease(f, T2 + 4, T3), f); m = 1 - .55 * li; k1.data.energy = 1.55 * m; k2.data.energy = .10 * m; k3.data.energy = .30 * m
    v = ease(f, 1, LAST, "smooth"); aim(cam, C0 + Vector((-.085 - .010 * v, .205 + .045 * v, -.075 - .012 * v)), C0 + Vector((.006 + .010 * v, .004, -.004 - .006 * v)), lens=70, focus=C0 + Vector((0, .004, 0)), shake=.15, f=f)
run(P, LAST, animate, [cam, mv, so, k1, k2, k3, pe] + [l["o"] for l in L] + [e["o"] for e in E] + [o for c in FE for o, _ in c["m"]], bounces=(5, 3, 3, 3, 12))
