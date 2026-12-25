"""Plan n1 « Le nom sur la pierre » : COLAS GABON gravé au-dessus de la grande porte, vue du dehors ; le soleil descend et creuse les lettres, la grue recule. (24 i/s, 96 images)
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


MUR_H = {n: lire(n)[:2] for n in ("pres", "loin")}
def relief(x, z):
    """hauteur de la muraille (m, vers nous) aux points (x, z)"""
    out = np.zeros(np.shape(x))
    for n in ("loin", "pres"):
        I, h = MUR_H[n]; u, v = (x - I["x0"]) / I["pas"], (I["z1"] - z) / I["pas"]; ok = (u > 1) & (v > 1) & (u < I["nx"] - 2) & (v < I["nz"] - 2); i, j = np.clip(np.floor(u).astype(int), 0, I["nx"] - 2), np.clip(np.floor(v).astype(int), 0, I["nz"] - 2); a, b = u - i, v - j
        out = np.where(ok, (h[j, i] * (1 - a) + h[j, i + 1] * a) * (1 - b) + (h[j + 1, i] * (1 - a) + h[j + 1, i + 1] * a) * b, out)
    return out


def passage():
    """piédroits et intrados de l'arche, du bord du mur jusqu'à la porte ; le premier rang suit exactement l'arête usée de l'ouverture"""
    I, h, s, y = lire("passage"); a = ZS_ - ZP; t = (s - a) / R; g, d = s < a, s > a + math.pi * R; ca, sa = np.cos(t), np.sin(t)
    bx, bz = np.where(g, -R, np.where(d, R, -R * ca)), np.where(g, ZP + s, np.where(d, ZS_ - (s - a - math.pi * R), ZS_ + R * sa)); nx, nz = np.where(g, 1.0, np.where(d, -1.0, ca)), np.where(g | d, 0.0, -sa)
    k = np.clip(y / .10, 0, 1); k = k * k * (3 - 2 * k); h = h * .8 * k; bord = -relief(bx + 1e-3 * np.sign(bx), bz) + .003; grille("passage", np.stack([bx + nx * h, YW + y + bord * (1 - k), bz + nz * h], -1), pierre("passage", uv=True, k=0), None, True, True)


def contrefort(nom, x0):
    """pilier plaqué contre la muraille : flanc gauche, face, flanc droit d'un seul tenant, glacis de pierres au-dessus"""
    I, h, u, z = lire(nom); c1, c2 = G.CF_P, G.CF_P + G.CF_L; w = .012; a, b = np.clip((u - c1) / w * .5 + .5, 0, 1), np.clip((u - c2) / w * .5 + .5, 0, 1); f = G.CF_P * .035 * z / G.CF_Z[0]                                    # léger fruit
    bx = np.where(u < c1, x0, np.where(u < c2, x0 + u - c1, x0 + G.CF_L)); by = np.where(u < c1, YW - u * (1 - .035 * z / G.CF_Z[0]), np.where(u < c2, YW - G.CF_P + f, YW - G.CF_P + f + (u - c2) * (1 - .035 * z / G.CF_Z[0]))); nx, ny = -(1 - a) + b, -(a * (1 - b)); q = np.maximum(np.hypot(nx, ny), 1e-6)
    top = np.where(u < c1, G.CF_Z[1] + (G.CF_Z[0] - G.CF_Z[1]) * u / c1, np.where(u < c2, G.CF_Z[0], G.CF_Z[0] + (G.CF_Z[1] - G.CF_Z[0]) * (u - c2) / c1)); zz = np.minimum(z, top); g = (z[1:, :-1] < top[1:, :-1]) & (z[1:, 1:] < top[1:, 1:] + .02)
    grille(nom, np.stack([bx + nx / q * h, by + ny / q * h, zz], -1), pierre(nom, uv=True), g, False, True)


for nom, x0 in (("cf_g", -G.CF_X - G.CF_L), ("cf_d", G.CF_X)): contrefort(nom, x0)
PIERRE = grimer(pbr("pierre", "p2_mur", 1.0, coords="UV", normal=1.0, rough=(.10, .85), tint=(2.0, 2.12, 2.18)), coule=.55, tache=(.50, 1.10)); MORTIER = material("mortier", (.105, .086, .066), .95)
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
def laterite(m, k, y0=-60.0, y1=-50.0):
    """poussière rouge du pays, par plaques ; plus dense de y0 vers y1"""
    t = m.node_tree; p = principled(m); src = p.inputs["Base Color"].links[0].from_socket; pos = nd(t, "ShaderNodeNewGeometry").outputs["Position"]; a = nd(t, "ShaderNodeTexNoise", {"Vector": pos, "Scale": .8, "Detail": 7.0, "Roughness": .62}).outputs[0]; b = nd(t, "ShaderNodeTexNoise", {"Vector": pos, "Scale": 14.0, "Detail": 4.0}).outputs[0]
    y = nd(t, "ShaderNodeMapRange", {0: nd(t, "ShaderNodeSeparateXYZ", {0: pos}).outputs[1], 1: y0, 2: y1, 3: .45, 4: 1.0}).outputs[0]; f = nd(t, "ShaderNodeMapRange", {0: nd(t, "ShaderNodeMath", {0: b, 1: .34, 2: a}, operation="MULTIPLY_ADD").outputs[0], 1: .56, 2: .82, 3: .10 * k, 4: k}).outputs[0]
    q = nd(t, "ShaderNodeMix", {}, data_type="RGBA"); t.links.new(nd(t, "ShaderNodeMath", {0: f, 1: y}, operation="MULTIPLY").outputs[0], q.inputs[0]); t.links.new(src, q.inputs[6]); q.inputs[7].default_value = (.190, .078, .036, 1); t.links.new(q.outputs[2], p.inputs["Base Color"]); return m


SOL = laterite(sol_mouille("sol", (.80, .70, .56), sec=(.40, .72), eau=.60), .62, -9.0, -3.2); TERRE = material("terre", (.112, .056, .032), .95)
dalles("parvis", -14.0, 14.0, -21.5, G.YP - .02, 0.0, SOL, n=(7, 5, 1), creux=False); dalles("palier", -14.0, 14.0, G.YP + .50, .30, ZP, SOL, graine=6, creux=False)
x = np.r_[-14.0, np.cumsum(rng.uniform(1.25, 1.95, 24)) - 14.0]; x = x[x < 15.5]; n = len(x) - 1
C = np.c_[(x[1:] + x[:-1]) / 2, np.full(n, G.YP + .25) + rng.normal(0, .006, n), np.full(n, ZP - .15) + rng.normal(0, .003, n)]; H = np.c_[(x[1:] - x[:-1]) / 2 - .008, np.full(n, .262), np.full(n, .15)]
blocs("marche", C, H, .026, SOL, FT, n=(12, 4, 2), faces="+z,-y,-x,+x", amp=.005, freq=2.2, usure=1.3, graine=12)
for y0, y1, z, na, nb in ((-21.6, G.YP - .02, -.0165, 420, 280), (G.YP + .45, .32, ZP - .0165, 400, 60)):
    X, Y = np.meshgrid(np.linspace(-14.2, 14.2, na), np.linspace(y0, y1, nb)); P = np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3); P[:, 2] = z + (bruit(P * 2.3, 51, 3) - .5) * .012; i = (np.arange(nb - 1)[:, None] * na + np.arange(na - 1)[None]).ravel(); maille("terre", P, np.stack([i, i + 1, i + na + 1, i + na], 1), TERRE)
mesh("plaine", [(-80, -80, -.05), (80, -80, -.05), (80, 2, -.05), (-80, 2, -.05)], [(0, 1, 2, 3)], material("plaine", (.09, .085, .05), .95))

# ================================================================ ce qui pousse : fougères dans les joints, herbes au pied, petit figuier et ses racines
from mathutils import Matrix, Euler
def modeles(aid):
    """objets d'un modèle Poly Haven, échelle appliquée ; renvoie [(objet, hauteur)]"""
    O = []
    for o in sorted((o for o in ph_model(aid, "1k").values() if o.type == "MESH" and "geometry_nodes" not in o.name and not o.name.endswith(("LOD1", "LOD2", "LOD3"))), key=lambda o: o.name):
        M = o.matrix_basis.copy(); M.translation = (0, 0, 0); o.data.transform(M); o.matrix_basis = Matrix(); b = np.array([list(c) for c in o.bound_box]); O.append((o, b[:, 2].max() - max(0, b[:, 2].min())))
        for m in o.data.materials:
            for q in (m.node_tree.nodes if m and m.use_nodes else ()):
                if q.type == "BSDF_PRINCIPLED": q.inputs["Specular IOR Level"].default_value = .25
    print("INFO", aid, [(o.name, len(o.data.polygons), round(float(h), 2)) for o, h in O], flush=True); return O


def tourne(penche, spin, cap=0.0):
    """angles d'une plante : tournée sur elle-même (spin), penchée vers nous (penche), puis de côté (cap)"""
    return tuple((Matrix.Rotation(cap, 3, "Y") @ Matrix.Rotation(penche, 3, "X") @ Matrix.Rotation(spin, 3, "Z")).to_euler())


def semer(nom, O, L, graine=1):
    """L : [(x, y, z, hauteur voulue, angles, n° d'objet)]"""
    k = [q[5] % len(O) for q in L]; return scatter(nom, [o for o, _ in O], np.array([q[:3] for q in L]), np.array([q[4] for q in L]), np.array([q[3] / O[i][1] for q, i in zip(L, k)]), np.array(k))


JO = json.load(open(L1 + "/joints.json")); NOEUDS = np.array([(b, c) for a, b, c, d in JO["pierres"]]); r_ = np.random.default_rng(311)
def joint(x, z):
    """croisement de joints le plus proche : c'est là que la terre s'amasse et que les plantes prennent"""
    q = NOEUDS[np.argmin(np.hypot(NOEUDS[:, 0] - x, (NOEUDS[:, 1] - z) * 1.6))]; return float(q[0]), float(q[1])


DX0, DX1, DZ0, DZ1 = G.DALLE; FOUG = modeles("fern_02"); HERBE = modeles("grass_medium_01"); MAUV = modeles("weed_plant_02"); ARB = modeles("shrub_04"); P = []
def fougere(x, z, t, n=1, y=None):
    """touffe de fougères : une grande et ses petites, dans le même joint"""
    if y is None: x, z = joint(x, z)
    for i in range(n): k = len(P); u = 0 if i == 0 else r_.normal(0, .26 * t / .4); P.append((x + u, (YW + .02) if y is None else y, z + .004 + (abs(u) * .1 if y is None else 0), t * (1 if i == 0 else r_.uniform(.35, .75)), tourne(math.radians(r_.uniform(26, 46) if y is None else r_.uniform(8, 26)), r_.uniform(0, 6.28), r_.uniform(-.4, .4)), int(r_.integers(0, 4)) + k * 0))


for q in ((-10.3, 7.2, .46, 3), (-12.9, 4.6, .40, 2), (-3.5, 5.7, .24, 1), (3.7, 5.25, .26, 2), (10.9, 5.9, .42, 3), (12.7, 7.9, .34, 1), (4.35, 3.1, .22, 1), (-9.2, 9.0, .28, 1), (9.4, 3.3, .34, 2), (-2.75, 3.3, .18, 1)): fougere(*q)
P += [(-1.93, YW + .015, DZ1 - .004, .19, tourne(.62, 1.0, .1), 2), (-2.05, YW + .015, DZ1 - .004, .11, tourne(.72, 2.4, -.2), 0), (DX1 + .02, YW + .01, 7.86, .20, tourne(.7, 2.0, -.2), 3), (R + .33, YW + .01, 6.05, .20, tourne(.7, 3.0, -.3), 2)]
for s_, u, t, n in ((-1, .30, .36, 3), (-1, 1.75, .20, 1), (1, 1.50, .30, 2), (1, .12, .16, 1)): fougere(s_ * (G.CF_X + u), 7.00, t, n, YW - .06)
semer("fougeres", FOUG, P); P = []
for i in range(150):                                                                                                      # herbes : pied du mur et des contreforts, marche, joints du dallage, glacis
    k = r_.random(); a = (r_.normal(0, .20), r_.normal(0, .20), r_.uniform(0, 6.28))
    if k < .42:
        x = r_.uniform(-13, 13)
        if abs(x) < R + .12: continue
        y = YW - .05 - abs(r_.normal(0, .03)); y -= (G.CF_P * .99) if G.CF_X - .02 < abs(x) < G.CF_X + G.CF_L + .02 else 0; P.append((x, y, ZP - .015, r_.uniform(.08, .30), a, i))
    elif k < .60: P.append((r_.uniform(-13, 13), G.YP - .03 - abs(r_.normal(0, .02)), -.015, r_.uniform(.06, .22), a, i))
    elif k < .80: P.append((r_.uniform(-11, 11), r_.uniform(-16, -3.4), -.02, r_.uniform(.03, .08), a, i))
    else: s = r_.choice((-1, 1)); u = r_.random(); P.append((s * (G.CF_X + u * G.CF_L), YW - .04 - abs(r_.normal(0, .05)), 7.03, r_.uniform(.06, .20), a, i))
for x, z in ((-4.3, DZ1), (-3.0, DZ1), (.55, DZ1), (.75, DZ1), (2.9, DZ1), (3.1, DZ1), (4.4, DZ1), (-3.6, DZ0), (3.3, DZ0), (3.5, DZ0), (-6.3, 7.76), (DX0 - .03, 8.1), (DX1 + .03, 8.4), (-8.7, 5.7), (-8.5, 5.7), (10.2, 7.2), (3.1, 4.3)): P.append((x + r_.normal(0, .1), YW - .004, z, r_.uniform(.07, .16), tourne(r_.uniform(.5, 1.1), r_.uniform(0, 6.28), r_.uniform(-.5, .5)), int(r_.integers(0, 99))))
semer("herbes", HERBE, P); P = []
for i in range(34):
    x = r_.choice((-1, 1)) * r_.uniform(R + .3, 13); y = YW - .07 - abs(r_.normal(0, .05)); y -= (G.CF_P * .99) if G.CF_X - .1 < abs(x) < G.CF_X + G.CF_L + .1 else 0; P.append((x, y, ZP - .01, r_.uniform(.10, .30), (r_.normal(0, .15), r_.normal(0, .15), r_.uniform(0, 6.28)), i))
semer("mauvaises_herbes", MAUV, P)

ECORCE = material("ecorce", (.150, .118, .086), .85); t = ECORCE.node_tree; n = nd(t, "ShaderNodeTexNoise", {"Vector": nd(t, "ShaderNodeVectorMath", {0: nd(t, "ShaderNodeNewGeometry").outputs["Position"], 1: (1, 1, .35)}, operation="MULTIPLY").outputs[0], "Scale": 38.0, "Detail": 5.0}).outputs[0]
q = nd(t, "ShaderNodeMix", {}, data_type="RGBA"); t.links.new(n, q.inputs[0]); q.inputs[6].default_value = (.060, .045, .032, 1); q.inputs[7].default_value = (.30, .245, .185, 1); t.links.new(q.outputs[2], principled(ECORCE).inputs["Base Color"]); t.links.new(nd(t, "ShaderNodeBump", {"Height": n, "Strength": .7, "Distance": .006}).outputs[0], principled(ECORCE).inputs["Normal"])
def tube(P, r):
    """racine : tube de section variable le long des points P"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.cross(T, [0, 1.0, .01]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); q = np.arange(9) * math.tau / 9; V = P[:, None] + np.asarray(r)[:, None, None] * (np.cos(q)[None, :, None] * a[:, None] + .8 * np.sin(q)[None, :, None] * b[:, None]); n, m = len(P), 9
    return V.reshape(-1, 3), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]


def racine(x, z, a, lon, r0, r, S_, niveau=0):
    """marche au hasard plaquée contre la pierre, attirée vers le bas et par les joints ; se ramifie"""
    n = int(lon / .03); P, Q = [], []
    for i in range(n):
        t = i / n; rr = r0 * (1 - t) ** .75 + .0025; P.append((x, YW - float(relief(np.array([x]), np.array([z]))[0]) - rr * .55, z)); Q.append(rr * (1 + .18 * math.sin(i * .9 + niveau) * r.random()))
        a += r.normal(0, .20) + .10 * math.sin(i * .21 + niveau * 2); a += (-math.pi / 2 - a) * .055; x += .03 * math.cos(a); z += .03 * math.sin(a)
        if niveau < 2 and .12 < t < .85 and r.random() < .055: racine(x, z, a + r.choice((-1, 1)) * r.uniform(.5, 1.1), lon * (1 - t) * r.uniform(.45, .8), rr * .62, r, S_, niveau + 1)
    if len(P) < 6: return
    P = np.array(P)
    for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    S_.append(tube(P, Q))


FIG = (8.75, 8.06); PR = []; r2 = np.random.default_rng(77)
for a, l, q in ((-1.35, 2.3, .034), (-1.95, 1.7, .026), (-.75, 1.3, .020), (-2.6, .8, .014)): racine(FIG[0], FIG[1] + .01, a, l, q, r2, PR)
V, F = solide(PR); maille("racines", V, F, ECORCE)
semer("figuier", ARB, [(FIG[0] + dx, YW - .01, FIG[1] + .02, h, tourne(p, s, c), i) for i, (dx, h, p, s, c) in enumerate(((0, .95, .55, 1.0, .15), (.05, .75, .85, 2.6, -.45), (-.05, .70, .75, 4.0, .55), (.02, .50, 1.15, 5.0, 0)))])

z = ZP + 1.30; b = min((q for q in JO["pierres"] if q[2] < z + .12 < q[3]), key=lambda q: abs((q[0] + q[1]) / 2 - 3.6)); x = (b[0] + b[1]) / 2 + .05; y = YW - float(relief(np.array([x]), np.array([z + .12]))[0]) - .004      # anneau de fer pour les chevaux : la seule mesure humaine
V, F = solide([boite((x, y - .006, z + .125), (.052, .010, .070), .004), tore((x, y - .018, z + .125), .034, .0105, (0, -1, 0), (1, 0, 0), 20, 8), tore((x + .004, y - .046, z), .112, .0118, (math.cos(.16), -math.sin(.16), 0), (.02, .06, 1), 40, 10)] + [clou((x + a, y - .016, z + .125 + c), .010) for a in (-.036, .036) for c in (-.052, .052)]); maille("anneau", V, F, FER); print("INFO anneau", round(x, 2), round(y, 3), round(z, 2), flush=True)

FEU = [material("feuille", (.16, .075, .030), .62, Thin_Wall=True, Subsurface_Weight=.45, Subsurface_Radius=(1.0, .55, .25)), material("feuille2", (.21, .125, .045), .60, Thin_Wall=True, Subsurface_Weight=.45, Subsurface_Radius=(1.0, .6, .3))]; parts = [[], []]
for i in range(130):                                                                                                      # feuilles mortes poussées contre la marche, le mur et la porte
    k = i % 5; x, y, z = (r_.uniform(-12, 12), G.YP - .05 - abs(r_.normal(0, .12)), .0) if k < 2 else (r_.uniform(-6, 6), r_.uniform(-2.6, -.10), ZP) if k < 3 else (r_.normal(0, 5), r_.uniform(-15, -4), .0) if k < 4 else (r_.normal(0, 1.0), -.10 - abs(r_.normal(0, .12)), ZP)
    V, F = feuille(r_); M = np.array(Euler((r_.normal(0, .22), r_.normal(0, .22), r_.uniform(0, 6.28))).to_matrix()); V = V @ M.T; V[:, 2] -= V[:, 2].min() - .001; parts[i % 2].append((V + (x, y, z), F))
for i in (0, 1): V, F = solide(parts[i]); maille("feuilles", V, F, FEU[i])
n = 260; h = np.exp(r_.uniform(np.log(.005), np.log(.030), n))[:, None] * r_.uniform(.55, 1.2, (n, 3)); x = r_.uniform(-12, 12, n); k = r_.random(n) < .55; C = np.c_[x, np.where(k, YW - .05 - np.abs(r_.normal(0, .10, n)), G.YP - .04 - np.abs(r_.normal(0, .14, n))), np.where(k, ZP, 0) + h[:, 2] * .8]; C[k & (np.abs(C[:, 0]) > G.CF_X) & (np.abs(C[:, 0]) < G.CF_X + G.CF_L), 1] -= G.CF_P
a = r_.uniform(0, 6.28, n); rot = np.zeros((n, 3, 3)); rot[:, 0, 0] = rot[:, 1, 1] = np.cos(a); rot[:, 0, 1] = -np.sin(a); rot[:, 1, 0] = np.sin(a); rot[:, 2, 2] = 1; blocs("gravats", C, h, h.min(1) * .55, PIERRE, MB, n=(1, 1, 1), faces="+z,-x,+x,-y,+y", rot=rot, amp=.002, freq=30, usure=.8, graine=83, creuse=False)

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
S.world = None; sys.argv += ["--out", OUT + "/soleil", "--spp", str(max(4, int(round(A.spp * .5))))]; run("n1 soleil", G.LAST, animate, [C_], bounces=(2, 2, 1, 1, 5))
S.world = CIEL; SOLEIL.data.energy = 0; sys.argv[:] = ARGS; run("n1", G.LAST, animate, [C_], bounces=(3, 3, 1, 1, 5))
