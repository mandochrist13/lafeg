"""Le portique de quai, le palonnier et la grappe de lampes du film BGFIBourse « Le port, la nuit » (A12 ; A16 vu à travers la vitre ; A17).

    from bf_portique import portique, charge, poser_charge, lumieres, eclairer_charge
    C = charge(n=1612, res="pres")                 # le panier de levage plein de lampes, son palonnier, son crochet, ses câbles. Origine : dessous du panier, au centre.
        n    : nombre EXACT de lampes (A12 : 1612, un peu plus de 1 600 ; A16 : 101)
        dims : ((long, large, haut) en mètres, (nx, ny, nz) rangs de lampes) ; sinon choisi tout seul d'après n (1612 → 5,20 x 2,90 x 2,74 m ; 101 → 1,84 x 1,40 x 1,30 m)
        res  : "pres" (rivets, câblage, notre fanal en vrai verre) ou "loin" (A16, A17 : quelques milliers de faces, mêmes silhouettes)
        noeud: notre fanal au nœud bleu et blanc, pendu à une potence devant une plaque d'acier sombre, au coin gauche (False : absent)
        teintes : {"palonnier": matière, "crochet": matière, "cables": matière} pour que ce qui tient la charge se voie (A12) ; sinon, comme le portique
        rend : {"vide" (à animer : location, rotation), "h" (hauteur du panier), "dims", "fanal", "cables", "haut" (z de l'axe des poulies au-dessus du dessous du panier), "lampes", "objets", "n"}
    poser_charge(C, (x, y, z), balance=(rx, ry), rz=0, poulie=z_haut)     # place le tout et tend les câbles jusqu'à la hauteur z_haut ; à appeler dans animate
    portique(x0=-17, x1=8.6, y=0, haut=11., res="pres")                   # deux palées, poutre double, passerelle, chariot
    L = lumieres(C, watts)                         # la SEULE lumière du décor : les faces du panier, six grands panneaux chauds (watts par m²) ; les lampes, elles, sont visibles mais n'éclairent pas
    E = eclairer_charge(C)                         # ce que les lampes se renvoient entre elles (n'éclaire que la charge)
    Brillance des flammes de la grappe : variable LAMPES (.2). Pour l'éteindre (couches de lumière) : mettre à 0 l'entrée « Strength » des nœuds Emission.
Couleurs : acier peint sauge (famille du logo) pour l'engin, bleu nuit pour le panier. Aucune inscription."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from bf_acier import *
import bf_commun as K
import bf_fanal as BF
from bf_fanal import fanal, H_ANSE, BLEU, CH
SAUGE = (.128, .158, .126); NUIT_ACIER = (.014, .030, .058); PX, PY, PZ = .24, .25, .36
# tissus des autres lampes : toutes les couleurs, sauf le bleu, qui est à nous
TISSUS = np.array([(.42, .030, .022), (.50, .16, .015), (.62, .36, .04), (.06, .20, .055), (.028, .14, .095), (.30, .020, .10), (.17, .035, .20), (.55, .50, .40), (.48, .10, .05), (.22, .27, .06), (.60, .22, .16), (.12, .055, .03)])


# ------------------------------------------------------------------ le panier
def dims_pour(n):
    """panier assez grand pour n lampes, long et bas comme un vrai panier de levage : A12 (1612) -> 5,20 x 2,90 x 2,74 m ; A16 (101) -> 1,84 x 1,40 x 1,32 m environ. Pas entre deux lampes : 24 x 25 x 36 cm"""
    if n > 700: N = (21, 11, 7)
    else: k = (n / (7 * 5 * 3.)) ** (1 / 3); nx, ny = max(3, round(7 * k)), max(2, round(5 * k)); N = (nx, ny, max(2, math.ceil(n / (nx * ny))))
    return ((N[0] - 1) * PX + .40, (N[1] - 1) * PY + .40, N[2] * PZ + .22), N


def _panier(D, N, res):
    L, P, H = D; nx, ny, nz = N; A, F = Acier(), Acier(); x, y = L / 2, P / 2; fin = res == "pres"
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.boite((.10, .10, H - .20), (sx * (x - .05), sy * (y - .05), H / 2), ch=.010)
            for z in (.059, H - .059):                                                       # pièces de coin, comme sur un conteneur
                A.boite((.176, .160, .118), (sx * (x - .075), sy * (y - .068), z), ch=.012)
                if fin:
                    for ax, c, r1 in ((0, (sx * (x + .0135), sy * (y - .068), z), .030), (1, (sx * (x - .075), sy * (y + .0125), z), .030)): F.disque(c, (1, 0, 0) if ax == 0 else (0, 1, 0), r1, .003, 14, .0005)
        A.boite((.09, P - .30, .13), (sx * (x - .05), 0, .070), ch=.008); A.boite((.08, P - .30, .10), (sx * (x - .05), 0, H - .055), ch=.008)
        if fin:                                                                              # contreventement des petits côtés
            for a, b in (((-1, .16), (1, H - .13)), ((1, .16), (-1, H - .13))): A.barre((sx * (x - .012), a[0] * (y - .11), a[1]), (sx * (x - .012), b[0] * (y - .11), b[1]), .045, .008, .002)
            A.boite((.012, .20, .20), (sx * (x - .012), 0, H / 2 + .015), mat3(math.pi / 4), .002)
    for sy in (-1, 1):
        A.boite((L - .33, .09, .15), (0, sy * (y - .05), .080), ch=.008); A.boite((L - .33, .08, .11), (0, sy * (y - .05), H - .060), ch=.008)
        for k in ((-1, 0, 1) if nx > 9 else (0,)): A.boite((.042, .030, H - .30), (k * L / 4, sy * (y - .03), H / 2), ch=.004)
    for k in range(int(L / .24)): A.boite((.050, P - .16, .035), (-x + .16 + k * (L - .32) / (int(L / .24) - 1), 0, .135), ch=.003)      # plancher à claire-voie
    zs = [H - .150 - k * (H - .20) / nz for k in range(nz)]; ys = np.linspace(-(y - .19), y - .19, ny); xs = np.linspace(-(x - .18), x - .18, nx)
    G = Acier()
    for z in zs:                                                                             # tringles, et leurs appuis
        for sy in ys: G.tube([(-x + .06, sy, z), (x - .06, sy, z)], .0085, 6 if fin else 4)
        for sx in ((-x + .055, -L / 4, 0, L / 4, x - .055) if nx > 9 else (-x + .055, x - .055)): A.boite((.018, P - .12, .040), (sx, 0, z - .028), ch=.003)
    for sx in (-1, 1):
        for sy in (-1, 1):                                                                   # pattes et manilles de levage
            A.boite((.022, .11, .13), (sx * (x - .075), sy * (y - .068), H + .055), ch=.004); t = np.linspace(-.35, math.pi + .35, 12); G.tube([(sx * (x - .075) + .036 * math.cos(a), sy * (y - .068), H + .105 + .040 * math.sin(a)) for a in t], .0085, 8); G.disque((sx * (x - .075), sy * (y - .068), H + .088), (1, 0, 0), .012, .105, 10, .002)
    return A, F, G, xs, ys, zs


def _places(n, xs, ys, zs, rng):
    """les n places occupées (les rares manques sont au fond) et leur profondeur : 0 sur les faces vues, puis 1, 2…"""
    I = np.array([(i, j, k) for i in range(len(xs)) for j in range(len(ys)) for k in range(len(zs))]); assert len(I) >= n, "panier trop petit"
    prof = np.minimum(np.minimum(I[:, 0], len(xs) - 1 - I[:, 0]), I[:, 1]); o = np.lexsort((rng.random(len(I)), prof > 1)); q = I[o[:n]]; return np.c_[xs[q[:, 0]], ys[q[:, 1]], np.array(zs)[q[:, 2]] - .012], prof[o[:n]]


COEUR = (.0245, .0140)                                                                   # demi-largeur et demi-hauteur (m) du cœur lumineux des petites lampes : plus large que haut, jamais une flamme de bougie (traitement, partie 6)


def verre_grappe(nom="verre_grappe", force=1.0, coeur=None):
    """verre strié allumé, SANS calcul de verre : pour chaque point vu, on cherche où la droite du regard passe au plus près de l'axe de la lampe, et on y peint la source grossie par le verre (un cœur court et plein, à bord flou, coupé par les anneaux du verre : la même lumière que notre fanal), sa lueur et les bords clairs.
    Le cœur s'élargit et s'adoucit avec la distance (à énergie égale) : il ne scintille pas d'une image à l'autre. Attributs d'instance : force, teinte. Vue par la caméra seulement (les reflets passent par le relais de lumieres())."""
    def f():
        m = material(nom, (0, 0, 0), 1.); q = N_(m); nt = q.nt; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); sep = lambda v: q.n("ShaderNodeSeparateXYZ", Vector=v).outputs
        P = sep(q.n("ShaderNodeTexCoord").outputs["Object"]); D = sep(q.n("ShaderNodeVectorTransform", dict(vector_type="VECTOR", convert_from="WORLD", convert_to="OBJECT"), _0=q.n("ShaderNodeNewGeometry").outputs["Incoming"]).outputs[0]); X = lambda a, b: q.f("MULTIPLY", a, b); S = lambda a, b: q.f("ADD", a, b)
        den = q.f("MAXIMUM", S(X(D[0], D[0]), X(D[1], D[1])), 1e-4); p = q.f("DIVIDE", q.f("ABSOLUTE", q.f("SUBTRACT", X(P[0], D[1]), X(P[1], D[0]))), q.f("SQRT", den)); u = q.f("DIVIDE", S(X(P[0], D[0]), X(P[1], D[1])), den); z = S(q.f("SUBTRACT", P[2], X(u, D[2])), H_ANSE)      # hauteur, au-dessus du socle, du point de l'axe que l'on vise
        d = q.n("ShaderNodeCameraData").outputs["View Distance"]; px = X(d, 3.1e-4); cw, ch = coeur or COEUR; w = q.f("SQRT", S(X(px, px), cw ** 2)); h = q.f("SQRT", S(X(px, px), ch ** 2)); e = S(q.f("POWER", q.f("DIVIDE", p, w), 2.), q.f("POWER", q.f("DIVIDE", q.f("SUBTRACT", z, .1085), h), 2.)); fl = X(q.f("EXPONENT", X(q.f("POWER", e, 1.35), -.85)), q.f("DIVIDE", .0050 * .0170, X(w, h)))
        lue = X(q.f("EXPONENT", X(p, -1 / .021)), q.f("EXPONENT", X(q.f("POWER", q.f("DIVIDE", q.f("SUBTRACT", z, .112), .046), 2.), -1.))); bord = X(q.rampe(p, .0385, .0500), q.rampe(z, .055, .080)); pres = q.rampe(d, 8., 4.6); an = X(q.f("SINE", X(S(P[2], H_ANSE), math.tau / .0102)), pres); on = q.f("MULTIPLY_ADD", an, .28, 1.); onc = q.f("MULTIPLY_ADD", an, .40, 1.)
        fo = q.f("MULTIPLY", q.att("force", "INSTANCER").outputs["Fac"], force * float(os.environ.get("LAMPES", .2))); a = q.att("teinte", "INSTANCER"); te = q.mel(a.outputs["Alpha"], (1, 1, 1), a.outputs["Color"]); sc = lambda c, k: q.n("ShaderNodeVectorMath", dict(operation="SCALE"), _0=c, Scale=k).outputs[0]; E1 = q.n("ShaderNodeEmission", _0=sc(q.mel(1., (1., .74, .40), te, "MULTIPLY"), X(X(X(fl, 62.), onc), fo)), _1=1.); E2 = q.n("ShaderNodeEmission", _0=sc(q.mel(1., (1., .50, .17), te, "MULTIPLY"), X(X(S(S(X(lue, 5.2), X(bord, 1.5)), .42), on), fo)), _1=1.)      # « Strength » reste libre : 0 éteint la grappe (couches de A16)
        E = q.n("ShaderNodeAddShader", _0=E1.outputs[0], _1=E2.outputs[0])
        lp = q.n("ShaderNodeLightPath"); mx = q.n("ShaderNodeMixShader", _0=q.f("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Transmission Ray"]), _1=q.n("ShaderNodeBsdfTransparent").outputs[0], _2=E.outputs[0]); nt.links.new(mx.outputs[0], out.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
    return memo(nom, f)


def lampes(nom, pts, rot, ech, rubans, force, teinte, facettes=20):
    """des milliers de fanaux en instances : pts = point d'accroche de l'anse ; chacun sa taille, son inclinaison, son tissu, sa force, sa teinte"""
    me = memo("lampe_%d" % facettes, lambda: BF._loin(facettes)); me.name = "lampe_%d" % facettes; me.materials[1] = verre_grappe(); n = len(pts); base = bpy.data.objects.new(nom + "_modele", me); p = bpy.data.meshes.new(nom); p.vertices.add(n); p.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    for k, ty, v, f in (("rot", "FLOAT_VECTOR", rot, "vector"), ("ech", "FLOAT", ech, "value"), ("ruban", "FLOAT_COLOR", np.c_[rubans, np.ones(n)], "color"), ("teinte", "FLOAT_COLOR", np.c_[teinte, np.ones(n)], "color"), ("force", "FLOAT", force, "value")): p.attributes.new(k, ty, "POINT").data.foreach_set(f, np.asarray(v, np.float32).ravel())
    o = link(bpy.data.objects.new(nom, p)); g = bpy.data.node_groups.new(nom, "GeometryNodeTree")
    for d in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry")
    N, L = g.nodes.new, g.links.new; i, out, oi, ins, e2r, tr = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeObjectInfo"), N("GeometryNodeInstanceOnPoints"), N("FunctionNodeEulerToRotation"), N("GeometryNodeTransform"); oi.inputs["Object"].default_value = base; tr.inputs["Translation"].default_value = (0, 0, -H_ANSE)
    def att(k, ty): a = N("GeometryNodeInputNamedAttribute"); a.data_type = ty; a.inputs["Name"].default_value = k; return a.outputs["Attribute"]
    L(oi.outputs["Geometry"], tr.inputs[0]); L(tr.outputs[0], ins.inputs["Instance"]); L(i.outputs[0], ins.inputs["Points"]); L(att("rot", "FLOAT_VECTOR"), e2r.inputs[0]); L(e2r.outputs[0], ins.inputs["Rotation"]); L(att("ech", "FLOAT"), ins.inputs["Scale"]); L(ins.outputs[0], out.inputs[0]); o.modifiers.new("grappe", "NODES").node_group = g; return o


# ------------------------------------------------------------------ palonnier, crochet, câbles
def _palonnier(L, P, H, res):
    """palonnier en H : poutre maîtresse, deux traverses, quatre élingues d'aplomb vers les coins du panier, anneau central pris dans le crochet, moufle à deux poulies. Rend (peint, noir, câbles, hauteur de l'axe des poulies)"""
    A, B, G = Acier(), Acier(), Acier(); fin = res == "pres"; l = L - .02; z0 = H + .62; h = .32; zc = z0 + h / 2; xe, ye = L / 2 - .075, P / 2 - .068
    A.boite((l, .15, h - .05), (0, 0, zc), ch=.004); A.boite((l + .02, .27, .028), (0, 0, z0 + .014), ch=.005); A.boite((l + .02, .27, .028), (0, 0, z0 + h - .014), ch=.005); nr = 11 if fin else 5
    for k in range(nr):                                                                       # raidisseurs
        u = -l / 2 + .02 + k * (l - .04) / (nr - 1)
        for sy in (-1, 1): A.boite((.014, .055, h - .058), (u, sy * .102, zc), ch=.003)
    for s in (-1, 1):                                                                       # traverses, boulonnées sous la poutre
        A.boite((.15, 2 * ye + .24, .20), (s * xe, 0, z0 - .102), ch=.008); A.boite((.30, .40, .022), (s * xe, 0, z0 - .010), ch=.004)
        for sy in (-1, 1):
            A.boite((.024, .11, .13), (s * xe, sy * ye, z0 - .245), ch=.004); B.disque((s * xe, sy * ye, z0 - .265), (1, 0, 0), .017, .115, 12); G.tube([(s * xe, sy * ye, z0 - .275), (s * xe, sy * ye, H + .115)], .0125, 10)
            for z in (z0 - .315, H + .170): B.tube([(s * xe, sy * ye, z - .035), (s * xe, sy * ye, z + .035)], .021, 10)          # manchons sertis
    if fin:
        for sy in (-1, 1):
            for z in (z0 + .058, z0 + h - .058): A.rivets([(-l / 2 + .07 + i * .095, sy * .0755, z) for i in range(int((l - .1) / .095))], (0, sy, 0), .0095)
            for s in (-1, 1): A.rivets([(s * xe + a * .115, sy * .165, z0 + .002) for a in (-1, 1)] + [(s * xe + a * .115, sy * .165, z0 + h * 0 - .0) for a in (-.4, .4)], (0, 0, 1), .012)
    zt = z0 + h                                                                             # anneau central
    A.boite((.62, .20, .020), (0, 0, zt + .008), ch=.004); A.boite((.36, .036, .15), (0, 0, zt + .085), ch=.006); A.boite((.20, .034, .11), (0, 0, zt + .205), ch=.010)
    for s in (-1, 1): A.disque((0, s * .024, zt + .185), (0, 1, 0), .082, .014, 24, .003); A.boite((.012, .15, .14), (s * .15, 0, zt + .085), ch=.003)
    B.disque((0, 0, zt + .190), (0, 1, 0), .050, .066, 20, .002); zh = zt + .235                 # trou, puis crochet
    t = np.linspace(-.6, math.pi * 1.22, 22); B.tube([(-.105 * math.cos(a), 0, zh + .06 - .105 * math.sin(a)) for a in t] + [(.0, 0, zh + .20), (0, 0, zh + .30)], np.r_[np.linspace(.014, .036, 6), np.full(10, .036), np.linspace(.036, .030, 6), .030, .030], 14); B.disque((0, 0, zh + .30), (0, 0, 1), .062, .07, 18, .008); zm = zh + .62
    for s in (-1, 1): A.boite((.44, .024, .60), (0, s * .125, zm), ch=.012); A.boite((.30, .024, .16), (0, s * .125, zm - .36), ch=.010)
    if fin:
        for s in (-1, 1): A.rivets([(a * .18, s * .137, zm + b * .25) for a in (-1, 1) for b in (-1, 1)], (0, s, 0), .013); B.disque((0, s * .150, zm), (0, 1, 0), .050, .030, 18, .006)
    for s in (-.055, .055): B.disque((0, s, zm), (0, 1, 0), .245, .052, 36, .010, .05)
    A.boite((.10, .22, .05), (0, 0, zm - .32), ch=.006); return A, B, G, zm


def charge(n=1612, res="pres", noeud=True, graine=12, dims=None, hero=("moyen", 1.32), hero_rz=-.35, teintes=None):
    te_ = teintes or {}; rng = np.random.default_rng(graine); D, N = dims or dims_pour(n); L, P, H = D; vide = link(bpy.data.objects.new("charge", None)); vide.rotation_mode = "XYZ"
    A, F, G, xs, ys, zs = _panier(D, N, res); bleu = peinture("panier_bleu", NUIT_ACIER, .75, .40, .45); O = [A.objet("panier", bleu, vide), G.objet("tringles", galva(), vide)]
    if F.V: O.append(F.objet("trous", material("trou", (.004, .004, .005), .9), vide))
    pts, prof = _places(n - (1 if noeud else 0), xs, ys, zs, rng); m = len(pts); pts = pts + rng.normal(0, 1, (m, 3)) * (.016, .012, .002); ech = np.clip(rng.normal(.87, .060, m), .74, 1.); rot = np.c_[rng.normal(0, .055, (m, 2)), rng.random(m) * math.tau]
    force = np.clip(rng.lognormal(-.02, .26, m), .5, 1.7) * (.26 + .74 * np.exp(-prof / 1.15)); gv = np.clip(rng.normal(1.0, .07, m), .84, 1.14); te = np.c_[np.ones(m), gv, np.clip(rng.normal(.92, .16, m), .5, 1.25) * gv ** 2]      # les rangs du fond s'éteignent peu à peu : chaque lampe de devant se détache
    g = lampes("lampes", pts, rot, ech, TISSUS[rng.integers(0, len(TISSUS), m)] * rng.uniform(.6, 1.1, (m, 1)), force, te, 20 if res == "pres" else 8); g.parent = vide; g.visible_shadow = g.visible_glossy = False
    PA, PN, PG, zm = _palonnier(L, P, H, res); sauge = peinture("portique_sauge", SAUGE, .85, .46, .85); O += [PA.objet("palonnier", te_.get("palonnier") or sauge, vide), PN.objet("crochet", te_.get("crochet") or fonte(), vide), PG.objet("elingues", te_.get("cables") or cable(), vide)]
    fa = None
    if noeud:                                                                                # notre fanal, à l'avant : seul devant une plaque d'acier sombre, pendu à une potence, plus grand que les autres
        gr = n > 700; x, z, c = (-L / 2 + .66, H * .56, .22) if gr else (-L / 2 + .36, H * .60, .15); yp = -P / 2 - .012; k = hero[1]; xp = x + (.10 if gr else .07); B = Acier(); B.boite((2 * c, .008, 3 * c), (xp, yp, z + .04), ch=.002, w=.02)      # la plaque est décalée vers la droite : vue de la gauche, elle reste derrière le fanal
        for sz in (-1, 1): B.boite((L / 4 if gr else 2 * c, .014, .055), (-3 * L / 8 if gr else xp, yp + .016, z + .04 + sz * (1.5 * c - .055)), ch=.003)      # deux plats, du poteau d'angle au premier montant, portent la plaque
        B.rivets([(xp + a_ * (c - .035), yp - .004, z + .04 + b_ * (1.5 * c - .055)) for a_ in (-1, -.33, .33, 1) for b_ in (-1, 1)], (0, -1, 0), .011); O.append(B.objet("plaque", peinture("plaque_acier", (.024, .032, .044), .55, .50, .5), vide))
        T = Acier(); yl = yp - .125 * max(1, k) - .17; zc = z + H_ANSE * k * .5 + .045; T.tube([(x, yp - .002, zc + .072), (x, yp - .10, zc + .078), (x, yl + .07, zc + .072), (x, yl + .02, zc + .052), (x, yl - .012, zc + .030), (x, yl - .020, zc + .006), (x, yl, zc - .010), (x, yl + .018, zc + .002)], .0085, 12); T.tube([(x, yp - .002, zc - .115), (x, yl + .10, zc + .071)], .0060, 10); T.boite((.05, .010, .235), (x, yp - .007, zc - .02), ch=.002); O.append(T.objet("patte", galva("potence", (.085, .083, .080), .46), vide))
        fa = fanal((x, yl, zc - .0085 - H_ANSE * k), hero_rz, 3.0, True, hero[0] if res == "pres" else "loin"); fa["vide"].parent = vide; fa["vide"].scale = (k,) * 3; fa["place"] = (x, yl, zc - H_ANSE * k * .6)
    cb = []
    for sx in (-.235, .235):                                                                # quatre brins, du moufle au chariot : cylindres unité, étirés par poser_charge
        for sy in (-.055, .055): c_ = Acier(); c_.tube([(0, 0, 0), (0, 0, 1)], .0125, 10); o = c_.objet("cable", te_.get("cables") or cable()); o["dec"] = (sx, sy, zm); cb.append(o)
    print("INFO grappe : %d lampes, panier %.2f x %.2f x %.2f m" % (m + (1 if noeud else 0), L, P, H)); return {"vide": vide, "h": H, "dims": D, "rangs": N, "fanal": fa, "cables": cb, "haut": zm, "lampes": g, "objets": O + cb, "n": n}


def poser_charge(C, loc, balance=(0., 0.), rz=0., poulie=11., dpoulie=(0., 0.)):
    """loc : dessous du panier ; balance : petit balancement (radians) autour de x et y, le crochet restant sous le chariot ; poulie : hauteur (m) où les câbles s'arrêtent"""
    v = C["vide"]; v.rotation_euler = (balance[0], balance[1], rz); R = Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(balance[1], 3, "Y") @ Matrix.Rotation(balance[0], 3, "X"); acc = Vector((0, 0, C["haut"])); v.location = Vector(loc) + acc - R @ acc
    for o in C["cables"]: a = v.location + R @ Vector(o["dec"]); b = Vector((loc[0] + o["dec"][0] * 1.4 + dpoulie[0], loc[1] + o["dec"][1] * 2 + dpoulie[1], poulie)); d = b - a; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.location = a; o.scale = (1, 1, d.length)


FACES = dict(avant=((0, -1, 0), 0, 1.0), arriere=((0, 1, 0), 0, 1.0), gauche=((-1, 0, 0), 1, 1.25), droite=((1, 0, 0), 1, 1.0), dessous=((0, 0, -1), 2, .35), dessus=((0, 0, 1), 2, .22))


def liens(nom, seul=None, sauf=None):
    """collection pour « light linking » : seul = les objets éclairés, ou sauf = les objets que la lumière ignore"""
    c = bpy.data.collections.new(nom); [c.objects.link(o) for o in (seul or sauf)]
    if not seul:
        for q in c.collection_objects: q.light_linking.link_state = "EXCLUDE"
    return c


def lumieres(C, watts=60., parts=None, reflet=1.0, decor=None, jeu=.02):
    """La lumière de la grappe sur le décor : chaque face du panier est un grand panneau chaud (watts par m²), comme si toutes les lampes étaient fondues en une seule source. Les chapeaux et les socles arrêtent ce qui monte et ce qui descend (dessus, dessous plus faibles).
    parts : {"arriere": .6, …} corrige une face ; reflet : force du relais vu seulement dans les reflets (sol mouillé, peinture satinée), avec le dessin des rangs. decor : collection éclairée, faite avec liens(…) (None : tout) ; jeu : écart aux faces du panier (m), différent pour deux jeux de lumières. Rend la liste des objets lumineux."""
    L, P, H = C["dims"]; nx, ny, nz = C["rangs"]; R = []; V, F, U = [], [], []; dim = ((L, H), (P, H), (L, P)); no = ((nx, nz), (ny, nz), (nx, ny)); parts = parts or {}
    for nom, (n, k, f) in FACES.items():
        n = Vector(n); a, b = dim[k]; f = f * parts.get(nom, 1.); c = Vector((n.x * (L / 2 + jeu), n.y * (P / 2 + jeu), H / 2 + n.z * (H / 2 + jeu))); o = area(c, c + n, a, watts * a * b * f, CH, "grappe_" + nom, 180, b); o.parent = C["vide"]; o.visible_camera = o.visible_glossy = False; R.append(o)
        if decor: o.light_linking.receiver_collection = decor
        M = o.rotation_euler.to_matrix(); m = len(V); V += [c + M @ Vector((sx * a / 2, sy * b / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F.append((m, m + 3, m + 2, m + 1)); U += [(0, 0, f), (0, no[k][1], f), (no[k][0], no[k][1], f), (no[k][0], 0, f)]
    if reflet:
        def f_():
            m = material("relais", (0, 0, 0), 1.); q = N_(m); s = q.n("ShaderNodeSeparateXYZ", Vector=q.att("lu").outputs["Vector"]).outputs; g = lambda x, c, w: q.f("EXPONENT", q.f("MULTIPLY", q.f("POWER", q.f("DIVIDE", q.f("SUBTRACT", q.f("FRACT", x), c), w), 2.), -1.)); e = q.f("MULTIPLY", q.f("MULTIPLY_ADD", q.f("MULTIPLY", g(s[0], .5, .24), g(s[1], .40, .20)), 4.3, .25), s[2]); lp = q.n("ShaderNodeLightPath").outputs; vu = q.f("MULTIPLY", q.f("SUBTRACT", 1., q.n("ShaderNodeNewGeometry").outputs["Backfacing"]), q.f("GREATER_THAN", lp["Ray Length"], .9)); em = q.n("ShaderNodeEmission", _0=CH, _1=q.f("MULTIPLY", q.f("MULTIPLY", e, watts / 4 * reflet), vu)); mx = q.n("ShaderNodeAddShader", _0=q.n("ShaderNodeBsdfTransparent").outputs[0], _1=em.outputs[0]); q.nt.links.new(mx.outputs[0], next(n for n in q.nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); m.cycles.emission_sampling = "NONE"; return m      # invisible de l'intérieur et de tout près : la charge ne se reflète pas elle-même ; transparent, pour que deux jeux de lumières (mur, reste) ne se cachent pas l'un l'autre
        o = mesh("relais", V, F, memo("relais", f_)); o.data.attributes.new("lu", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", np.array(U, np.float32).ravel()); o.parent = C["vide"]; o.visible_camera = o.visible_diffuse = o.visible_transmission = o.visible_shadow = o.visible_volume_scatter = False; R.append(o)
        if decor: o.light_linking.receiver_collection = decor
    return R


def eclairer_charge(C, dedans=42., devant=14.):
    """ce que la grappe se renvoie à elle-même (laitons, tringles, tissus) : trois points au cœur du panier et un grand panneau doux devant ; rien d'autre ne les reçoit. Rend les lampes."""
    L, P, H = C["dims"]; col = bpy.data.collections.new("recoit_grappe"); R = []
    for o in C["objets"] + [C["lampes"]] + (C["fanal"]["pieces"] if C["fanal"] else []): col.objects.link(o)
    for k, (x, w) in enumerate(((-.30 * L, .36), (0., .28), (.30 * L, .36))):
        l = bpy.data.lights.new("coeur_%d" % k, "POINT"); l.energy, l.color, l.shadow_soft_size = dedans * w, CH, .55; o = link(bpy.data.objects.new("coeur_%d" % k, l)); o.location = (x, -.10 * P, .5 * H); o.parent = C["vide"]; o.visible_camera = False; R.append(o)
    a = area((-.12 * L, -P / 2 - 3.2, .30 * H), (0, 0, .5 * H), .75 * L, devant, (1, .66, .34), "devant"); a.parent = C["vide"]; a.visible_camera = a.visible_glossy = False; R.append(a)
    for o in R: o.light_linking.receiver_collection = col
    return R


# ------------------------------------------------------------------ le portique
def portique(x0=-17., x1=8.6, y=0., haut=11., res="pres", ecart=3.1):
    """deux palées à deux jambes sur boggies (rails le long de y), poutre double en travers (le long de x), passerelle, chariot"""
    A, B, G, S = Acier(), Acier(), Acier(), Acier(); fin = res == "pres"; vide = link(bpy.data.objects.new("portique", None)); vide.location = (0, y, 0)
    for xx in (x0, x1):
        for s in (-1, 1):
            p, q = np.array([xx, s * ecart, 1.38]), np.array([xx, s * 1.45, haut]); A.barre(p, q, .52, .62, .010, .05); d = (q - p) / np.linalg.norm(q - p)
            for u in (.0, .455, .985):                                                       # brides boulonnées
                c = p + (q - p) * u; R = vers(d); A.boite((.78, .70, .055) if abs(d[0]) < .5 else (.70, .78, .055), c, R, .006)
                if fin: A.rivets([c + R @ np.array([a, b, .030]) for a in (-.34, 0, .34) for b in (-.31, .31)] + [c + R @ np.array([a, b, .030]) for a in (-.34, .34) for b in (-.1, .1)], tuple(d), .021)
            if fin:                                                                          # files de rivets le long des arêtes, faces vues
                R = vers(d); n = 74; ts = np.linspace(.02, .97, n)
                for a in (-.262, .262): A.rivets([p + (q - p) * t + R @ np.array([a * .84, -.312, 0]) for t in ts], tuple(R @ np.array([0, -1., 0])), .0125)
                for b in (-.25, .25): A.rivets([p + (q - p) * t + R @ np.array([-.262, b, 0]) for t in ts], tuple(R @ np.array([-1., 0, 0])), .0125)
                for u in (.17, .31, .62, .78):                                               # goussets et soudures
                    c = p + (q - p) * u; A.boite((.56, .66, .012), c, R, .002)
            for u in (-.62, .62):                                                            # galets
                c = np.array([xx, s * ecart + u, .33]); S.disque(c, (1, 0, 0), .26, .13, 30, .012); S.disque(c, (1, 0, 0), .30, .030, 30, .006); B.boite((.30, .56, .30), c + (0, 0, .24), ch=.02); S.disque(c, (1, 0, 0), .07, .36, 16, .01)
            B.boite((.34, 1.75, .26), (xx, s * ecart, .80), ch=.02)
        A.boite((.60, 2 * ecart + 1.5, .52), (xx, 0, 1.13), ch=.014, w=.05); A.boite((.42, 2 * ecart * .82, .40), (xx, 0, haut * .56), ch=.010, w=.05)
        if fin:
            for f_ in (-.21, .21): A.rivets([(xx - .302, -ecart - .6 + i * .17, 1.13 + f_) for i in range(int((2 * ecart + 1.2) / .17))], (-1, 0, 0), .0125)
        for s in (-1, 1): A.tube([(xx, s * ecart * .93, 1.9), (xx, 0, haut * .54)], .075, 12); A.boite((.03, .60, .60), (xx, s * ecart * .84, 1.78), mat3(.5 * s), .004)
        # échelle et sa crinoline, sur la jambe du fond
        if fin:
            p, q = np.array([xx - .42, ecart, 1.6]), np.array([xx - .42, 1.45, haut]); u = lambda t, dx, dy=0.: tuple(p + (q - p) * t + (dx, dy, 0))
            for dx in (-.21, .21): G.tube([u(0, dx), u(1, dx)], .021, 8)
            for i in range(30): G.tube([u(i / 30, -.21), u(i / 30, .21)], .011, 6)
            for i in range(7): c = p + (q - p) * (.28 + i * .115); G.tube([(c[0] + .36 * math.sin(a) * (1 if 1 else 0), c[1] - .05 - .42 * math.cos(a) * .9 - .30, c[2]) for a in np.linspace(-2.2, 2.2, 14)], .012, 6)
            for dx in (.12, .19): B.tube([(xx + dx, -ecart - .02 - .34, 1.5), (xx + dx, -1.45 - .34 - .02, haut)], .022, 8)
            B.boite((.42, .20, .62), (xx + .02, -ecart - .42, 2.05), ch=.02)
    l = x1 - x0 + 3.; xc = (x0 + x1) / 2
    for s in (-1, 1):
        A.boite((l, .42, 1.22), (xc, s * 1.45, haut + .66), ch=.010, w=.06); A.boite((l, .62, .045), (xc, s * 1.45, haut + .045), ch=.006); A.boite((l, .62, .045), (xc, s * 1.45, haut + 1.285), ch=.006)
        for k in range(int(l / 1.4) + 1): A.boite((.016, .10, 1.15), (xc - l / 2 + .02 + k * (l - .04) / int(l / 1.4), s * 1.45 - .26, haut + .66), ch=.003)
        if fin:
            for z in (haut + .13, haut + 1.20): A.rivets([(xc - l / 2 + .1 + i * .15, s * 1.45 - .212, z) for i in range(int(l / .15))], (0, -1, 0), .0125)
    for sy in (-2.35,):                                                                      # passerelle et garde-corps
        G.boite((l, .70, .035), (xc, sy + .28, haut + 1.30), ch=.004)
        for k in range(int(l / 1.5) + 1): x = xc - l / 2 + .05 + k * (l - .1) / int(l / 1.5); G.tube([(x, sy, haut + 1.3), (x, sy, haut + 2.36)], .021, 8)
        for z in (1.62, 2.0, 2.36): G.tube([(xc - l / 2, sy, haut + z), (xc + l / 2, sy, haut + z)], .019, 8)
    sauge = peinture("portique_sauge", SAUGE, .85, .46, .85); O = [A.objet("portique_acier", sauge, vide), B.objet("portique_noir", fonte(), vide), G.objet("portique_garde", galva(), vide), S.objet("galets", galva("galet", (.22, .20, .18), .34), vide)]
    T, U = Acier(), Acier(); T.boite((1.9, 3.4, .22), (0, 0, haut + 1.45), ch=.01); T.boite((1.1, 1.3, .8), (0, 0, haut + 1.95), ch=.03)
    for s in (-1, 1): U.disque((s * .33, 0, haut + 1.0), (0, 1, 0), .30, .16, 30, .01)
    U.tube([(-.6, -.45, haut + 1.75), (.6, -.45, haut + 1.75)], .26, 22); ch = link(bpy.data.objects.new("chariot", None)); ch.parent = vide; O += [T.objet("chariot_acier", sauge, ch), U.objet("chariot_galets", fonte(), ch)]
    return {"vide": vide, "chariot": ch, "haut": haut, "objets": O}
