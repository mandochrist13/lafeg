"""n9a_pupitre.py : le pupitre de l'orateur (n9a ; réutilisable par n9b). Okoumé verni, moulure, filet et rebord de laiton, lampe de lecture, deux micros à col de cygne, feuilles.
pupitre(mat) → (objets, lampes). Repère : l'orateur est à l'origine, tourné vers +Y ; le plateau descend vers lui. Rien n'est ajouté à la scène en dehors de ces objets."""
import math, os
import numpy as np, bpy
from mathutils import Matrix, Vector
from b3d import LIB, link, principled, material, area

X0, LARG, PROF = .045, .92, .50                         # axe, largeur, profondeur du plateau
Y_PRES, Z_PRES, PENTE = .285, 1.085, math.radians(11)   # bord proche de l'orateur, et pente
LAMPE = (.345, .690, 1.392)                             # centre de l'abat-jour (x compté depuis l'axe)


def nd(t, typ, ent=None, **pr):
    n = t.nodes.new(typ)
    for k, v in pr.items(): setattr(n, k, v)
    for k, v in (ent or {}).items():
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n


def okoume(nom="okoume_pupitre", taille=.95, teinte=(.80, .66, .50), rot=0.0, coords="Object"):
    """le même bois que le bureau (p3) et le mur du nom (p5) : placage photographié, vernis satiné, contrefil moiré"""
    from b3d import pbr
    m = pbr(nom, "okoume_veneer", taille, coords, .5, (.18, .30), teinte, blend=.25 if coords == "Object" else 0, rot=rot); t = m.node_tree; p = principled(m); g = nd(t, "ShaderNodeTexCoord").outputs["Object"]
    p.inputs["Coat Weight"].default_value = .9; p.inputs["Coat IOR"].default_value = 1.5; n = nd(t, "ShaderNodeTexNoise", {"Vector": g, "Scale": 9.0, "Detail": 4.0}).outputs[0]
    t.links.new(nd(t, "ShaderNodeMapRange", {0: n, 1: .3, 2: .7, 3: .12, 4: .24}).outputs[0], p.inputs["Coat Roughness"]); return m


def laiton(nom="laiton_pupitre", rug=.20):
    m = material(nom, (.92, .62, .22), rug, 1.0); t = m.node_tree; p = principled(m); g = nd(t, "ShaderNodeTexCoord").outputs["Object"]; n = nd(t, "ShaderNodeTexNoise", {"Vector": g, "Scale": 26.0, "Detail": 5.0}).outputs[0]
    t.links.new(nd(t, "ShaderNodeMapRange", {0: n, 1: .3, 2: .75, 3: rug - .05, 4: rug + .12}).outputs[0], p.inputs["Roughness"]); c = nd(t, "ShaderNodeMix", {0: nd(t, "ShaderNodeMapRange", {0: n, 1: .45, 2: .75}).outputs[0]}, data_type="RGBA"); c.inputs[6].default_value, c.inputs[7].default_value = (.92, .62, .22, 1), (.62, .38, .12, 1); t.links.new(c.outputs[2], p.inputs["Base Color"]); return m


def mousse():
    m = material("mousse", (.013, .013, .014), .95, Sheen_Weight=.55, Sheen_Roughness=.45); t = m.node_tree; p = principled(m); g = nd(t, "ShaderNodeTexCoord").outputs["Object"]; v = nd(t, "ShaderNodeTexVoronoi", {"Vector": g, "Scale": 900.0}).outputs["Distance"]; t.links.new(nd(t, "ShaderNodeBump", {"Height": v, "Distance": .0012, "Strength": 1.0}).outputs[0], p.inputs["Normal"]); return m


def feuille_m():
    """papier blanc cassé, quelques lignes grises illisibles"""
    m = material("papier_pupitre", (.80, .77, .70), .75); t = m.node_tree; p = principled(m); u = nd(t, "ShaderNodeSeparateXYZ", {0: nd(t, "ShaderNodeUVMap").outputs[0]}); x, y = u.outputs[0], u.outputs[1]
    M = lambda op, a, b=0., c=0.: nd(t, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op).outputs[0]
    k = M("MULTIPLY", y, 30.); li = M("FRACT", k); num = M("FLOOR", k); rnd = nd(t, "ShaderNodeTexWhiteNoise", {"W": num}, noise_dimensions="1D").outputs["Value"]; trait = M("MULTIPLY", M("GREATER_THAN", li, .42), M("LESS_THAN", li, .72)); larg = M("MULTIPLY", M("GREATER_THAN", x, .13), M("LESS_THAN", x, M("MULTIPLY_ADD", rnd, .22, .66))); haut = M("MULTIPLY", M("GREATER_THAN", y, .10), M("LESS_THAN", y, .86)); mots = M("GREATER_THAN", nd(t, "ShaderNodeTexNoise", {"Vector": nd(t, "ShaderNodeCombineXYZ", {0: M("MULTIPLY", x, 26.), 1: num}).outputs[0], "Scale": 1., "Detail": 0.}).outputs[0], .40)
    f = M("MULTIPLY", M("MULTIPLY", trait, larg), M("MULTIPLY", haut, mots)); c = nd(t, "ShaderNodeMix", {0: M("MULTIPLY", f, .55)}, data_type="RGBA"); c.inputs[6].default_value, c.inputs[7].default_value = (.80, .77, .70, 1), (.16, .16, .17, 1); t.links.new(c.outputs[2], p.inputs["Base Color"]); return m


def plateau(x, y, z=0.0):
    """point du plateau : x depuis l'axe, y depuis le bord proche (le long de la pente), z au-dessus du bois"""
    c, s = math.cos(PENTE), math.sin(PENTE); return (X0 + x, Y_PRES + y * c - z * s, Z_PRES + y * s + z * c)


def pupitre(O):
    """O : outils de n9a.py (maille, fusion, pave, tube, tour)"""
    maille, fusion, pave, tube, tour = O["maille"], O["fusion"], O["pave"], O["tube"], O["tour"]; objs, lampes = [], []; BOIS, BOIS2, LAITON, NOIR = okoume(), okoume("okoume_caisse", 1.1, (.62, .48, .36)), laiton(), material("noir_pupitre", (.02, .02, .021), .34)
    MP = Matrix.Translation((X0, Y_PRES, Z_PRES)) @ Matrix.Rotation(PENTE, 4, "X")
    def pose(nom, L, mat, lisse=False, plan=True):
        v, f, u = fusion(L); o = maille(nom, v, f, mat, u, lisse); objs.append(o)
        if plan: o.matrix_world = MP
        return o
    l, p = LARG / 2, PROF
    pose("plateau", [pave((0, p / 2, -.013), (l, p / 2, .013), 0, .003)], BOIS)
    # moulure : tore et doucine tout autour, sauf au bord proche
    pr = [(0, -.030), (.010, -.030), (.016, -.024), (.018, -.012), (.022, -.002), (.024, .008), (.020, .015), (.012, .017), (.004, .015), (0, .010)]; L = []
    def moulure(a, b, n):
        a, b, n = np.array(a, float), np.array(b, float), np.array(n, float); m = len(pr); V = np.array([[*(q + n * r), z] for q in (a, b) for r, z in pr]); F = np.array([(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)]); return V, F, np.zeros((m, 4, 2))
    g = .024; L += [moulure((-l - g, p), (l + g, p), (0, 1)), moulure((l, -.004), (l, p + g), (1, 0)), moulure((-l, p + g), (-l, -.004), (-1, 0))]; o = pose("moulure", L, BOIS, True); o.data.use_auto_smooth = True if hasattr(o.data, "use_auto_smooth") else None
    # filet de laiton incrusté et rebord
    e, d = .0022, .038; pose("filet", [pave((0, p - d, .0004), (l - d, e, .0006), 0, .0002), pave((0, d + .02, .0004), (l - d, e, .0006), 0, .0002), pave((l - d, p / 2 + .01, .0004), (e, p / 2 - d - .01, .0006), 0, .0002), pave((-l + d, p / 2 + .01, .0004), (e, p / 2 - d - .01, .0006), 0, .0002)], LAITON)
    pose("rebord", [pave((0, .003, .008), (l - .02, .0035, .014), 0, .0016)], LAITON)
    # caisse
    pose("caisse", [pave((X0, .60, .53), (.37, .19, .53), 0, .006)], BOIS2, plan=False); pose("plinthe", [pave((X0, .60, .045), (.40, .22, .045), 0, .006)], NOIR, plan=False)
    # micros : embase, col de cygne, bonnette
    MOUSSE = mousse(); COL = material("col_de_cygne", (.045, .045, .048), .30, .85); t_ = np.linspace(0, 1, 26)[:, None]
    for (bx, by), tete, axe in (((.085, .455), (.150, .470, 1.512), (-.35, -.86, .36)), ((.215, .462), (.262, .515, 1.478), (-.52, -.80, .30))):
        b = np.array(plateau(bx, by, .004)); h = np.array(tete); ax = np.array(axe) / np.linalg.norm(axe); q = h - ax * .035; c1, c2 = b + (0, 0, .19), q - ax * .13
        P = (1 - t_) ** 3 * b + 3 * t_ * (1 - t_) ** 2 * c1 + 3 * t_ ** 2 * (1 - t_) * c2 + t_ ** 3 * q; r = .0042 + .0004 * (np.arange(26) % 2); r[:6], r[-3:] = .0052, .0050; pose("col", [tube(P, r, 12)], COL, True, False)
        s = np.linspace(0, 1, 15); R = .0185 * np.sqrt(np.clip(1 - np.abs(2 * s - .92) ** 3.2 * .92, .02, 1)); R[0] = .0075; pose("bonnette", [tube(q + ax * (s[:, None] * .062), R, 22)], MOUSSE, True, False)
        v, f, u = tour([(.0, .010), (.012, .010), (.016, .007), (.017, .0), (.017, -.004)], 24); o = pose("embase", [(v, f, u)], NOIR, True); o.matrix_world = MP @ Matrix.Translation((bx, by, 0))
    # lampe de lecture : pied, tige courbe, abat-jour en demi-cylindre
    lx, ly, lz = LAMPE; b = np.array(plateau(.405, .452, .0)); s = np.array((X0 + lx, ly, lz + .021)); P = (1 - t_) ** 3 * b + 3 * t_ * (1 - t_) ** 2 * (b + (.010, .004, .16)) + 3 * t_ ** 2 * (1 - t_) * (s + (.060, .035, .060)) + t_ ** 3 * s; pose("tige_lampe", [tube(P, .0046, 14)], LAITON, True, False)
    v, f, u = tour([(.0, .016), (.022, .015), (.030, .010), (.032, .0), (.032, -.004)], 32); o = pose("pied_lampe", [(v, f, u)], LAITON, True); o.matrix_world = MP @ Matrix.Translation((.405, .452, 0))
    a = np.linspace(math.radians(-24), math.radians(204), 21); hl, rr = .108, .0235; pc = [(np.cos(q) * rr, np.sin(q) * rr) for q in a] + [(np.cos(q) * (rr - .0014), np.sin(q) * (rr - .0014)) for q in a[::-1]]; m = len(pc); V = np.array([[x, y, z] for x in (-hl, -hl + .003, hl - .003, hl) for y, z in pc]); V[:m, 1:] *= .93; V[-m:, 1:] *= .93; F = np.array([(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(3) for j in range(m)])
    ha = 21; bouts = np.array([(k0 * m + 0, k0 * m + j, k0 * m + j + 1, k0 * m + j + 1) for k0 in (0, 3) for j in range(1, ha - 1)]); o = pose("abat_jour", [(V, F, np.zeros((len(F), 4, 2))), ], LAITON, True, False); MA = Matrix.Translation((X0 + lx, ly, lz)) @ Matrix.Rotation(math.radians(-7), 4, "Z") @ Matrix.Rotation(math.radians(16), 4, "X"); o.matrix_world = MA
    J = [(V[bouts[bouts < 10 ** 9].reshape(-1, 4)][:, :, :].reshape(-1, 3), np.arange(4 * len(bouts)).reshape(-1, 4), np.zeros((len(bouts), 4, 2)))]; o = pose("joues", J, LAITON, False, False); o.matrix_world = MA
    em = material("tube_lampe", (0, 0, 0)); q = principled(em); q.inputs["Emission Color"].default_value = (1, .70, .38, 1); q.inputs["Emission Strength"].default_value = 26; o = pose("tube_lampe", [tube([(-.092, 0, .004), (.092, 0, .004)], .0062, 12)], em, True, False); o.matrix_world = MA
    A = area((X0 + lx, ly - .002, lz - .004), (X0 + lx - .02, ly - .10, lz - .30), .19, float(os.environ.get("LAMPE", 2.6)), (1, .70, .38), "lampe_pupitre", 150, .026); lampes.append(A)
    # feuilles : une liasse sous les mains, deux feuilles à droite, un peu courbées
    PAP = feuille_m(); rng = np.random.default_rng(12)
    def feuille(cx, cy, rz, z0, courbe, coin):
        nx, ny = 13, 17; X, Y = np.meshgrid(np.linspace(-.105, .105, nx), np.linspace(-.1485, .1485, ny), indexing="ij"); Z = z0 + courbe * (X / .105) ** 2 + coin * np.clip((X / .105 + Y / .1485) - .9, 0, 2) ** 2 + .0006 * np.sin(X * 40 + Y * 23 + rz * 9); c, s_ = math.cos(rz), math.sin(rz); V = np.stack([cx + X * c - Y * s_, cy + X * s_ + Y * c, Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); F = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1); uv = np.stack([np.stack([(F // ny) / (nx - 1), (F % ny) / (ny - 1)], -1)], 0)[0]; return V, F, uv
    pose("liasse", [pave((-.02 + rng.normal(0, .0008), .235, .0009 + k * .0017), (.105, .1485, .0008), rng.normal(.02, .006), .0002) for k in range(7)], PAP); pose("feuilles", [feuille(-.02, .235, .024, .0135, .0012, .004), feuille(.262, .238, -.09, .0012, .0010, .006), feuille(.287, .246, .06, .0032, .0022, .012)], PAP, True)
    return objs, lampes
