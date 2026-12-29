"""jouet_camion.py : le petit camion de bois que Charles fabrique pour les fêtes (à importer après b3d.reset()). Mètres.
  camion(mat=None, charge=True, nom="camion") → (e, roule)
      e       vide, posé sur le bois : origine au sol, sous le milieu du camion ; l'avant regarde vers +x ; environ 18 cm de long, 7 de large, 8 de haut. Placer, tourner, redimensionner e.
      roule   roule(d, tangage=0, roulis=0, saut=0) : d = distance parcourue (m) → les quatre roues tournent d'autant ; tangage (degrés, + = le nez descend) et roulis de la caisse sur ses roues ; saut (m)
              roule.objets : les objets animés, à donner à run() avec e → run(..., [cam, e] + roule.objets, ...)
              roule.avant, roule.arriere : abscisses des essieux (m) ; roule.voie : écart entre les roues, d'axe en axe (m) ; roule.rayon
      mat     dictionnaire facultatif pour changer une matière : {"clair": …, "sombre": …, "blond": …, "laiton": …, "ficelle": …}
      charge  six petites planches blondes liées par une ficelle
Deux bois : okoumé (cabine, capot, plateau, ridelles) et noyer fumé (châssis, garde-boue, roues, toit, poteaux). Un clou de laiton pour chaque phare. Traces de lime, arêtes cassées, rien de bien d'équerre.
Le bruit des matières suit l'objet (fixe) : la crasse ne glisse pas sur le bois quand le camion avance."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from f04_commun import *
RR, EPR = .0140, .0108                                                   # rayon et largeur d'une roue
AV, AR, VOIE = .0600, -.0520, .0540                                      # essieux avant et arrière, voie


# ------------------------------------------------------------------ matières
def fixe(m):
    """le bruit calculé sur la position du monde est remis sur l'objet : rien ne glisse quand la pièce bouge"""
    t = m.node_tree; co = None
    for l in list(t.links):
        if l.from_node.type == "NEW_GEOMETRY" and l.from_socket.name == "Position": co = co or objco(m); t.links.new(co, l.to_socket)
    return m


def limer(m, force=1., clair=1.25):
    """coups de lime et de râpe : fines stries en biais, par endroits, un peu plus claires"""
    p = principled(m); co = objco(m); n0 = p.inputs["Normal"].links[0].from_socket; c0 = p.inputs["Base Color"].links[0].from_socket
    a = noise(m, etire(m, co, (130, 90, 1150), (.5, .35, .3)), 1., 2, .5); b = noise(m, etire(m, co, (1050, 120, 120), (.2, -.4, .55)), 1., 2, .5); z = noise(m, co, 55, 3, .6); z2 = noise(m, co, 41, 3, .6)
    k = math_(m, "ADD", math_(m, "MULTIPLY", remap(m, a, .50, .68), remap(m, z, .50, .62)), math_(m, "MULTIPLY", remap(m, b, .50, .68), remap(m, z2, .52, .64)), clamp_=True)
    wire(m, mixc(m, math_(m, "MULTIPLY", k, .42 * force), c0, mixc(m, 1., c0, (clair, clair, clair), "MULTIPLY")), "Base Color"); wire(m, bump(m, k, -.00012 * force, .8, n0), "Normal"); return m


def _mat(d):
    d = dict(d or {}); g = lambda k, f: d.get(k) or bpy.data.materials.get("camion_" + k) or f("camion_" + k)
    return {"clair": g("clair", lambda n: limer(fixe(bois_(n, "okoume_veneer", .36, (.60, .335, .185), (.30, .42), .06, .70, 1., .42, .26, 2.1)))),
            "sombre": g("sombre", lambda n: limer(fixe(bois_(n, "smoked_walnut_veneer", .30, (.150, .082, .046), (.26, .44), .10, .85, 1., .40, .30, 1.6)), .8, 1.7)),
            "blond": g("blond", lambda n: limer(fixe(bois_(n, "okoume_veneer", .30, (.80, .585, .355), (.36, .42), .0, .35, 1., .16, .24, 1.7)), .6)),
            "laiton": g("laiton", lambda n: laiton_vieux(n, patine=.40, r=(.14, .32), taille=.05)), "ficelle": g("ficelle", _mat_ficelle), "roue": g("roue", _mat_roue)}


def _mat_ficelle(nom):
    m = material(nom, (.70, .55, .35), .88, 0., Specular_IOR_Level=.15); co = objco(m); a = noise(m, etire(m, co, (900, 900, 900), (.6, .4, .2)), 1., 2, .6); wire(m, mixc(m, remap(m, a, .30, .70), (.40, .28, .155), (.80, .66, .44)), "Base Color"); wire(m, bump(m, a, .00035, .9), "Normal"); return m


def _mat_roue(nom):
    """noyer tourné : cercles d'outil, un trait brûlé au fil de fer, chant poli par l'usage"""
    m = fixe(bois_(nom, "smoked_walnut_veneer", .26, (.215, .118, .064), (.24, .42), .12, .90, 1., .35, .35, 1.7)); p = principled(m); co = objco(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: co}).outputs; r = math_(m, "SQRT", math_(m, "ADD", math_(m, "MULTIPLY", q[0], q[0]), math_(m, "MULTIPLY", q[2], q[2])))
    tr = lambda r0, l: math_(m, "SUBTRACT", 1., remap(m, math_(m, "ABSOLUTE", math_(m, "SUBTRACT", r, r0)), l * .45, l)); br = tr(.01165, .00042); ch = math_(m, "GREATER_THAN", r, RR - .0003); fl = math_(m, "SUBTRACT", 1., remap(m, math_(m, "ABSOLUTE", math_(m, "SUBTRACT", math_(m, "ABSOLUTE", q[1]), .0026)), .00018, .00042)); br = math_(m, "MAXIMUM", br, math_(m, "MULTIPLY", fl, ch))
    c0 = p.inputs["Base Color"].links[0].from_socket; n0 = p.inputs["Normal"].links[0].from_socket; v = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", r, 1.)}).outputs[0]; to = noise(m, etire(m, v, (1900, 1, 1)), 1., 2, .5); c = mixc(m, math_(m, "MULTIPLY", remap(m, to, .52, .70), .30), c0, mixc(m, 1., c0, (1.7, 1.6, 1.5), "MULTIPLY")); wire(m, mixc(m, math_(m, "MULTIPLY", br, .88), c, (.018, .010, .006)), "Base Color")
    wire(m, bump(m, br, -.00030, .8, bump(m, to, .00007, .7, n0)), "Normal"); return m


# ------------------------------------------------------------------ formes
def profil(nom, P, trous, ep, mat, bis=.0009, fil=0, parent=None, al=.5, loc=(0, 0, 0), pas=.004, seg=48):
    """bloc de bois découpé à la scie d'après son profil (x, z), épais de ep selon y et centré, percé de trous ronds de part en part ; fil : 0 = le long de x, 2 = debout"""
    P = np.asarray(P, float); P = P if aire2(P) > 0 else P[::-1]; o = panneau(nom, P, trous, ep, bis, mat, lambda V, N: (V - (0, ep / 2, 0), N), pas, parent=parent, al=al, seg=seg); me = o.data; n = len(me.loops); vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    fn = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", fn); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); a = np.repeat(np.abs(fn.reshape(-1, 3)).argmax(1), lt); Q = v[vi]; r = np.arange(n); b = a == fil; u = np.where(b, Q[r, (fil + 1) % 3], Q[:, fil]); w = np.where(b, Q[r, (fil + 2) % 3], Q[r, np.clip(3 - a - fil, 0, 2)])
    me.uv_layers["uv"].data.foreach_set("uv", np.stack([u + al * 3.1, w + al * 5.7 + a * .13], 1).astype(np.float32).ravel()); bt = np.zeros(len(v)); np.maximum.at(bt, vi, b.astype(float) * .8); me.attributes["bout"].data.foreach_set("value", bt.astype(np.float32)); o.location = loc; return o


def coins(P, r, n=6):
    """polygone aux angles arrondis ; r : rayon, ou un rayon par sommet"""
    P = np.asarray(P, float); m = len(P); r = np.broadcast_to(r, m); O = []
    for i in range(m):
        a, b, c = P[i - 1], P[i], P[(i + 1) % m]; u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); t = min(r[i] / math.tan(math.acos(np.clip(u @ v, -1, 1)) / 2), .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); q = np.linspace(0, 1, n + 1)[:, None]; O.append((1 - q) ** 2 * (b + u * t) + 2 * q * (1 - q) * b + q * q * (b + v * t))
    return np.concatenate(O)


def _roue(nom, M, cote, g, parent):
    """roue tournée, percée de cinq trous, moyeu et bout d'essieu ; axe y ; cote : -1 du côté de la caméra (dehors vers -y), +1 de l'autre"""
    t0 = g.uniform(0, TAU); T = [(.0084 * math.cos(t0 + k * TAU / 5), .0084 * math.sin(t0 + k * TAU / 5), .00205) for k in range(5)]
    o = profil(nom, cercle(RR, 144), T, EPR, M["roue"], .0011, 0, parent, g.uniform(), pas=.0032, seg=36); X = Matrix.Rotation(-cote * math.pi / 2, 4, "X"); y = EPR / 2 * 1e3
    h = tour(nom + "_moyeu", [(0, y - .4), (5.0, y - .4), (5.0, y + 1.2, .7), (3.9, y + 2.2, .7), (0, y + 2.2)], M["clair"], 56, parent=o, uv=1000.); h.matrix_basis = X; b = tour(nom + "_bout", [(0, y + 2.), (2.5, y + 2.), (2.5, y + 4.1, .7), (0, y + 4.4)], M["blond"], 40, parent=o, uv=1000.); b.matrix_basis = X
    for q in (h, b): attribut(q, "bout", np.full(len(q.data.vertices), .35)); attribut(q, "al", np.full(len(q.data.vertices), g.uniform()))
    return o


def _noeud(x, z, M, parent, graine=1):
    """petit nœud plat et ses deux bouts de ficelle"""
    g = np.random.default_rng(graine); t = np.linspace(0, TAU, 60); k = .80; P = np.stack([x * 1e3 + k * (np.cos(t) - 2 * np.cos(2 * t)), k * (np.sin(t) + 2 * np.sin(2 * t)) * 1.1, z * 1e3 + 1.1 - .55 * np.sin(3 * t)], 1); tige("noeud", P, .62, M["ficelle"], parent, 8)
    for s in (-1, 1): L = np.array([(0, 0, 1.1), (3.2 * s, 2.2 * s, 2.0), (7.5 * s, 3.2 * s + g.normal(0, 1), .9), (12 * s, 1.5 * s + g.normal(0, 2), .55), (16 * s, 3.5 * s + g.normal(0, 2), .6)]); L = affine(L + (x * 1e3, 0, z * 1e3), 8); tige("bout_ficelle", L, .58, M["ficelle"], parent, 8)


def camion(mat=None, charge=True, nom="camion"):
    M = _mat(mat); g = np.random.default_rng(41); e = vide(nom); c = vide(nom + "_caisse", (0, 0, RR)); c.parent = e; mm = 1e-3
    def met(b, q, m): o = b.objet(nom + q, m); o.parent = c; o.location = (0, 0, -RR); return o
    def R(ax=0., ay=0., az=0.): return np.array(Matrix.Rotation(math.radians(az), 3, "Z") @ Matrix.Rotation(math.radians(ay), 3, "Y") @ Matrix.Rotation(math.radians(ax), 3, "X"))
    # ---- noyer fumé : châssis, traverses, garde-boue, pare-chocs, toit, poteaux
    b = Bois(141); b.piece((.164, .037, .0095), (-.0005, 0, .0222), 0, .0011, 3); b.piece((.040, .0625, .0042), (AV + .0010, .0004, .0312), 0, .0013, 3, R(az=.5)); b.piece((.0052, .0600, .0070), (.0862, -.0005, .0238), 1, .0014, 3, R(az=-.8))
    for x in (-.071, -.016): b.piece((.0100, .0520, .0055), (x, 0, .0296), 1, .0009, 2)
    b.piece((.0350, .0410, .0066), (.0222, .0003, .0300), 1, .0010, 2); b.piece((.0300, .0360, .0030), (AV, 0, .0281), 1, .0006, 2)      # marchepied sous la cabine, cale sous le garde-boue
    b.piece((.0430, .0530, .0042), (.0248, .0003, .0774), 0, .0013, 3, R(ay=-1.6, az=.6))
    PX = (-.0800, -.0535, -.0270, -.0010)
    for s in (-1, 1):
        for i, x in enumerate(PX): b.piece((.0050, .0044, .0215), (x + g.normal(0, .0003), s * .0272, .0467 + g.normal(0, .0003)), 2, .0008, 2, R(g.normal(0, .7), g.normal(0, 1.1)))
    met(b, "_noyer", M["sombre"])
    # ---- okoumé : plateau, ridelles, panneau avant
    b = Bois(142); b.piece((.0880, .0305, .0050), (-.0400, -.01535, .0348), 0, .0010, 3); b.piece((.0880, .0300, .0049), (-.0402, .01520, .0347), 0, .0010, 3)      # deux lames
    for s in (-1, 1):
        for z, h in ((.0428, .0056), (.0522, .0060)): b.piece((.0862 + g.normal(0, .0006), .0026, h), (-.0403, s * .0306, z + g.normal(0, .0003)), 0, .0008, 2, R(0, g.normal(0, .35), 0))
    b.piece((.0036, .0570, .0290), (.0014, 0, .0520), 1, .0010, 3, R(0, -1.2)); met(b, "_okoume", M["clair"])
    # ---- capot et cabine : deux blocs sciés d'après leur profil, la fenêtre est un simple trou de mèche
    o = profil(nom + "_capot", coins([(.0445, .0333), (.0822, .0333), (.0826, .0500), (.0445, .0540)], [.0006, .0012, .0068, .0006], 8), [], .0430, M["clair"], .0013, 0, c, .23, (0, 0, -RR))
    o = profil(nom + "_cabine", coins([(.0052, .0333), (.0446, .0333), (.0446, .0545), (.0405, .0758), (.0052, .0752)], [.0008, .0008, .0010, .0012, .0012], 5), [(.0238, .0610, .0079)], .0470, M["clair"], .0012, 0, c, .71, (0, .0002, -RR)); o.rotation_euler = (0, 0, math.radians(.4))
    b = Bois(143); a = math.atan2(.0041, .0213); b.piece((.0012, .0350, .0125), (.0428, 0, .0655), 1, .0005, 2, np.array(Matrix.Rotation(-a, 3, "Y"))); 
    for k in range(5): b.piece((.0010, .0014, .0120), (.0826, (k - 2) * .0036, .0418), 2, .0004, 2)      # pare-brise et calandre : placage de noyer
    met(b, "_parebrise", M["sombre"])
    # ---- laiton : les phares sont deux clous de tapissier ; petites pointes dans les ridelles
    for s in (-1, 1):
        o = tour(nom + "_phare", [(0, -3), (.8, -3), (.8, -.2), (3.5, -.2, .2), (3.45, .5, .4), (2.4, 1.75, 1.6), (0, 2.15)], M["laiton"], 48, parent=c); o.matrix_basis = Matrix.Translation((.0826, s * .0146, .0428 - RR)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        for x in PX:
            for z in (.0428, .0522): o = tour(nom + "_pointe", [(0, 0), (.85, 0), (.8, .35, .2), (0, .5)], M["laiton"], 16, parent=c); o.matrix_basis = Matrix.Translation((x + g.normal(0, .0004), s * .0319, z - RR + g.normal(0, .0004))) @ Matrix.Rotation(-s * math.pi / 2, 4, "X")
    # ---- la charge : six planchettes blondes, deux ficelles
    if charge:
        b = Bois(144); z = .0373 + .0012; H = []
        for y, l, w, h, x, az in ((-.0118, .104, .0222, .0074, -.0465, .5), (.0116, .1010, .0230, .0070, -.0448, -.4), (-.0104, .0980, .0240, .0068, -.0432, -1.1), (.0128, .1060, .0206, .0072, -.0490, .7), (-.0092, .1000, .0196, .0070, -.0452, 1.6), (.0112, .0930, .0186, .0064, -.0425, -1.3)):
            i = len(H) // 2; z0 = z + sum(max(H[2 * k:2 * k + 2]) for k in range(i)); H.append(h); b.piece((l, w, h), (x, y, z0 + h / 2 + .0001), 0, .0007, 2, R(g.normal(0, .25), 0, az))
        met(b, "_charge", M["blond"]); zt = z + sum(max(H[2 * k:2 * k + 2]) for k in range(3))
        for n_, x in enumerate((-.0700, -.0185)):
            q = [(-.0236, z - .0006), (.0236, z - .0006), (.0246, z + .0150), (.0208, zt + .0006), (-.0200, zt + .0006), (-.0236, z + .0145)]; C = coins(q, .0016, 4); C = np.concatenate([C, C[:3]]); C = np.concatenate([np.linspace(C[i], C[i + 1], 4)[:-1] for i in range(len(C) - 1)]); t = np.linspace(0, TAU, len(C)); L = np.stack([x + .0012 * np.sin(t * 2 + n_), C[:, 0], C[:, 1] - RR], 1) * 1e3; tige("ficelle", L, .62, M["ficelle"], c, 8); tige("ficelle", L + np.array([1.35, 0, .05]), .60, M["ficelle"], c, 8); _noeud(x + .0006, zt - RR + .0006, M, c, 3 + n_)
    # ---- roues
    W = []
    for k, (x, s) in enumerate(((AV, -1), (AV, 1), (AR, -1), (AR, 1))): o = _roue(nom + "_roue%d" % k, M, s, g, e); o.location = (x, s * VOIE / 2, RR); W.append((o, math.radians(g.uniform(.3, .7)) * (1 if k % 2 else -1), g.uniform(0, TAU)))
    b = Bois(145)
    for x in (AV, AR): b.piece((.0110, .0400, .0100), (x, 0, .0146), 1, .0010, 2)
    met(b, "_essieux", M["sombre"])

    def roule(d, tangage=0., roulis=0., saut=0.):
        for o, w, p in W: o.rotation_euler = (w, d / RR + p, 0)
        c.location = (0, 0, RR + saut); c.rotation_euler = (math.radians(roulis), math.radians(tangage), 0)
    roule.objets = [c] + [o for o, _, _ in W]; roule.avant, roule.arriere, roule.voie, roule.rayon, roule.caisse = AV, AR, VOIE, RR, c; roule(0.); return e, roule
