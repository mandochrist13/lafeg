"""n9a_pupitre.py : le pupitre de l'orateur (n9a ; réutilisable par n9b). Okoumé verni, moulure, filet et rebord de laiton, lampe de lecture, deux micros à col de cygne, feuilles.
pupitre(mat) → (objets, lampes). Repère : l'orateur est à l'origine, tourné vers +Y ; le plateau descend vers lui. Rien n'est ajouté à la scène en dehors de ces objets."""
import math, os
import numpy as np, bpy
from mathutils import Matrix, Vector
from b3d import LIB, link, principled, material, area

X0, LARG, PROF = .045, .92, .50                         # axe, largeur, profondeur du plateau
Y_PRES, Z_PRES, PENTE = .285, 1.085, math.radians(11)   # bord proche de l'orateur, et pente
PIED_LAMPE, TETE_LAMPE = (.392, .452, .0), (.352, .605, 1.468)   # pied (sur le plateau), centre de l'ouverture de la cloche (scène)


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
    p.inputs["Coat Weight"].default_value = .55; p.inputs["Coat IOR"].default_value = 1.5; n = nd(t, "ShaderNodeTexNoise", {"Vector": g, "Scale": 9.0, "Detail": 4.0}).outputs[0]
    t.links.new(nd(t, "ShaderNodeMapRange", {0: n, 1: .3, 2: .7, 3: .12, 4: .24}).outputs[0], p.inputs["Coat Roughness"]); return m


def laiton(nom="laiton_pupitre", rug=.20):
    m = material(nom, (.92, .62, .22), rug, 1.0); t = m.node_tree; p = principled(m); g = nd(t, "ShaderNodeTexCoord").outputs["Object"]; n = nd(t, "ShaderNodeTexNoise", {"Vector": g, "Scale": 26.0, "Detail": 5.0}).outputs[0]
    t.links.new(nd(t, "ShaderNodeMapRange", {0: n, 1: .3, 2: .75, 3: rug - .05, 4: rug + .12}).outputs[0], p.inputs["Roughness"]); c = nd(t, "ShaderNodeMix", {0: nd(t, "ShaderNodeMapRange", {0: n, 1: .45, 2: .75}).outputs[0]}, data_type="RGBA"); c.inputs[6].default_value, c.inputs[7].default_value = (.92, .62, .22, 1), (.62, .38, .12, 1); t.links.new(c.outputs[2], p.inputs["Base Color"]); return m


def mousse():
    m = material("mousse", (.013, .013, .014), .95, Sheen_Weight=.55, Sheen_Roughness=.45); t = m.node_tree; p = principled(m); g = nd(t, "ShaderNodeTexCoord").outputs["Object"]; v = nd(t, "ShaderNodeTexVoronoi", {"Vector": g, "Scale": 900.0}).outputs["Distance"]; t.links.new(nd(t, "ShaderNodeBump", {"Height": v, "Distance": .0012, "Strength": 1.0}).outputs[0], p.inputs["Normal"]); return m


def plateau(x, y, z=0.0):
    """point du plateau : x depuis l'axe, y depuis le bord proche (le long de la pente), z au-dessus du bois"""
    c, s = math.cos(PENTE), math.sin(PENTE); return (X0 + x, Y_PRES + y * c - z * s, Z_PRES + y * s + z * c)


def pupitre(O):
    """O : outils de n9a.py (maille, fusion, pave, tube, tour)"""
    maille, fusion, pave, tube, tour = O["maille"], O["fusion"], O["pave"], O["tube"], O["tour"]; objs, lampes = [], []; BOIS, BOIS2, LAITON, NOIR = okoume(teinte=(.27, .205, .125)), okoume("okoume_caisse", 1.1, (.22, .165, .105)), laiton(), material("noir_pupitre", (.02, .02, .021), .34)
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
    g = .024; L += [moulure((-l - g, p), (l + g, p), (0, 1)), moulure((l, -.004), (l, p + g), (1, 0)), moulure((-l, p + g), (-l, -.004), (-1, 0))]; pose("moulure", L, BOIS, True)
    # filet de laiton incrusté et rebord
    e, d = .0022, .038; pose("filet", [pave((0, p - d, .0004), (l - d, e, .0006), 0, .0002), pave((0, d + .02, .0004), (l - d, e, .0006), 0, .0002), pave((l - d, p / 2 + .01, .0004), (e, p / 2 - d - .01, .0006), 0, .0002), pave((-l + d, p / 2 + .01, .0004), (e, p / 2 - d - .01, .0006), 0, .0002)], LAITON)
    pose("rebord", [pave((0, .003, .008), (l - .02, .0035, .014), 0, .0016)], LAITON)
    # caisse
    pose("caisse", [pave((X0, .60, .53), (.37, .19, .53), 0, .006)], BOIS2, plan=False); pose("plinthe", [pave((X0, .60, .045), (.40, .22, .045), 0, .006)], NOIR, plan=False)
    # micros : embase, col de cygne, bonnette
    MOUSSE = mousse(); COL = material("col_de_cygne", (.045, .045, .048), .30, .85); t_ = np.linspace(0, 1, 26)[:, None]
    for (bx, by), tete, axe in (((.085, .455), (.150, .470, 1.512), (-.35, -.86, .36)), ((.190, .462), (.222, .520, 1.470), (-.50, -.80, .30))):
        b = np.array(plateau(bx, by, .004)); h = np.array(tete); ax = np.array(axe) / np.linalg.norm(axe); q = h - ax * .035; c1, c2 = b + (0, 0, .19), q - ax * .13
        P = (1 - t_) ** 3 * b + 3 * t_ * (1 - t_) ** 2 * c1 + 3 * t_ ** 2 * (1 - t_) * c2 + t_ ** 3 * q; r = .0042 + .0004 * (np.arange(26) % 2); r[:6], r[-3:] = .0052, .0050; pose("col", [tube(P, r, 12)], COL, True, False)
        s = np.linspace(0, 1, 15); R = .0185 * np.sqrt(np.clip(1 - np.abs(2 * s - .92) ** 3.2 * .92, .02, 1)); R[0] = .0075; pose("bonnette", [tube(q + ax * (s[:, None] * .062), R, 22)], MOUSSE, True, False)
        v, f, u = tour([(.0, .010), (.012, .010), (.016, .007), (.017, .0), (.017, -.004)], 24); o = pose("embase", [(v, f, u)], NOIR, True); o.matrix_world = MP @ Matrix.Translation((bx, by, 0))
    # lampe de lecture : la même petite cloche de laiton que dans n9b, au bout d'un bras courbe ; elle éclaire le document
    b = np.array(plateau(*PIED_LAMPE)); T = np.array(TETE_LAMPE); vise = np.array(plateau(.10, .10, .015)); dl = (T - vise) / np.linalg.norm(T - vise); C5 = np.array([b, b + (-.008, .004, .17), b + (-.004, .026, .36), T + (.012, .030, .115), T + dl * .052]); P = sum(math.comb(4, i) * (1 - t_) ** (4 - i) * t_ ** i * C5[i] for i in range(5)); pose("bras_lampe", [tube(P, .0043, 14)], LAITON, True, False)
    v, f, u = tour([(.0, .012), (.017, .012), (.0225, .010), (.0245, .005), (.0245, -.002)], 40); o = pose("pied_lampe", [(v, f, u)], LAITON, True); o.matrix_world = MP @ Matrix.Translation((PIED_LAMPE[0], PIED_LAMPE[1], 0))
    MA = Matrix.Translation(T) @ Vector(dl).to_track_quat("Z", "Y").to_matrix().to_4x4(); EMAIL = material("email_lampe", (.86, .84, .78), .35)
    for nom, prof, mat in (("abat_jour", [(.0, .0605), (.004, .0605), (.016, .0585), (.027, .048), (.0372, .023), (.0452, .0), (.0445, -.0006)], LAITON), ("email", [(.0437, .0002), (.0354, .0222), (.0254, .0455), (.015, .0552), (.0, .0555)], EMAIL)): v, f, u = tour(prof, 40); o = pose(nom, [(v, f, u)], mat, True, False); o.matrix_world = MA
    em = material("ampoule", (0, 0, 0)); q = principled(em); q.inputs["Emission Color"].default_value = (1, .78, .50, 1); q.inputs["Emission Strength"].default_value = 30; a_ = np.linspace(-math.pi / 2, math.pi / 2, 9); v, f, u = tour([(.0125 * math.cos(x), .024 + .0125 * math.sin(x)) for x in a_], 20); o = pose("ampoule", [(v, f, u)], em, True, False); o.matrix_world = MA; o.visible_shadow = False
    A = area(tuple(T + dl * .012), tuple(vise), .034, float(os.environ.get("LAMPE", 1.5)), (1, .78, .52), "lampe_pupitre", 160); A.data.shape = "DISK"; lampes.append(A)
    # le document relié : 258 feuilles à l'italienne, ouvert au tiers, couverture de toile verte, posé contre le rebord (même objet que dans n9b)
    PAP = material("papier_document", (.80, .77, .70), .78); TR = material("tranche", (.72, .69, .62), .85); t = TR.node_tree; g_ = nd(t, "ShaderNodeTexCoord").outputs["Object"]; z_ = nd(t, "ShaderNodeMapping", {"Vector": g_, "Scale": (3., 3., 5200.)}).outputs[0]; n_ = nd(t, "ShaderNodeTexNoise", {"Vector": z_, "Scale": 1.0, "Detail": 2.0}).outputs[0]; cr = nd(t, "ShaderNodeMix", {0: nd(t, "ShaderNodeMapRange", {0: n_, 1: .35, 2: .65}).outputs[0]}, data_type="RGBA"); cr.inputs[6].default_value, cr.inputs[7].default_value = (.36, .33, .28, 1), (.78, .75, .68, 1); t.links.new(cr.outputs[2], principled(TR).inputs["Base Color"])
    TOILE = material("toile_verte", (.010, .052, .036), .82, Sheen_Weight=.3); lp, hp, xg, y0 = .240, .160, -.02, .016
    pose("couverture", [pave((xg, y0 + hp / 2, .0017), (lp + .006, hp / 2 + .005, .0015), 0, .0008)], TOILE); D_, T_ = [], []
    for sg, ep in ((-1, .0099), (1, .0198)):
        s_ = np.concatenate([np.linspace(0, .045, 14), np.linspace(.06, lp, 12)]); z = .0034 + ep * (1 - (1 - np.clip(s_ / .034, 0, 1)) ** 2.4) + .0042 * np.sin(np.pi * np.clip(s_ / lp, 0, 1)) ** 1.3 * np.exp(-s_ / .16); xh = xg + sg * s_; xb = xg + sg * np.minimum(s_, lp - .0015); m = len(s_)
        V = np.concatenate([np.stack([x_, np.full(m, y), zz], 1) for y, zz, x_ in ((y0, z, xh), (y0 + hp, z, xh), (y0, np.full(m, .0034), xb), (y0 + hp, np.full(m, .0034), xb))]); i = np.arange(m - 1); q = lambda a, b, c, d: np.stack([a, b, c, d], 1)
        haut = q(i, i + 1, m + i + 1, m + i); D_.append((V, haut if sg > 0 else haut[:, ::-1], np.zeros((m - 1, 4, 2)))); bords_ = np.concatenate([q(2 * m + i, 2 * m + i + 1, i + 1, i), q(m + i, m + i + 1, 3 * m + i + 1, 3 * m + i), np.array([(2 * m + m - 1, 3 * m + m - 1, m + m - 1, m - 1)])]); T_.append((V, bords_ if sg > 0 else bords_[:, ::-1], np.zeros((len(bords_), 4, 2))))
    pose("pages", D_, PAP, True); pose("tranches", T_, TR)
    return objs, lampes
