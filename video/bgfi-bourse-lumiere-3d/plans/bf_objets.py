"""bf_objets.py : ce que partagent les petits objets de laiton du film (A08 transmetteur d'ordres, A09 casiers et jeton, A11 règle « CONSEIL »). À importer dans Blender après b3d.reset().
Matières : laiton_(…) (poli, brossé, patiné ; attributs « creux » et « bord »), laiton_tourne(…) (pièces tournées), piece_reflets(…) (une vraie pièce pour les seuls reflets), verre_mince(…) (sans réfraction donc sans bruit), email_creux(…), bois_(…), tissu_(…).
Formes   : tour(…) pièce tournée à normales exactes (profil en mm), Solide (plaques découpées, chanfreins, vraies gravures, vis fendues), jonc(…) barre bombée, tige(…), Bois (planches aux arêtes adoucies), Toile (rubans simulés, avec épaisseur), ligne(texte, police, …) lettres espacées à l'œil.
Reflets : fenetre(…) et reflet_seul(…) : ce qui ne se voit que dans le métal et le verre.
Tours, gravures et lettres viennent des plans n2 et n6 du portrait (recopiés : les originaux ne sont pas modifiés)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
import numpy as np
from mathutils.geometry import tessellate_polygon
TAU = 2 * math.pi; E_ = lambda k, d: float(os.environ.get(k, d)); BF = os.path.join(LIB, "bf")


# ------------------------------------------------------------------ nœuds
def arbre(m): return m.node_tree if hasattr(m, "node_tree") else m
def N_(m, typ, inputs=None, **props):
    """crée un nœud ; inputs = {nom ou rang : valeur, ou sortie d'un autre nœud}"""
    t = arbre(m); n = t.nodes.new(typ)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (inputs or {}).items():
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: i = n.inputs[k]; i.default_value = (*v, 1) if i.type == "RGBA" and len(v) == 3 else v
    return n
def math_(m, op, a, b=None, c=None, clamp_=False):
    n = N_(m, "ShaderNodeMath", operation=op); n.use_clamp = clamp_; t = arbre(m)
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]
def remap(m, v, a, b, c=0., d=1., doux=True): return N_(m, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type="SMOOTHSTEP" if doux else "LINEAR").outputs[0]
def mixc(m, f, a, b, mode="MIX"):
    n = N_(m, "ShaderNodeMix", data_type="RGBA", blend_type=mode); t = arbre(m)
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v if i == 0 else (*v[:3], 1)
    return n.outputs[2]
def wire(m, src, key): arbre(m).links.new(src, principled(m).inputs[key])
def objco(m): return N_(m, "ShaderNodeTexCoord").outputs["Object"]
def monde_(m): return N_(m, "ShaderNodeNewGeometry").outputs["Position"]
def uvco(m, nom="uv"): return N_(m, "ShaderNodeUVMap", uv_map=nom).outputs[0]
def etire(m, co, scl, rot=(0, 0, 0), loc=(0, 0, 0)): return N_(m, "ShaderNodeMapping", {"Vector": co, "Scale": scl, "Rotation": rot, "Location": loc}).outputs[0]
def noise(m, co, scale, detail=4., rough=.5, dist=0., scl=None):
    if scl: co = etire(m, co, scl)
    return N_(m, "ShaderNodeTexNoise", {"Vector": co, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}).outputs[0]
def image(m, path, co, data=True, ext="REPEAT", interp="Linear", **k):
    n = N_(m, "ShaderNodeTexImage", {"Vector": co} if co else None, **k); n.image = bpy.data.images.load(path, check_existing=True); n.extension = ext; n.interpolation = interp
    if data: n.image.colorspace_settings.name = "Non-Color"
    return n.outputs[0]
def sep(m, c): return N_(m, "ShaderNodeSeparateColor", {0: c}).outputs
def bump(m, h, dist, strength=1., normal=None):
    d = {"Height": h, "Distance": dist, "Strength": strength}
    if normal: d["Normal"] = normal
    return N_(m, "ShaderNodeBump", d).outputs[0]
def attr(m, nom): return N_(m, "ShaderNodeAttribute", attribute_name=nom).outputs["Fac"]
def nu(nom):
    """matière sans Principled → (matière, sortie Surface)"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); return m, o.inputs["Surface"]


# ------------------------------------------------------------------ matières
def laiton_(nom, clair=(.86, .60, .245), sombre=(.34, .185, .065), r=(.15, .36), brosse=None, grain=1., patine=.45, ray=1., bosse=1., alea=0.):
    """laiton de marine : brillance inégale, micro-rayures, creux ternis (attribut « creux »), arêtes polies (attribut « bord »). brosse : échelles (x, y, z) du brossage, en 1/m ; alea > 0 : chaque copie d'une même pièce a ses rayures et sa patine"""
    m = material(nom, clair, .25, 1.); co = objco(m); al = N_(m, "ShaderNodeObjectInfo").outputs["Random"] if alea else None; co = N_(m, "ShaderNodeVectorMath", {0: co, 1: N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", al, 3.1), 1: math_(m, "MULTIPLY", al, 5.7), 2: math_(m, "MULTIPLY", al, 7.3)}).outputs[0]}, operation="ADD").outputs[0] if alea else co; a = noise(m, co, 42 * grain, 5, .62); b = noise(m, co, 330 * grain, 3, .5); cr, bo = attr(m, "creux"), attr(m, "bord")
    te = math_(m, "ADD", cr, math_(m, "MULTIPLY", remap(m, a, .46, .74), patine), clamp_=True); te = math_(m, "ADD", te, math_(m, "MULTIPLY", remap(m, math_(m, "FRACT", math_(m, "MULTIPLY", al, 17.3)), .45, 1.), alea), clamp_=True) if alea else te; te = math_(m, "SUBTRACT", te, math_(m, "MULTIPLY", bo, .6), clamp_=True); c = mixc(m, te, clair, sombre); c = mixc(m, math_(m, "MULTIPLY", remap(m, noise(m, co, 95 * grain, 4), .60, .74), .22 * min(1., 2 * patine)), c, (.10, .075, .045)); wire(m, c, "Base Color")
    ro = math_(m, "ADD", remap(m, a, .30, .70, *r), math_(m, "MULTIPLY_ADD", b, .10, math_(m, "MULTIPLY", cr, .22)), clamp_=True); n = None
    if brosse: st = noise(m, co, 1., 3, .6, scl=brosse); n = bump(m, st, .0000042 * bosse, .7); ro = math_(m, "ADD", ro, math_(m, "MULTIPLY_ADD", st, .16, -.08), clamp_=True)
    wire(m, ro, "Roughness"); ra = noise(m, co, 1., 2, .5, .4, scl=(200, 4300, 200)); rb = noise(m, co, 1., 2, .5, .4, scl=(3900, 240, 300))
    n = bump(m, math_(m, "MULTIPLY", math_(m, "ADD", remap(m, ra, .62, .74), remap(m, rb, .66, .76)), -1.), .0000026 * ray, .5, n); n = bump(m, a, .000030 * bosse, .35, n); wire(m, n, "Normal"); return m
AC = os.path.join(LIB, "ambientcg")
def polaire(m, co=None):
    """coordonnées d'une pièce tournée autour de z → (angle, rayon, z), en mètres"""
    q = N_(m, "ShaderNodeSeparateXYZ", {0: co or objco(m)}).outputs; return math_(m, "ARCTAN2", q[1], q[0]), math_(m, "SQRT", math_(m, "ADD", math_(m, "MULTIPLY", q[0], q[0]), math_(m, "MULTIPLY", q[1], q[1]))), q[2]
def doigts_(m, uv, k=1.):
    """traces de doigts (0 à 1), seulement par endroits. uv : 1 = 14 cm"""
    f = N_(m, "ShaderNodeTexImage", {"Vector": uv}); f.image = bpy.data.images.load(AC + "/Fingerprints002/Fingerprints002_2K-JPG_Opacity.jpg", check_existing=True); f.image.colorspace_settings.name = "Non-Color"; return math_(m, "MULTIPLY", remap(m, f.outputs[0], .22, .75), remap(m, noise(m, uv, 1.7, 3), .50, .62, 0., k))
def laiton_tourne(nom, clair=(.87, .60, .25), sombre=(.30, .155, .050), r=(.15, .23), aniso=.55, doigts=.16, patine=.30, rayon=.14, sillons=1., grain=1.):
    """laiton tourné puis entretenu au chiffon : cercles de tournage (reflet étiré), creux brunis, arêtes polies, quelques traces de doigts et piqûres. Axe de la pièce : z de l'objet"""
    m = material(nom, clair, .2, 1.); co = objco(m); a, ra, z = polaire(m, co); cr, bo = attr(m, "creux"), attr(m, "bord"); s = math_(m, "ADD", ra, math_(m, "MULTIPLY", z, .8)); v = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", math_(m, "COSINE", a), .55), 1: math_(m, "MULTIPLY", math_(m, "SINE", a), .55), 2: math_(m, "MULTIPLY", s, 1.)}).outputs[0]
    fin, gros = noise(m, etire(m, v, (1, 1, 1500 * grain)), 1., 3, .65), noise(m, etire(m, v, (1.6, 1.6, 260 * grain)), 1., 3, .6); nu_ = noise(m, co, 26 * grain, 5, .62); pt = noise(m, co, 900 * grain, 2)
    te = math_(m, "ADD", math_(m, "MULTIPLY", cr, .95), math_(m, "MULTIPLY", remap(m, nu_, .50, .82), patine), clamp_=True); te = math_(m, "ADD", te, math_(m, "MULTIPLY", remap(m, gros, .56, .74), patine * .5), clamp_=True); te = math_(m, "SUBTRACT", te, math_(m, "MULTIPLY", bo, .7), clamp_=True); c = mixc(m, te, clair, sombre); c = mixc(m, math_(m, "MULTIPLY", remap(m, pt, .70, .78), .55), c, (.06, .032, .016)); wire(m, c, "Base Color")
    uv = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", a, rayon / .14), 1: math_(m, "MULTIPLY", s, 1 / .14)}).outputs[0]; do = doigts_(m, uv); ro = math_(m, "ADD", remap(m, nu_, .30, .72, *r), math_(m, "MULTIPLY_ADD", fin, .10, -.05)); ro = math_(m, "ADD", ro, math_(m, "ADD", math_(m, "MULTIPLY", do, doigts), math_(m, "MULTIPLY", cr, .20))); wire(m, math_(m, "ADD", ro, 0., clamp_=True), "Roughness")
    p = principled(m); p.inputs["Anisotropic"].default_value = aniso; arbre(m).links.new(N_(m, "ShaderNodeTangent", direction_type="RADIAL", axis="Z").outputs[0], p.inputs["Tangent"]); n = bump(m, math_(m, "ADD", fin, math_(m, "MULTIPLY", gros, 1.5)), .0000022 * sillons, .8); ry = noise(m, co, 1., 2, .5, .6, scl=(260, 2900, 260)); n = bump(m, remap(m, ry, .66, .76), -.0000028, .6, n); wire(m, bump(m, nu_, .000018, .3, n), "Normal"); return m
def piece_reflets(aid="warm_bar", rot=0., force=.10, sat=.45, nuit=None, teinte=(1., 1., 1.), res="2k", plafond=4.):
    """monde : la nuit pour l'éclairage, une vraie pièce photographiée pour les seuls reflets (le métal et le verre ont quelque chose à refléter). force : multiplicateur ; sat : couleur gardée ; plafond : les ampoules nues ne font pas de points blancs dans les vitres. → prise « Strength » des reflets"""
    import bf_commun as K; w = bpy.data.worlds.new("piece"); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); d = os.path.join(LIB, "hdri", aid); e = N_(t, "ShaderNodeTexEnvironment", {0: N_(t, "ShaderNodeMapping", {"Vector": N_(t, "ShaderNodeTexCoord").outputs["Generated"], "Rotation": (0, 0, math.radians(rot))}).outputs[0]}); e.image = bpy.data.images.load(os.path.join(d, sorted(x for x in os.listdir(d) if x.endswith(".hdr") and res in x)[0]), check_existing=True)
    c = N_(t, "ShaderNodeVectorMath", {0: e.outputs[0], 1: (plafond,) * 3}, operation="MINIMUM").outputs[0]; c = N_(t, "ShaderNodeHueSaturation", {"Saturation": sat, "Color": c}).outputs[0]; c = mixc(t, 1., c, teinte, "MULTIPLY"); b1 = N_(t, "ShaderNodeBackground", {0: c, 1: force}); b0 = N_(t, "ShaderNodeBackground", {0: tuple(K.NUIT if nuit is None else nuit[0]), 1: K.NUIT_FORCE if nuit is None else nuit[1]}); lp = N_(t, "ShaderNodeLightPath").outputs
    t.links.new(N_(t, "ShaderNodeMixShader", {0: lp["Is Glossy Ray"], 1: b0.outputs[0], 2: b1.outputs[0]}).outputs[0], N_(t, "ShaderNodeOutputWorld").inputs[0]); w.cycles.sampling_method = "NONE"; return b1.inputs[1]
def email_creux(nom, coul, r=(.16, .34)):
    """émail ou encre au fond d'une gravure"""
    m = material(nom, coul, .3, Coat_Weight=.4, Coat_Roughness=.10); co = objco(m); wire(m, mixc(m, remap(m, noise(m, co, 420, 4), .4, .75), coul, tuple(.62 * c for c in coul)), "Base Color"); wire(m, remap(m, noise(m, co, 900, 3), .3, .7, *r), "Roughness"); return m
def verre_mince(nom, traces=None, co=None, voile=1., refl=1.6, teinte=(1., 1., 1.), rug=.004, onde=0.):
    """vitre : transparent + reflet de Fresnel (Schlick, deux faces), voile de doigts et poussière qui prennent la lumière. Aucun rayon dévié, donc aucun bruit. traces : fonction (matière) → (gras, poussière) de 0 à 1 ; onde : verre soufflé, hauteur (m)"""
    m, out = nu(nom); geo = N_(m, "ShaderNodeNewGeometry").outputs; cs = math_(m, "ABSOLUTE", N_(m, "ShaderNodeVectorMath", {0: geo["Incoming"], 1: geo["Normal"]}, operation="DOT_PRODUCT").outputs["Value"])
    fr = math_(m, "MULTIPLY", math_(m, "MULTIPLY_ADD", math_(m, "POWER", math_(m, "SUBTRACT", 1., cs), 5.), .96, .04), refl, clamp_=True); gr, po = traces(m) if traces else (None, None)
    e = {"Color": (1, 1, 1, 1), "Roughness": rug if gr is None else math_(m, "MULTIPLY_ADD", gr, .10, rug)}
    if onde: e["Normal"] = bump(m, noise(m, objco(m), 14, 2), onde, 1.)
    gl = N_(m, "ShaderNodeBsdfAnisotropic", e).outputs[0]; mx = N_(m, "ShaderNodeMixShader", {0: fr, 1: N_(m, "ShaderNodeBsdfTransparent", {0: teinte}).outputs[0], 2: gl}).outputs[0]
    if gr is not None: k = math_(m, "ADD", math_(m, "MULTIPLY", gr, .035 * voile), math_(m, "MULTIPLY", po, .30 * voile), clamp_=True); mx = N_(m, "ShaderNodeMixShader", {0: k, 1: mx, 2: N_(m, "ShaderNodeBsdfDiffuse", {"Color": (.8, .79, .76, 1)}).outputs[0]}).outputs[0]
    m.node_tree.links.new(mx, out); return m
def emission(nom, coul, force=1., voit=True):
    """matière lumineuse → (matière, prise « Strength » à animer)"""
    m, out = nu(nom); e = N_(m, "ShaderNodeEmission", {0: coul, 1: force}); m.node_tree.links.new(e.outputs[0], out); m.cycles.emission_sampling = "NONE" if not voit else "AUTO"; return m, e.inputs[1]
def clef(sock, v, f): sock.default_value = v; sock.keyframe_insert("default_value", frame=f)


# ------------------------------------------------------------------ pièces tournées (mm, axe z)
def npmesh(name, V, F, mat=None, normals=None, uv=None):
    """maillage lisse à partir de tableaux numpy ; F (n, 3 ou 4) ; uv : (sommets, 2)"""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new(name); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if uv is not None: me.uv_layers.new(name="uv").data.foreach_set("uv", np.asarray(uv, np.float32)[F.ravel()].ravel())
    if normals is not None: me.normals_split_custom_set_from_vertices([tuple(n) for n in normals])
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))
def bomber(o, R, cx=0., cz=0., onde=0., graine=0, Rz=None):
    """plaque un peu bombée vers nous (rayon R, m ; Rz : rayon dans la hauteur) et à peine cabossée (onde, m) : un reflet y glisse au lieu de la remplir d'un coup. Sommets et normales suivent"""
    me = o.data; n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); c = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", c); c = c.reshape(-1, 3).astype(float); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li)
    g = np.random.default_rng(graine); K_ = [(g.uniform(90, 260), g.uniform(0, TAU), g.uniform(0, TAU)) for _ in range(5)]; x, z = v[:, 0] - cx, v[:, 2] - cz; Rz = Rz or R; gx, gz, s = x / R, z / Rz, x * x / (2 * R) + z * z / (2 * Rz)
    for k, a, f in K_: q = k * (x * math.cos(a) + z * math.sin(a)) + f; e = onde / len(K_) * 2; s = s + e * np.sin(q); gx = gx + e * k * math.cos(a) * np.cos(q); gz = gz + e * k * math.sin(a) * np.cos(q)
    v[:, 1] += s; ny = c[:, 1]; c[:, 0] -= gx[li] * ny; c[:, 2] -= gz[li] * ny; c /= np.linalg.norm(c, axis=1, keepdims=True); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.normals_split_custom_set([tuple(a) for a in c]); me.update(); return o
def attribut(o, nom, v): o.data.attributes.new(nom, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))
def grille(m, n, ferme=True): j = np.arange(n if ferme else n - 1); i = np.arange(m - 1)[:, None] * n; k = (j + 1) % n; return np.stack([i + j, i + k, i + n + k, i + n + j], -1).reshape(-1, 4)
def arrondi(P, seg=6):
    """profil (r, z[, rayon d'arrondi]) → points et normales exactes, usure (arêtes) ; la matière est à droite du sens de parcours"""
    P = [(p[0], p[1], p[2] if len(p) > 2 else 0.) for p in P]; pts, nor, us = [], [], []; seg_n = lambda a, b: (lambda dx, dz: np.array([dz, -dx]) / max(1e-9, math.hypot(dx, dz)))(b[0] - a[0], b[1] - a[1])
    for i, p in enumerate(P):
        c = np.array(p[:2]); na = seg_n(P[i - 1], p) if i else None; nb = seg_n(p, P[i + 1]) if i < len(P) - 1 else None
        if na is None: pts.append(c); nor.append(nb); us.append(0.); continue
        if nb is None: pts.append(c); nor.append(na); us.append(0.); continue
        rho = p[2]; cr = na[0] * nb[1] - na[1] * nb[0]; an = math.atan2(cr, float(na @ nb)); w = an / (math.pi / 2)
        if rho <= 0 or abs(an) < 1e-3: pts += [c, c]; nor += [na, nb]; us += [w, w]; continue
        t = min(rho * math.tan(abs(an) / 2), .48 * math.hypot(*(c - np.array(P[i - 1][:2]))), .48 * math.hypot(*(np.array(P[i + 1][:2]) - c))); rho = t / math.tan(abs(an) / 2); s = 1 if an > 0 else -1; ta = np.array([-na[1], na[0]]); a0 = c - ta * t; ce = a0 - na * rho * s
        for k in range(seg + 1): q = an * k / seg; n = np.array([na[0] * math.cos(q) - na[1] * math.sin(q), na[0] * math.sin(q) + na[1] * math.cos(q)]); pts.append(ce + n * rho * s); nor.append(n); us.append(w)
    return np.array(pts), np.array(nor), np.array(us)
def tour(nom, P, mat, n=192, centre=(0, 0), M=None, parent=None, seg=6, cannelures=None, uv=None):
    """solide de révolution. cannelures : (nombre, profondeur, r mini) : le rayon ondule au-delà de r mini. Attributs « bord » (arêtes saillantes) et « creux » (angles rentrants)"""
    p, q, us = arrondi(P, seg); n = n if cannelures is None else cannelures[0] * 8; a = np.arange(n) * TAU / n; c, s = np.cos(a), np.sin(a); r = np.repeat(p[:, :1], n, 1); m = len(p); N = np.stack([q[:, :1] * c, q[:, :1] * s, np.repeat(q[:, 1:], n, 1)], -1)
    if cannelures: k, pr, r0 = cannelures; w = np.abs(np.sin(a * k / 2)) ** .7; g = np.clip((r - r0) / .35, 0, 1); r = r - pr * g * (1 - w)
    V = np.stack([r * c, r * s, np.repeat(p[:, 1:], n, 1)], -1)
    if cannelures: dt = np.roll(V, -1, 1) - np.roll(V, 1, 1); dp = np.gradient(V, axis=0); X = np.cross(dt, dp); X /= np.linalg.norm(X, axis=-1, keepdims=True) + 1e-12; N = X * g[..., None] + N * (1 - g[..., None])
    V, N = V.reshape(-1, 3), N.reshape(-1, 3); V = V + np.array([centre[0], centre[1], 0])
    if M is not None: M = np.array(M); V, N = V @ M[:3, :3].T + M[:3, 3], N @ M[:3, :3].T
    o = npmesh(nom, V * 1e-3, grille(m, n), mat, N, None if uv is None else V[:, :2] / uv + .5); o.parent = parent; attribut(o, "bord", np.repeat(np.clip(us, 0, 1), n)); attribut(o, "creux", np.repeat(np.clip(-us, 0, 1), n)); return o


def jonc(nom, C, l, h, z, mat, k=17, parent=None, socle=.30, dome=1., plan="xz"):
    """barre bombée en mm : ligne médiane C (n, 2), demi-largeurs l (n), épaisseurs h (n), posée à la hauteur z ; section : flanc droit (part « socle ») puis dôme (dome 1 : ellipse ; plus grand : arête vive). Repère de cloison : x, z du mur, hauteur vers -y"""
    C = np.asarray(C, float); l, h = np.broadcast_to(np.asarray(l, float), len(C)), np.broadcast_to(np.asarray(h, float), len(C)); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); G = np.stack([T[:, 1], -T[:, 0]], 1); t = np.linspace(0, math.pi, k); u = np.r_[1., np.cos(t), -1.]; v = np.r_[0., socle + (1 - socle) * np.sin(t) ** dome, 0.]
    P = C[:, None] + G[:, None] * (l[:, None] * u)[..., None]; H = z + h[:, None] * v; V = np.stack([P[..., 0], -H, P[..., 1]], -1); du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1); N = np.cross(dv, du); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); N[:, 0], N[:, -1] = np.c_[G[:, 0], 0 * l, G[:, 1]], -np.c_[G[:, 0], 0 * l, G[:, 1]]
    N = N if (N[len(C) // 2, k // 2, 1] < 0) else -N; F = grille(len(C), k + 2, False); W, M_ = V.reshape(-1, 3), N.reshape(-1, 3); q = F[(len(C) // 2) * (k + 1) + k // 2]; F = F if np.cross(W[q[1]] - W[q[0]], W[q[2]] - W[q[0]]) @ M_[q[0]] > 0 else F[:, ::-1]; o = npmesh(nom, W * 1e-3, F, mat, M_); o.parent = parent; w = np.zeros((len(C), k + 2)); w[:, [1, 2, -3, -2]] = .6; attribut(o, "bord", w.ravel()); attribut(o, "creux", 0 * w.ravel()); return o


# ------------------------------------------------------------------ plaques découpées, chanfreins, gravures (mètres ; face avant tournée vers -y, x vers la droite, z vers le haut)
def decale(p, d):
    """contour décalé de d vers sa gauche (vers l'intérieur pour un contour direct)"""
    e = np.roll(p, -1, 0) - p; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-12); n1 = np.stack([-e[:, 1], e[:, 0]], 1); n0 = np.roll(n1, 1, 0); m = (n0 + n1) / np.maximum(1 + (n0 * n1).sum(1), .30)[:, None]; return p + m * d
def rect(l, h, r=.0016, n=5, cx=0., cz=0.):
    a = np.linspace(0, np.pi / 2, n + 1); return np.concatenate([np.stack([cx + sx * (l / 2 - r) + r * np.cos(a + t), cz + sz * (h / 2 - r) + r * np.sin(a + t)], 1) for sx, sz, t in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi))])
def cercle(r, n=28, cx=0., cz=0.): a = np.arange(n) * TAU / n; return np.stack([cx + r * np.cos(a), cz + r * np.sin(a)], 1)
class Solide:
    """polygones à normales choisies ; matières par rang ; attribut « bord » par face"""
    def __init__(s): s.V, s.F, s.N, s.M, s.B = [], [], [], [], []
    def anneau(s, P, y): i = len(s.V); s.V += [(q[0], y, q[1]) for q in P]; return i
    def face(s, idx, nrm, m, b=0.): s.F.append(tuple(idx)); s.N.append(nrm); s.M.append(m); s.B.append(b)
    def plan(s, polys, dep, ny, m):
        """face plane (triangles) limitée par polys[0], percée par les autres"""
        flat = np.concatenate(polys); idx = [i0 + j for P, i0 in zip(polys, dep) for j in range(len(P))]
        for a, b, c in tessellate_polygon([[Vector((q[0], q[1], 0)) for q in P] for P in polys]):
            if abs((flat[b][0] - flat[a][0]) * (flat[c][1] - flat[a][1]) - (flat[c][0] - flat[a][0]) * (flat[b][1] - flat[a][1])) > 1e-13: s.face((idx[a], idx[b], idx[c]), [(0, ny, 0)] * 3, m)
    def paroi(s, P, niveaux, m, bord=None):
        """parois le long d'un contour ; niveaux : (décalage, y, inclinaison de la normale vers l'avant en degrés). Normale vers la DROITE du contour (dehors)"""
        n = len(P); e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-12); en = np.stack([e[:, 1], -e[:, 0]], 1); pn = np.roll(en, 1, 0); vif = (en * pn).sum(1) < math.cos(math.radians(26)); av = en + pn; av /= np.maximum(np.linalg.norm(av, axis=1, keepdims=True), 1e-9)
        na = np.where(vif[:, None], en, av); nb = np.where(np.roll(vif, -1)[:, None], en, np.roll(av, -1, 0)); R = [s.anneau(decale(P, d) if d else P, y) for d, y, _ in niveaux]
        for i, ((r0, (_, _, t0)), (r1, (_, _, t1))) in enumerate(zip(zip(R, niveaux), zip(R[1:], niveaux[1:]))):
            c0, s0, c1, s1 = math.cos(math.radians(t0)), -math.sin(math.radians(t0)), math.cos(math.radians(t1)), -math.sin(math.radians(t1)); mm = m[i] if isinstance(m, (list, tuple)) else m
            for j in range(n): k = (j + 1) % n; a, b = na[j], nb[j]; s.face((r0 + j, r0 + k, r1 + k, r1 + j), [(a[0] * c0, s0, a[1] * c0), (b[0] * c0, s0, b[1] * c0), (b[0] * c1, s1, b[1] * c1), (a[0] * c1, s1, a[1] * c1)], mm, bord if bord and i else 0.)
        return R
    def bloc(s, P, y0, y1, bis, m=0, nb=3, dos=True, trous=(), bordv=1., nu=None):
        """prisme plein de contour P (direct) du dos y0 à la face y1 < y0, arêtes arrondies ; trous : contours (sens inverse) déjà posés dans la face, avec leur rang"""
        niv = [(0., y0, 0.)] + [(bis * (1 - math.cos(a)), y1 + bis * (1 - math.sin(a)), math.degrees(a)) for a in np.linspace(0, math.pi / 2, nb + 1)]; R = s.paroi(P, niv, m if nu is None else [m] + [nu] * nb, bordv); s.plan([decale(P, bis)] + [t for t, _ in trous], [R[-1]] + [i for _, i in trous], -1, m)
        if dos: s.plan([P], [R[0]], 1, m)
    def grave(s, ext, trous, y1, prof, m, fond, bis=.00022, percees=()):
        """creux dans la face y1 : ext (direct) et ses îlots (sens inverse) → liste (contour inversé, rang) à percer dans la face"""
        out, bas = [], []
        for i, P in enumerate([ext] + list(trous)):
            Q = P[::-1]; e = decale(Q, bis); R = s.paroi(Q, [(bis, y1, 78.), (bis * .35, y1 + bis * .35, 45.), (0., y1 + bis, 8.), (0., y1 + prof, 0.)], [m, m, fond], .8); bas.append((P, len(s.V))); s.anneau(P, y1 + prof); (out.append((e, R[0])) if i == 0 else s.plan([e] + [t for t, _ in percees], [R[0]] + [r for _, r in percees], -1, m))
        s.plan([p for p, _ in bas], [i for _, i in bas], -1, fond); return out
    def vis(s, cx, cz, r, y, m, creux, a, saillie=0.):
        """vis fendue posée dans son logement ; a : angle de la fente"""
        t = cercle(r + .0003, 30, cx, cz); bas = s.anneau(t, y + .0012); s.plan([t], [bas], -1, creux); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); f = r * .16
        for sg in (-1, 1): w = np.linspace(math.asin(f / r), math.pi - math.asin(f / r), 15); P = np.array([(cx, cz) + r * (math.cos(q) * u + math.sin(q) * v * sg) for q in w]); P = P if sg > 0 else P[::-1]; s.bloc(P, y + .0011, y + .00012 - saillie, .00022 if not saillie else r * .16, m, 2, False, bordv=.8)
    def objet(s, nom, mats, uv=None, loc=(0, 0, 0)):
        V = np.array(s.V); F, NN = [], []
        for f, n in zip(s.F, s.N):
            P = V[list(f)]; g = np.zeros(3)
            for i in range(1, len(f) - 1): g += np.cross(P[i] - P[0], P[i + 1] - P[0])
            if g @ np.mean(n, 0) < 0: f, n = f[::-1], n[::-1]
            F.append(f); NN += list(n)
        me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F)
        for q in mats: me.materials.append(q)
        me.polygons.foreach_set("material_index", s.M); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.attributes.new("bord", "FLOAT", "FACE").data.foreach_set("value", np.array(s.B, np.float32))
        if uv: idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); me.uv_layers.new(name="uv").data.foreach_set("uv", uv(V[idx]).astype(np.float32).ravel())
        me.update(); me.normals_split_custom_set([Vector(n).normalized() for n in NN]); o = link(bpy.data.objects.new(nom, me)); o.location = loc; return o


# ------------------------------------------------------------------ lettres : contours de police, espacement à l'œil (même surface d'air entre deux lettres voisines)
def aire2(p): return .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
def contours(ch, font, step=.028):
    cu = bpy.data.curves.new("g", "FONT"); cu.body, cu.font, cu.size = ch, font, 1.; o = bpy.data.objects.new("g", cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); c2 = o.evaluated_get(dg).to_curve(dg); out = []
    for sp in c2.splines:
        B = sp.bezier_points; pts = []
        for i in range(len(B)):
            a, b = B[i], B[(i + 1) % len(B)]; p0, p1, p2, p3 = (np.array(v[:2]) for v in (a.co, a.handle_right, b.handle_left, b.co)); L = np.linalg.norm(p3 - p0); u = (p3 - p0) / max(L, 1e-9); cr = lambda q: abs(u[0] * q[1] - u[1] * q[0]); dev = max(cr(p1 - p0), cr(p2 - p0)) if L > 1e-6 else 0; n = 1 if dev < 1e-5 else max(4, int(math.ceil(L * 1.1 / step)))
            for t in np.arange(n) / n: pts.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3)
        pts = np.array(pts); out.append(pts[np.linalg.norm(pts - np.roll(pts, 1, 0), axis=1) > 1e-6])
    bpy.data.objects.remove(o); return out
def dedans(q, P):
    c = False
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if (y0 > q[1]) != (y1 > q[1]) and q[0] < (x1 - x0) * (q[1] - y0) / (y1 - y0) + x0: c = not c
    return c
def formes(polys):
    """regroupe des contours en pièces : un contour extérieur (sens direct) et ses trous (sens inverse)"""
    polys = sorted(polys, key=lambda p: -abs(aire2(p))); ext = []
    for p in polys:
        mere = next((e for e in ext if dedans(p.mean(0) if dedans(p.mean(0), p) else p[0], e[0]) and all(dedans(q, e[0]) for q in p[::max(1, len(p) // 8)])), None)
        if mere is None: ext.append([p if aire2(p) > 0 else p[::-1], []])
        else: mere[1].append(p if aire2(p) < 0 else p[::-1])
    return ext
_CAP = {}
def police(chemin):
    f = bpy.data.fonts.load(chemin, check_existing=True)
    if f.name not in _CAP: p = np.concatenate(contours("H", f, .05)); _CAP[f.name] = p[:, 1].max() - p[:, 1].min()
    return f
def ligne(txt, chemin, cap, air=.36, mot=.52, prof=.22):
    """capitales de hauteur cap (m) → pièces [(contour, [trous])] centrées en (0, 0), largeur"""
    font = police(chemin); k = cap / _CAP[font.name]; h = (np.arange(60) + .5) / 60 * cap; X, G, x = [], [], 0.; prec = None; side = None
    for ch in txt:
        if ch == " ": prec = "mot"; continue
        g = [p * k for p in contours(ch, font)]; lo, hi = np.full(60, 9.), np.full(60, -9.); A = np.concatenate(g); a0, a1 = A[:, 0].min(), A[:, 0].max()
        for P in g:
            for (x0, z0), (x1, z1) in zip(P, np.roll(P, -1, 0)): q = (z0 > h) != (z1 > h); xx = np.where(q, x0 + (x1 - x0) * (h - z0) / ((z1 - z0) or 1e-12), np.nan); lo = np.fmin(lo, xx); hi = np.fmax(hi, xx)
        if G:
            f0, f1 = side; ga = np.minimum(f1 - f0, prof * cap); gb = np.minimum(np.where(lo > 8, prof * cap, lo - a0), prof * cap); v = np.minimum(ga + gb, prof * cap * 1.35); gap = max(air * cap - v.mean(), .07 * cap)
            if prec == "mot": gap = max(gap, 0) + mot * cap
            x += gap
        prec = None; X.append(x - a0); G.append(g); x += a1 - a0; side = (np.where(hi < -8, a0, hi), a1)
    W = x; out = []
    for g, dx in zip(G, X): out += [(o + np.array([dx - W / 2, -cap / 2]), [q + np.array([dx - W / 2, -cap / 2]) for q in t]) for o, t in formes(g)]
    return out, W
def plaque_gravee(nom, l, h, ep, txt, chemin, cap, mats, air=.36, prof=.0008, bis=.0012, coin=.002, vis=(), rvis=.003, dz=0., dx=0., trous=(), graine=1, bisl=.00020):
    """plaque de métal gravée. mats : [métal, fond des lettres, vis, noir, chanfrein]. vis : [(x, z)…]. trous : contours directs percés de part en part (vus noirs). Dos en y = 0, face en y = -ep. → (objet, largeur du texte)"""
    r = np.random.default_rng(graine); s = Solide(); y1 = -ep; pc = []; W = 0.
    if txt:
        P, W = ligne(txt, chemin, cap, air)
        for o, t in P: pc += s.grave(o + [dx, dz], [q + [dx, dz] for q in t], y1, prof, 0, 1, bisl)
    for x, z in vis: pc += s.grave(cercle(rvis + .0003, 30, x, z), [], y1, .0013, 0, 3, .00025); s.vis(x, z, rvis, y1, 2, 3, r.uniform(0, math.pi), rvis * .16)
    for c in trous: pc += s.grave(c, [], y1, ep * .96, 0, 3, .0004)
    s.bloc(rect(l, h, coin), 0., y1, bis, 0, 4, True, pc, nu=4); return s.objet(nom, mats), W


# ------------------------------------------------------------------ tiges, fenêtre vue dans les reflets
def tige(nom, P, r, mat, parent=None, n=20):
    """tige ronde de rayon r (nombre ou liste) le long des points P, en mm"""
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); a = np.cross(d, [0, 1., .13]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); q = np.arange(n) * TAU / n; r = np.broadcast_to(r, len(P)); N = a[:, None] * np.cos(q)[None, :, None] + b[:, None] * np.sin(q)[None, :, None]; V = P[:, None] + N * r[:, None, None]; o = npmesh(nom, V.reshape(-1, 3) * 1e-3, grille(len(P), n), mat, N.reshape(-1, 3)); o.parent = parent; return o
def reflet_seul(o):
    """l'objet ne se voit que dans les reflets : il n'éclaire pas, ne cache rien, ne fait pas de bruit"""
    for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"): setattr(o, "visible_" + k, False)
    return o
def fenetre(nom, coul, force, l, h, nx, ny, mt=.045, flou=.02):
    """fenêtre à petits bois, vue seulement dans les reflets → (objet, prise de force à animer)"""
    m, out = nu(nom); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Generated"]}).outputs; v = None
    for i, n in ((0, nx), (1, ny)):
        g = math_(m, "ABSOLUTE", math_(m, "SUBTRACT", math_(m, "FRACT", math_(m, "MULTIPLY", q[i], n)), .5)); g = math_(m, "SUBTRACT", 1., remap(m, g, .5 - mt * n * .5 - flou * n, .5 - mt * n * .5 + flou * n * .2)); v = g if v is None else math_(m, "MULTIPLY", v, g)
    e = N_(m, "ShaderNodeEmission", {0: coul, 1: force}); prise = N_(m, "ShaderNodeValue"); prise.outputs[0].default_value = force; m.node_tree.links.new(math_(m, "MULTIPLY", v, prise.outputs[0]), e.inputs[1]); m.node_tree.links.new(e.outputs[0], out); m.cycles.emission_sampling = "NONE"
    return reflet_seul(mesh(nom, [(-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), (-l / 2, h / 2, 0)], [(0, 1, 2, 3)], m)), prise.outputs[0]
def viser(o, p, c): o.location = p; o.rotation_euler = (Vector(c) - Vector(p)).to_track_quat("Z", "Y").to_euler()


# ------------------------------------------------------------------ bois
class Bois:
    """planches et tasseaux aux arêtes adoucies, réunis en un seul maillage. UV « uv » en mètres, u le long du fil, chaque pièce prise ailleurs dans la planche ; attributs « bord » (arêtes polies par les mains), « bout » (bois de bout), « al » (hasard par pièce)"""
    def __init__(s, graine=1): s.V, s.N, s.U, s.F, s.B, s.E, s.A, s.n, s.g = [], [], [], [], [], [], [], 0, np.random.default_rng(graine)
    def piece(s, t, c, fil=0, r=.0012, k=2, M=None):
        """t : taille (x, y, z) ; c : centre ; fil : axe du fil du bois (0 x, 1 y, 2 z) ; r : arrondi des arêtes ; M : matrice appliquée avant le déplacement"""
        h = np.array(t, float) / 2; r = min(r, .95 * h.min()); al = s.g.random(); d = s.g.uniform(0, 7, 2); th = np.tan(np.linspace(0, math.pi / 4, k + 1)); w = np.r_[-th[::-1], th]; q = 2 * k + 2; M = np.eye(3) if M is None else np.array(M)[:3, :3]
        for a in range(3):
            i, j = ((1, 2), (2, 0), (0, 1))[a]; bi, bj = np.r_[[r - h[i]] * (k + 1), [h[i] - r] * (k + 1)], np.r_[[r - h[j]] * (k + 1), [h[j] - r] * (k + 1)]
            for sg in (-1, 1):
                W = np.zeros((q, q, 3)); W[..., a] = sg; W[..., i] = w[:, None]; W[..., j] = w[None]; N = W / np.linalg.norm(W, axis=-1, keepdims=True); P = np.zeros_like(W); P[..., a] = sg * (h[a] - r); P[..., i] = bi[:, None]; P[..., j] = bj[None]; P = P + r * N
                g = np.arange(q - 1); f = (g[:, None] * q + g).ravel(); f = np.stack([f, f + q, f + q + 1, f + 1], 1) + s.n; s.F.append(f if sg > 0 else f[:, ::-1]); o = 3 - a - fil if a != fil else j
                U = np.stack([P[..., fil if a != fil else i] + d[0], P[..., o] + d[1] + a * .37 + (sg > 0) * .19], -1); s.V.append((P.reshape(-1, 3) @ M.T) + c); s.N.append(N.reshape(-1, 3) @ M.T); s.U.append(U.reshape(-1, 2)); s.B.append(np.clip((1 - np.abs(N).max(-1)) / .29, 0, 1).ravel()); s.E.append(np.full(q * q, float(a == fil))); s.A.append(np.full(q * q, al)); s.n += q * q
    def objet(s, nom, mat): o = npmesh(nom, np.concatenate(s.V), np.concatenate(s.F), mat, np.concatenate(s.N), np.concatenate(s.U)); attribut(o, "bord", np.concatenate(s.B)); attribut(o, "bout", np.concatenate(s.E)); attribut(o, "al", np.concatenate(s.A)); return o
PLACAGES = {"okoume_veneer": (.647, .375, .229), "smoked_walnut_veneer": (.502, .328, .211), "black_walnut_veneer_01": (.419, .304, .214), "cherry_veneer": (.753, .441, .234)}      # couleur moyenne des photos (linéaire)
def bois_(nom, aid="okoume_veneer", taille=1.0, teinte=(.62, .43, .30), r=(.10, .75), vernis=.35, usure=.5, relief=.8, sale=.45, ecart=.22, veine=1.):
    """bois verni et servi : photo de placage aux vraies dimensions (UV en mètres), chaque planche un peu différente (ecart), arêtes éclaircies par les mains (usure), crasse douce (sale), pores marqués. veine > 1 : dessin du bois plus marqué, comme sous un vieux vernis ; teinte est alors la couleur moyenne voulue"""
    m = material(nom, teinte, .45, 0., Coat_Weight=vernis, Coat_Roughness=.20, Specular_IOR_Level=.4); F = tex_files(aid); uv = uvco(m); q = etire(m, uv, (1 / taille,) * 3); c = image(m, F["diff"], q, False)
    if veine != 1.: c = N_(m, "ShaderNodeVectorMath", {0: N_(m, "ShaderNodeGamma", {0: c, 1: veine}).outputs[0], 1: tuple(a / b ** veine for a, b in zip(teinte, PLACAGES[aid]))}, operation="MULTIPLY").outputs[0]
    else: c = mixc(m, 1., c, teinte, "MULTIPLY")
    al, bo, bt = attr(m, "al"), attr(m, "bord"), attr(m, "bout")
    v = math_(m, "ADD", 1 - ecart / 2, math_(m, "MULTIPLY", al, ecart)); t1 = N_(m, "ShaderNodeCombineColor", {0: v, 1: math_(m, "POWER", v, 1.25), 2: math_(m, "POWER", v, 1.5)}).outputs[0]; c = mixc(m, 1., c, t1, "MULTIPLY"); po = monde_(m); g = noise(m, po, 9, 5, .6); g2 = noise(m, po, 70, 4, .6)
    c = mixc(m, math_(m, "MULTIPLY", remap(m, g, .42, .72), sale), c, tuple(.42 * x for x in teinte)); c = mixc(m, math_(m, "MULTIPLY", bt, .45), c, tuple(.30 * x for x in teinte)); c = mixc(m, math_(m, "MULTIPLY", math_(m, "MULTIPLY", bo, remap(m, g2, .34, .62)), usure), c, tuple(min(1., 1.55 * x) for x in teinte)); wire(m, c, "Base Color")
    ro = math_(m, "MULTIPLY_ADD", image(m, F["rough"], q), r[1], r[0]); ro = math_(m, "ADD", ro, math_(m, "MULTIPLY_ADD", g2, .16, -.08), clamp_=True); wire(m, ro, "Roughness"); wire(m, math_(m, "ADD", remap(m, g2, .3, .7, .12, .30), 0.), "Coat Roughness")
    nm = N_(m, "ShaderNodeNormalMap", {"Strength": relief, "Color": image(m, F["nor"], q)}, uv_map="uv").outputs[0]; n = bump(m, noise(m, uv, 1., 3, .55, scl=(26, 620, 1)), .00007 * relief, .7, nm); wire(m, bump(m, g2, .00005, .5, n), "Normal"); wire(m, bump(m, noise(m, po, 34, 3), .00006, .6), "Coat Normal"); return m


# ------------------------------------------------------------------ tissu
def affine(V, k, axe=0):
    """grille k fois plus fine, lissée (Catmull-Rom)"""
    if k <= 1: return V
    V = np.moveaxis(np.asarray(V, float), axe, 0); n = len(V); t = np.linspace(0, n - 1, (n - 1) * k + 1); i = np.clip(t.astype(int), 0, n - 2); h = (t - i).reshape(-1, *[1] * (V.ndim - 1)); P = np.concatenate([2 * V[:1] - V[1:2], V, 2 * V[-1:] - V[-2:-1]]); a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return np.moveaxis(.5 * (2 * b + (c - a) * h + (2 * a - 5 * b + 4 * c - d) * h ** 2 + (3 * b - a - 3 * c + d) * h ** 3), 0, axe)
def normales(V): N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)); return N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)
class Toile:
    """morceaux d'une bande de tissu de largeur LR (grilles de points, rangs le long de la bande), réunis en un maillage : deux faces et la tranche ; UV « uv » : u = longueur / largeur, v = 0 à 1 d'un bord à l'autre"""
    def __init__(s, LR, ep=.00030, graine=1): s.LR, s.ep, s.V, s.N, s.U, s.F, s.n, s.g = LR, ep, [], [], [], [], 0, np.random.default_rng(graine)
    def pan(s, V, u0=0., v0=0., v1=1., fin=(2, 2), dechire=.0):
        """dechire : amplitude (m) des bords irréguliers"""
        V = affine(affine(np.asarray(V, float), fin[0], 0), fin[1], 1); n, m = V.shape[:2]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2).mean(1))]
        if dechire: x = np.linspace(-1, 1, m); L = V[:, -1] - V[:, 0]; L /= np.maximum(np.linalg.norm(L, axis=1, keepdims=True), 1e-9); p = s.g.uniform(0, 6.3, 4); e0, e1 = (np.sin(d * 900 + p[k]) * np.sin(d * 2300 + p[k + 1]) + 1.2 * np.sin(d * 310 + p[k]) for k in (0, 2)); V = V + L[:, None] * (dechire * (e1[:, None] * np.clip(x, 0, 1) ** 4 - e0[:, None] * np.clip(-x, 0, 1) ** 4))[..., None]
        N = normales(V); e = s.ep / 2; T = np.concatenate([V + N * e, (V - N * e)[:, ::-1], (V + N * e)[:, :1]], 1); NT = np.concatenate([N, -N[:, ::-1], N[:, :1]], 1); U = np.stack(np.broadcast_arrays(u0 + d[:, None] / s.LR, np.linspace(v0, v1, m)[None]), -1); UT = np.concatenate([U, U[:, ::-1], U[:, :1]], 1); w = 2 * m + 1; i, j = np.meshgrid(np.arange(n - 1), np.arange(w - 1), indexing="ij"); a = (i * w + j).ravel() + s.n
        s.F.append(np.stack([a, a + 1, a + w + 1, a + w], 1)); s.V.append(T.reshape(-1, 3)); s.N.append(NT.reshape(-1, 3)); s.U.append(UT.reshape(-1, 2)); s.n += n * w; return V
    def maille(s, nom): o = npmesh(nom, np.concatenate(s.V), np.concatenate(s.F), None, np.concatenate(s.N), np.concatenate(s.U)); me = o.data; bpy.data.objects.remove(o); return me
def tissu_(nom, chemin, rep=2., trame=46., doux=.24, clair=1.):
    """coton imprimé, un peu translucide, trame visible de près. chemin : image dont la hauteur est la largeur de la bande et la longueur vaut rep largeurs ; trame : fils par largeur / 2 pi"""
    m = material(nom, (.5, .5, .5), .88, 0., Sheen_Weight=.20, Sheen_Roughness=.5, Specular_IOR_Level=.16); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); uv = uvco(m); c = image(m, chemin, etire(m, uv, (1 / rep, 1, 1)), False); q = N_(m, "ShaderNodeSeparateXYZ", {0: uv}).outputs; t = math_(m, "MULTIPLY", math_(m, "SINE", math_(m, "MULTIPLY", q[0], trame * TAU)), math_(m, "SINE", math_(m, "MULTIPLY", q[1], trame * TAU))); g = noise(m, uv, 7, 4, .6)
    v = math_(m, "ADD", math_(m, "MULTIPLY_ADD", g, .34, .80 * clair), math_(m, "MULTIPLY", t, .05)); c = mixc(m, 1., c, N_(m, "ShaderNodeCombineColor", {0: v, 1: v, 2: v}).outputs[0], "MULTIPLY"); wire(m, c, "Base Color"); wire(m, bump(m, math_(m, "ADD", math_(m, "MULTIPLY", t, .00004), math_(m, "MULTIPLY", g, .0007)), 1., .8), "Normal")
    tl = N_(m, "ShaderNodeBsdfTranslucent", {0: c}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: doux, 1: principled(m).outputs[0], 2: tl}).outputs[0], out.inputs["Surface"]); return m
