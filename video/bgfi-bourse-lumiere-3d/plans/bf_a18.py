"""Plan bf_a18 « Une seule étoile reste » (82,25 → 86,00 s, 90 images) : vue du ciel à l'aube, le nord en haut ; on quitte un quai, il ne reste que la côte, et la côte est le logo : la mer à gauche, la forêt à droite, le phare entre les deux.
Blender calcule la terre seule, en deux couches de lumière : le premier soleil (dossier couches/) et le ciel d'avant l'aube (fichiers principaux). La mer, les lampes, la brume, l'étoile et l'étalonnage : bf_a18_fini.py. LEGER=1 : arbres simplifiés."""
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "tools"), ICI]
from b3d import *
import resource, numpy as np, bf_a18_commun as K, bf_a18_arbres as A, bf_phare as PH
S = reset(); D = K.DON; f4 = np.float32; rng = np.random.default_rng(17); FIN = .12 if os.environ.get("LEGER") else .36


# ------------------------------------------------------------------ sols
def grille(nom, X, Y, Z, mat, U=None, V=None):
    """nappe : X, Y, Z (lignes, colonnes) ; U, V : coordonnées de texture"""
    n, w = X.shape; P = np.stack([X, Y, Z], -1).reshape(-1, 3); i = (np.arange(n - 1)[:, None] * w + np.arange(w - 1)).ravel(); F = np.stack([i, i + 1, i + w + 1, i + w], -1); me = bpy.data.meshes.new(nom); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(f4).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if U is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([U, V], -1).reshape(-1, 2)[F.ravel()].astype(f4).ravel())
    me.materials.append(mat); me.update(calc_edges=True); return link(bpy.data.objects.new(nom, me))
def mat_image(nom, fichier, rug=.9, relief=None, dist=.05, ext="EXTEND", grain=0.0, spec=.25):
    m = material(nom, (.5, .5, .5), rug, Specular_IOR_Level=spec); N, L = m.node_tree.nodes, m.node_tree.links; p = principled(m); u = N.new("ShaderNodeUVMap"); u.uv_map = "UVMap"; h = None
    for f, data in ((fichier, False), (relief, True)):
        if not f: continue
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(D + "/" + f); t.extension = ext; t.interpolation = "Cubic" if data else "Linear"; L.new(u.outputs[0], t.inputs[0])
        if data: t.image.colorspace_settings.name = "Non-Color"; h = t.outputs[0]
        else: L.new(t.outputs[0], p.inputs["Base Color"])
    if grain: g = N.new("ShaderNodeNewGeometry"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.0; n.inputs["Detail"].default_value = 5; L.new(g.outputs["Position"], n.inputs["Vector"]); h, dist = n.outputs[0], grain
    if h is not None: b = N.new("ShaderNodeBump"); b.inputs["Distance"].default_value = dist; L.new(h, b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    return m
def sols():
    ys = np.arange(K.Y0_P - 2, K.Y1_P + 3, 1.0); vs = np.r_[np.arange(-8, 12.7, .4)]; V, Y = np.meshgrid(vs, ys); grille("plage", K.eau(Y) + V, Y, np.where(V < -7.7, -1.1, K.profil(V)), mat_image("sable", "plage_c.png", .92, "plage_h.png", K.H_MAX), (Y - K.Y0_P) / (K.Y1_P - K.Y0_P), (V - K.VB) / (K.VH - K.VB))
    w = np.r_[12.3, np.arange(13, 70, 1.4), np.arange(70, 330, 6.0)]; W_, Y = np.meshgrid(w, ys); X = K.eau(Y) + W_; Z = K.sol_z(X, Y); Z[:, 0] -= .05; grille("terre", X, Y, Z, mat_image("terre_", "terre_c.png", 1.0, grain=.10, spec=.05), (X - K.TX0) / (K.TX1 - K.TX0), (Y - K.Y0_P) / (K.Y1_P - K.Y0_P))
    s = np.r_[np.arange(0, 170, 1.0), np.arange(170, 312, 4.0)]; e = np.linspace(-1, 1, 7); P = K.route(s); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N_ = np.c_[-T[:, 1], T[:, 0]]; X = P[:, 0][:, None] + N_[:, 0][:, None] * e * K.ROUTE_L / 2; Y = P[:, 1][:, None] + N_[:, 1][:, None] * e * K.ROUTE_L / 2; grille("route", X[:, ::-1], Y[:, ::-1], K.z_route(X) + .07 * (1 - e * e), mat_image("bitume", "chaussee_c.png", .82, ext="MIRROR", grain=.012, spec=.4), (s / K.ROUTE_S)[:, None] + 0 * X, (e * .5 + .5) + 0 * X)
    X, Y = np.meshgrid(np.linspace(K.QX0, K.QX1, 60), np.linspace(K.QY0, K.QUAI_N, 24)); mq = mat_image("dalle", "quai_c.png", .86, grain=.015, spec=.35); o = grille("quai", X, Y, np.full(X.shape, K.QUAI_Z), mq, (X - K.QX0) / (K.QX1 - K.QX0), (Y - K.QY0) / (K.QUAI_N - K.QY0)); mur = PH.mat("beton")
    x0, x1 = K.QX0, K.QX1; mesh("quai_mur", [(x0, K.QUAI_N, -4), (x1, K.QUAI_N, -4), (x1, K.QUAI_N, K.QUAI_Z), (x0, K.QUAI_N, K.QUAI_Z)], [(3, 2, 1, 0)], mur); box("margelle", (K.QX1 - K.QX0 - 6, .42, .24), ((K.QX0 + K.QX1) / 2 - 3, K.QUAI_N - .21, K.QUAI_Z + .12), mur, .03)
sols()


# ------------------------------------------------------------------ le port : bornes d'amarrage, défenses, lampadaires, conteneurs, grumes
def tole(nom, c):
    """tôle peinte d'un conteneur : ondes en travers, peinture passée, rouille et poussière"""
    m = material(nom, c, .55, 0, Specular_IOR_Level=.35); t = m.node_tree; p = principled(m); o = PH.noeud(t, "ShaderNodeTexCoord").outputs["Object"]; q = PH.noeud(t, "ShaderNodeObjectInfo").outputs["Random"]; dec = PH.noeud(t, "ShaderNodeVectorMath", {0: o, 1: PH.noeud(t, "ShaderNodeCombineXYZ", {0: PH.M_(t, "MULTIPLY", q, 40.0)}).outputs[0]}, operation="ADD").outputs[0]
    k = PH.pas_(t, PH.bruit(t, dec, .9, 6.0, .65), .54, .74); col = PH.fois(t, c, PH.M_(t, "MULTIPLY_ADD", PH.bruit(t, dec, .35, 4.0), .9, .55)); col = PH.melange(t, PH.M_(t, "MULTIPLY", k, .75), col, (.13, .062, .032)); col = PH.melange(t, PH.M_(t, "MULTIPLY", PH.pas_(t, PH.bruit(t, dec, .5, 5.0), .45, .75), .35), col, (.30, .27, .22)); t.links.new(col, p.inputs["Base Color"])
    w = PH.noeud(t, "ShaderNodeTexWave", {"Vector": o, "Scale": 1.12, "Distortion": 0.0}, bands_direction="X").outputs[1]; t.links.new(PH.noeud(t, "ShaderNodeBump", {"Height": w, "Distance": .035}).outputs[0], p.inputs["Normal"]); return m
def port():
    noir, acier = material("caoutchouc", (.018, .018, .019), .8), material("acier_gris", (.23, .24, .25), .5, .6); jaune = material("jaune_use", (.52, .33, .035), .6)
    for i, x in enumerate(np.arange(-122, 0, 17.4)): PH.revol("borne%d" % i, [(.30, 0), (.27, .10), (.20, .28), (.20, .42), (.36, .50), (.36, .58), (.02, .64)], jaune if i % 1 == 0 else noir, 18).location = (x + rng.normal(0, .1), K.QUAI_N - .95, K.QUAI_Z)
    for x in np.arange(-126, 6, 8.7): PH.tubes("defense", [((x, K.QUAI_N + .42, -.6), (x, K.QUAI_N + .42, 2.55), .40)], noir, 14)
    L_ = []
    for x, y, z, p, t in K.LAMPES[:-2]:
        haut = p > .5; g = K.QUAI_Z if (x < K.QUAI_X and haut) else float(K.sol_z(x, y)); sx, sy = (0, -1.4) if haut else (-.5, 0); sy = -1.6 if haut and x > K.QUAI_X else (1.5 if haut else 0); L_ += [((x, y - sy, g - .3), (x, y - sy, z + .25), .075 if haut else .045), ((x, y - sy, z + .22), (x, y, z + .32), .045 if haut else .03)]; box("tete", (.34, .74, .12) if haut else (.30, .30, .16), (x, y, z + .32), acier, .02); box("massif", (.62, .62, .34), (x, y - sy, g + .10), PH.mat("beton"), .03)
    PH.tubes("mats", L_, acier, 8); T = [tole("tole%d" % i, c) for i, c in enumerate(((.050, .115, .18), (.30, .062, .036), (.085, .16, .125), (.42, .40, .35), (.33, .165, .045), (.075, .080, .090)))]; r = np.random.default_rng(8)
    for bx, by, nx, ny in ((-64.0, -136.2, 3, 3), (-118.0, -137.0, 3, 3), (-24.0, -144.5, 2, 2)):
        for i in range(nx):
            for j in range(ny):
                for k in range(r.integers(1, 3)): box("conteneur", (12.19, 2.44, 2.59), (bx + i * 13.0 + r.normal(0, .12), by + j * 2.95 + r.normal(0, .05), K.QUAI_Z + 1.30 + 2.60 * k), T[r.integers(len(T))], .035, 2).rotation_euler[2] = r.normal(0, .004)
    b = pbr("grume", "bark_brown_02", 1.6, coords="Object", tint=(.95, .78, .62)) if os.path.isdir(ROOT + "/lib/texture/bark_brown_02") else material("grume", (.20, .115, .065), .9); bout = material("bout_grume", (.42, .20, .095), .85)
    for x0, y0, n, L in ((-14.5, -122.8, 9, 7.4), (-79.0, -123.0, 8, 8.6)):
        y = y0
        for k in range(n):
            R = r.uniform(.33, .56); y -= R; o = PH.revol("grume", [(R * .97, -L / 2 - r.uniform(0, .5)), (R * 1.03, 0), (R * .95, L / 2 + r.uniform(0, .5))], b, 20); o.rotation_euler = (0, math.pi / 2, r.normal(0, .02)); o.location = (x0 + r.normal(0, .25), y, K.QUAI_Z + R); y -= R + .03
            if 0 < k < n - 1 and r.random() < .75: R2 = r.uniform(.30, .46); o = PH.revol("grume2", [(R2, -L / 2), (R2 * .94, L / 2)], b, 18); o.rotation_euler = (0, math.pi / 2, r.normal(0, .03)); o.location = (x0 + r.normal(0, .3), y + .2, K.QUAI_Z + 2 * R * .86 + R2)
    q = np.random.default_rng(5); n = 210; x = q.uniform(-12.5, 13, n); y = K.QUAI_N + np.abs(q.normal(0, 1.5, n)) + .4 + np.clip(x - 2, 0, 12) * .06; PH.rochers("enroche_quai", np.c_[x, y, np.clip(2.1 - 1.15 * (y - K.QUAI_N), -.8, 2.4) + np.where(x > 0, .3, 0)], q.uniform(.45, .95, n), 3, 7)
port()


# ------------------------------------------------------------------ le phare et sa maison (bf_phare.py), sur une terrasse, avec des rochers côté mer
PHARE = []
def phare_():
    P = PH.phare(K.C.PHARE, pied=3.0, res="moyen", feu=0.0, fenetres=False); PHARE.extend(P["objets"]); PH.maison(K.MAISON, res="moyen", W_nom=0.0, W_ligne=0.0); b = PH.mat("beton"); PH.revol("terrasse", [(7.2, -1.5), (6.9, 2.75), (6.9, 3.35), (6.55, 3.35), (6.55, 2.98), (.02, 2.98)], b, 64)
    x, y = K.MAISON[:2]; box("parvis", (46.6, 15.4, 2.2), (x + 21.4, y + 4.2, 1.84), b, .03); q = np.random.default_rng(11); n = 330; a = q.uniform(math.radians(158), math.radians(382), n); r = 7.7 + np.abs(q.normal(0, 1.7, n)); PH.rochers("enroche_phare", np.c_[r * np.sin(a), r * np.cos(a), np.clip(2.0 - .75 * (r - 7.5), -.9, 2.2)], q.uniform(.42, 1.05, n), 4, 8)
def toit():
    """ce qui fait qu'un toit plat vu du ciel est un vrai toit"""
    x0, y0, z0 = K.MAISON; z = z0 + 7.46; q = np.random.default_rng(21); cadre, verre = material("alu", (.55, .56, .57), .4, .7), material("panneau_solaire", (.010, .022, .050), .16, 0, Specular_IOR_Level=.6, Coat_Weight=.5); blanc, zinc = material("clim", (.66, .67, .66), .5), material("zinc", (.38, .40, .41), .45, .5); b = PH.mat("beton")
    for i in range(2):
        for j in range(15):
            if (i, j) in ((0, 7), (1, 7), (0, 14)): continue
            o = box("solaire", (1.66, 1.02 * 2, .05), (x0 + 2.4 + j * 2.02, y0 + 2.15 + i * 3.55, z + .42), verre, 0); o.rotation_euler[0] = math.radians(11); o = box("solaire_c", (1.72, 1.02 * 2 + .08, .04), (x0 + 2.4 + j * 2.02, y0 + 2.15 + i * 3.55, z + .385), cadre, 0); o.rotation_euler[0] = math.radians(11)
    for x, y in ((17.0, 2.0), (17.1, 5.7), (31.2, 7.4)): box("clim", (1.15, .95, .9), (x0 + x + q.normal(0, .08), y0 + y, z + .45), blanc, .04); PH.revol("grille", [(.36, z + .91), (.36, z + .95), (.05, z + .95)], material("grille", (.05, .05, .05), .6), 20).location = (x0 + x, y0 + y, 0)
    for x in (4.0, 12.5, 26.5): box("lanterneau", (1.5, 1.1, .34), (x0 + x, y0 + 7.6, z + .17), blanc, .05); box("verriere", (1.3, .9, .10), (x0 + x, y0 + 7.6, z + .37), zinc, .03)
    for a, c, t in (((-.30, 0), (34.7, 0), 0), ((-.30, 9.2), (34.7, 9.2), 0), ((-.2, -.9), (-.2, 9.2), 1), ((34.6, -.9), (34.6, 9.2), 1)): xa, ya, xb, yb = x0 + a[0], y0 + a[1] - (.95 if a[1] == 0 and t == 0 else 0), x0 + c[0], y0 + c[1] - (.95 if a[1] == 0 and t == 0 else 0); box("acrotere", (abs(xb - xa) + .32, abs(yb - ya) + .32, .38), ((xa + xb) / 2, (ya + yb) / 2, z + .16), b, .03)
    PH.revol("citerne", [(1.25, 0), (1.25, 2.3), (1.1, 2.5), (.02, 2.62)], blanc, 28).location = (x0 + 41.0, y0 + 12.2, 2.9)
    for i in range(6): box("jardiniere", (2.2, .8, .7), (x0 + 3 + i * 5.6, y0 - 3.0, 3.25), b, .04); o = A.arbre("jard%d" % i, 200 + i, .62, 1.3, "okoume", fin=.5, nl=5, nt=12, tr=.20, nf=40, s=.07); link(o); o.location = (x0 + 3 + i * 5.6, y0 - 3.0, 3.4)
phare_(); toit()


# ------------------------------------------------------------------ forêt
def famille(L, nl=None, nt=24):
    O = []
    for nom, g, R, H, pal, *q in L:
        k = dict(q[-1]); q_ = A.ECORCE_CLAIRE if k.pop("clair", 0) else A.ECORCE
        if pal is None: O.append(A.parasolier(nom, g, R, H)); continue
        O.append(A.arbre(nom, g, R, H, pal, ecorce=q_, fin=FIN, **{"nl": max(6, int((nl or .70) * R * R * (1 - .38 * k.get("ouvert", 0)))), "nt": nt, **k}))
    return O
def poser(nom, objs, P):
    if len(P): scatter(nom, objs, P[:, :3], np.c_[rng.normal(0, .035, (len(P), 2)), P[:, 5]], np.c_[P[:, 3], P[:, 3], P[:, 4]], P[:, 6].astype(int))
def foret():
    T = np.load(D + "/foret.npz"); PE = famille(K.PETITS, 1.35, 20); poser("grands", famille(K.GRANDS), T["grands"]); poser("geants", famille(K.GEANTS), T["geants"]); poser("petits", PE, T["petits"]); poser("etage", PE, T["etage"]) if False else scatter("etage", [o.copy() for o in PE], T["etage"][:, :3], T["etage"][:, 5], np.c_[T["etage"][:, 3], T["etage"][:, 3], T["etage"][:, 4]], T["etage"][:, 6].astype(int)); poser("buissons", famille(K.BUISSONS, 1.35, 20), T["buissons"])
    poser("cocotiers", [A.palmier("coco%d" % i, 60 + i, h, n, lg, pe) for i, (h, n, lg, pe) in enumerate(K.COCOS)], T["cocotiers"]); poser("elaeis", [A.palmier("elaeis%d" % i, 70 + i, h, 34, (4.4, 5.6), (0, 0), "palme", 26, .72, .085, False, 5) for i, h in enumerate((10.0, 12.5))], T["elaeis"])
    li = np.random.default_rng(31); y = li.uniform(K.Y0_P, K.Y1_P, 120); y = y[(y > K.QUAI_N + 6) & ~((y > -25) & (y < 13))]; x = K.lisiere(y) - li.uniform(-.2, 1.1, len(y)); scatter("liserons", [A.liseron("lis%d" % i, 50 + i) for i in range(3)], np.c_[x, y, K.sol_z(x, y)], None, li.uniform(.6, 1.4, len(y)))
foret()


# ------------------------------------------------------------------ deux silhouettes sur la plage, vues d'en haut
def gens():
    C_ = {"epaules_mere": ((.62, .54, .40), (.050, .085, .24)), "ouvriere_petite": ((.64, .30, .045), (.64, .30, .045))}; peau, noir = material("peau", (.095, .050, .030), .55), material("cheveux", (.012, .010, .010), .8)
    for x, y, nom, ech, cap in K.GENS:
        d = np.load(ROOT + "/lib/n7/p_%s.npz" % nom); v = d["v"].astype(np.float64); v[:, 2] -= v[:, 2].min(); me = bpy.data.meshes.new(nom); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(f4).ravel()); me.loops.add(len(d["li"])); me.loops.foreach_set("vertex_index", d["li"].astype(np.int32)); me.polygons.add(len(d["ls"])); me.polygons.foreach_set("loop_start", d["ls"].astype(np.int32)); me.update(calc_edges=True); h, b = (material(nom + s, c, .85) for s, c in zip(("_h", "_b"), C_[nom]))
        for m in (peau, h, b, h, noir, h, noir, h, noir, h, b, b): me.materials.append(m)
        me.polygons.foreach_set("material_index", d["mt"].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(d["ls"]), bool)); me.update(); o = link(bpy.data.objects.new(nom, me)); o.location = (x, y, float(K.profil(K.vers_terre(x, y))) - .02); o.scale = (ech,) * 3; o.rotation_euler[2] = math.radians(cap)
gens()


# ------------------------------------------------------------------ pirogues tirées au sec (forme de n10b)
def pirogue(x, y, a, L_=8.4, coul=(.035, .13, .17)):
    n, m = 30, 13; larg, creux = .56, .58; t = np.linspace(0, 1, n + 1); q = np.linspace(-1, 1, m)
    def coque(e, z0):
        P = []
        for u in t: s = 2 * u - 1; w = max(.006, max(.012, larg * (1 - abs(s) ** 2.2) ** .95) - e); lev = .26 * abs(s) ** 3; rk = .88 * (creux - z0) * abs(s) ** 7; P.append(np.stack([np.full(m, s * L_ / 2 * (1 - e * .03)), w * np.sign(q) * np.abs(q) ** .72, z0 + lev + rk + (creux - z0 - rk) * np.abs(q) ** 2.4], -1))
        return np.array(P)
    ext, itr = coque(0, 0), coque(.075, .055); F, M = [], []
    for P, k, s in ((ext, 0, 1), (itr, 1, -1)):
        for i in range(n):
            for j in range(m - 1): F.append([P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]][::s]); M.append(2 if k == 0 and j in (0, m - 2) else k)
    for i in range(n):
        for j in (0, m - 1): F.append([ext[i, j], ext[i + 1, j], itr[i + 1, j], itr[i, j]]); M.append(2)
    for xb in (-2.9, -1.4, .2, 1.8, 2.9):
        w = larg * (1 - abs(xb / (L_ / 2)) ** 2.2) ** .95 - .05
        for f in A.barre((xb, -w, creux - .08), (xb, w, creux - .08), .085, None, 4): F.append(f); M.append(3)
    o = A.maille("pirogue", np.array([np.asarray(f, float) for f in F]), None, M, [material("coque", coul, .8), material("dedans", (.23, .15, .085), .85), material("liston", (.45, .40, .30), .7), material("bancs", (.33, .24, .15), .8)]); v = float(K.vers_terre(x, y)); o.location = (x, y, float(K.profil(v)) - .04); o.rotation_euler = (math.radians(4), math.radians(-3), math.radians(a)); return link(o)
if os.environ.get("PIROGUES"): pirogue(float(K.eau(41.0)) + 7.2, 41.0, 71); pirogue(float(K.eau(46.2)) + 7.9, 46.2, 80, 7.2, (.33, .070, .035)); pirogue(float(K.eau(-41.0)) + 7.6, -41.0, 104, 8.0, (.40, .38, .33))


# ------------------------------------------------------------------ lumière : ciel d'avant l'aube, plus clair et plus chaud vers l'est ; soleil bas dans sa propre couche
def ciel_noeuds():
    w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); d = PH.noeud(t, "ShaderNodeTexCoord").outputs["Generated"]; x, y, z = PH.noeud(t, "ShaderNodeSeparateXYZ", {0: d}).outputs; est = PH.noeud(t, "ShaderNodeVectorMath", {0: d, 1: (math.sin(K.AZ), math.cos(K.AZ), .10)}, operation="DOT_PRODUCT").outputs["Value"]; h = PH.M_(t, "MAXIMUM", z, 0.0)
    k = PH.M_(t, "MULTIPLY", PH.pas_(t, est, -.2, 1.0), PH.M_(t, "SUBTRACT", 1.0, PH.pas_(t, h, .0, .75))); c = PH.melange(t, k, tuple(1.0 * v for v in K.C_CIEL), (1.75, 1.18, .82)); b = PH.noeud(t, "ShaderNodeBackground", {0: c, 1: 1.0}); t.links.new(b.outputs[0], t.nodes.new("ShaderNodeOutputWorld").inputs[0]); return b
FOND = ciel_noeuds(); SOL = sun(Vector(K.SUN.tolist()), K.F_SOLEIL, K.C_SOLEIL, .9); SOL.hide_render = True; S.render.film_transparent = True; C = camera(K.FOC, None, K.CAPTEUR, (1.0, 2000)); S.camera = C
def animate(f): m = Matrix(K.matrice(f).tolist()); C.location = m.to_translation(); C.rotation_quaternion = m.to_quaternion()
_c = [0.]
def _avant(*_): _c[0] = time.process_time()
def _apres(*_): q = time.process_time() - _c[0]; print("INFO processeur %.1f s, soit %.1f s sur 4 coeurs libres ; memoire %.2f Go" % (q, q / 4, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576), flush=True)
bpy.app.handlers.render_pre.append(_avant); bpy.app.handlers.render_post.append(_apres)
def couche_soleil(out):
    """le soleil seul (dossier couches/), puis la carte de profondeur vue du soleil pour la brume"""
    A_ = parse(); cd = os.path.join(out, "couches"); os.makedirs(cd, exist_ok=True); a, b = (int(q) for q in A_.frames.split("-")) if A_.frames else (0, 0); fr = [int(q) for q in A_.still.split(",")] if A_.still else list(range(a, b + 1, A_.step)); spp, bo = S.cycles.samples, S.cycles.max_bounces; FOND.inputs[1].default_value = 0.; SOL.hide_render = False
    if not os.path.exists(D + "/soleil.exr") or os.environ.get("CARTE") or os.path.getmtime(D + "/soleil.exr") < os.path.getmtime(D + "/foret.npz"): t1 = time.time(); [setattr(o, "hide_render", True) for o in PHARE]; sun_map(K.SUN.tolist(), (92., -22., 8.), 205., D + "/soleil", 3000); [setattr(o, "hide_render", False) for o in PHARE]; print("INFO carte du soleil %.1f s" % (time.time() - t1), flush=True)
    lot = int(os.environ.get("LOT", 1)); neuf = lambda p: not os.path.exists(p) or A_.force or bool(A_.still)      # LOT=n (petites séries d'essai) : n images, soleil et ciel, à chaque tour de la file d'attente commune
    def une(p, f, ciel, nom): S.frame_set(f); S.render.filepath = p[:-4] + "_part"; FOND.inputs[1].default_value = float(ciel); SOL.hide_render = ciel; t1 = time.time(); bpy.ops.render.render(write_still=True); os.replace(p[:-4] + "_part.exr", p); print("IMAGE bf_a18 %d, couche du %s : %.1f s de calcul" % (f, nom, time.time() - t1), flush=True)
    F_ = [f for f in fr if neuf(cd + "/%04d.exr" % f) or (lot > 1 and neuf(out + "/%04d.exr" % f))]
    for i in range(0, len(F_), lot):
        with turn():
            for f in F_[i:i + lot]:
                if neuf(cd + "/%04d.exr" % f): une(cd + "/%04d.exr" % f, f, False, "soleil")
                if lot > 1 and not A_.still and neuf(out + "/%04d.exr" % f): une(out + "/%04d.exr" % f, f, True, "ciel")
    FOND.inputs[1].default_value = 1.; SOL.hide_render = True
print("INFO sommets", sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"), flush=True)
if __name__ == "__main__": run("bf_a18", K.LAST + 26, animate, [C], before=couche_soleil, bounces=(3, 2, 1, 2, 3), clamp_indirect=5.0)
