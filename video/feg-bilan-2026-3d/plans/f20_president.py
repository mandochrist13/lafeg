"""f20_president : plein jour. La photo officielle du président, tirage encadré d'okoumé ; à côté, soixante et onze points de soleil. À la fin le soleil gagne tout le mur : le logo, l'adresse.
La photo n'est pas calculée ici : un carton gris prend la lumière, le vrai tirage est posé en finition, sans retouche."""
import sys, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from ch_chaise import *; from ch_outils import cle; from f20_commun import *
I = lambda t: int(round(t * 24)) + 1; DS = Vector((-.62, -1., .58)).normalized()      # vers le soleil
link(quads("mur", [[(-2.6, 0, -1.6), (2.6, 0, -1.6), (2.6, 0, 1.6), (-2.6, 0, 1.6)]], pbr("mur_clair", "white_plaster_02", 1.15, normal=.9, rough=(.55, .5), tint=(1.30, 1.22, 1.09), blend=.2)))


def baguettes(l, h, w, e, mat):
    """cadre à onglets : ouverture l x h, baguette de largeur w, d'épaisseur e"""
    prof = [(0, -.004), (0, -(e - .0035)), (.0035, -e), (w - .0025, -e), (w, -(e - .0025)), (w, 0)]
    for k, (cx, cz, ang, L) in enumerate(((0, h / 2, 0, l), (l / 2, 0, math.pi / 2, h), (0, -h / 2, math.pi, l), (-l / 2, 0, -math.pi / 2, h))):
        V, N, U, F = [], [], [], []; c, s_ = math.cos(ang), math.sin(ang); al = .17 + .23 * k
        for i, ((o0, y0), (o1, y1)) in enumerate(zip(prof, prof[1:])):
            n = np.array([-(y1 - y0), 0, 0]); d = np.array([o1 - o0, y1 - y0]); q = np.array([d[1], -d[0]]) / np.hypot(*d); b = len(V)
            for s0 in np.linspace(0, 1, 9):
                for o, y in ((o0, y0), (o1, y1)): x = -(L / 2 + o) + s0 * (L + 2 * o); V.append((x * c + o * s_, y, -x * s_ + o * c)); N.append((q[0] * s_, q[1], q[0] * c)); U.append((x + k * .7, o + y * .7 + al * 3.1))
            F += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(8)]
        V, N, F = np.array(V), np.array(N), np.array(F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); inv = (g * N[F].sum(1)).sum(1) < 0; F[inv] = F[inv][:, ::-1]
        o = npmesh("baguette%d" % k, V + np.array([cx, 0, cz]), F, mat, N, np.array(U)); o.location = (PX, 0, PZ)
        for a, v in (("bord", 0.), ("bout", 0.), ("al", al)): attribut(o, a, np.full(len(V), v))
baguettes(FL + 2 * MARGE, FH + 2 * MARGE, BOIS, EP, okoume("okoume_huile"))
bl = material("carton", (.86, .85, .82), .75); a, b, c, d = PX - FL / 2, PX + FL / 2, PZ - FH / 2, PZ + FH / 2; m = MARGE + .004; y = YP - .0016; bi = .0014
Q = [[(a - m, y, c - m), (b + m, y, c - m), (b + m, y, c - bi), (a - m, y, c - bi)], [(a - m, y, d + bi), (b + m, y, d + bi), (b + m, y, d + m), (a - m, y, d + m)], [(a - m, y, c - bi), (a - bi, y, c - bi), (a - bi, y, d + bi), (a - m, y, d + bi)], [(b + bi, y, c - bi), (b + m, y, c - bi), (b + m, y, d + bi), (b + bi, y, d + bi)]]
Q += [[(a - bi, y, c - bi), (b + bi, y, c - bi), (b, YP, c), (a, YP, c)], [(b, YP, d), (b + bi, y, d + bi), (a - bi, y, d + bi), (a, YP, d)], [(a - bi, y, d + bi), (a - bi, y, c - bi), (a, YP, c), (a, YP, d)], [(b, YP, c), (b + bi, y, c - bi), (b + bi, y, d + bi), (b, YP, d)]]
link(quads("passe_partout", Q, bl)); link(quads("photo", [[(a - .003, YP, c - .003), (b + .003, YP, c - .003), (b + .003, YP, d + .003), (a - .003, YP, d + .003)]], material("gris", (.5, .5, .5), .6)))

# ---- la lumière : soleil, ciel ; un écran percé des 71 points du logo tient la droite du mur à l'ombre
so = sun(tuple(DS), 5.2, (1., .91, .78), .42); w = bpy.data.worlds.new("jour"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.72, .84, 1., 1); w.node_tree.nodes["Background"].inputs[1].default_value = .62
P = json.load(open("/home/user/lafeg/video/feg-portrait-kit/assets/img/feg-logo-dots.json")); k = LH / 800.; C = np.array([((p["x"] - 433) * k + LX, (400 - p["y"]) * k + LZ) for p in P]); print("INFO points", len(C), C.min(0).round(3), C.max(0).round(3), flush=True)
YE = -.30; dec = DS * (YE / DS.y); noir = material("noir", (0, 0, 0), 1.); rid = material("rideau", (0, 0, 0), 1.); ou = next(q for q in rid.node_tree.nodes if q.type == "OUTPUT_MATERIAL"); mi = rid.node_tree.nodes.new("ShaderNodeMixShader"); tr = rid.node_tree.nodes.new("ShaderNodeBsdfTransparent"); rid.node_tree.links.new(principled(rid).outputs[0], mi.inputs[1]); rid.node_tree.links.new(tr.outputs[0], mi.inputs[2]); rid.node_tree.links.new(mi.outputs[0], ou.inputs["Surface"]); mi.inputs[0].default_value = 0.; R = 35. * k / 2 * 1.02
n = 40; an = np.arange(n) * TAU / n; ext = np.array([(-.045, -.75), (1.6, -.75), (1.6, .95), (.065, .95)])
import mathutils.geometry as mg
pts = [Vector((x, z)) for x, z in ext] + [Vector((x + R * math.cos(t), z + R * math.sin(t))) for x, z in C for t in an]; ed = [(i, (i + 1) % 4) for i in range(4)] + [(4 + j * n + i, 4 + j * n + (i + 1) % n) for j in range(len(C)) for i in range(n)]
v2, _, f2, *_ = mg.delaunay_2d_cdt(pts, ed, [], 0, 1e-7); v2 = np.array([tuple(v) for v in v2]); f2 = [f for f in f2 if np.hypot(*(v2[list(f)].mean(0) - C).T).min() > R * .97 and v2[list(f)].mean(0)[0] > -.045 + (v2[list(f)].mean(0)[1] + .75) * (.11 / 1.7) - 1e-6]
me = bpy.data.meshes.new("ecran"); me.from_pydata([(x + dec.x, YE, z + dec.z) for x, z in v2], [], [list(map(int, f)) for f in f2]); me.materials.append(rid); ec = link(bpy.data.objects.new("ecran", me))
for q in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"): setattr(ec, "visible_" + q, False)


def palme(nom, L=.95, n=46, graine=1):
    """fronde de palmier (ombre seulement) : nervure courbe, folioles en lame"""
    g = np.random.default_rng(graine); V, F = [], []; t = np.linspace(0, 1, n); X = np.stack([L * t, -.16 * L * t ** 2.2], 1); T_ = np.gradient(X, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
    for i in range(3, n):
        for sg in (-1, 1): l = L * .42 * math.sin(math.pi * min(1, .16 + .84 * t[i])) ** .7 * g.uniform(.85, 1.1) + .02; a = math.radians(58 - 34 * t[i] + g.uniform(-5, 5)) * sg; u = np.array([T_[i, 0] * math.cos(a) - T_[i, 1] * math.sin(a), T_[i, 0] * math.sin(a) + T_[i, 1] * math.cos(a)]); v = np.array([-u[1], u[0]]); w_ = .0085 * g.uniform(.8, 1.2); b = len(V); V += [tuple(X[i] - v * w_ * .4), tuple(X[i] + u * l * .45 - v * w_), tuple(X[i] + u * l), tuple(X[i] + u * l * .45 + v * w_)]; F.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(nom); me.from_pydata([(x, 0, z) for x, z in V], [], F); me.materials.append(noir); o = link(bpy.data.objects.new(nom, me))
    for q in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"): setattr(o, "visible_" + q, False)
    return o
PAL = []
for j, (x, z, y_, rz, L, gr) in enumerate(((-1.18, .60, -2.2, -14, .80, 1), (-1.12, -.02, -2.6, -62, .60, 2), (1.02, .20, -2.0, 212, .62, 3), (1.00, -.40, -2.4, 172, .60, 4))): o = palme("palme%d" % j, L, 46, gr); e_ = DS * (y_ / DS.y); PAL.append((o, Vector((x + e_.x, y_, z + e_.z)), math.radians(rz), j))
cam = camera(50, 8.)
def animate(f):
    t = (f - 1) / 24.
    for o, p, r, j in PAL: o.location = p; o.rotation_mode = "XYZ"; o.rotation_euler = (0, -(r + .030 * math.sin(t * .9 + j * 1.7) + .014 * math.sin(t * 2.3 + j)), 0)
    q = ease(f, I(T["balaie"][0]), I(T["balaie"][1]), "smooth"); cle(mi.inputs[0], q, f)
    k = (f - 1) / (LAST - 1.); e = ease(k, 0, 1, "smooth"); aim(cam, (.055 - .055 * e, -(1.985 - .115 * e), .012 - .008 * e), (.004, 0, 0), lens=50, focus=(PX, YP, PZ), shake=.05, f=f)
if __name__ == "__main__": run("f20_president", LAST, animate, [cam] + [q[0] for q in PAL], bounces=(4, 3, 2, 2, 4))
