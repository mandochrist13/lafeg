"""Plan n1 « Le nom sur la pierre » : COLAS GABON / GROUPE BOUYGUES gravés au-dessus de la grande porte, vue du dehors ; le soleil taille les lettres, la grue recule. (24 i/s, 96 images)
Géométrie, caméra, soleil : n1_commun.py. Relief des pierres et des lettres : n1_prep.py (à lancer une fois) → lib/n1/. Porte : celle du plan 2 (n1_formes.py).

DEUX PASSES par image, mélangées par n1_fini.py : <dossier>/soleil/%04d.exr (le soleil seul, partout) puis <dossier>/%04d.exr (le ciel seul).
La marche de la lumière sur le mur est donc réglée en finition, sans recalculer d'image."""
import sys, os, json
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_H, "..", "tools"), _H]
from b3d import *
import numpy as np
import n1_commun as G
S = reset()
from n1_formes import nd, maille, bruit, blocs, MB, FT, grimer, sol_mouille, FER, BOIS, dalles, solide, boite, cylindre, tore, clou, vantail, feuille, rng
L1 = os.path.join(LIB, "n1"); YW, R, ZS_, ZP = G.YW, G.R, G.ZS, G.ZP


# ================================================================ pierre taillée : champs de hauteur calculés par n1_prep.py
def grille(nom, P, mat, garde=None, retourne=False, uv=False):
    """maillage d'une grille P (nz, nx, 3), rang 0 en haut ; garde : cases à garder"""
    nz, nx = P.shape[:2]; i = np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)[None]; Q = np.stack([i + nx, i + nx + 1, i + 1, i], -1); Q = Q[..., ::-1] if retourne else Q; Q = Q[garde] if garde is not None else Q.reshape(-1, 4); V = P.reshape(-1, 3)
    T = None
    if uv: c, r = Q % nx, Q // nx; T = np.stack([c / (nx - 1), 1 - r / (nz - 1)], -1)
    if garde is not None: u = np.zeros(len(V), bool); u[Q.ravel()] = True; k = np.cumsum(u) - 1; V, Q = V[u], k[Q]
    return maille(nom, V, Q, mat, T)


def pierre(nom, uv=False, k=1.0, teinte=(1, 1, 1)):
    """matière d'un morceau de mur : couleur et détail fin des normales, posés à plat sur le relief"""
    I = json.load(open("%s/%s.json" % (L1, nom))); m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; p = principled(m)
    if uv: c = nd(t, "ShaderNodeTexCoord").outputs["UV"]
    else:
        q = nd(t, "ShaderNodeSeparateXYZ", {0: nd(t, "ShaderNodeNewGeometry").outputs["Position"]}); w, h = I["x1"] - I["x0"], I["z1"] - I["z0"]
        c = nd(t, "ShaderNodeMapping", {"Vector": nd(t, "ShaderNodeCombineXYZ", {0: q.outputs[0], 1: q.outputs[2]}).outputs[0], "Location": (-I["x0"] / w, -I["z0"] / h, 0), "Scale": (1 / w, 1 / h, 1)}).outputs[0]
    def im(s, data):
        a = nd(t, "ShaderNodeTexImage", {0: c}, extension="EXTEND"); a.image = bpy.data.images.load("%s/%s_%s.png" % (L1, nom, s)); a.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; return a.outputs[0]
    co = im("coul", False); t.links.new(nd(t, "ShaderNodeVectorMath", {0: co, 1: teinte}, operation="MULTIPLY").outputs[0], p.inputs["Base Color"])
    y = nd(t, "ShaderNodeRGBToBW", {0: co}).outputs[0]; t.links.new(nd(t, "ShaderNodeMapRange", {0: y, 1: .03, 2: .25, 3: .74, 4: .93}).outputs[0], p.inputs["Roughness"]); p.inputs["Specular IOR Level"].default_value = .32
    if k:
        n = nd(t, "ShaderNodeNewGeometry").outputs["Normal"]; d = nd(t, "ShaderNodeSeparateXYZ", {0: nd(t, "ShaderNodeVectorMath", {0: im("nor", True), 1: (2, 2, 2), 2: (-1.004, -1.004, -1.004)}, operation="MULTIPLY_ADD").outputs[0]})
        u = nd(t, "ShaderNodeVectorMath", {0: (0, 0, 1), 1: n}, operation="CROSS_PRODUCT").outputs[0]; a = nd(t, "ShaderNodeVectorMath", {0: u, "Scale": d.outputs[0]}, operation="SCALE").outputs[0]; b = nd(t, "ShaderNodeVectorMath", {0: (0, 0, 1), "Scale": d.outputs[1]}, operation="SCALE").outputs[0]
        s = nd(t, "ShaderNodeVectorMath", {0: nd(t, "ShaderNodeVectorMath", {0: a, 1: b}, operation="ADD").outputs[0], "Scale": k}, operation="SCALE").outputs[0]
        t.links.new(nd(t, "ShaderNodeVectorMath", {0: nd(t, "ShaderNodeVectorMath", {0: n, 1: s}, operation="ADD").outputs[0]}, operation="NORMALIZE").outputs[0], p.inputs["Normal"])
    return m


def lire(nom):
    I = json.load(open("%s/%s.json" % (L1, nom))); h = np.load("%s/%s_h.npy" % (L1, nom)).astype(np.float64); x = I["x0"] + np.arange(I["nx"]) * I["pas"]; z = I["z1"] - np.arange(I["nz"]) * I["pas"]; return I, h, *np.meshgrid(x, z)


def contour(X, Z):
    """distance signée au bord de l'ouverture (positive dans le mur) et point du bord le plus proche"""
    r = np.hypot(X, Z - ZS_); haut = Z > ZS_; d = np.where(haut, r - R, np.abs(X) - R); k = R / np.maximum(r, 1e-6)
    return d, np.where(haut, X * k, np.sign(X) * R), np.where(haut, ZS_ + (Z - ZS_) * k, Z)


def pan(nom, trou=None):
    """morceau de la muraille, percé de l'arche ; trou = (x0, x1, z0, z1) : place laissée à un morceau plus fin"""
    I, h, X, Z = lire(nom); d, bx, bz = contour(X, Z); X, Z = np.where(d < 0, bx, X), np.where(d < 0, bz, Z); c = lambda a: np.maximum(np.maximum(a[:-1, :-1], a[1:, :-1]), np.maximum(a[:-1, 1:], a[1:, 1:]))
    g = c(d) > 0
    if trou: xm, zm = (X[:-1, :-1] + X[1:, 1:]) / 2, (Z[:-1, :-1] + Z[1:, 1:]) / 2; e = I["pas"] * 1.5; g &= ~((xm > trou[0] + e) & (xm < trou[1] - e) & (zm > trou[2] + e) & (zm < trou[3] - e))
    return grille(nom, np.stack([X, YW - h, Z], -1), pierre(nom), g)


Ip = json.load(open(L1 + "/pres.json")); pan("loin", (Ip["x0"], Ip["x1"], Ip["z0"], Ip["z1"])); pan("pres", (G.DALLE[0] + .03, G.DALLE[1] - .03, G.DALLE[2] + .03, G.DALLE[3] - .03))
I, h, X, Z = lire("dalle"); grille("dalle", np.stack([X, YW - h, Z], -1), pierre("dalle"))


def passage():
    """piédroits et intrados de l'arche, du dehors jusqu'à la porte"""
    I, h, s, y = lire("passage"); a = ZS_ - ZP; t = (s - a) / R; g, d = s < a, s > a + math.pi * R; ca, sa = np.cos(t), np.sin(t)
    bx, bz = np.where(g, -R, np.where(d, R, -R * ca)), np.where(g, ZP + s, np.where(d, ZS_ - (s - a - math.pi * R), ZS_ + R * sa)); nx, nz = np.where(g, 1.0, np.where(d, -1.0, ca)), np.where(g | d, 0.0, -sa)
    k = np.clip(y / .08, 0, 1); k = k * k * (3 - 2 * k); h = h * .8 * k - .014 * (1 - k); grille("passage", np.stack([bx + nx * h, YW + y, bz + nz * h], -1), pierre("passage", uv=True, k=0), None, True, True)


def contrefort(nom, x0):
    """pilier plaqué contre la muraille : flanc gauche, face, flanc droit d'un seul tenant, glacis de pierres au-dessus"""
    I, h, u, z = lire(nom); c1, c2 = G.CF_P, G.CF_P + G.CF_L; w = .012; a, b = np.clip((u - c1) / w * .5 + .5, 0, 1), np.clip((u - c2) / w * .5 + .5, 0, 1); f = G.CF_P * .035 * z / G.CF_Z[0]                                    # léger fruit
    bx = np.where(u < c1, x0, np.where(u < c2, x0 + u - c1, x0 + G.CF_L)); by = np.where(u < c1, YW - u * (1 - .035 * z / G.CF_Z[0]), np.where(u < c2, YW - G.CF_P + f, YW - G.CF_P + f + (u - c2) * (1 - .035 * z / G.CF_Z[0]))); nx, ny = -(1 - a) + b, -(a * (1 - b)); q = np.maximum(np.hypot(nx, ny), 1e-6)
    top = np.where(u < c1, G.CF_Z[1] + (G.CF_Z[0] - G.CF_Z[1]) * u / c1, np.where(u < c2, G.CF_Z[0], G.CF_Z[0] + (G.CF_Z[1] - G.CF_Z[0]) * (u - c2) / c1)); zz = np.minimum(z, top); g = (z[1:, :-1] < top[1:, :-1]) & (z[1:, 1:] < top[1:, 1:] + .02)
    grille(nom, np.stack([bx + nx / q * h, by + ny / q * h, zz], -1), pierre(nom, uv=True), g, False, True)


for nom, x0 in (("cf_g", -G.CF_X - G.CF_L), ("cf_d", G.CF_X)): contrefort(nom, x0)
PIERRE = grimer(pbr("pierre", "p2_mur", 1.0, coords="UV", normal=1.0, rough=(.10, .85), tint=(1.25, 1.02, .72)), coule=.45, tache=(.55, 1.05)); MORTIER = material("mortier", (.105, .086, .066), .95)
dz, dy = G.CF_Z[1] - G.CF_Z[0], G.CF_P; lg = math.hypot(dz, dy); ez = np.array([0, dy, dz]) / lg; ey = np.array([0, dz, -dy]) / lg * 1.0                          # glacis : deux rangs de dalles inclinées, débord en larmier
for j, x0 in enumerate((-G.CF_X - G.CF_L, G.CF_X)):
    C, H = [], []
    for i, (a, b) in enumerate(((-.10, lg * .50), (lg * .50, lg + .04))):
        e = [x0 - .07, x0 + G.CF_L * (.42, .60)[(i + j) % 2], x0 + G.CF_L + .07]
        for p, q in zip(e, e[1:]): C.append(((p + q) / 2, .02 - (.03 if i == 0 else 0), (a + b) / 2)); H.append(((q - p) / 2 - .006, .09, (b - a) / 2 - .006))
    blocs("glacis", C, H, .028, PIERRE, MB, n=(8, 2, 5), faces="-y,-z,-x,+x,+z", base=((0, YW - G.CF_P, G.CF_Z[0] + .02), (1, 0, 0), ey, ez), amp=.007, usure=1.0, graine=130 + j)
x = [-15.0]                                                                                                               # corniche
while x[-1] < 15: x.append(x[-1] + rng.uniform(.95, 1.55))
x = np.array(x); n = len(x) - 1; z0, z1 = G.CORDON; C = np.c_[(x[1:] + x[:-1]) / 2, YW - .10 + rng.normal(0, .006, n), np.full(n, (z0 + z1) / 2) + rng.normal(0, .003, n)]; H = np.c_[(x[1:] - x[:-1]) / 2 - .006, np.full(n, .22), np.full(n, (z1 - z0) / 2)]
blocs("corniche", C, H, .035, PIERRE, MB, n=(7, 3, 2), faces="-y,-z,+z,-x,+x", amp=.008, usure=1.2, graine=12)
box("haut", (32, .5, 5), (0, YW + .27, 12.55 + 2.5), MORTIER); box("noir", (9, .2, 9), (0, .40, 4.5), material("noir", (0, 0, 0), 1))

# ================================================================ la porte et le sol
VD, VG = vantail(1), vantail(-1)
SOL = sol_mouille("sol", (.80, .70, .56), sec=(.40, .72), eau=.60); TERRE = material("terre", (.055, .046, .034), .95)
dalles("parvis", -14.0, 14.0, -21.5, G.YP - .02, 0.0, SOL, n=(7, 5, 1), creux=False); dalles("palier", -14.0, 14.0, G.YP + .50, .30, ZP, SOL, graine=6, creux=False)
x = np.r_[-14.0, np.cumsum(rng.uniform(1.25, 1.95, 24)) - 14.0]; x = x[x < 15.5]; n = len(x) - 1
C = np.c_[(x[1:] + x[:-1]) / 2, np.full(n, G.YP + .25) + rng.normal(0, .006, n), np.full(n, ZP - .15) + rng.normal(0, .003, n)]; H = np.c_[(x[1:] - x[:-1]) / 2 - .008, np.full(n, .262), np.full(n, .15)]
blocs("marche", C, H, .026, SOL, FT, n=(12, 4, 2), faces="+z,-y,-x,+x", amp=.005, freq=2.2, usure=1.3, graine=12)
for y0, y1, z, na, nb in ((-21.6, G.YP - .02, -.0165, 420, 280), (G.YP + .45, .32, ZP - .0165, 400, 60)):
    X, Y = np.meshgrid(np.linspace(-14.2, 14.2, na), np.linspace(y0, y1, nb)); P = np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3); P[:, 2] = z + (bruit(P * 2.3, 51, 3) - .5) * .012; i = (np.arange(nb - 1)[:, None] * na + np.arange(na - 1)[None]).ravel(); maille("terre", P, np.stack([i, i + 1, i + na + 1, i + na], 1), TERRE)
mesh("plaine", [(-80, -80, -.05), (80, -80, -.05), (80, 2, -.05), (-80, 2, -.05)], [(0, 1, 2, 3)], material("plaine", (.09, .085, .05), .95))

# ================================================================ lumière : ciel de p1, tourné pour que sa lueur soit du côté du soleil ; soleil de p1
CIEL = hdri("drackenstein_quarry_puresky", rot=-133 - 33.5, strength=float(os.environ.get("CF", ".42"))); t = CIEL.node_tree; bg = next(n for n in t.nodes if n.type == "BACKGROUND"); s = bg.inputs[0].links[0].from_socket
t.links.new(nd(t, "ShaderNodeVectorMath", {0: s, 1: (4, 4, 4)}, operation="MINIMUM").outputs[0], bg.inputs[0])                # le disque du soleil photographié est écrêté : il est donné par la passe soleil
SOLEIL = sun(G.SOLEIL, 21.0, (1, .57, .28), .55)

# ================================================================ mouvement et rendu
C_ = camera(lens=G.FOCALE, clip=(.05, 400))
def animate(f):
    p, v, r = G.camera_a(f); aim(C_, p, v, roll=r)


print("INFO sommets : %d k, polygones : %d k" % (sum(len(o.data.vertices) for o in S.objects if o.type == "MESH") // 1000, sum(len(o.data.polygons) for o in S.objects if o.type == "MESH") // 1000), flush=True)
ARGS = list(sys.argv); A = parse(); OUT = A.out or os.path.join(ROOT, "epreuves", "n1")
S.world = None; sys.argv += ["--out", OUT + "/soleil", "--spp", str(max(4, int(round(A.spp * .5))))]; run("n1 soleil", G.LAST, animate, [C_], bounces=(2, 2, 1, 1, 2))
S.world = CIEL; SOLEIL.data.energy = 0; sys.argv[:] = ARGS; run("n1", G.LAST, animate, [C_], bounces=(3, 3, 1, 1, 2))
