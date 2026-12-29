"""f02_decor.py : l'atelier la nuit, habillé pour les plans larges (f02_nuit, f14_lampe). À importer après b3d.reset().
  atelier_nuit(outils=…, planches=…)   → dictionnaire de ch_atelier.atelier() ; murs plus sombres, étagères garnies au fond à gauche, billot et perceuse, nuit bleue derrière la fenêtre
  porte(nom, …), paquet(nom, …), fagot(nom, …)   les commandes finies : porte d'okoumé à panneaux, meuble bas emballé de kraft et ficelé, pieds de table en botte
  dehors()                             le ciel de nuit, un palmier, des toits et un réverbère, vus par la fenêtre
  voisin(nom, …)                       un voisin à la fenêtre : silhouette presque noire (aucun visage ne se lit)"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from f02_commun import *
import ch_atelier as _A, bl_gens as G_, f02_gens_noms
BILLOT = .55                                                             # hauteur du billot qui porte la perceuse


def pose_modele(aid, loc, rz=0., ech=1., rx=0., ry=0., noms=None):
    """comme _ajoute(), sans le tri qui oublie les modèles dont le nom commence par « old »"""
    k = "f02_" + aid + (("_" + "_".join(noms)) if noms else "")
    if k not in bpy.data.collections: O = ph_model(aid, names=noms); collection(k, [o for n, o in O.items() if o.type == "MESH" and not n.startswith(("wdg", "06_old")) and n != "old" and "_LOD" not in n])
    e = instance(bpy.data.collections[k], loc, 0, ech, aid); e.rotation_euler = (rx, ry, rz); return e


def accroche(aid, dehors, haut, p, mur="gauche", ang=0., ech=1.):
    """pend un outil au mur ; dehors, haut : axes du modèle (« +x », « -y »…) qui regardent la pièce et le plafond ; p : origine du modèle"""
    from ch_outils import _repere
    O = ph_model(aid); e = vide("pendu_" + aid)
    for n, o in O.items():
        if o.type == "MESH" and not n.startswith("wdg"): link(o); o.parent = e if o.parent is None or o.parent.name.startswith("wdg") or o.parent.name not in O else o.parent
    e.matrix_world = Matrix.Translation(p) @ Matrix.Rotation({"droite": 0., "gauche": math.pi, "fond": math.pi / 2}[mur], 4, "Z") @ Matrix.Rotation(math.radians(ang), 4, (-1, 0, 0)) @ _repere(dehors, haut).to_4x4() @ Matrix.Scale(ech, 4); return e


def assombrit(nom, k):
    """multiplie la couleur d'une matière du décor"""
    m = bpy.data.materials.get(nom)
    if m and not m.get("assombri"): p = principled(m); s = p.inputs["Base Color"].links[0].from_socket; wire(m, mixc(m, 1., s, (k, k, k) if np.ndim(k) == 0 else tuple(k), "MULTIPLY"), "Base Color"); m["assombri"] = 1


def patine_mur(nom="enduit", force=1.):
    """vieux murs : grandes auréoles, coulures, plaques repeintes, fissures, bas de mur plus sale, traces de mains à hauteur d'homme"""
    m = bpy.data.materials[nom]; p = principled(m); src = p.inputs["Base Color"].links[0].from_socket; po = monde_(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: po}).outputs; g = noise(m, po, .75, 5, .62); c = mixc(m, math_(m, "MULTIPLY", remap(m, g, .42, .66), .62 * force), src, mixc(m, 1., src, (.42, .36, .30), "MULTIPLY"))
    co = noise(m, etire(m, po, (5.5, 5.5, .55)), 1., 5, .68); c = mixc(m, math_(m, "MULTIPLY", remap(m, co, .56, .74), .50 * force), c, mixc(m, 1., c, (.38, .33, .28), "MULTIPLY"))                                  # coulures
    pl = noise(m, po, 1.15, 2, .4, 0.); c = mixc(m, math_(m, "MULTIPLY", math_(m, "MULTIPLY", remap(m, pl, .60, .625), remap(m, noise(m, po, 9, 4, .6), .30, .55)), .40 * force), c, mixc(m, 1., c, (1.45, 1.42, 1.36), "MULTIPLY"))    # plaques d'enduit plus clair
    v = N_(m, "ShaderNodeTexVoronoi", {"Vector": mixc(m, .22, po, N_(m, "ShaderNodeTexNoise", {0: po, 2: 2.6, 3: 5.}).outputs[1]), "Scale": .62}, feature="DISTANCE_TO_EDGE").outputs[0]; fi = math_(m, "MULTIPLY", remap(m, v, .0036, .0008), remap(m, noise(m, po, 1.3, 4, .6), .53, .62)); c = mixc(m, math_(m, "MULTIPLY", fi, .60 * force), c, (.055, .042, .032))                               # fissures
    c = mixc(m, math_(m, "MULTIPLY", remap(m, math_(m, "ADD", q[2], math_(m, "MULTIPLY_ADD", g, .9, -.45)), 1.15, .15), .55 * force), c, mixc(m, 1., c, (.50, .41, .33), "MULTIPLY")); wire(m, c, "Base Color"); nr = p.inputs["Normal"].links[0].from_socket if p.inputs["Normal"].links else None
    h = math_(m, "SUBTRACT", math_(m, "MULTIPLY", noise(m, po, 6.5, 5, .62), .8), fi); wire(m, bump(m, h, .012, .55, nr) if nr else bump(m, h, .012, .55), "Normal"); return m


# ------------------------------------------------------------------ les commandes finies
def porte(nom, l=.83, h=2.04, ep=.040, mat=None, graine=1, poignee=True):
    """porte d'okoumé debout, face vers -y, bas en z = 0, centrée en x : deux montants, quatre traverses, trois panneaux en creux ; trou de serrure et poignée à poser"""
    b = Bois(70 + graine); m = .112; Z = [0., .74, 1.02, 1.72, h]; T = [.19, .11, .11, .125]; e = vide(nom)
    for s in (-1, 1): b.piece((m, ep, h), (s * (l / 2 - m / 2), 0, h / 2), 2, .0025)
    tr = [(0, .20), (.78, .12), (1.22, .12), (h - .125, .125)]
    for z, t in tr: b.piece((l - 2 * m - .001, ep - .001, t), (0, 0, z + t / 2), 0, .0025)
    for (z0, t0), (z1, _) in zip(tr, tr[1:]):
        a, c = z0 + t0, z1; w = l - 2 * m; b.piece((w + .02, .016, c - a + .02), (0, 0, (a + c) / 2), 2, .002); b.piece((w - .075, .028, c - a - .075), (0, 0, (a + c) / 2), 2, .009, 3)
        for s in (-1, 1): b.piece((.014, .034, c - a), (s * (w / 2 - .007), 0, (a + c) / 2), 2, .006); b.piece((w - .028, .034, .014), (0, 0, (a if s < 0 else c) - s * .007), 0, .006)
    o = b.objet(nom + "_bois", mat); o.parent = e
    if poignee: q = tour(nom + "_trou", [(0, 0), (11, 0, .5), (11.6, .4), (11.6, -2)], material("noir_trou2", (.012, .010, .009), .7), 32, parent=e); q.rotation_euler = (math.pi / 2, 0, 0); q.location = (l / 2 - .056, -ep / 2 - .0004, 1.03)
    return e


def kraft(nom="kraft"):
    """papier kraft : fibres, plis froissés, un peu lustré aux arêtes"""
    m = material(nom, (.40, .245, .130), .62, 0., Specular_IOR_Level=.35, Sheen_Weight=.08); co = objco(m); n1 = noise(m, co, 7, 5, .6); f = noise(m, co, 90, 4, .65); c = mixc(m, remap(m, n1, .30, .72), (.44, .275, .150), (.33, .195, .100)); c = mixc(m, math_(m, "MULTIPLY", remap(m, f, .45, .70), .35), c, (.52, .35, .21)); wire(m, c, "Base Color")
    v = N_(m, "ShaderNodeTexVoronoi", {"Vector": mixc(m, .16, co, N_(m, "ShaderNodeTexNoise", {0: co, 2: 6.}).outputs[1]), "Scale": 9.}, feature="DISTANCE_TO_EDGE").outputs[0]; v2 = N_(m, "ShaderNodeTexVoronoi", {"Vector": co, "Scale": 23.}, feature="DISTANCE_TO_EDGE").outputs[0]; h = math_(m, "ADD", remap(m, v, 0., .16), math_(m, "MULTIPLY", remap(m, v2, 0., .10), .35)); wire(m, bump(m, h, .004, .75), "Normal"); wire(m, remap(m, n1, .3, .7, .48, .70), "Roughness"); return m


def ficelle(nom="ficelle"):
    m = material(nom, (.66, .52, .34), .85, 0.); co = objco(m); wire(m, bump(m, noise(m, co, 900, 2, .6), .0006, .8), "Normal"); return m


def paquet(nom, l=.98, p=.46, h=.74, graine=3, pieds=True):
    """meuble bas emballé : volume aux arêtes molles, papier un peu tendu entre les coins, deux tours de ficelle et un nœud ; posé en z = 0, centré ; l en x, p en y"""
    g = np.random.default_rng(graine); e = vide(nom); n = 26; V, F, U = [], [], []; km = kraft(); H = [l / 2, p / 2, h / 2]; z0 = .09 if pieds else 0.
    t = np.linspace(-1, 1, n); t = np.sign(t) * np.abs(t) ** .72; P = np.meshgrid(t, t, indexing="ij"); k = 0; ph = g.uniform(0, 6, (6, 4))
    for a in range(3):
        for s in (-1, 1):
            i, j = [q for q in range(3) if q != a]; W = np.zeros((n, n, 3)); W[..., a] = s; W[..., i], W[..., j] = P; R_ = .030; Q = W * (np.array(H) - R_); N = np.sign(W) * np.maximum(0, np.abs(W) - .93) / .07; N[..., a] = s; N /= np.linalg.norm(N, axis=-1, keepdims=True); Q = Q + N * R_
            x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; creux = (1 - P[0] ** 2) * (1 - P[1] ** 2); d = -.007 * creux + .0035 * np.sin(21 * x + 9 * z + ph[a, 0]) * np.sin(17 * z - 11 * y + ph[a, 1]) + .0022 * np.sin(43 * x - 31 * z + 27 * y + ph[a, 2]); Q = Q + N * d[..., None]; q = grille(n, n, False); ok = np.cross(Q[1, 0] - Q[0, 0], Q[0, 1] - Q[0, 0])[a] * s > 0; F.append((q if not ok else q[:, ::-1]) + k); V.append(Q.reshape(-1, 3)); U.append(np.stack([Q[..., i], Q[..., j]], -1).reshape(-1, 2)); k += n * n
    V = np.concatenate(V) + (0, 0, h / 2 + z0); o = npmesh(nom + "_papier", V, np.concatenate(F), km, None, np.concatenate(U)); o.parent = e; fi = ficelle(); r = .0036
    def tour_f(axe, c):                                                  # ficelle autour du paquet, dans le plan perpendiculaire à l'axe
        A = {0: (H[1], H[2]), 1: (H[0], H[2]), 2: (H[0], H[1])}[axe]; Q = rect(2 * A[0] + .003, 2 * A[1] + .003, .030, 6); Q = np.concatenate([Q, Q[:2]]); L = np.zeros((len(Q), 3))
        if axe == 2: L[:, 0], L[:, 1], L[:, 2] = Q[:, 0], Q[:, 1], c + h / 2 + z0 + .004 * np.sin(Q[:, 0] * 9)
        else: L[:, 1 - axe], L[:, 2], L[:, axe] = Q[:, 0], Q[:, 1] + h / 2 + z0, c
        tige(nom + "_f", L * 1e3, r * 1e3, fi, e, 8)
    tour_f(0, -l * .27); tour_f(0, l * .24); tour_f(1, 0.); tour_f(2, h * .06); x = l * .24;                                                                        # deux tours en travers, un en long ; nœud dessus
    for s in (-1, 1): a = np.linspace(0, TAU, 40); L = np.stack([x + s * (.030 - .030 * np.cos(a)), .016 * np.sin(a) + s * .004, h + z0 + .006 + .014 * np.sin(a / 2) ** 2], 1); tige(nom + "_boucle", L * 1e3, r * .9e3, fi, e, 8)
    if pieds:
        b = Bois(graine + 40)
        for sx in (-1, 1):
            for sy in (-1, 1): b.piece((.045, .045, .12), (sx * (H[0] - .07), sy * (H[1] - .06), .06), 2, .004)
        b.objet(nom + "_pieds", okoume("okoume_huile")).parent = e
    return e


def fagot(nom, n=9, L=.72, mat=None, graine=5):
    """pieds de table tournés, tenus en botte par deux liens ; axe z, bas en z = 0"""
    g = np.random.default_rng(graine); e = vide(nom); mat = mat or okoume("okoume_brut", True); pr = [(0, 0), (13, 0, 2), (15, 30, 6), (18, 120, 60), (22, 330, 60), (25, 470, 18), (20, 500, 5), (26, 520, 5), (20, 540, 4), (27, 560, 3), (27, L * 1e3, 2), (0, L * 1e3)]; C = [(0, 0)] + [(.058 * math.cos(a), .058 * math.sin(a)) for a in np.arange(6) * TAU / 6 + .2] + [(.105 * math.cos(a), .105 * math.sin(a)) for a in (.7, 1.7, 2.7, 3.9)]; me = None
    for k, (x, y) in enumerate(C[:n]):
        if me is None:
            q = tour(nom + "_pied", pr, mat, 28, parent=e); me = q; co = np.empty(len(q.data.vertices) * 3, np.float32); q.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); uv = np.stack([co[:, 2], np.arctan2(co[:, 1], co[:, 0]) * .024], 1); lay = q.data.uv_layers.get("uv") or q.data.uv_layers.new(name="uv"); idx = np.empty(len(q.data.loops), np.int32); q.data.loops.foreach_get("vertex_index", idx); lay.data.foreach_set("uv", uv[idx].astype(np.float32).ravel())
        else: q = link(bpy.data.objects.new(nom + "_pied%d" % k, me.data)); q.parent = e
        q.location = (x, y, g.uniform(0, .02)); q.rotation_euler = (g.uniform(-.03, .03) - y * .25, g.uniform(-.03, .03) + x * .25, g.uniform(0, 6))
    fi = ficelle()
    for z, r in ((.16, .098), (.52, .122)):
        for d in (0, .006): a = np.linspace(0, TAU, 60); rr = r * (1 + .05 * np.sin(6 * a)); tige(nom + "_lien", np.stack([rr * np.cos(a), rr * np.sin(a), z + d + .002 * np.sin(3 * a)], 1) * 1e3, 2.6, fi, e, 8)
    return e


# ------------------------------------------------------------------ la nuit derrière la fenêtre
def dehors(force=1., palmier=(4.50, 2.16), lampe=(4.02, 1.46), toits=((1.6, 3.35, .98, .24, 2.9), (3.55, 4.6, .82, .20, 4.0), (4.75, 6.6, 1.02, .30, 5.3))):
    """grande toile lumineuse à 4 m derrière la fenêtre : ciel bleu nuit plus clair vers l'horizon, toits, palmier (y, z du bouquet), un réverbère et une fenêtre allumée au loin ; ne se voit que de la caméra. La caméra de f02 et f14 en voit y = 2,8 à 5,8 et z = 0,4 à 2,8"""
    m, k = emission("ciel_nuit", (.05, .11, .27), .30 * force, False); e = next(n for n in m.node_tree.nodes if n.type == "EMISSION"); q = N_(m, "ShaderNodeSeparateXYZ", {0: monde_(m)}).outputs; c = mixc(m, remap(m, q[2], .7, 3.0), (.115, .205, .40), (.020, .045, .130)); n_ = noise(m, monde_(m), .55, 4, .6); c = mixc(m, math_(m, "MULTIPLY", remap(m, n_, .45, .75), .35), c, (.16, .22, .36)); m.node_tree.links.new(c, e.inputs[0]); x = GAU - 4.2
    o = link(quads("ciel_nuit", [[(x, -7, -.5), (x, 9, -.5), (x, 9, 5), (x, -7, 5)]], m)); noir = material("silhouettes", (.0025, .004, .009), 1.); g = np.random.default_rng(4); Q = []
    for y0, y1, z, h_, ym in toits:                                      # maisons basses : mur, toit de tôle qui déborde
        Q += [[(x + .3, y0, 0), (x + .3, y1, 0), (x + .3, y1, z), (x + .3, y0, z)], [(x + .3, y0 - .13, z - .03), (x + .3, y1 + .13, z - .03), (x + .3, ym + .02, z + h_), (x + .3, ym - .02, z + h_)]]
    ya, za = toits[0][4] + .28, toits[0][2]; Q += [[(x + .31, ya - .004, za), (x + .31, ya + .004, za), (x + .31, ya + .004, za + .62), (x + .31, ya - .004, za + .62)]] + [[(x + .31, ya - .13 + .02 * i, za + .60 - .07 * i), (x + .31, ya + .13 - .02 * i, za + .60 - .07 * i), (x + .31, ya + .13 - .02 * i, za + .606 - .07 * i), (x + .31, ya - .13 + .02 * i, za + .606 - .07 * i)] for i in range(4)]      # antenne
    P = Vector((x + .5, *palmier)); Q.append([(P.x, P.y - .16, 0), (P.x, P.y - .08, 0), (P.x, P.y + .035, P.z), (P.x, P.y - .02, P.z)])                # tronc un peu penché
    for a in np.linspace(-.55, math.pi + .55, 13):                       # palmes : arcs qui retombent, frangés de folioles
        L = g.uniform(.62, .92); t = np.linspace(0, 1, 15); y = P.y + np.cos(a) * L * t; z = P.z + np.sin(a) * L * t * .75 - .60 * t ** 2.1; dy, dz = np.gradient(y), np.gradient(z); n = np.hypot(dy, dz)
        for i in range(1, 15):
            f_ = .19 * math.sin(math.pi * min(1., t[i] * .9 + .08)) * g.uniform(.75, 1.1)
            for sg in (-1, 1): vy, vz = (dy[i] * .75 - sg * dz[i] * .8) / n[i] * f_, (dz[i] * .75 + sg * dy[i] * .8) / n[i] * f_ - .035; w = .011; Q.append([(P.x, y[i] - w, z[i] - w * .5), (P.x, y[i] + w, z[i] + w * .5), (P.x, y[i] + vy, z[i] + vz), (P.x, y[i] + vy - .003, z[i] + vz)])
            Q.append([(P.x, y[i - 1], z[i - 1] - .008), (P.x, y[i], z[i] - .006), (P.x, y[i], z[i] + .006), (P.x, y[i - 1], z[i - 1] + .008)])
    link(quads("silhouettes", Q, noir)); m2, sf = nu("reverbere"); i = remap(m2, math_(m2, "SUBTRACT", 1., N_(m2, "ShaderNodeLayerWeight", {0: .5}).outputs["Facing"]), 0., .93, 0., 3.5 * force); m2.node_tree.links.new(N_(m2, "ShaderNodeAddShader", {0: N_(m2, "ShaderNodeBsdfTransparent", {}).outputs[0], 1: N_(m2, "ShaderNodeEmission", {0: (1., .60, .28), 1: i}).outputs[0]}).outputs[0], sf)      # bord fondu : net, son contour changeait à chaque image (peu de rayons dans le flou)
    import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=.0235); me = bpy.data.meshes.new("reverbere"); bm.to_mesh(me); bm.free(); me.materials.append(m2); me.shade_smooth(); t = link(bpy.data.objects.new("reverbere", me)); t.location = (x + .6, *lampe); m3, _ = emission("fenetre_loin", (1., .52, .20), 1.1 * force, False); w_ = link(quads("fenetre_loin", [[(x + .31, 5.22, .74), (x + .31, 5.40, .74), (x + .31, 5.40, .94), (x + .31, 5.22, .94)]], m3))
    for o_ in (o, bpy.data.objects["silhouettes"], t, w_): o_.visible_shadow = o_.visible_diffuse = o_.visible_glossy = False
    return k


def ignore(lampe, objets, quoi="ombre"):
    """la lampe ne tient pas compte de ces objets : « ombre » (ils ne lui font pas d'ombre) ou « lumiere » (elle ne les éclaire pas)"""
    K = bpy.data.collections.new("hors_" + lampe.name)
    for o in objets: K.objects.link(o)
    if quoi == "ombre": lampe.light_linking.blocker_collection = K
    else: lampe.light_linking.receiver_collection = K
    for c in K.collection_objects: c.light_linking.link_state = "EXCLUDE"


def sans_boule(R):
    """la boule de lumière vue à travers le verre de l'ampoule changeait de forme et de force à chaque image (trop peu de rayons la trouvent) : la lampe n'éclaire plus le verre, la boule est dessinée en finition (boule() de f02_fini_commun.py). À appeler quand l'ampoule est en place."""
    import bmesh
    b = R["bulbe"]; g = b.copy(); g.data = b.data.copy(); g.name = "bulbe_verre"; bpy.context.scene.collection.objects.link(g); v = next(i for i, m in enumerate(b.data.materials) if "glass" in m.name)
    for o, verre in ((b, False), (g, True)):
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.faces if (q.material_index == v) != verre], context="FACES"); bm.to_mesh(o.data); bm.free()
    ignore(R["ampoule"], [g], "lumiere"); R["ampoule"].visible_camera = False; return g


def cache_ombre(nom, Q):
    """panneaux qui ne font que de l'ombre (poteaux de la façade, linteau) ; Q : quadrilatères"""
    o = link(quads(nom, Q, bpy.data.materials.get("cache_ombre") or material("cache_ombre", (0, 0, 0), 1.)))
    for r in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"): setattr(o, "visible_" + r, False)
    return o


def drapeau(nom, p0, p1, z0=0., z1=3., fondu=.45, sens=1, force=.94):
    """drapeau de cinéma : panneau invisible (ombre seule) dressé de p0 à p1 (x, y) ; l'ombre naît en douceur sur la longueur « fondu » (m) à partir de p0"""
    m, sf = nu(nom); q = N_(m, "ShaderNodeSeparateXYZ", {0: uvco(m)}).outputs[0]; k = math_(m, "MULTIPLY", remap(m, q, 0., fondu), force); m.node_tree.links.new(N_(m, "ShaderNodeBsdfTransparent", {0: N_(m, "ShaderNodeCombineColor", {i: math_(m, "SUBTRACT", 1., k) for i in range(3)}).outputs[0]}).outputs[0], sf); L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); o = npmesh(nom, np.array([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)]), np.array([[0, 1, 2, 3]]), m, None, np.array([(0, z0), (L, z0), (L, z1), (0, z1)]))
    for r in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"): setattr(o, "visible_" + r, False)
    return o


def chapeau(nom, parent, loc, mat, r=.098, bord=.172, incl=(0, 0, 0)):
    """petit chapeau de paille à bord court"""
    o = tour(nom, [(0, 118), (r * 560, 117, 14), (r * 930, 104, 16), (r * 1000, 30, 10), (r * 1020, 8, 6), (bord * 700, 2, 30), (bord * 1000, 6, 2), (bord * 1000, 3, 1), (r * 1000, -2, 6), (r * 960, 20)], mat, 48); o.parent = parent; o.location = loc; o.rotation_euler = incl; return o


def voisin(nom, loc, rz, teinte=(.0035, .0045, .0075), ech=1., coiffe=None):
    """personnage dont toutes les matières sont remplacées par une étoffe presque noire : silhouette à contre-jour, bord un peu bleu ; se penche avec rotation_euler"""
    m = bpy.data.materials.get("contrejour") or material("contrejour", teinte, .9, 0., Sheen_Weight=.10, Sheen_Roughness=.4, Specular_IOR_Level=.12); P = G_.personne(nom, (0, 0, 0), rz, lampe=None, res="2k", ech=ech); c = P["vide"].instance_collection; n = "noir_" + nom
    if n not in bpy.data.collections:
        L = []
        for o in c.objects:
            q = o.copy(); q.data = o.data.copy()
            if hasattr(q.data, "materials"): q.data.materials.clear(); q.data.materials.append(m)
            L.append(q)
        collection(n, L)
    e = P["vide"]; e.instance_collection = bpy.data.collections[n]; h = vide("voisin_" + nom, loc); e.location.x, e.location.y = 0, 0; e.parent = h
    if coiffe: D = P["D"]; M_ = np.array(D["tete_m"]); c_ = D["corps/v"]; top = c_[np.argmax(c_[:, 2])]; k = np.array([-math.sin(rz), math.cos(rz)]); chapeau("chapeau_" + nom, h, Vector((-(top[0] * math.cos(rz) - top[1] * math.sin(rz)) * ech, -(top[0] * math.sin(rz) + top[1] * math.cos(rz)) * ech, (float(top[2]) - float(D["sol"]) - .075) * ech)), m, incl=(math.radians(-7) * math.cos(rz), math.radians(-7) * math.sin(rz), 0))
    return h


# ------------------------------------------------------------------ l'atelier habillé
def etagere(x0, x1, z, y=FOND, prof=.24, mat=None, graine=1):
    b = Bois(120 + graine); b.piece((x1 - x0, prof, .030), ((x0 + x1) / 2, y - prof / 2 - .004, z - .015), 0, .003)
    for x in (x0 + .12, x1 - .12): b.piece((.036, prof - .03, .036), (x, y - prof / 2, z - .048), 1, .003); b.piece((.036, .036, .20), (x, y - .022, z - .13), 2, .003)
    return b.objet("etagere%d" % graine, mat)


def atelier_nuit(outils=False, planches=True, murs=.55, garni=True, copeaux=1., amp=None, **k):
    """amp : place de l'ampoule, si ce n'est pas celle du décor commun"""
    if amp is not None: _A.AMP = Vector(amp)
    R = atelier(True, outils, copeaux, planches, **k); assombrit("enduit", (murs, murs * .96, murs * .90)); assombrit("sol", .75); patine_mur(); v = R["vieux"]
    for i in range(9):                                                   # les copeaux modèles du décor commun restent sinon en tas au milieu de la pièce
        o = bpy.data.objects.get("copeaux_%03d" % i)
        if o and o.name in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.unlink(o)
    if garni:
        etagere(-2.46, -1.02, 1.52, mat=v, graine=1); etagere(-2.30, -1.10, 1.98, mat=v, graine=2); y = FOND - .13
        for a, x, z, r, e in (("oil_tin", -2.30, 1.52, .4, 1.), ("can_rusted", -2.12, 1.52, 1., 1.), ("can_rusted", -1.98, 1.52, 2.4, .82), ("small_oil_can_01", -1.80, 1.52, .5, 1.), ("vintage_oil_lamp", -1.58, 1.52, .3, 1.), ("oil_tin", -1.34, 1.52, 2.0, .9), ("can_rusted", -1.18, 1.52, .3, 1.05), ("cardboard_box_01", -2.02, 1.98, .12, .62), ("metal_toolbox", -1.56, 1.98, .08, .8), ("wicker_basket_01", -1.24, 1.98, .2, .7)): pose_modele(a, (x, y, z), r, e)
        b = Bois(140); y0, y1, z0, z1 = R["fenetre_yz"]                       # tableau de la fenêtre doublé de planches
        for y in (y0 + .007, y1 - .007): b.piece((.165, .013, z1 - z0), (GAU - .086, y, (z0 + z1) / 2), 2, .001)
        for z in (z0 + .006, z1 - .007): b.piece((.165, y1 - y0 - .028, .013), (GAU - .086, (y0 + y1) / 2, z), 1, .001)
        b.objet("tableau", v); accroche("handsaw_wood", "+x", "+z", (GAU + .022, 1.42, 1.86), "gauche", 5); accroche("rusted_hacksaw", "-y", "+z", (GAU + .020, 2.02, 1.70), "gauche", -4); pose_modele("wooden_ladder", (-.78, FOND - .32, 0), math.radians(94), 1.12); pose_modele("metal_jerrycan", (-1.30, FOND - .25, 0), .3); pose_modele("plastic_crate_01", (-1.86, FOND - .30, 0), .06); pose_modele("wooden_stool_01", (-1.95, -1.55, 0), .5)
    return R


def billot(loc, r=.25, h=BILLOT):
    """tronçon d'arbre qui porte la perceuse"""
    m = bois_("billot", "smoked_walnut_veneer", .9, (.20, .125, .075), (.55, .4), 0., .4, 1.4, .8, .1, 1.7); n = 64; a = np.arange(n) * TAU / n; g = np.random.default_rng(6); f = 1 + .035 * np.sin(3 * a + 1) + .02 * np.sin(7 * a) + g.normal(0, .006, n); Z = [0, .02, .1, .2, .3, .4, h - .02, h, h]; K_ = [1.04, 1.06, 1.03, 1., 1., 1.01, 1.0, .97, 0]; V = np.concatenate([np.stack([np.cos(a) * r * f * k, np.sin(a) * r * f * k, np.full(n, z)], 1) for z, k in zip(Z, K_)]); U = np.concatenate([np.stack([np.full(n, z) + (.0 if k else .3), a * r], 1) for z, k in zip(Z, K_)]); o = npmesh("billot", V, grille(len(Z), n), m, None, U); o.location = loc; vif(o, 50)
    for q in ("bord", "bout"): attribut(o, q, np.zeros(len(V)))
    attribut(o, "al", np.full(len(V), .5)); return o


def poste(x, y, rz, cable=True):
    """billot + vieille perceuse ; (x, y) : aplomb de la broche ; rz : l'ouvrier se tient du côté (sin rz, -cos rz)"""
    c, s_ = math.cos(rz), math.sin(rz); o = Vector((x, y, 0)) - Vector((-s_ * AXE.y, c * AXE.y, 0)); q = Vector((-s_ * .06, c * .06, 0)); billot((o.x + q.x, o.y + q.y, 0)); P = perceuse((o.x, o.y, BILLOT), rz, False); return P


# ------------------------------------------------------------------ un personnage qui bouge : plusieurs poses de mêmes maillages, et l'on passe de l'une à l'autre
class Poses:
    """noms : poses fabriquées avec les mêmes jambes (maillages de même taille) ; etat(f) → numéro réel de pose (0 à n - 1) ; bouge(f, piece, V) : retouche facultative. Repère local du personnage : regard vers -y, sa droite vers -x, pieds en z = 0"""
    def __init__(s, noms, loc, rz, etat, bouge=None):
        s.D = [G_.donnees(n) for n in noms]; s.etat = etat; n0 = noms[0]; des = [G_._dessous(D, rentre=.005, doublure=True) for D in s.D]; e = vide("homme", (loc[0], loc[1], loc[2] - float(s.D[0]["sol"]))); e.rotation_euler = (0, 0, rz + math.pi); s.vide = e; s.P = {}; D = s.D[0]
        for q, mt, so, ep in zip(D["noms"], D["matieres"], D["sous"], D["ep"]):
            q = str(q); K_ = [np.asarray(d[q][0], float) if q in d else np.asarray(Dk[q + "/v"], float) for d, Dk in zip(des, s.D)]; garde = np.any([d[q][1] if q in d else np.ones(len(D[q + "/f"]), bool) for d in des], 0)
            if garde.sum() < 12: continue
            o = G_._objet(D, q, [G_.MATIERES[x](n0) for x in str(mt).split("|")], so, ep, False, {q: (K_[0], garde)}, True); link(o); o.parent = e; W = np.stack(K_); s.P[q] = W
            def forme(f, W=W, q=q):
                V = s.entre(W, etat(f)); return bouge(f, q, V) if bouge else V
            v = Vivant.__new__(Vivant); v.o, v.forme, v.normales, v.f = o, forme, None, None; Vivant.tous.append(v)
        if n0 in G_.CHEVEUX: n, l, gr = G_.CHEVEUX[n0]; h = link(G_._cheveux(n0, D["corps/v"].astype(np.float64), D["corps/f"], D["corps/a_cheveux"], n // 2, l, gr)); h.parent = e; h.rotation_mode = "XYZ"; s.cheveux = h; s.M = [Matrix(np.array(Dk["tete_m"]).tolist()) @ Matrix(np.array(D["tete_m"]).tolist()).inverted() for Dk in s.D]
    def entre(s, W, t):                                                  # courbe de Catmull-Rom d'une pose à la suivante
        n = len(W); t = min(n - 1., max(0., t)); i = min(n - 2, int(t)); u = t - i; a, b, c, d = W[max(0, i - 1)], W[i], W[i + 1], W[min(n - 1, i + 2)]; return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) if 0 < u < 1 else (b if u <= 0 else c)
    def tete(s, f):                                                      # à appeler dans animate(f) : les cheveux suivent la tête
        t = min(len(s.M) - 1., max(0., s.etat(f))); i = min(len(s.M) - 2, int(t)); (la, qa, _), (lb, qb, _) = s.M[i].decompose(), s.M[i + 1].decompose(); M = Matrix.LocRotScale(la.lerp(lb, t - i), qa.slerp(qb, t - i), None); s.cheveux.location, s.cheveux.rotation_euler = M.translation, M.to_euler()


def douille_chaine(amp, vers, courbe=None, bas=1.93, remplace=True):
    """douille de laiton à tirette au-dessus de l'ampoule (amp : place de l'ampoule) ; vers : direction (x, y) où sort la chaînette ; courbe(f) → points de la chaînette, de la sortie au bout ; sinon elle pend droit jusqu'à la hauteur « bas » """
    if remplace:
        for n in ("douille",):
            o = bpy.data.objects.get(n)
            if o: bpy.data.objects.remove(o)
    lai = bpy.data.materials.get("laiton_vieux") or laiton_("laiton_vieux", (.52, .36, .15), (.16, .09, .035), (.26, .5)); noir = material("bakelite", (.018, .015, .013), .32); v = Vector((vers[0], vers[1], 0)).normalized(); az = math.atan2(v.y, v.x)
    tour("douille_corps", [(15.5, 56), (18.5, 56, .6), (18.8, 70, 1.2), (17.2, 72, 1.), (17.2, 92, 2), (13, 104, 4), (6, 108, 1.5), (5.4, 116, 1), (0, 117)], lai, 48).location = amp; q = tour("douille_sortie", [(0, 0), (4.2, 0, .6), (4.2, 11, .8), (2.2, 13.5, .8), (0, 13.6)], lai, 24); q.location = amp + v * .016 + Vector((0, 0, .084)); q.rotation_euler = (0, math.pi / 2, az)
    s0 = amp + v * .030 + Vector((0, 0, .084)); courbe = courbe or (lambda f: [s0, s0 + v * .004 + Vector((0, 0, -.004)), Vector((s0.x + v.x * .006, s0.y + v.y * .006, bas))]); L = [np.array([tuple(x) for x in courbe(1)], float)]; long = np.linalg.norm(np.diff(L[0], axis=0), axis=1).sum(); n = max(8, int(long / .0046)); a = np.arange(6) * TAU / 6; r = .0019
    S = np.concatenate([[(0, 0, 1)], np.stack([np.cos(a) * .87, np.sin(a) * .87, np.full(6, .5)], 1), np.stack([np.cos(a + .52) * .87, np.sin(a + .52) * .87, np.full(6, -.5)], 1), [(0, 0, -1)]]) * r; i = np.arange(6); j = (i + 1) % 6; F = np.concatenate([np.stack([0 * i, 1 + i, 1 + j], 1), np.stack([1 + i, 7 + i, 1 + j], 1), np.stack([1 + j, 7 + i, 7 + j], 1), np.stack([7 + i, 0 * i + 13, 7 + j], 1)])
    def billes(f):
        P = np.array([tuple(x) for x in courbe(f)], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); C = np.stack([np.interp(u, d, P[:, k]) for k in range(3)], 1); return (S[None] + C[:, None]).reshape(-1, 3)
    ch = Vivant("chainette", billes(1), (F[None] + np.arange(n)[:, None, None] * 14).reshape(-1, 3), lai, billes); b = tour("poucier", [(0, 1), (2.2, 0, .8), (3.4, -4, 2), (5.2, -13, 2), (4.6, -17, 1.5), (0, -18)], noir, 28); b.location = L[0][-1]; return {"sortie": s0, "chaine": ch, "poucier": b, "courbe": courbe}


def sciure_rond(loc, r0=.012, r1=.062, h=.0045, graine=8, mat=None):
    """petit anneau de sciure et de copeaux laissé par la mèche sur le plateau de la perceuse"""
    g = np.random.default_rng(graine); n, m = 22, 72; a = np.arange(m) * TAU / m; u = np.linspace(0, 1, n); ph = g.uniform(0, 6, 4); R_ = (r0 + (r1 - r0) * u)[:, None] * (1 + .10 * np.sin(3 * a + ph[0]) + .06 * np.sin(7 * a + ph[1]))[None]; H_ = h * np.sin(math.pi * u ** .7)[:, None] * (1 + .35 * np.sin(5 * a + ph[2] + 6 * u[:, None])) + g.normal(0, .0006, (n, m)) * np.sin(math.pi * u)[:, None]; V = np.stack([R_ * np.cos(a), R_ * np.sin(a), np.maximum(H_, 0) + .0004], -1)
    mt = mat or material("sciure_mat", (.62, .40, .24), .95); o = npmesh("rond_sciure", V.reshape(-1, 3), grille(n, m), mt); o.location = loc; mc = bpy.data.materials.get("copeau") or mat_copeau(); C = [copeau("rc%d" % i, 40 + i, mc, .035, .009, .0035, .008, .004) for i in range(4)]; k = 26; q = g.uniform(0, TAU, k); rr = g.uniform(r0 * 1.5, r1 * 1.35, k); seme("rond_copeaux", C, np.stack([loc[0] + rr * np.cos(q), loc[1] + rr * np.sin(q), np.full(k, loc[2] + .005)], 1), np.stack([g.uniform(-.5, .5, k), g.uniform(-.4, .4, k), g.uniform(0, TAU, k)], 1), g.uniform(.6, 1.2, k)); return o
