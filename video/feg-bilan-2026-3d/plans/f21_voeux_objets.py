"""f21_voeux_objets.py : les objets propres à f21_voeux (à importer après b3d.reset()) : planche brute et sciure, guirlande, sapin de lattes, jouets et rubans, gestes de l'ancien."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from f02_decor import *
TAU_ = 2 * math.pi


def planche_brute(nom="okoume_2027"):
    """okoumé tout juste raboté : rosé, mat, le dessin du bois bien marqué (éclairée de face, une planche trop claire avait l'air d'un abat-jour en papier)"""
    return bois_(nom, "okoume_veneer", .62, (.56, .315, .185), (.40, .45), 0., .20, .95, .12, .16, float(os.environ.get("VEINE27", "3.6")))
def CP_crayon(m):
    p = principled(m); s_ = p.inputs["Base Color"].links[0].from_socket; wire(m, mixc(m, .22, s_, (.80, .56, .36)), "Base Color"); return m


def sciure_2027(K, H):
    """la sciure fraîche des 55 trous, tombée au pied de la planche, devant, et quelques copeaux"""
    g = np.random.default_rng(21); mt = material("sciure_claire", (.74, .50, .31), .95); co = objco(mt); wire(mt, bump(mt, noise(mt, co, 1400, 3, .7), .0009, .9), "Normal"); wire(mt, mixc(mt, remap(mt, noise(mt, co, 700, 3, .7), .35, .65), (.60, .38, .22), (.86, .62, .41)), "Base Color")
    for i, (x, r, h) in enumerate(((-.115, .040, .010), (-.035, .030, .007), (.050, .036, .0085), (.128, .044, .011), (-.165, .022, .005), (.176, .020, .005))):
        n, m = 14, 40; a = np.arange(m) * TAU_ / m; u = np.linspace(0, 1, n); ph = g.uniform(0, 6, 3); rr = r * u[:, None] * (1 + .16 * np.sin(2 * a + ph[0]) + .10 * np.sin(5 * a + ph[1]))[None]; hh = h * np.exp(-(u[:, None] * 1.75) ** 2) * (1 + .10 * np.sin(7 * a + ph[2])) - .0010 * u[:, None] ** 2; hh = hh + g.normal(0, .00035, (n, m)); V = np.stack([rr * np.cos(a) * 1.35, rr * np.sin(a) * .62, hh], -1)
        o = npmesh("sciure2027_%d" % i, V.reshape(-1, 3), grille(n, m), mt); o.location = (K.XC + x, K.YB - .014, H - .0085 * (1 - (x / .234) ** 2) ** 1.5 + .0004)


# ------------------------------------------------------------------ les guirlandes
def pose_guirlande(K):
    """fil noir, clous, douilles et petites ampoules allongées ; la grande (fenêtre, étagère) et la petite (sapin, établi) ; deux groupes, une ampoule sur deux → {"lampes": [...], "regle": f(groupe, force, image)}"""
    noir = material("fil_noir", (.010, .010, .011), .55); clou = acier("clou_noir", (.30, .28, .25), (.25, .5), .5); tige("guirlande_fil", np.array(K.FIL) * 1e3, 2.1, noir, n=8); tige("guirlande_fil2", np.array(K.FIL2) * 1e3, 1.0, noir, n=6)
    for p, _ in K.CLOUS: o = tour("clou", [(0, 6), (3.6, 6, .8), (3.6, 4.6, .4), (1.4, 4.2, .3), (1.4, -22), (0, -22)], clou, 14); o.location = Vector(p) + Vector((.004, 0, 0)); o.rotation_euler = (0, math.pi / 2, 0)
    E = []; g = np.random.default_rng(5); eb = float(os.environ.get("EB", "15"))
    for k in (0, 1):
        m, sf = nu("ampoule_%s" % "AB"[k]); lw = N_(m, "ShaderNodeLayerWeight", {0: .35}).outputs["Facing"]; c = mixc(m, remap(m, lw, .05, .85), (1., .62, .25), (1., .34, .07)); em = N_(m, "ShaderNodeEmission", {0: c, 1: 0.}); m.node_tree.links.new(em.outputs[0], sf); m.cycles.emission_sampling = "NONE"; E.append((m, em.inputs[1]))
    L = []
    for serie, (AT, AM, r, eg) in enumerate(((K.ATTACHES, K.AMPOULES, 11.5, float(os.environ.get("EG", ".15"))), (K.ATTACHES2, K.AMPOULES2, 6.6, float(os.environ.get("EG2", ".030"))))):
        e = r / 11.5; prof = [(0, -31 * e), (r * .45, -30 * e, 4 * e), (r, -16 * e, 9 * e), (r * .92, -4 * e, 7 * e), (6.2 * e, 3 * e, 3 * e), (6.0 * e, 5 * e)]; B0, D0 = {}, None
        for i, (a, b_) in enumerate(zip(np.array(AT), np.array(AM))):
            k = i % 2; n = "%d_%02d" % (serie, i); o = tour("bulbe_" + n, prof, E[k][0], 20) if k not in B0 else link(bpy.data.objects.new("bulbe_" + n, B0[k])); B0[k] = o.data; q = (Vector(a) - Vector(b_)).to_track_quat("Z", "Y"); o.location = b_; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            dq = tour("douille_" + n, [(0, 25 * e), (4.2 * e, 25 * e, e), (5.2 * e, 20 * e, e), (7.6 * e, 15 * e, 2 * e), (7.8 * e, 3 * e, e), (6.4 * e, 2 * e)], noir, 16) if D0 is None else link(bpy.data.objects.new("douille_" + n, D0)); D0 = dq.data; dq.location = b_; dq.rotation_mode = "QUATERNION"; dq.rotation_quaternion = q
            if serie == 0: tige("pend_" + n, [a * 1e3, (a * .6 + b_ * .4) * 1e3 + np.array([1.5, 0, 0]), (b_ + (a - b_) * .5) * 1e3], 1.7, noir, n=6)
            l = bpy.data.lights.new("guir_" + n, "POINT"); l.energy, l.color, l.shadow_soft_size = 0., (1., .54, .20), .013 * e; lo = link(bpy.data.objects.new("guir_" + n, l)); lo.location = Vector(b_) + Vector((.004, 0, -.012 * e)); lo["k"], lo["w"] = k, float(g.uniform(.82, 1.14)) * eg; L.append(lo); lo.visible_camera = False
    def regle(k, force, f):
        cle(E[k][1], eb * force, f)
        for lo in L:
            if lo["k"] == k: lo.data.energy = lo["w"] * force
    return {"lampes": L, "regle": regle}


# ------------------------------------------------------------------ le sapin de menuisier
def sapin(loc, rayon, rz=0.):
    """lattes d'okoumé de plus en plus courtes, enfilées sur une tige et ouvertes en éventail ; un socle, une étoile découpée"""
    b = Bois(210); g = np.random.default_rng(31); n = 23; ep = .0142; z0 = .030; e = vide("sapin", loc); e.rotation_euler = (0, 0, rz); H_ = n * ep; ang = 0.
    for i in range(n):
        t = i / (n - 1.); L = 2 * rayon(t); ang += RAD_(31. + 6. * t) * (1 + g.uniform(-.14, .14)); c, s_ = math.cos(ang), math.sin(ang); M = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]); b.piece((L, .0205, ep - .0012), (0, 0, z0 + ep * (i + .5)), 0, .0011, 2, M)
    o = b.objet("sapin_lattes", okoume("okoume_huile")); o.parent = e; b = Bois(211); b.piece((.105, .105, .026), (0, 0, .013), 0, .003); o = b.objet("sapin_socle", bpy.data.materials["vieux_bois"]); o.parent = e
    tige("sapin_tige", [(0, 0, 20), (0, 0, (z0 + H_) * 500), (0, 0, (z0 + H_) * 1e3 + 18)], 3.0, okoume("okoume_brut", True), e, 12); a = np.arange(10) * TAU_ / 10 + math.pi / 2; r = np.where(np.arange(10) % 2 == 0, .047, .0200); P = np.stack([r * np.cos(a), r * np.sin(a)], 1); P = P if aire2(P) > 0 else P[::-1]
    et = panneau("sapin_etoile", P, [], .0075, .0006, mat_etoile(), lambda V, N: (V - np.array([0, .00375, 0]), N), .006, fil="z", al=.7); et.parent = e; et.location = (0, 0, z0 + H_ + .012 + .036); et.rotation_euler = (0, .06, -rz + .62); return e
RAD_ = math.radians
def mat_etoile(): m = okoume("okoume_etoile", True); p = principled(m); s_ = p.inputs["Base Color"].links[0].from_socket; wire(m, mixc(m, .55, s_, (.92, .66, .32)), "Base Color"); return m


# ------------------------------------------------------------------ les jouets et leurs rubans
def _satin(nom, c):
    m = bpy.data.materials.get(nom)
    if m: return m
    m = material(nom, c, .55, 0., Sheen_Weight=.12, Sheen_Roughness=.35, Specular_IOR_Level=.22); co = objco(m); wire(m, bump(m, noise(m, co, 260, 3, .6), .0006, .5), "Normal"); return m
def bande(nom, P, W, mat, parent):
    """ruban plat le long des points P (mm), de demi-largeur W (vecteurs, mm)"""
    P, W = np.asarray(P, float), np.broadcast_to(np.asarray(W, float), np.shape(P)); V = np.stack([P - W, P - W * .5, P, P + W * .5, P + W], 1) * 1e-3; o = npmesh(nom, V.reshape(-1, 3), grille(len(P), 5, False), mat, normales(V).reshape(-1, 3)); o.parent = parent; return o
def ruban(nom, parent, x, y, z0, z1, mat, l=7., noeud=1.):
    """un tour de ruban autour de l'objet dans le plan x = cste (demi-largeur y, de z0 à z1, en mm), et son noeud dessus : deux boucles, deux bouts"""
    Q = rect(2 * y, z1 - z0, 2.2, 5, 0, (z0 + z1) / 2); Q = np.concatenate([Q, Q[:1]]); bande(nom + "_tour", np.stack([np.full(len(Q), x), Q[:, 0], Q[:, 1]], 1), (l, 0, 0), mat, parent); a = np.linspace(0, TAU_, 34); n = noeud
    for s_ in (-1, 1):
        r = 15.5 * n; Y = s_ * r * (1 - np.cos(a)) * .92; Zb = z1 + 2.5 + (9.5 * n * np.sin(a) + 7. * n * (1 - np.cos(a)) / 2) * np.clip(np.sin(a / 2) * 1.5, 0, 1); w = l * (.45 + .75 * np.sin(a / 2) ** 2); bande(nom + "_boucle", np.stack([x + s_ * 1.5 + 0 * a, Y, Zb], 1), np.stack([w, 0 * a, 0 * a], 1), mat, parent)
        t = np.linspace(0, 1, 16); bande(nom + "_bout", np.stack([x + 9 * t * n, s_ * (3 + 23 * n * t ** .8), z1 + 3.2 + 4 * np.sin(t * 3.1) * n - (z1 - z0) * .42 * t ** 2.2], 1), np.stack([l * (.5 + .4 * t), 0 * t, 0 * t], 1), mat, parent)
    b = Bois(9); b.piece((l * 1.6e-3, .0085 * n, .0062 * n), (x * 1e-3, 0, (z1 + 3.4) * 1e-3), 0, .0022, 3); o = b.objet(nom + "_coeur", mat); o.parent = parent
def jouets(K):
    """le camion (plans/jouet_camion.py) et le bateau (plans/jouet_bateau.py), chacun avec son ruban"""
    import jouet_camion as JC, jouet_bateau as JB
    (p, r), (q, t) = K.CAMION, K.BATEAU; e, roule = JC.camion(); e.location, e.rotation_euler, e.scale = p, (0, 0, RAD_(r)), (K.ECH_JOUETS,) * 3; f = JB.bateau(); f.location, f.rotation_euler, f.scale = q, (0, 0, RAD_(t)), (K.ECH_JOUETS,) * 3
    ruban("ruban_camion", e, 25., 28.2, 17., 80.6, _satin("ruban_rouge", (.52, .040, .030))); ruban("ruban_bateau", f, 55., 33.5, -.5, 36., _satin("ruban_vert", (.030, .235, .110)), noeud=.9); return e, f, roule
def copeaux_etabli():
    """quelques copeaux oubliés sur l'établi"""
    mc = bpy.data.materials.get("copeau") or mat_copeau()
    for i, (x, y, rz, e) in enumerate(((-2.20, .42, .5, 1.), (-2.52, -.50, 1.9, 1.15), (-2.22, -.62, -.4, .9), (-2.70, .30, 2.6, 1.), (-2.24, .98, 1.2, 1.))): o = copeau("ce%d" % i, 71 + i, mc, .15, .024, .010, .021, .012); o.location = (x, y, .88 + .019 * e); o.rotation_euler = (0, 0, rz); o.scale = (e,) * 3


# ------------------------------------------------------------------ l'ancien hausse les épaules et fait non de la tête (formes clés sur les maillages de sa silhouette)
def gestes_ancien():
    """→ regle(hausse 0 à 1, non -1 à 1, image)"""
    C_ = [o for o in bpy.data.collections["noir_ancien"].objects if o.type == "MESH"]; KH, KN = [], []; Z = []
    for o in C_: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); Z.append(v); print("INFO ancien", o.name, [round(float(q), 3) for q in v.min(0)], [round(float(q), 3) for q in v.max(0)], [round(q, 3) for q in o.matrix_world.translation], flush=True)
    A = np.concatenate(Z); top = A[:, 2].max(); cou = top - .285; tete = A[A[:, 2] > top - .16]; cx, cy = tete[:, 0].mean(), tete[:, 1].mean(); print("INFO ancien sommet", round(float(top), 3), "axe de la tête", round(float(cx), 3), round(float(cy), 3), flush=True)
    for o, v in zip(C_, Z):
        o.shape_key_add(name="base", from_mix=False); z = v[:, 2]; r = np.abs(v[:, 0] - cx); s1 = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((q - a) / (b - a), 0, 1))
        w = s1(.055, .15, r) * s1(cou - .62, cou - .22, z) * (1 - s1(cou + .02, cou + .10, z) * (r < .11)); k = o.shape_key_add(name="hausse", from_mix=False); q = v.copy(); q[:, 2] += .046 * w; q[:, 0] -= np.sign(v[:, 0] - cx) * .010 * w; k.data.foreach_set("co", q.ravel()); KH.append(k)
        w = s1(cou - .02, cou + .07, z); a = RAD_(13.) * w; k = o.shape_key_add(name="non", from_mix=False); q = v.copy(); dx, dy = v[:, 0] - cx, v[:, 1] - cy; q[:, 0] = cx + dx * np.cos(a) - dy * np.sin(a); q[:, 1] = cy + dx * np.sin(a) + dy * np.cos(a); k.slider_min = -1; k.data.foreach_set("co", q.ravel()); KN.append(k)
    CV = [o for o in bpy.data.collections["noir_ancien"].objects if o.type != "MESH"]; print("INFO cheveux qui suivent la tête", [(o.name, o.type, [round(q, 3) for q in o.location], [round(q, 3) for q in o.rotation_euler]) for o in CV], flush=True)      # les cheveux ne sont pas un maillage : sans cela ils restaient immobiles pendant qu'il faisait non, et le trait sombre autour du crâne clignotait
    for o in CV: o.rotation_mode = "XYZ"
    def regle(h, n, f):
        for k in KH: k.value = h; k.keyframe_insert("value", frame=f)
        for k in KN: k.value = n; k.keyframe_insert("value", frame=f)
        a = RAD_(13.); u, v = 1 + n * (math.cos(a) - 1), n * math.sin(a); t, e = math.atan2(v, u), math.hypot(u, v)      # exactement ce que la forme clé « non » fait au crâne : un tour t autour de l'axe de la tête, et un très léger agrandissement e
        for o in CV:
            o.rotation_euler, o.scale, o.location = (0, 0, t), (e, e, 1), (cx - (u * cx - v * cy), cy - (v * cx + u * cy), 0)
            for q in ("rotation_euler", "scale", "location"): o.keyframe_insert(q, frame=f)
    return regle


# ------------------------------------------------------------------ le laiton du bateau a quelque chose à refléter
def reflet_laiton(f, cam_pos, force, decale=(-.10, .05), D=.95, taille=.62):
    """la charnière dressée sur le pont est un miroir terni : dans la pièce sombre elle devenait noire. Un panneau chaud, vu d'elle seule, à l'endroit exact où elle regarde (un peu décalé : le reflet s'éteint vers un bord) → lampe à ajouter à la guirlande"""
    bpy.context.view_layer.update(); O = [o for o in f["charniere"].children_recursive if o.type == "MESH"]; best = None
    for o in f["lame"].children_recursive:
        if o.type != "MESH": continue
        M = o.matrix_world; N3 = M.to_3x3().inverted().transposed()
        for q in o.data.polygons:
            c = M @ q.center; n = (N3 @ q.normal).normalized()
            if n.dot(Vector(cam_pos) - c) > 0 and (best is None or q.area > best[0]): best = (q.area, c.copy(), n.copy())
    _, c, n = best; c = sum((o.matrix_world @ Vector(o.bound_box[i]) for o in f["lame"].children_recursive if o.type == "MESH" for i in range(8)), Vector()) / (8 * len([o for o in f["lame"].children_recursive if o.type == "MESH"])); d = (c - Vector(cam_pos)).normalized(); r = (d - 2 * d.dot(n) * n).normalized(); u = r.cross(Vector((0, 0, 1))).normalized(); v = u.cross(r)
    p = c + r * D + u * decale[0] + v * decale[1]; print("INFO laiton", [round(q, 3) for q in c], "normale", [round(q, 3) for q in n], "reflet vers", [round(q, 3) for q in r], "panneau", [round(q, 3) for q in p], flush=True)
    A = area(tuple(p), tuple(c), taille, 0., (1., .66, .31), "reflet_laiton", 170); A.visible_camera = False; k = bpy.data.collections.new("laiton_seul"); [k.objects.link(o) for o in O]
    for q in k.collection_objects: q.light_linking.link_state = "INCLUDE"
    A.light_linking.receiver_collection = k; A["k"], A["w"] = 1, force; return A


# ------------------------------------------------------------------ la voisine tourne la tête vers l'ancien
def gestes_voisine():
    """→ regle(angle de la tête sur les épaules, en radians, image) : rotation exacte autour du cou (deux formes clés : 1 - cosinus, et sinus), fondue dans la nuque ; le turban suit"""
    C_ = [o for o in bpy.data.collections["noir_maman"].objects if o.type == "MESH"]; Z = []
    for o in C_: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); Z.append(v); print("INFO maman", o.name, [round(float(q), 3) for q in v.min(0)], [round(float(q), 3) for q in v.max(0)], [round(q, 3) for q in o.matrix_world.translation], flush=True)
    co = max((v for o, v in zip(C_, Z) if o.name.startswith("corps")), key=len); top = float(co[:, 2].max()); T = co[co[:, 2] > top - .16]; cx, cy = float(T[:, 0].mean()), float(T[:, 1].mean()); cou = top - .275; print("INFO maman sommet", round(top, 3), "axe", round(cx, 3), round(cy, 3), flush=True); KC, KS = [], []
    for o, v in zip(C_, Z):
        if v[:, 2].max() < cou - .02: continue
        q = np.clip((v[:, 2] - (cou - .02)) / .10, 0, 1); w = (q * q * (3 - 2 * q))[:, None]; d = np.stack([v[:, 0] - cx, v[:, 1] - cy, 0 * v[:, 0]], 1); e = np.stack([-d[:, 1], d[:, 0], d[:, 2]], 1); o.shape_key_add(name="base", from_mix=False)
        for n, u, L in (("cos", -w * d, KC), ("sin", w * e, KS)): k = o.shape_key_add(name=n, from_mix=False); k.slider_min, k.slider_max = -1, 2; k.data.foreach_set("co", (v + u).astype(np.float32).ravel()); L.append(k)
    def regle(a, f):
        for k in KC: k.value = 1 - math.cos(a); k.keyframe_insert("value", frame=f)
        for k in KS: k.value = math.sin(a); k.keyframe_insert("value", frame=f)
    return regle
