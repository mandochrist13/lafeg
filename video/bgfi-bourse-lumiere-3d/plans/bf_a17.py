"""Plan bf_a17 « Plus d'un sur dix » (79,25 → 82,25 s, 72 images) : notre fanal parmi les autres, puis la caméra monte d'un coup ; le navire vu du ciel, dix travées de sept conteneurs, huit sont ouverts et pleins de lampes.
Un seul calcul par image, deux groupes de lumières (« lampes » et « ciel ») réglés en finition (bf_a17_fini.py) ; la mer, les points des lampes, le texte peint, le faisceau et la brume sont faits en finition. Géométrie, caméra et comptes : bf_a17_commun.py. VOLUMES=1 : formes simples."""
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "tools"), ICI]
from b3d import *
import resource, numpy as np, bf_commun as K, bf_a17_commun as C, bf_a18_commun as K18, bf_phare as PH
from bf_phare import noeud, M_, pas_, fois, melange, bruit
from bf_debruit import separer
S = reset(); f4 = np.float32; rng = np.random.default_rng(17); VOL = bool(os.environ.get("VOLUMES")); LAMPES_G = []      # objets du groupe « lampes »


# ------------------------------------------------------------------ petites fabriques
class Tas:
    """quadrilatères indépendants réunis en un seul maillage, avec matières et coordonnées de texture"""
    def __init__(s): s.V, s.M, s.U = [], [], []
    def quads(s, V, m=0, U=None): V = np.asarray(V, float).reshape(-1, 4, 3); s.V.append(V); s.M.append(np.full(len(V), m)); s.U.append(np.zeros((len(V), 4, 2)) if U is None else np.asarray(U, float).reshape(-1, 4, 2)); return s
    def boite(s, x0, x1, y0, y1, z0, z1, m=0, dessous=False):
        q = [[(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)]]
        if dessous: q.append([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)])
        return s.quads(q, m)
    def objet(s, nom, mats, lien=True):
        V, M, U = np.concatenate(s.V), np.concatenate(s.M), np.concatenate(s.U); o = quads(nom, V, None); me = o.data
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", M.astype(np.int32)); me.uv_layers.new(name="uv").data.foreach_set("uv", U.astype(f4).ravel()); me.update(); return link(o) if lien else o
def onde(a, b, pas):
    """profil d'une tôle nervurée : abscisses et creux (0 ou 1)"""
    n = max(1, int(round((b - a) / pas))); p = (b - a) / n; u = (np.arange(n)[:, None] + np.array([0, .26, .5, .76])).ravel() * p + a; return np.r_[u, b], np.r_[np.tile([0., 0, 1, 1], n), 0.]
def rideau(u, d, z0, z1, axe, pos, sens, creux, m=0, tas=None, cadre=None):
    """paroi verticale nervurée ; axe 0 : le long de x, à y = pos ; sens : côté extérieur (+1 / -1) ; creux vers l'intérieur"""
    w = pos - sens * creux * d; p = (lambda a, b, z: np.stack([a, b, np.full(len(a), z)], -1)) if axe == 0 else (lambda a, b, z: np.stack([b, a, np.full(len(a), z)], -1)); A, B = p(u, w, z0), p(u, w, z1); Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); Q = Q if (sens < 0) == (axe == 0) else Q[:, ::-1]
    UV = None
    if cadre is not None: x0, x1, y0, y1, a, b, h = cadre; t = lambda q: np.stack([x0 + (x1 - x0) * ((q[..., axe] - a) / (b - a)), y0 + (y1 - y0) * (q[..., 2] - z0) / h], -1); UV = t(Q)
    tas.quads(Q, m, UV); return tas


# ------------------------------------------------------------------ matières
def toles(nom="tole_conteneur"):
    """tôle peinte propre : la teinte vient de chaque conteneur (couleur d'objet), à peine passée, un peu de poussière sur le toit"""
    m = material(nom, (.2, .2, .2), .50, 0, Specular_IOR_Level=.40); t = m.node_tree; p = principled(m); o = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; oi = noeud(t, "ShaderNodeObjectInfo"); al = oi.outputs["Random"]
    dec = noeud(t, "ShaderNodeVectorMath", {0: o, 1: noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", al, 91.0), 1: M_(t, "MULTIPLY", al, 37.0)}).outputs[0]}, operation="ADD").outputs[0]; sx = noeud(t, "ShaderNodeSeparateXYZ", {0: dec}).outputs
    n1 = bruit(t, dec, .55, 5.0, .6); n2 = bruit(t, noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", sx[0], .5), 1: M_(t, "MULTIPLY", sx[1], 3.4), 2: sx[2]}).outputs[0], 1.0, 4.0, .6); n3 = bruit(t, dec, 4.5, 5.0, .62)
    c = fois(t, oi.outputs["Color"], M_(t, "MULTIPLY_ADD", n1, .46, .78)); c = fois(t, c, M_(t, "MULTIPLY_ADD", pas_(t, n2, .46, .76), -.16, 1.04)); nn = noeud(t, "ShaderNodeSeparateXYZ", {0: noeud(t, "ShaderNodeNewGeometry").outputs["True Normal"]}); dessus = M_(t, "GREATER_THAN", nn.outputs[2], .5)
    c = melange(t, M_(t, "MULTIPLY", M_(t, "MULTIPLY", dessus, pas_(t, n1, .40, .72)), .22), c, (.30, .305, .295)); c = melange(t, M_(t, "MULTIPLY", pas_(t, n3, .69, .75), .35), c, (.12, .075, .05)); t.links.new(c, p.inputs["Base Color"]); t.links.new(M_(t, "MULTIPLY_ADD", n1, .30, .34), p.inputs["Roughness"]); return m
def unie(nom, c, rug=.6, var=.5, ech=.7, metal=0.0, **k):
    """peinture simple avec de larges nuances (coordonnées du monde)"""
    m = material(nom, c, rug, metal, **k); t = m.node_tree; p = principled(m); g = noeud(t, "ShaderNodeNewGeometry").outputs["Position"]; n = bruit(t, g, ech, 6.0, .62); t.links.new(fois(t, c, M_(t, "MULTIPLY_ADD", n, 2 * var, 1 - var)), p.inputs["Base Color"]); return m
def mat_pont():
    """pont peint gris vert : tôles soudées, usure du passage, traces d'eau"""
    m = material("pont", (.11, .135, .13), .62, 0, Specular_IOR_Level=.4); t = m.node_tree; p = principled(m); g = noeud(t, "ShaderNodeNewGeometry").outputs["Position"]; x, y, z = noeud(t, "ShaderNodeSeparateXYZ", {0: g}).outputs; n = bruit(t, g, .45, 6.0, .62); f = bruit(t, g, 3.2, 5.0, .6)
    dj = lambda v, pas: M_(t, "MULTIPLY", M_(t, "PINGPONG", M_(t, "DIVIDE", v, pas), .5), pas); jo = M_(t, "MINIMUM", pas_(t, dj(x, 6.95), .012, .05), pas_(t, dj(y, 2.35), .012, .05)); c = fois(t, (.105, .130, .126), M_(t, "MULTIPLY_ADD", n, .95, .52)); c = fois(t, c, M_(t, "MULTIPLY_ADD", jo, .30, .70)); c = melange(t, M_(t, "MULTIPLY", pas_(t, f, .56, .70), .40), c, (.19, .205, .195)); t.links.new(c, p.inputs["Base Color"]); t.links.new(M_(t, "MULTIPLY_ADD", n, .35, .40), p.inputs["Roughness"]); return m
def mat_image(nom, chemin, rug=.9, grain=0.0, spec=.25):
    m = material(nom, (.5, .5, .5), rug, Specular_IOR_Level=spec); t = m.node_tree; p = principled(m); u = noeud(t, "ShaderNodeUVMap"); u.uv_map = "uv"; i = noeud(t, "ShaderNodeTexImage", {0: u.outputs[0]}, extension="EXTEND"); i.image = bpy.data.images.load(chemin); t.links.new(i.outputs[0], p.inputs["Base Color"])
    if grain: n = bruit(t, noeud(t, "ShaderNodeNewGeometry").outputs["Position"], 3.0, 5.0); t.links.new(noeud(t, "ShaderNodeBump", {"Height": n, "Distance": grain}).outputs[0], p.inputs["Normal"])
    return m


# ------------------------------------------------------------------ le quai de A18 : dalle, mur, margelle, bornes, défenses, lampadaires
def quai():
    x, y = np.linspace(C.QX0 - 8, C.QX1, 41), np.linspace(C.QY0, C.QUAI_N, 25); X, Y = np.meshgrid(x, y); P = np.stack([X, Y, np.full(X.shape, C.QUAI_Z)], -1); Q = np.stack([P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]], 2); U = np.stack([np.abs((Q[..., 0] - C.QX0) / (C.QX1 - C.QX0)), (Q[..., 1] - C.QY0) / (C.QUAI_N - C.QY0)], -1); Tas().quads(Q, 0, U).objet("quai", [mat_image("dalle", K18.DON + "/quai_c.png", .86, .015, .35)])
    mur = PH.mat("beton"); x0, x1, yn = C.QX0 - 8, C.QX1, C.QUAI_N; mesh("quai_mur", [(x0, yn, -4), (x1, yn, -4), (x1, yn, C.QUAI_Z), (x0, yn, C.QUAI_Z)], [(3, 2, 1, 0)], mur); box("margelle", (x1 - x0, .42, .24), ((x0 + x1) / 2, yn - .21, C.QUAI_Z + .12), mur, .03)
    noir, acier, jaune = material("caoutchouc", (.018, .018, .019), .8), material("acier_gris", (.23, .24, .25), .5, .6), material("jaune_use", (.52, .33, .035), .6)
    for i, x in enumerate(BORNES): PH.revol("borne%d" % i, [(.30, 0), (.27, .10), (.20, .28), (.20, .42), (.36, .50), (.36, .58), (.02, .64)], jaune, 18).location = (x, yn - .95, C.QUAI_Z)
    PH.tubes("defenses", [((x, yn + .42, -.6), (x, yn + .42, 2.55), .40) for x in np.arange(-134.7, 6, 8.7)], noir, 14); L = []
    for (x, y), (hx, hy, hz) in zip(C.MATS, C.TETES): L += [((x, y, C.QUAI_Z - .3), (x, y, hz + .25), .075), ((x, y, hz + .22), (hx, hy, hz + .32), .045)]; box("tete", (.34, .74, .12), (hx, hy, hz + .32), acier, .02); box("massif", (.62, .62, .34), (x, y, C.QUAI_Z + .10), mur, .03)
    PH.tubes("mats", L, acier, 8)
BORNES = [float(x) for x in np.arange(-122, 0, 17.4)]
quai()
def dockers():
    """deux dockers au bord du quai, casque et gilet : ils donnent l'échelle ; loin du texte"""
    tons = [((.030, .042, .085), (.045, .042, .040), (.62, .27, .035), (.70, .70, .66)), ((.10, .115, .13), (.030, .034, .050), (.62, .27, .035), (.66, .46, .045))]; peau, noir = material("peau", (.095, .050, .030), .55), material("noir_docker", (.014, .012, .012), .8)
    for k, (nom, x, y, cap) in enumerate((("attente_pere", -71.6, -109.35, 142), ("parents_pere", -58.3, -109.5, -158))):
        d = np.load(ROOT + "/lib/n7/p_%s.npz" % nom); v = d["v"].astype(np.float64); v -= (v[:, 0].mean(), v[:, 1].mean(), v[:, 2].min()); me = bpy.data.meshes.new(nom); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(len(d["li"])); me.loops.foreach_set("vertex_index", d["li"].astype(np.int32)); me.polygons.add(len(d["ls"])); me.polygons.foreach_set("loop_start", d["ls"].astype(np.int32)); me.update(calc_edges=True)
        ch, pa, gi, ca = (material("docker%d_%s" % (k, u), c, .85) for u, c in zip(("chemise", "pantalon", "gilet", "casque"), tons[k]))
        for m in (peau, ch, pa, gi, noir, ca, noir): me.materials.append(m)
        me.polygons.foreach_set("material_index", d["mt"].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(d["ls"]), bool)); me.update(); o = link(bpy.data.objects.new(nom, me)); o.location = (x, y, C.QUAI_Z); o.rotation_euler[2] = math.radians(cap)
dockers()


# ------------------------------------------------------------------ les conteneurs de 20 pieds
def cadre(T, ouvert=False):
    """cadre commun, origine au milieu du dessous : longerons, traverses, montants, coins ISO"""
    a, b, h = C.LC / 2, C.WC / 2, C.HC
    for s in (-1, 1):
        y0, y1 = sorted((s * b, s * (b - .062))); T.boite(-a, a, y0, y1, 0, .16); T.boite(-a, a, y0, y1, h - .062, h); x0, x1 = sorted((s * a, s * (a - .075))); T.boite(x0, x1, -b, b, 0, .16); T.boite(x0, x1, -b, b, h - .11, h)
        for r in (-1, 1):
            X, Y = sorted((s * a, s * (a - .13))), sorted((r * b, r * (b - .10))); T.boite(*X, *Y, .1, h - .1); X, Y = sorted((s * (a + .004), s * (a - .174))), sorted((r * (b + .004), r * (b - .158)))
            for z in (0, h - .114): T.boite(*X, *Y, z, z + .118, 1)
            x, y = s * (a - .085), r * (b - .077); T.quads([[(x - .062, y - .032, h + .0055), (x + .062, y - .032, h + .0055), (x + .062, y + .032, h + .0055), (x - .062, y + .032, h + .0055)]], 2)
    return T
def flancs(T, sens=1, portes=True):
    a, b, h = C.LC / 2, C.WC / 2, C.HC; u, d = onde(-a + .13, a - .13, .278); v, e = onde(-b + .10, b - .10, .25)
    for s in (-1, 1): rideau(u, d, .16, h - .06, 0, s * (b - .014), s, .036, 0, T)
    rideau(v, e, .16, h - .11, 1, a - .02, 1, .045, 0, T); x = -a + .012; T.quads([[(x, y1, .16), (x, y0, .16), (x, y0, h - .11), (x, y1, h - .11)] for y0, y1 in ((-b + .10, -.006), (.006, b - .10))], 0)
    for y in (-.86, -.36, .36, .86): T.boite(x - .035, x, y - .018, y + .018, .10, h - .09, 3)
    return T
def ferme():
    T = flancs(cadre(Tas())); a, b, h = C.LC / 2, C.WC / 2, C.HC; u, d = onde(-a + .22, a - .22, .209); z = h - .010 - .022 * d; y0, y1 = -b + .062, b - .062; T.quads(np.stack([np.stack([u[:-1], np.full(len(u) - 1, y0), z[:-1]], -1), np.stack([u[1:], np.full(len(u) - 1, y0), z[1:]], -1), np.stack([u[1:], np.full(len(u) - 1, y1), z[1:]], -1), np.stack([u[:-1], np.full(len(u) - 1, y1), z[:-1]], -1)], 1), 0)
    for s in (-1, 1): x0, x1 = sorted((s * (a - .22), s * (a - .07))); T.quads([[(x0, y0, h - .010), (x1, y0, h - .010), (x1, y1, h - .010), (x0, y1, h - .010)]], 0)
    return T
# ---- la lumière des lampes, posée d'avance sur le fond et les parois des conteneurs ouverts (aucun bruit, aucun scintillement)
W_LAMPE = .70; COUL = np.array([1.0, .60, .26]); CREME = np.array([.62, .585, .50]); BOIS = np.array([.35, .275, .185]); PXF, PXP = 40, 20; OUV = [c for c in C.CONT if c[4]]; HI = C.HC - .06 - .16      # W par lampe, points par mètre (fond, parois), hauteur intérieure
def eclairement(P, n, L, I, h):
    """éclairement (N, 3) aux points P de normale n, par les flammes L (hauteur h au-dessus du fond) d'intensité I (3)"""
    E = np.zeros((len(P), 3)); z0 = C.Z_FOND
    for i in range(0, len(P), 20000):
        v = L[None] - P[i:i + 20000, None]; r = np.hypot(v[..., 0], v[..., 1]); d2 = (v ** 2).sum(-1) + 4e-4; cos = np.maximum((v * n).sum(-1), 0) / np.sqrt(d2)
        if n[2] > .5: o = np.clip((r - .060) / .10, 0, 1); o = o * o * (3 - 2 * o)                       # le socle cache le pied
        else: e = np.degrees(np.arctan2(-v[..., 2], r)); o = 1 - .88 * np.clip((e - 34) / 30, 0, 1)       # le chapeau cache le haut
        E[i:i + 20000] = ((cos / d2 * o)[..., None] * I[None]).sum(1)
    return E
def cuisson():
    """atlas : pour chaque conteneur ouvert, une ligne « fond » puis deux lignes de parois"""
    a, b = C.LC / 2 - .02, C.WC / 2 - .02; nx, ny, nz, nw = int(2 * a * PXF), int(2 * b * PXF), int(HI * PXP) + 1, int(2 * a * PXP); nv = int(2 * b * PXP); H = ny + 2 * nz + 6; W = nx + 4; A = np.zeros((H * len(OUV), W, 4), f4); A[..., 3] = 1; R = []
    gx, gy = (np.arange(nx) + .5) / nx * 2 * a - a, (np.arange(ny) + .5) / ny * 2 * b - b; gu, gv, gz = (np.arange(nw) + .5) / nw * 2 * a - a, (np.arange(nv) + .5) / nv * 2 * b - b, (np.arange(nz) + .5) / nz * HI; hors = np.zeros(C.NL, bool); hors[C.VOISINES] = True
    for q, c in enumerate(OUV):
        s = (C.L_CONT == q); L = C.LAMPES[s] + np.c_[np.zeros((s.sum(), 2)), C.H_FEU * C.L_ECH[s]]; I = W_LAMPE / (4 * math.pi) * C.L_FORCE[s][:, None] * COUL * C.L_TEINTE[s] * np.where(hors[s], 0, 1)[:, None]; It = W_LAMPE / (4 * math.pi) * C.L_FORCE[s][:, None] * COUL * C.L_TEINTE[s]; o = np.array([c[2], c[3], C.Z_FOND]); y0 = q * H
        G = np.stack(np.meshgrid(gx, gy), -1).reshape(-1, 2); F = eclairement(np.c_[G, np.zeros(len(G))] + o, np.array([0, 0, 1.]), L, I, 0); moy = eclairement(np.c_[G[::7], np.zeros(len(G[::7]))] + o, np.array([0, 0, 1.]), L, It, 0).mean(0); ind = moy * BOIS * .32; A[y0 + 1:y0 + 1 + ny, 1:1 + nx, :3] = (F + ind).reshape(ny, nx, 3); zi = 1 - .42 * gz / HI
        def mur(g, axe, pos, sens): U, Z = np.meshgrid(g, gz); P = np.zeros((U.size, 3)); P[:, axe], P[:, 1 - axe], P[:, 2] = U.ravel(), pos, Z.ravel(); n = np.zeros(3); n[1 - axe] = sens; return (eclairement(P + o, n, L, I, 0).reshape(*U.shape, 3) + 1.7 * ind * zi[:, None, None])
        ya, yb = y0 + ny + 2, y0 + ny + 4 + nz; A[ya:ya + nz, 1:1 + nw, :3] = mur(gu, 0, -b, 1); A[yb:yb + nz, 1:1 + nw, :3] = mur(gu, 0, b, -1); xa = 1 + nw + 2; A[ya:ya + nz, xa:xa + nv, :3] = mur(gv, 1, -a, 1); A[yb:yb + nz, xa:xa + nv, :3] = mur(gv, 1, a, -1)
        X, Y = float(W), float(H * len(OUV)); R.append(dict(fond=(1 / X, (1 + nx) / X, (y0 + 1) / Y, (y0 + 1 + ny) / Y), sud=(1 / X, (1 + nw) / X, ya / Y, (ya + nz) / Y), nord=(1 / X, (1 + nw) / X, yb / Y, (yb + nz) / Y), ouest=(xa / X, (xa + nv) / X, ya / Y, (ya + nz) / Y), est=(xa / X, (xa + nv) / X, yb / Y, (yb + nz) / Y)))
    im = bpy.data.images.new("cuisson", A.shape[1], A.shape[0], float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(A.ravel()); im.pack(); print("INFO cuisson %s, fond : %s" % (A.shape, np.round(A[1:1 + ny, 1:1 + nx, :3].mean((0, 1)), 2))); return im, R
def pose(m, t, p, c, im):
    """la lumière déjà posée : émission = couleur x éclairement / pi, plus sombre au pied des lampes (occlusion)"""
    t.links.new(c, p.inputs["Base Color"]); u = noeud(t, "ShaderNodeUVMap"); u.uv_map = "uv"; i = noeud(t, "ShaderNodeTexImage", {0: u.outputs[0]}, extension="EXTEND", interpolation="Linear"); i.image = im; ao = noeud(t, "ShaderNodeAmbientOcclusion", {"Distance": .19}, samples=4).outputs["AO"]; ao = M_(t, "MULTIPLY_ADD", pas_(t, ao, .30, .95), .66, .34); t.links.new(fois(t, fois(t, c, i.outputs[0]), ao), p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1 / math.pi; m.cycles.emission_sampling = "NONE"; return m
def interieur(im):
    """parois peintes en clair, salies en bas"""
    m = material("interieur", tuple(CREME), .55, 0, Specular_IOR_Level=.3); t = m.node_tree; p = principled(m); g = noeud(t, "ShaderNodeNewGeometry").outputs["Position"]; z = noeud(t, "ShaderNodeSeparateXYZ", {0: g}).outputs[2]; n, f = bruit(t, g, 1.6, 6.0, .6), bruit(t, noeud(t, "ShaderNodeVectorMath", {0: g, 1: (1.0, 1.0, .16)}, operation="MULTIPLY").outputs[0], 7.0, 5.0, .62)
    c = fois(t, tuple(CREME), M_(t, "MULTIPLY_ADD", n, .30, .84)); c = fois(t, c, M_(t, "MULTIPLY_ADD", pas_(t, f, .52, .76), -.20, 1.0)); bas = M_(t, "MULTIPLY", pas_(t, z, C.Z_FOND + .55, C.Z_FOND), pas_(t, M_(t, "ADD", f, M_(t, "MULTIPLY", n, .5)), .45, .95)); c = melange(t, M_(t, "MULTIPLY", bas, .62), c, (.21, .165, .115)); return pose(m, t, p, c, im)
def plancher(im):
    """contreplaqué d'okoumé usé, poussiéreux, joints et vis (lib/bf_a17/plancher.png et bois.jpg) ; retourné d'un conteneur à l'autre"""
    m = material("plancher", tuple(BOIS), .62, 0, Specular_IOR_Level=.35); t = m.node_tree; p = principled(m); sep = lambda v: noeud(t, "ShaderNodeSeparateXYZ", {0: v}).outputs; lx, ly, _ = [o for o in sep(noeud(t, "ShaderNodeTexCoord").outputs["Object"])]; X, Y, _ = [o for o in sep(noeud(t, "ShaderNodeObjectInfo").outputs["Location"])]
    s1, s2 = (M_(t, "SIGN", M_(t, "SINE", M_(t, "ADD", M_(t, "MULTIPLY", Y, a), M_(t, "MULTIPLY", X, b)))) for a, b in ((7.3, 1.9), (3.1, 5.3))); u, v = M_(t, "MULTIPLY", lx, s1), M_(t, "MULTIPLY", ly, s2)
    def im_(fic, coul, x, y): i = noeud(t, "ShaderNodeTexImage", {0: noeud(t, "ShaderNodeCombineXYZ", {0: x, 1: y}).outputs[0]}, extension="REPEAT"); i.image = bpy.data.images.load(ROOT + "/lib/bf_a17/" + fic); i.image.colorspace_settings.name = coul; return i.outputs[0]
    us = noeud(t, "ShaderNodeSeparateColor", {0: im_("plancher.png", "Non-Color", M_(t, "MULTIPLY_ADD", u, 1 / 6.02, .5), M_(t, "MULTIPLY_ADD", v, 1 / 2.40, .5))}).outputs; b = im_("bois.jpg", "sRGB", M_(t, "MULTIPLY_ADD", u, 1 / 1.5, M_(t, "MULTIPLY", Y, .37)), M_(t, "MULTIPLY_ADD", v, 1 / 1.5, M_(t, "MULTIPLY", Y, .61))); w = fois(t, b, (1.30, 1.58, 2.10)); q = M_(t, "MULTIPLY", noeud(t, "ShaderNodeRGBToBW", {0: w}).outputs[0], 1 / .212)
    c = melange(t, us[0], w, fois(t, (.41, .34, .245), M_(t, "MULTIPLY_ADD", q, .5, .5))); c = fois(t, c, M_(t, "MULTIPLY", M_(t, "MULTIPLY", us[1], 2.0), M_(t, "MULTIPLY_ADD", us[2], -.86, 1.0))); h = noeud(t, "ShaderNodeBump", {"Strength": .35, "Distance": .0012, "Height": M_(t, "SUBTRACT", M_(t, "MULTIPLY", q, .4), us[2])}); t.links.new(h.outputs[0], p.inputs["Normal"]); return pose(m, t, p, c, im)
def ouvert(R):
    """conteneur sans toit : parois peintes en clair dedans, bâche roulée et sanglée sur le longeron nord"""
    T = flancs(cadre(Tas())); a, b, h = C.LC / 2 - .02, C.WC / 2 - .02, C.HC; u, d = onde(-a + .06, a - .06, .278); v, e = onde(-b + .06, b - .06, .25); z = .16; ha = z + HI
    f = R["fond"]; T.quads([[(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]], 6, [[(f[0], f[2]), (f[1], f[2]), (f[1], f[3]), (f[0], f[3])]])
    for s, k in ((-1, "sud"), (1, "nord")): rideau(u, 1 - d, z, ha, 0, s * (b - .060), -s, -.036, 4, T, (*R[k], -a, a, HI))
    for s, k in ((-1, "ouest"), (1, "est")): rideau(v, 1 - e, z, ha, 1, s * (a - .060), -s, -.036, 4, T, (*R[k], -b, b, HI))
    t = np.arange(11) / 10 * math.tau; r = .105 * (1 + .05 * np.sin(3 * t)); cy, cz = C.WC / 2 - .035, h + .100; xs = np.linspace(-a + .15, a - .15, 25); rr = 1 + .035 * np.sin(np.arange(25) * 2.4)[:, None] * np.cos(2 * t)[None]; P = np.stack([np.repeat(xs[:, None], 11, 1), cy + r * np.cos(t) * rr, cz + r * np.sin(t) * rr], -1); T.quads(np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2), 5)
    for x in np.linspace(-a + .5, a - .5, 6): T.boite(x - .025, x + .025, cy - .118, cy + .118, cz - .1, cz + .116, 3)
    return T
def conteneurs():
    t = toles(); coin, trou, barre = unie("coin_iso", (.10, .105, .11), .55, .3, 2.0, .3), material("trou", (.004, .004, .005), .9), unie("cremone", (.36, .37, .37), .45, .2, 3.0, .5); f = ferme().objet("ferme", [t, coin, trou, barre], False); me = f.data; n = 0
    im, R = cuisson(); inte, plan = interieur(im), plancher(im); bache = unie("bache", (.085, .125, .155), .48, .35, 2.4); q = 0
    for i, j, x, y, o, c in C.CONT:
        if o: ob = ouvert(R[q]).objet("ouvert_%d" % q, [t, coin, trou, barre, inte, bache, plan]); q += 1; ob.location = (x, y, C.Z_CALE); LAMPES_G.append(ob)
        else: ob = link(bpy.data.objects.new("ferme_%d_%d" % (i, j), me)); ob.location = (x, y, C.Z_CALE + .02); ob.rotation_euler[2] = math.pi * (rng.random() < .4) + rng.normal(0, .0012); n += 1
        k = C.TEINTES[c] if not o else np.array([.20, .235, .24]); ob.color = (*(k * rng.uniform(.93, 1.07)), 1)
    print("INFO conteneurs : %d fermés, %d ouverts, total %d" % (n, q, n + q)); assert (n, q) == (62, 8)
conteneurs()


# ------------------------------------------------------------------ les lampes
def lueur():
    """la lueur de la flamme dans le verre : cylindre invisible, juste derrière le verre, qui ajoute une lumière douce autour de l'axe (elle se voit aussi quand le chapeau cache la flamme) ; pour les fanaux à vrai verre"""
    m = bpy.data.materials.new("lueur"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); sep = lambda v: noeud(t, "ShaderNodeSeparateXYZ", {0: v}).outputs; geo = noeud(t, "ShaderNodeNewGeometry"); P = sep(noeud(t, "ShaderNodeTexCoord").outputs["Object"]); D = sep(noeud(t, "ShaderNodeVectorTransform", {0: geo.outputs["Incoming"]}, vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT").outputs[0]); f = lambda op, a, b=0., c=0.: M_(t, op, a, b, c)
    den = f("MAXIMUM", f("ADD", f("MULTIPLY", D[0], D[0]), f("MULTIPLY", D[1], D[1])), 1e-4); q = f("DIVIDE", f("ABSOLUTE", f("SUBTRACT", f("MULTIPLY", P[0], D[1]), f("MULTIPLY", P[1], D[0]))), f("SQRT", den)); z = f("SUBTRACT", P[2], f("MULTIPLY", f("DIVIDE", f("ADD", f("MULTIPLY", P[0], D[0]), f("MULTIPLY", P[1], D[1])), den), D[2]))      # distance à l'axe de la droite du regard, et hauteur où elle passe
    cl = lambda k, r, z0, dz: f("MULTIPLY", k, f("EXPONENT", f("MULTIPLY", -1., f("ADD", f("POWER", f("DIVIDE", q, r), 2.), f("POWER", f("DIVIDE", f("SUBTRACT", z, z0), dz), 2.))))); g = f("ADD", cl(1.9, .0105, .1045, .0150), cl(.62, .0270, .1040, .0300)); lp = noeud(t, "ShaderNodeLightPath").outputs; g = f("MULTIPLY", f("MULTIPLY", g, f("SUBTRACT", 1.0, geo.outputs["Backfacing"])), f("MAXIMUM", lp["Is Camera Ray"], lp["Is Transmission Ray"]))
    e = noeud(t, "ShaderNodeEmission", {0: (1.0, .62, .27, 1), 1: g}); a = noeud(t, "ShaderNodeAddShader", {0: e.outputs[0], 1: noeud(t, "ShaderNodeBsdfTransparent").outputs[0]}); t.links.new(a.outputs[0], noeud(t, "ShaderNodeOutputMaterial").inputs[0]); m.cycles.emission_sampling = "NONE"; n = 32; an = np.arange(n) / n * math.tau; V = [(.0370 * math.cos(u), .0370 * math.sin(u), zz) for zz in (.0690, .1550) for u in an]; me = bpy.data.meshes.new("lueur"); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(m); me.update(); return me
def pose_lueur(F, k=1.0):
    global _LU
    if _LU is None: _LU = lueur()
    o = link(bpy.data.objects.new("lueur", _LU)); o.parent = F["vide"]; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; LAMPES_G.append(o); return o
_LU = None
def feux():
    import bf_portique as BP; from bf_fanal import fanal
    F = fanal(tuple(C.FANAL), C.FANAL_RZ, 1.7, True, "haut", 60.); F["feu"].data.shadow_soft_size = .013; LAMPES_G.extend(F["pieces"] + [F["flamme"], F["feu"]]); pose_lueur(F); k = C.L_ECH; cx = np.cos(C.L_ROT[:, 0]) * np.cos(C.L_ROT[:, 1]); P = C.LAMPES + np.c_[C.H_ANSE * k * np.sin(C.L_ROT[:, 1]) * 0, np.zeros(C.NL), C.H_ANSE * k * cx]; r = np.random.default_rng(12); rub = BP.TISSUS[r.integers(0, len(BP.TISSUS), C.NL)] * r.uniform(.6, 1.1, (C.NL, 1)); rot = C.L_ROT * (0, 0, 1); pres = np.zeros(C.NL, bool); pres[C.VOISINES] = True; tout = np.ones(C.NL, bool); tout[C.PROCHES] = False
    for i, e in zip(C.PROCHES, (6, 3, 9, 8, 1, 4, 10, 2, 0, 9)): G = fanal(tuple(C.LAMPES[i]), float(C.L_ROT[i, 2]), W_LAMPE * C.L_FORCE[i], True, "moyen", 45. * min(C.L_FORCE[i], 1.3), tuple(BP.TISSUS[e] * .8)); G["vide"].scale = (float(k[i]),) * 3; G["feu"].data.shadow_soft_size = .013; LAMPES_G.extend(G["pieces"] + [G["flamme"], G["feu"]]); pose_lueur(G)      # les plus proches : vrai verre, vraie flamme
    for nom, s, fac in (("foule_pres", tout & (pres | (C.L_CONT == 1)), 20), ("foule", tout & ~(pres | (C.L_CONT == 1)), 10)): g = BP.lampes(nom, P[s], rot[s], k[s], rub[s], C.L_FORCE[s] * 1.0, C.L_TEINTE[s], fac); LAMPES_G.append(g)
    for i in [v for v in C.VOISINES if tout[v]]: l = PH.lampe("POINT", tuple(C.LAMPES[i] + (0, 0, C.H_FEU * k[i])), W_LAMPE * C.L_FORCE[i], COUL * C.L_TEINTE[i], "voisine", .020); l.visible_transmission = False; LAMPES_G.append(l)
    return F
FAN = feux()


# ------------------------------------------------------------------ le navire : coque, pont, panneaux de cale, coursives, gaillard, grue, château
def navire():
    xc, yc, zp = C.XC, C.YC, C.Z_PONT; pont, coque, blanc, sauge, gris, noir = mat_pont(), unie("coque", tuple(np.array(K.BLEU_LOGO) * (.42, .40, .50)), .42, .25), unie("blanc_navire", (.50, .525, .525), .5, .20, .5), unie("panneaux", tuple(np.array(K.SAUGE_LOGO) * .50), .6, .32, .55), unie("gris_navire", (.27, .29, .29), .55, .3, 1.2), material("vitre_navire", (.010, .014, .020), .10)
    Z1 = 7.75; XG = -115.6; xs = np.r_[np.linspace(C.CHATEAU[1], C.AVANT, 30), np.linspace(C.AVANT, C.ETRAVE, 60)[1:]]; h = C.demi(xs)
    def nappe(nom, xs, z, m, r=.0): y = np.maximum(C.demi(xs) - r, .01); Tas().quads(np.stack([np.stack([xs[1:], yc - y[1:], np.full(len(xs) - 1, z)], -1), np.stack([xs[:-1], yc - y[:-1], np.full(len(xs) - 1, z)], -1), np.stack([xs[:-1], yc + y[:-1], np.full(len(xs) - 1, z)], -1), np.stack([xs[1:], yc + y[1:], np.full(len(xs) - 1, z)], -1)], 1)).objet(nom, [m])
    nappe("pont", xs[xs > XG - .5], zp, pont); g = np.linspace(XG, C.ETRAVE, 60); nappe("gaillard", g, Z1, pont, .05); y = float(C.demi(XG)); T = Tas().quads([[(XG, yc + y, zp), (XG, yc - y, zp), (XG, yc - y, Z1), (XG, yc + y, Z1)]]); T.objet("fronteau", [blanc])
    if not VOL:
        T, L = Tas(), []; fx = XG + .012
        for y_ in (-4.4, 4.4): T.boite(fx, fx + .05, yc + y_ - .42, yc + y_ + .42, zp + .12, zp + 1.66, 0); T.boite(fx + .05, fx + .09, yc + y_ - .34, yc + y_ + .34, zp + .20, zp + 1.58, 1)
        for y_ in (-8.2, 8.2):                                                               # deux échelles inclinées vers le gaillard
            for w in (-.36, .36): L += [((XG + 1.35, yc + y_ + w, zp), (XG - .05, yc + y_ + w, Z1), .045), ((XG + 1.35, yc + y_ + w, zp + .95), (XG - .05, yc + y_ + w, Z1 + .95), .022), ((XG + 1.35, yc + y_ + w, zp), (XG + 1.35, yc + y_ + w, zp + .95), .022)]
            L += [((XG + 1.35 - 1.4 * k, yc + y_ - .36, zp + 1.75 * k), (XG + 1.35 - 1.4 * k, yc + y_ + .36, zp + 1.75 * k), .030) for k in np.linspace(.08, .96, 8)]
        L += [((XG + .10, yc - 6.9, zp + 1.42), (XG + .10, yc + 6.9, zp + 1.42), .040), ((XG + .10, yc - 6.9, zp + 1.28), (XG + .10, yc + 6.9, zp + 1.28), .024)]; T.objet("portes_gaillard", [gris, sauge]); PH.tubes("echelles_gaillard", L, gris, 6); T = Tas()
        for y_ in (-6.6, -2.2, 2.2, 6.6): T.boite(XG - .1, XG + .34, yc + y_ - .05, yc + y_ + .05, zp, Z1)
        T.objet("raidisseurs_gaillard", [blanc])
    T = Tas()
    for s in (-1, 1):                                                                        # bordé (droit), pavois du gaillard (acier peint, liston blanc)
        P = np.stack([xs, yc + s * h, 0 * xs], -1); zt = np.where(xs <= XG, Z1 + .95, zp + .10); T.quads(np.stack([P[:-1] + (0, 0, -1.5), P[1:] + (0, 0, -1.5), P[1:] + np.c_[0 * xs, 0 * xs, zt][1:], P[:-1] + np.c_[0 * xs, 0 * xs, zt][:-1]], 1)[:, ::s])
    T.objet("borde", [coque]); L = []
    for s in (-1, 1): gx = np.linspace(XG, C.ETRAVE, 46); Q = np.stack([gx, yc + s * C.demi(gx), np.full(46, Z1 + .97)], -1); L += [(a, b, .085) for a, b in zip(Q, Q[1:])]; q = np.linspace(C.CHATEAU[1], XG, 60); Q = np.stack([q, yc + s * (C.demi(q) - .05), np.full(60, zp + .10)], -1); L += [(a, b, .07) for a, b in zip(Q, Q[1:])]
    PH.tubes("listons", L, blanc, 6); L = []
    for s in (-1, 1):                                                                        # filières
        q = np.arange(XG, C.CHATEAU[1], 1.74); Q = np.stack([q, yc + s * (C.demi(q) - .12), np.full(len(q), zp)], -1); L += [(a, a + (0, 0, 1.05), .030) for a in Q] + [(a + (0, 0, z), b + (0, 0, z), r) for z, r in ((1.05, .034), (.70, .018), (.36, .018)) for a, b in zip(Q, Q[1:])]
    PH.tubes("filieres", L, blanc, 5); T = Tas(); yb = 3 * C.PY + C.WC / 2 + .16
    for x in C.TRAV:                                                                         # hiloires et panneaux de cale
        a = C.LC / 2 + .25; T.boite(x - a + .08, x + a - .08, yc - yb + .1, yc + yb - .1, zp, C.Z_CALE - .30); T.boite(x - a, x + a, yc - yb, yc + yb, C.Z_CALE - .30, C.Z_CALE)
        for s in (-1, 1):
            for u in np.linspace(-a + .5, a - .5, 4): T.boite(x + u - .06, x + u + .06, *sorted((yc + s * yb, yc + s * (yb + .12))), zp, C.Z_CALE - .05, 1)
    T.objet("panneaux", [sauge, gris])
    if VOL: return
    T, B, L = Tas(), Tas(), []                                                              # entre les travées : passerelles étroites et leurs échelles ; coursives : tuyaux, manches à air, caisses, ligne peinte
    for i in range(9):
        x = (C.TRAV[i] + C.TRAV[i + 1]) / 2; T.boite(x - .27, x + .27, yc - yb - .55, yc + yb + .55, C.Z_CALE + 1.05, C.Z_CALE + 1.10)
        for s in (-1, 1):
            L += [((x + s * .27, yc - yb - .55, C.Z_CALE + 2.05), (x + s * .27, yc + yb + .55, C.Z_CALE + 2.05), .022)] + [((x + s * .27, y, C.Z_CALE + 1.1), (x + s * .27, y, C.Z_CALE + 2.05), .020) for y in np.arange(yc - yb - .55, yc + yb + .56, (2 * yb + 1.1) / 7)]; y = yc + s * (yb + .55); L += [((x + u, y, zp), (x + u, y, C.Z_CALE + 2.05), .030) for u in (-.2, .2)] + [((x - .2, y, z), (x + .2, y, z), .018) for z in np.arange(zp + .3, C.Z_CALE + 1.1, .32)]
    T.objet("passerelles", [gris]); PH.tubes("rambardes", L, blanc, 5); L = []; r = np.random.default_rng(5)
    for s in (-1, 1):
        y = yc + s * (yb + .30); L += [((-113.5, y, zp + .30), (C.CHATEAU[0], y, zp + .30), .060), ((-113.5, y + s * .17, zp + .24), (C.CHATEAU[0], y + s * .17, zp + .24), .038)]; B.boite(-113.0, C.CHATEAU[0], *sorted((yc + s * 10.02, yc + s * 9.96)), zp + .004, zp + .006, 1)
        for i in range(10):
            x = C.TRAV[i] + C.PX / 2 * (.86 if s > 0 else 1.0); q = PH.revol("manche", [(.16, 0), (.16, .62), (.34, .66), (.34, .80), (.24, .92), (.02, .97)], gris if i % 3 else blanc, 16); q.location = (x - .75, yc + s * 9.72, zp)
            if r.random() < .55: B.boite(C.TRAV[i] - .5, C.TRAV[i] + .35, *sorted((yc + s * 9.42, yc + s * 9.86)), zp, zp + .62, 0)
    PH.tubes("tuyaux", L, gris, 8); B.objet("caisses", [blanc, unie("ligne_pont", (.45, .44, .36), .7, .4, 3.0)])
    def bitte(x, y, z, k=1.0):
        for u in (-.42, .42): q = PH.revol("bitte", [(.17, 0), (.17, .62), (.23, .68), (.23, .76), (.02, .78)], gris, 16); q.location = (x + u * k, y, z)
    for x, y in ((-122.5, -8.75), (-122.5, 8.75), (-129.5, -4.6), (-129.5, 4.6), (-117.6, -9.0), (-117.6, 9.0)): bitte(x, yc + y, Z1)
    for x in (-108.2, -60.4, -46.6):
        for s in (-1, 1): bitte(x + 3.475 * 0, yc + s * 9.70, zp, .9)
    T, L = Tas(), []                                                                         # gaillard : deux guindeaux de manœuvre, panneau d'écoutille, brise-lames, grue repliée, mât
    for s in (-1, 1):
        x, y = -127.2, yc + s * 3.6; T.boite(x - 1.0, x + 1.0, y - 1.35, y + 1.35, Z1, Z1 + .16, 0); T.boite(x - .45, x + .45, y + s * .95 - .28, y + s * .95 + .28, Z1 + .16, Z1 + 1.15, 0); L += [((x, y - .75, Z1 + .72), (x, y + .55, Z1 + .72), .40), ((x, y - .80, Z1 + .72), (x, y - .74, Z1 + .72), .62), ((x, y + .54, Z1 + .72), (x, y + .60, Z1 + .72), .62), ((x, y - s * 1.6, Z1 + .72), (x, y + s * 1.7, Z1 + .72), .09)]
    T.boite(-119.6, -118.0, yc - 5.2, yc - 3.6, Z1, Z1 + .62, 0); T.boite(-119.7, -117.9, yc - 5.3, yc - 3.5, Z1 + .62, Z1 + .70, 0); T.boite(-132.4, -131.2, yc - .7, yc + .7, Z1, Z1 + .62, 0); T.objet("guindeaux", [gris, blanc]); chanvre = unie("aussiere_tambour", (.42, .40, .33), .85, .3, 6.0); PH.tubes("tambours", L, chanvre, 18); L = [((-119.75, yc - 5.35 + 1.9 * a, Z1 + .70 + .55 * c), (-119.75, yc - 5.35 + 1.9 * b, Z1 + .70 + .55 * d), .028) for a, b, c, d in ((0, 0, 0, 1), (1, 1, 0, 1), (0, 1, 1, 1))] + [((-119.35 + .5 * k, yc - 5.32, Z1 + .72), (-119.35 + .5 * k, yc - 5.32, Z1 + .78), .05) for k in (0, 2)]
    for x, y, r0, n in ((-118.7, 4.9, .62, 4), (-124.6, -5.6, .55, 3), (-117.2, -2.0, .50, 3)):                       # glènes d'aussière lovées sur le pont
        for k in range(n):
            for m in range(3): rr = r0 - .085 * m; an = np.linspace(0, math.tau, 25); Q = np.stack([x + rr * np.cos(an), yc + y + rr * np.sin(an) * .94, np.full(25, Z1 + .05 + .082 * k)], -1); L += [(a, b, .045) for a, b in zip(Q, Q[1:])] if m == 0 or k == n - 1 else []
    PH.tubes("glenes", L, chanvre, 6)
    for x, y in ((-121.0, -.6), (-123.4, 5.8), (-129.6, 1.2)): q = PH.revol("champignon", [(.13, 0), (.13, .48), (.31, .50), (.31, .60), (.20, .70), (.02, .73)], gris, 18); q.location = (x, yc + y, Z1)
    T = Tas(); jau = unie("ligne_use", (.40, .31, .10), .75, .45, 3.0)
    for a, b in ((-8.0, -6.9), (6.9, 8.0)): T.boite(XG - 7.6, XG - .25, *sorted((yc + a, yc + a + .07)), Z1 + .004, Z1 + .006); T.boite(XG - 7.6, XG - .25, *sorted((yc + b, yc + b - .07)), Z1 + .004, Z1 + .006)
    T.objet("lignes_gaillard", [jau])
    for s in (-1, 1): Tas().quads([[(-124.5, yc, Z1), (-120.5, yc + s * 6.5, Z1), (-120.35, yc + s * 6.5, Z1 + .85), (-124.3, yc, Z1 + 1.0)]]).objet("brise_lames", [pont])
    gx, gy = -117.6, yc + 2.2; zt = Z1 + 2.5; ver = unie("fleche_", tuple(np.array(K.SAUGE_LOGO) * .60), .5, .2, 2.0); q = PH.revol("pied_grue", [(.78, 0), (.78, .10), (.48, .12), (.48, 2.2), (.72, 2.3), (.72, 2.5), (.02, 2.5)], blanc, 28); q.location = (gx, gy, Z1); T = Tas()                                                                   # petite grue de bord repliée, sa flèche couchée vers l'avant
    T.boite(gx - .2, gx + 1.05, gy - .55, gy + .55, zt, zt + 1.05, 0); T.boite(gx - .85, gx - .2, gy + .48, gy + 1.18, zt - .1, zt + 1.15, 0); T.boite(gx - .88, gx - .84, gy + .54, gy + 1.12, zt + .35, zt + 1.05, 1); T.objet("grue", [ver, noir]); L = []; e = np.array([gx - .2, gy, zt + .45]); f = np.array([gx - 12.6, gy, Z1 + 1.9]); n = 14
    for a, b in ((-.34, .26), (.34, .26), (-.34, -.26), (.34, -.26)): L.append((e + (0, a, b), f + (0, a * .45, b * .45), .050))
    for i in range(n):
        k0, k1 = i / n, (i + 1) / n; p = lambda k, a, b: e + (f - e) * k + (0, a * (1 - .55 * k), b * (1 - .55 * k)); s = 1 if i % 2 else -1; L += [(p(k0, -.34 * s, .26), p(k1, .34 * s, .26), .026), (p(k0, -.34 * s, -.26), p(k1, .34 * s, -.26), .026), (p(k1, -.34, .26), p(k1, .34, .26), .026)]
    L += [((gx - 11.8, gy - .6, Z1), (gx - 11.8, gy, Z1 + 1.65), .06), ((gx - 11.8, gy + .6, Z1), (gx - 11.8, gy, Z1 + 1.65), .06)]; PH.tubes("fleche", L, ver, 8)
    PH.tubes("mat_avant", [((-134.2, yc, Z1), (-134.2, yc, Z1 + 8.6), .13), ((-134.2, yc - 1.0, Z1 + 7.2), (-134.2, yc + 1.0, Z1 + 7.2), .05)], blanc, 8)
    # château : façade ouest à fenêtres, passerelle vitrée, ailerons, toit
    x0, x1, y0, y1, zt = C.CHATEAU; T, V, A = Tas(), Tas(), Tas(); T.boite(x0, x1, y0, y1, zp, zt - 2.7); T.boite(x0 + .5, x1, y0 + .6, y1 - .6, zt - 2.7, zt - .25); T.boite(x0 - .25, x1, y0 - 1.9, y1 + 1.9, zt - 2.95, zt - 2.7); T.boite(x0 + .1, x1, y0 + .3, y1 - .3, zt - .25, zt); r = np.random.default_rng(3)
    for k in range(3):
        z = zp + 1.25 + k * 2.55; T.boite(x0 - .42, x0, y0 - .3, y1 + .3, z + 1.22, z + 1.30)
        for y in np.linspace(y0 + 1.7, y1 - 1.7, 8): V.boite(x0 - .030, x0, y - .33, y + .33, z - .06, z + .72, 1); (A if (k, r.random() < .24)[1] else V).quads([[(x0 - .034, y + .25, z + .02), (x0 - .034, y - .25, z + .02), (x0 - .034, y - .25, z + .64), (x0 - .034, y + .25, z + .64)]])
    for y in np.linspace(y0 + 1.6, y1 - 1.6, 11): V.quads([[(x0 + .485, y + .72, zt - 1.75), (x0 + .485, y - .72, zt - 1.75), (x0 + .485, y - .72, zt - .55), (x0 + .485, y + .72, zt - .55)]])
    T.boite(-37.6, -36.2, yc - 6.6, yc - 5.2, zt, zt + .95, 1); T.boite(-34.6, -32.6, yc - 1.2, yc + 1.2, zt, zt + 1.4, 1); T.boite(-37.9, -37.0, yc + 5.2, yc + 6.6, zt, zt + .6, 1); T.quads([[(x0 + .42, y0 + .62, zt + .006), (x1, y0 + .62, zt + .006), (x1, y1 - .62, zt + .006), (x0 + .42, y1 - .62, zt + .006)]] + [[(x0 - .02, a, zt - 2.694), (x1, a, zt - 2.694), (x1, b, zt - 2.694), (x0 - .02, b, zt - 2.694)] for a, b in ((y0 - 1.72, y0 + .48), (y1 - .48, y1 + 1.72))], 2); T.objet("chateau", [blanc, gris, pont]); V.objet("fenetres", [noir, gris]); LAMPES_G.append(A.objet("fenetres_allumees", [PH.emis("fenetre_chaude", (1.0, .60, .27), 1.5)]))
    q = PH.revol("dome", [(.30, 0), (.30, .55), (.86, .75), (1.0, 1.25), (.86, 1.80), (.45, 2.1), (.02, 2.2)], blanc, 28); q.location = (-36.6, yc + 2.9, zt); L = [((x0 + .2, y, zt), (x0 + .2, y, zt + 1.05), .028) for y in np.linspace(y0 + .4, y1 - .4, 12)] + [((x0 + .2, y0 + .4, zt + z), (x0 + .2, y1 - .4, zt + z), .030 if z > 1 else .018) for z in (.55, 1.05)] + [((x0 - .15, y, zt - 2.7), (x0 - .15, y, zt - 1.65), .028) for y in np.linspace(y0 - 1.8, y1 + 1.8, 14)] + [((x0 - .15, y0 - 1.8, zt - 1.65), (x0 - .15, y1 + 1.8, zt - 1.65), .030)]
    L += [((-33.6, yc, zt + 1.4), (-33.6, yc, zt + 8.0), .16), ((-33.6, yc - 2.0, zt + 5.4), (-33.6, yc + 2.0, zt + 5.4), .07)]; PH.tubes("gardes_chateau", L, blanc, 6)
    # échelle de coupée et aussières jusqu'aux bornes du quai
    a, b = np.array([-47.4, yc - 10.25, zp + .25]), np.array([-56.2, C.QUAI_N - .55, C.QUAI_Z + .16]); d = b - a; L = []
    for w in (-.38, .38): L += [(a + (0, w, 0), b + (0, w, 0), .050), (a + (0, w, 1.0), b + (0, w, 1.0), .026)] + [(a + d * k + (0, w, 0), a + d * k + (0, w, 1.0), .020) for k in np.linspace(0, 1, 9)]
    L += [(a + d * k + (0, -.38, 0), a + d * k + (0, .38, 0), .035) for k in np.linspace(.01, .99, 34)]; alu = unie("alu_coupee", (.50, .52, .52), .42, .15, 2.0, .6); PH.tubes("coupee", L, alu, 6); L = []
    for xn, xb, zn in ((-117.6, BORNES[0], Z1 + .35), (-111.6, BORNES[0], zp + .25), (-108.2, BORNES[1], zp + .25), (-96.0, BORNES[1], zp + .25), (-60.4, BORNES[3], zp + .25), (-46.6, BORNES[4], zp + .25), (-42.0, BORNES[5], zp + .25)):
        p, q = np.array([xn, yc - 10.24, zn]), np.array([xb, C.QUAI_N - .95, C.QUAI_Z + .40]); k = np.linspace(0, 1, 14)[:, None]; Q = p + (q - p) * k; Q[:, 2] -= .9 * np.sin(np.pi * k[:, 0]) * min(1, np.linalg.norm(q - p) / 12); L += [(u, v, .042) for u, v in zip(Q, Q[1:])]
    PH.tubes("aussieres", L, unie("aussiere", (.50, .47, .38), .85, .25, 4.0), 7)
navire()


# ------------------------------------------------------------------ lumière : le ciel d'avant l'aube de A18 (même voûte), sans soleil
def ciel():
    w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); d = noeud(t, "ShaderNodeTexCoord").outputs["Generated"]; x, y, z = noeud(t, "ShaderNodeSeparateXYZ", {0: d}).outputs; est = noeud(t, "ShaderNodeVectorMath", {0: d, 1: (math.sin(K18.AZ), math.cos(K18.AZ), .10)}, operation="DOT_PRODUCT").outputs["Value"]; h = M_(t, "MAXIMUM", z, 0.0)
    k = M_(t, "MULTIPLY", pas_(t, est, -.2, 1.0), M_(t, "SUBTRACT", 1.0, pas_(t, h, .0, .75))); c = melange(t, k, tuple(1.0 * v for v in K18.C_CIEL), (1.75, 1.18, .82)); b = noeud(t, "ShaderNodeBackground", {0: c, 1: 1.0}); t.links.new(b.outputs[0], t.nodes.new("ShaderNodeOutputWorld").inputs[0])
ciel(); S.render.film_transparent = True; CAM = camera(C.F0, 3.2, 36.0, (.02, 2000)); S.camera = CAM
_l = bpy.data.lights.new("est", "SUN"); _l.energy, _l.color, _l.angle = 5.2, (1, 1, 1), math.radians(7.0); EST = link(bpy.data.objects.new("est", _l)); EST.rotation_euler = Vector((math.cos(C.EL) * math.sin(K18.AZ), math.cos(C.EL) * math.cos(K18.AZ), math.sin(C.EL))).to_track_quat("Z", "Y").to_euler()      # la lumière rasante de l'est, à part : lueur puis premier soleil, dosée en finition
separer({"lampes": LAMPES_G, "est": [EST]}, "ciel")
def animate(f):
    m = Matrix(C.matrice(f).tolist()); CAM.location = m.to_translation(); CAM.rotation_quaternion = m.to_quaternion(); CAM.data.lens = C.focale(f); CAM.data.dof.focus_distance = max(.2, float(C.ecran([C.FANAL + (0, 0, C.CZ)], f)[0, 2]))
_c = [0.]
def _avant(*_): _c[0] = time.process_time()
def _apres(*_): q = time.process_time() - _c[0]; print("INFO processeur %.1f s, soit %.1f s sur 4 coeurs libres ; memoire %.2f Go" % (q, q / 4, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576), flush=True)
def _rebonds(sc, *_): f = sc.frame_current; y = sc.cycles; y.max_bounces, y.diffuse_bounces, y.glossy_bounces, y.transmission_bounces, y.transparent_max_bounces = (12, 3, 4, 10, 12) if f <= 11 else (5, 3, 2, 3, 8); sc.camera.data.dof.use_dof = f <= 16
bpy.app.handlers.render_pre.append(_avant); bpy.app.handlers.render_post.append(_apres); bpy.app.handlers.frame_change_post.append(_rebonds)
print("INFO faces : %d" % sum(len(o.data.polygons) for o in S.objects if o.type == "MESH"))
if __name__ == "__main__": run("bf_a17", C.N, animate, [CAM], bounces=(12, 3, 4, 10, 12), clamp_indirect=12., denoise=False, passes=("position", "normal"))
