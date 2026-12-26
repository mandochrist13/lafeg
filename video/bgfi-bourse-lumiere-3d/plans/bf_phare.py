"""Le phare du film (A06 et autres plans) : tour de béton blanc d'aujourd'hui, optique tournante à huit panneaux, et la maison du phare qui porte le nom BGFIBourse.
Repère : x = est (la terre), y = nord, z = hauteur au-dessus de l'eau. Le pied de la tour est en (x, y), le feu à K.H_FEU au-dessus de l'eau (34 m).

    P = phare((0, 0), pied=3.0, res="haut", temps=lambda f: K.temps("a06", f), images=132)     # res : haut (visible en grand) | moyen (à plus de 150 m) | loin (à plus de 500 m ou vu du ciel)
    M = maison((x, y, z), res="haut")                                                            # façade au sud (vers -y), coin gauche de la façade en (x, y, z) ; M["corniche"], M["ligne"] : lampes des deux rangs
Chaque fonction rend un dictionnaire (objets, lampes, positions) ; les lampes ont visible_glossy = False : leur reflet sur l'eau se fait en finition (bf_reflets.py)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
import bmesh
import bf_commun as K
f4 = np.float32
# ---------------------------------------------------------------- petites fonctions
def noeud(nt, typ, entrees=None, **props):
    n = nt.nodes.new(typ)
    for k, v in props.items(): setattr(n, k, v)
    for k, v in (entrees or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def M_(nt, op, a, b=0.0, c=0.0, borne=False): return noeud(nt, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=borne).outputs[0]
def pas_(nt, x, a, b): return noeud(nt, "ShaderNodeMapRange", {"Value": x, "From Min": a, "From Max": b}, interpolation_type="SMOOTHSTEP").outputs[0]
def fois(nt, c, k):
    """couleur c multipliée par une valeur ou une couleur"""
    m = noeud(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); m.inputs[0].default_value = 1; m.clamp_result = False
    for i, v in ((6, c), (7, k)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, m.inputs[i])
        else: m.inputs[i].default_value = (*v, 1) if hasattr(v, "__len__") else (v, v, v, 1)
    return m.outputs[2]
def melange(nt, k, a, b):
    m = noeud(nt, "ShaderNodeMix", data_type="RGBA"); nt.links.new(k, m.inputs[0])
    for i, v in ((6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, m.inputs[i])
        else: m.inputs[i].default_value = (*v, 1)
    return m.outputs[2]
def bruit(nt, v, ech, det=4.0, rug=.55, dim="3D"): return noeud(nt, "ShaderNodeTexNoise", {"Vector": v, "Scale": ech, "Detail": det, "Roughness": rug}, noise_dimensions=dim).outputs[0]
def lisse(o, angle=32):
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(angle)); return o
def revol(nom, prof, mat, n=96, angle=32, ferme=False):
    """solide de révolution autour de z ; prof : [(rayon, z), …] de bas en haut"""
    a = np.arange(n) * math.tau / n; V = np.concatenate([np.c_[r * np.cos(a), r * np.sin(a), np.full(n, z)] for r, z in prof]); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    if ferme: F += [tuple(range((len(prof) - 1) * n, len(prof) * n))]
    return lisse(mesh(nom, V, F, mat), angle)
def tubes(nom, S, mat, n=6):
    """S : [(a, b, rayon), …] ; un seul maillage de barres rondes"""
    V, F = [], []
    for a, b, r in S:
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= max(np.linalg.norm(d), 1e-9); u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (1.0, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); t = np.arange(n) * math.tau / n; o = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v; k = len(V) * 2 * n
        V.append(np.concatenate([a + o * r, b + o * r])); F += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)] + [tuple(k + i for i in range(n))[::-1], tuple(k + n + i for i in range(n))]
    return lisse(mesh(nom, np.concatenate(V), F, mat), 50)
def lampe(typ, loc, watts, coul, nom, rayon=.05, vers=None, cone=120, fondu=1.0):
    l = bpy.data.lights.new(nom, typ); l.energy, l.color, l.shadow_soft_size = watts, tuple(coul), rayon; o = link(bpy.data.objects.new(nom, l)); o.location = loc; o.visible_glossy = False
    if typ == "SPOT": l.spot_size, l.spot_blend = math.radians(cone), fondu
    if vers is not None: o.rotation_euler = (Vector(vers) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def emis(nom, c, e):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); q = noeud(t, "ShaderNodeEmission", {0: (*c, 1), 1: e}); t.links.new(q.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m
def vitre(nom="vitre", teinte=(.93, .97, .97), reflet=.10):
    """vitre sans réfraction : peu chère, elle laisse passer la lumière et reflète un peu, plus de biais"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); fr = noeud(t, "ShaderNodeFresnel", {0: 1.5}); k = M_(t, "MULTIPLY_ADD", fr.outputs[0], 1.0, reflet * .4, True); a, b = noeud(t, "ShaderNodeBsdfTransparent", {0: (*teinte, 1)}), noeud(t, "ShaderNodeBsdfGlossy", {0: (1, 1, 1, 1), 1: .03}); x = t.nodes.new("ShaderNodeMixShader"); t.links.new(k, x.inputs[0]); t.links.new(a.outputs[0], x.inputs[1]); t.links.new(b.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m
_m = {}
def mat(cle):
    """matières partagées, créées une seule fois par scène"""
    if cle in _m and _m[cle].name in bpy.data.materials: return _m[cle]
    _m[cle] = {"tour": _tour, "beton": _beton, "panneau": _panneau, "lettres": _lettres, "quai": _quai, "sombre": lambda: material("alu_sombre", (.030, .034, .040), .42, .8), "laque": lambda: material("laque_blanche", (.72, .73, .72), .35, 0, Coat_Weight=.25), "bleu": lambda: material("laque_bleue", tuple(.8 * c for c in K.BLEU_LOGO), .32, 0, Coat_Weight=.4), "laiton": lambda: material("laiton", (.70, .50, .22), .28, 1.0), "vitre": vitre, "roche": _roche, "terre": lambda: material("terre", (.055, .060, .040), .95), "inox": lambda: material("inox", (.62, .63, .64), .30, 1.0)}[cle](); return _m[cle]
# ---------------------------------------------------------------- matières
def _tour():
    """béton blanc peint : levées de coffrage de 2,4 m, joints, coulures sous la galerie, pied un peu verdi. Coordonnées de l'objet, origine au pied, z en mètres"""
    m = material("beton_tour", (.7, .7, .68), .74, 0, Specular_IOR_Level=.35); t = m.node_tree; p = principled(m); o = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; s = noeud(t, "ShaderNodeSeparateXYZ", {0: o}); x, y, z = s.outputs; a = M_(t, "ARCTAN2", y, x)
    lv = M_(t, "FLOOR", M_(t, "DIVIDE", z, 2.4)); w = noeud(t, "ShaderNodeTexWhiteNoise", {"W": lv}, noise_dimensions="1D").outputs["Value"]; col = fois(t, (.735, .738, .72), M_(t, "MULTIPLY_ADD", w, .085, .945))
    fr = M_(t, "FRACT", M_(t, "DIVIDE", z, 2.4)); d = M_(t, "MULTIPLY", M_(t, "MINIMUM", fr, M_(t, "SUBTRACT", 1.0, fr)), 2.4); jh = pas_(t, d, .012, .055)
    fa = M_(t, "FRACT", M_(t, "MULTIPLY_ADD", a, 14 / math.tau, M_(t, "MULTIPLY", lv, .5))); jv = pas_(t, M_(t, "MINIMUM", fa, M_(t, "SUBTRACT", 1.0, fa)), .004, .016); col = fois(t, col, M_(t, "MULTIPLY_ADD", jh, .20, .80)); col = fois(t, col, M_(t, "MULTIPLY_ADD", jv, .09, .91))
    g = bruit(t, o, .33, 6.0, .62); col = fois(t, col, M_(t, "MULTIPLY_ADD", g, .30, .86))
    c = noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", a, 15.0), 1: M_(t, "MULTIPLY", z, .20)}).outputs[0]; co = pas_(t, bruit(t, c, 1.0, 3.0, .6), .50, .74); H = K.H_FEU - 3.0; haut = pas_(t, z, H - 14.0, H - 4.0); col = melange(t, M_(t, "MULTIPLY", M_(t, "MULTIPLY", co, haut), .42), col, (.26, .235, .20))
    pied = M_(t, "SUBTRACT", 1.0, pas_(t, M_(t, "MULTIPLY_ADD", bruit(t, o, .9, 4.0), 2.6, z), 1.6, 4.4)); col = melange(t, M_(t, "MULTIPLY", pied, .45), col, (.16, .18, .13)); t.links.new(col, p.inputs["Base Color"])
    h = M_(t, "ADD", M_(t, "MULTIPLY", jh, .012), M_(t, "MULTIPLY", bruit(t, o, 5.0, 5.0), .010)); t.links.new(noeud(t, "ShaderNodeBump", {"Height": h, "Strength": .8, "Distance": 1.0}).outputs[0], p.inputs["Normal"]); return m
def _beton(nom="beton_clair", teinte=(.92, .91, .88), planches=.20):
    """béton clair coulé dans des planches horizontales ; coordonnées du monde (mètres), pour que les blocs voisins se raccordent"""
    m = pbr(nom, "concrete_slab_wall", 5.0, normal=.55, rough=(.10, .85), tint=teinte, blend=.2); t = m.node_tree; p = principled(m); geo = noeud(t, "ShaderNodeNewGeometry").outputs["Position"]
    for n in t.nodes:
        if n.type == "MAPPING": t.links.new(geo, n.inputs[0])
    s = noeud(t, "ShaderNodeSeparateXYZ", {0: geo}); z = s.outputs[2]; u = M_(t, "DIVIDE", z, planches); fr = M_(t, "FRACT", u); pl = M_(t, "FLOOR", u); j = pas_(t, M_(t, "MINIMUM", fr, M_(t, "SUBTRACT", 1.0, fr)), .02, .13)
    w = noeud(t, "ShaderNodeTexWhiteNoise", {"W": pl}, noise_dimensions="1D").outputs["Value"]; old = p.inputs["Base Color"].links[0].from_socket; c = fois(t, old, M_(t, "MULTIPLY_ADD", w, .16, .92)); c = fois(t, c, M_(t, "MULTIPLY_ADD", j, .16, .84))
    v = noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", s.outputs[0], 1.6), 1: M_(t, "MULTIPLY", s.outputs[1], 1.6), 2: M_(t, "MULTIPLY", z, .16)}).outputs[0]; c = fois(t, c, M_(t, "MULTIPLY_ADD", pas_(t, bruit(t, v, 1.0, 5.0, .6), .42, .72), -.24, 1.02)); t.links.new(c, p.inputs["Base Color"])
    n0 = p.inputs["Normal"].links[0].from_socket; b = noeud(t, "ShaderNodeBump", {"Height": M_(t, "ADD", j, M_(t, "MULTIPLY", w, .6)), "Strength": .7, "Distance": .008, "Normal": n0}); t.links.new(b.outputs[0], p.inputs["Normal"]); return m
def _panneau():
    """fond sombre derrière les lettres : béton teinté bleu nuit, grands panneaux de 3,26 m, joints creux"""
    m = material("panneau_nuit", (.040, .056, .078), .62, 0, Specular_IOR_Level=.35); t = m.node_tree; p = principled(m); geo = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; s = noeud(t, "ShaderNodeSeparateXYZ", {0: geo}); u = M_(t, "DIVIDE", s.outputs[0], 3.26); fr = M_(t, "FRACT", u); j = pas_(t, M_(t, "MINIMUM", fr, M_(t, "SUBTRACT", 1.0, fr)), .002, .007)
    w = noeud(t, "ShaderNodeTexWhiteNoise", {"W": M_(t, "FLOOR", u)}, noise_dimensions="1D").outputs["Value"]; c = fois(t, (.043, .060, .083), M_(t, "MULTIPLY_ADD", w, .22, .89)); c = fois(t, c, M_(t, "MULTIPLY_ADD", bruit(t, geo, .8, 6.0, .6), .75, .62)); v = noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", s.outputs[0], 3.4), 2: M_(t, "MULTIPLY", s.outputs[2], .22)}).outputs[0]
    c = fois(t, c, M_(t, "MULTIPLY_ADD", pas_(t, bruit(t, v, 1.0, 4.0, .6), .45, .75), .40, .92)); c = fois(t, c, M_(t, "MULTIPLY_ADD", j, .6, .4)); lu = M_(t, "DIVIDE", s.outputs[0], .272); lf = M_(t, "FRACT", lu); lj = pas_(t, M_(t, "MINIMUM", lf, M_(t, "SUBTRACT", 1.0, lf)), .02, .16); lw = noeud(t, "ShaderNodeTexWhiteNoise", {"W": M_(t, "FLOOR", lu)}, noise_dimensions="1D").outputs["Value"]; c = fois(t, c, M_(t, "MULTIPLY_ADD", lj, .42, .58)); c = fois(t, c, M_(t, "MULTIPLY_ADD", lw, .34, .83)); t.links.new(c, p.inputs["Base Color"]); t.links.new(noeud(t, "ShaderNodeBump", {"Height": M_(t, "ADD", M_(t, "MULTIPLY", M_(t, "MULTIPLY_ADD", lj, .02, M_(t, "MULTIPLY", j, .01)), 1.0), M_(t, "MULTIPLY", bruit(t, geo, 9.0, 5.0), .006)), "Strength": .8, "Distance": 1.0}).outputs[0], p.inputs["Normal"]); return m
def _lettres():
    """métal clair satiné : prend la lumière rasante des lampes sans virer au miroir"""
    m = material("metal_lettres", (.86, .855, .835), .40, .35, Specular_IOR_Level=.5); t = m.node_tree; p = principled(m); o = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; b = bruit(t, o, 2.2, 5.0, .6); t.links.new(M_(t, "MULTIPLY_ADD", b, .22, .30), p.inputs["Roughness"]); t.links.new(fois(t, (.86, .855, .835), M_(t, "MULTIPLY_ADD", b, .18, .88)), p.inputs["Base Color"]); return m
def _quai():
    """béton de quai usé, bande sombre et mouillée près de l'eau"""
    m = pbr("beton_quai", "concrete_slab_wall", 3.6, normal=.8, rough=(.05, .9), tint=(.52, .52, .50), blend=.25, rot=.7); t = m.node_tree; p = principled(m); geo = noeud(t, "ShaderNodeNewGeometry").outputs["Position"]
    for n in t.nodes:
        if n.type == "MAPPING": t.links.new(geo, n.inputs[0])
    _mouille(t, p, geo, .62); return m
def rocs(nom, pts, tailles, graine=1, zh=.55):
    """enrochement en vrais rochers numérisés (Poly Haven, CC0 ; lib/bf_a06/rocs.blend, préparés par bf_a06_prep.py) ; tailles : rayon moyen (m)"""
    O = list(append(os.path.join(K.RACINE, "lib", "bf_a06", "rocs.blend"), None).values()); rng = np.random.default_rng(graine); N = len(pts); assert len(O) == 6, "rochers manquants"
    for o in O:
        m = o.data.materials[0]; t = m.node_tree; p = principled(m); c = p.inputs["Base Color"].links[0].from_socket; oi = noeud(t, "ShaderNodeObjectInfo").outputs["Random"]; h = noeud(t, "ShaderNodeHueSaturation", {"Saturation": .40, "Value": 1.12, "Color": c}).outputs[0]; t.links.new(fois(t, fois(t, h, (.94, 1.0, 1.04)), M_(t, "MULTIPLY_ADD", oi, .60, .55)), p.inputs["Base Color"]); _mouille(t, p, noeud(t, "ShaderNodeNewGeometry").outputs["Position"], zh)
    R = rng.uniform(-.6, .6, (N, 3)); R[:, 2] = rng.uniform(0, 6.28, N); return scatter(nom, O, np.asarray(pts, float), R, np.asarray(tailles)[:, None] * rng.uniform(.85, 1.18, (N, 3)), rng.integers(0, len(O), N))
def _mouille(t, p, geo, zh):
    """assombrit et lisse la matière sous l'altitude zh (marée, embruns), limite irrégulière"""
    z = noeud(t, "ShaderNodeSeparateXYZ", {0: geo}).outputs[2]; k = M_(t, "SUBTRACT", 1.0, pas_(t, M_(t, "MULTIPLY_ADD", bruit(t, geo, 1.3, 4.0), -.55, M_(t, "ADD", z, .27)), zh - .22, zh + .10)); c = p.inputs["Base Color"].links[0].from_socket; t.links.new(melange(t, k, c, fois(t, c, (.20, .22, .17))), p.inputs["Base Color"])
    r = p.inputs["Roughness"].links[0].from_socket if p.inputs["Roughness"].links else p.inputs["Roughness"].default_value; q = noeud(t, "ShaderNodeMix", data_type="FLOAT"); t.links.new(k, q.inputs[0]); t.links.new(r, q.inputs[2]) if isinstance(r, bpy.types.NodeSocket) else setattr(q.inputs[2], "default_value", r); q.inputs[3].default_value = .24; t.links.new(q.outputs[0], p.inputs["Roughness"])
def _roche():
    m = pbr("roche", "worn_rock_natural_01", 1.9, normal=.9, rough=(.0, .95), tint=(.62, .60, .57), blend=.3); t = m.node_tree; p = principled(m); oi = noeud(t, "ShaderNodeObjectInfo").outputs["Random"]; c = p.inputs["Base Color"].links[0].from_socket; t.links.new(fois(t, c, M_(t, "MULTIPLY_ADD", oi, .7, .60)), p.inputs["Base Color"]); _mouille(t, p, noeud(t, "ShaderNodeNewGeometry").outputs["Position"], .55); return m
# ---------------------------------------------------------------- la tour
def _optique(nom, c, r=.62, petit=False, n=48):
    """un panneau de Fresnel : œil bombé et anneaux à redents, dans un cadre de laiton ; axe optique +Y, centré en (0, d, 0)"""
    k = K_PETIT if petit else 1.0; R = r * k; d = .74; pr = [(0.0, .075)] + [(R * .30 * s, .075 * (1 - s * s) + .012) for s in (.3, .55, .78, 1.0)]
    for i in range(6): a, b = R * (.30 + .70 * i / 6) + .004, R * (.30 + .70 * (i + 1) / 6); pr += [(a, .012), (a + .002, .058 - .003 * i), (b, .014)]
    pr += [(R, 0.0), (0.0, 0.0)]; o = revol(nom, [(max(q, 1e-4), z) for q, z in pr], c["verre"], n, 20); q = revol(nom + "_cadre", [(R, -.02), (R + .05, -.02), (R + .05, .07), (R, .07), (R, -.02)], c["laiton"], n, 30)
    for x in (o, q): x.data.transform(Matrix.Translation((0, d, 0)) @ Matrix.Rotation(math.radians(-90), 4, "X"))
    return [o, q]
K_PETIT = .66
def _verre_optique():
    m = bpy.data.materials.new("verre_optique"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); lw = noeud(t, "ShaderNodeLayerWeight", {0: .35}); a = noeud(t, "ShaderNodeBsdfTransparent", {0: (.86, .94, .93, 1)}); b = noeud(t, "ShaderNodeBsdfGlossy", {0: (1, 1, 1, 1), 1: .06}); e = noeud(t, "ShaderNodeEmission", {0: (*K.BLANC, 1), 1: .9}); x = noeud(t, "ShaderNodeMixShader", {0: .55, 1: a.outputs[0], 2: b.outputs[0]}); t.links.new(M_(t, "MULTIPLY_ADD", lw.outputs[1], .7, .12), x.inputs[0]); y = noeud(t, "ShaderNodeAddShader", {0: x.outputs[0], 1: e.outputs[0]}); t.links.new(y.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m
def profil(z0, zg, r0, r1, n=34):
    """rayon de la tour : pied évasé puis fût presque droit"""
    return [(r1 + (r0 - r1) * (.42 * (1 - u) + .58 * (1 - u) ** 3.2), z0 + (zg - z0) * u) for u in np.linspace(0, 1, n)]
def phare(loc=K.PHARE, pied=3.0, res="haut", temps=None, images=0, feu=60000., fut=0., fenetres=True, cap_porte=math.radians(205)):
    """loc : pied (x, y) ; pied : altitude du sol au pied de la tour ; feu : puissance (W) de la lumière qui sort dans toutes les directions (éclaire galerie, toits, arbres) ; cap_porte : direction de la porte (0 = nord, vers l'est).
    temps, images : pour faire tourner l'optique (une clé par image, K.angle). Rend dict(racine, optique, feu, F=(x, y, 34))"""
    H = K.H_FEU; r = bpy.data.objects.new("phare", None); link(r); r.location = (loc[0], loc[1], 0); O = []; n = {"haut": 128, "moyen": 48, "loin": 20}[res]; zg = H - 3.35
    P = profil(pied - 1.2, zg - 1.25, 3.75, 2.05, 34 if res == "haut" else 10)
    # fût et encorbellement (origine au pied pour la matière : on décale ensuite)
    corps = revol("tour", [(a, z - pied) for a, z in P] + [(2.05 + .16, zg - 1.18 - pied), (2.05 + .16, zg - 1.02 - pied), (2.30, zg - .96 - pied), (3.02, zg - .30 - pied), (3.10, zg - .22 - pied)], mat("tour"), n, 30); corps.location.z = pied; O.append(corps)
    O.append(revol("galerie", [(0.01, zg - .22), (3.30, zg - .22), (3.34, zg - .18), (3.34, zg + .06), (3.30, zg + .10), (0.01, zg + .10)], mat("beton") if res != "loin" else mat("tour"), n, 30)); z = zg + .10
    O.append(revol("murette", [(1.80, z), (1.80, z + .10), (1.74, z + .14), (1.74, z + 1.08), (1.86, z + 1.12), (1.86, z + 1.20), (1.55, z + 1.20)], mat("laque"), n, 30)); zv = z + 1.20; zt = H + 1.75
    O.append(revol("dome", [(1.72, zt - .05), (2.02, zt), (2.04, zt + .10), (1.90, zt + .20), (1.45, zt + .52), (.90, zt + .74), (.40, zt + .86), (.36, zt + .90), (.36, zt + 1.18), (.46, zt + 1.22), (.40, zt + 1.36), (.14, zt + 1.48), (.02, zt + 1.52)], mat("bleu"), n, 28))
    rot = bpy.data.objects.new("optique", None); link(rot); rot.location = (0, 0, H); rot.parent = r
    if res == "loin": O.append(revol("lanterne", [(1.5, zv), (1.5, zt)], emis("lanterne_loin", K.BLANC, 6.0), n))
    else:
        S = []; q = 16; R = 1.66
        for i in range(q): a = (i + .5) * math.tau / q; c_, s_ = R * math.cos(a), R * math.sin(a); S.append(((c_, s_, zv), (c_, s_, zt), .026))
        for zz in (zv + .02, zv + (zt - zv) / 3, zv + 2 * (zt - zv) / 3, zt - .02):
            for i in range(q): a, b = (i + .5) * math.tau / q, (i + 1.5) * math.tau / q; S.append(((R * math.cos(a), R * math.sin(a), zz), (R * math.cos(b), R * math.sin(b), zz), .020))
        O.append(tubes("montants", S, mat("laque"), 6)); O.append(revol("vitrage", [(1.64, zv), (1.64, zt)], mat("vitre"), q, 5))
        G = []; q = 28 if res == "haut" else 14; R = 3.22                                        # garde-corps
        for i in range(q): a = i * math.tau / q; G.append(((R * math.cos(a), R * math.sin(a), zg + .08), (R * math.cos(a), R * math.sin(a), zg + 1.20), .024))
        for zz, rr in ((zg + 1.20, .032), (zg + .88, .014), (zg + .60, .014), (zg + .34, .014)):
            for i in range(q): a, b = i * math.tau / q, (i + 1) * math.tau / q; G.append(((R * math.cos(a), R * math.sin(a), zz), (R * math.cos(b), R * math.sin(b), zz), rr))
        O.append(tubes("garde_corps", G, mat("laque"), 6)); O.append(tubes("paratonnerre", [((0, 0, zt + 1.4), (0, 0, zt + 3.6), .022), ((0, 0, zt + 1.5), (0, 0, zt + 2.0), .036), ((2.16 * math.cos(2.2), 2.16 * math.sin(2.2), pied), (2.10 * math.cos(2.2), 2.10 * math.sin(2.2), zg - 1.3), .014)], mat("sombre"), 6))
        if res == "haut":
            c = {"verre": _verre_optique(), "laiton": mat("laiton")}
            for k in range(8):
                for x in _optique("panneau_%d" % k, c, petit=k % 2 == 1): x.rotation_euler[2] = -k * math.pi / 4; x.parent = rot
        ampoule = revol("ampoule", [(.001, -.30), (.12, -.27), (.14, 0), (.12, .27), (.001, .30)], emis("ampoule", K.BLANC, 40.0), 24, 40); ampoule.parent = rot; ampoule.visible_diffuse = False; ampoule.visible_glossy = False; O.append(revol("socle", [(.52, zv - 1.0), (.52, H - 1.05), (.80, H - 1.0), (.80, H - .92), (.10, H - .90)], mat("sombre"), 32, 30))
        # étroites fenêtres de l'escalier, en spirale, et la porte bleue
        rz = lambda zz: float(np.interp(zz, [p[1] for p in P], [p[0] for p in P])); fen = emis("escalier", K.CHAUD, .75 if fenetres else 0.0)
        for i, zz in enumerate(np.linspace(pied + 7.0, zg - 5.0, 5)):
            a = cap_porte + (-.42 + .26 * i); ux, uy = math.sin(a), math.cos(a); R = rz(zz); L_ = .28 if res == "haut" else .36
            for nom, l, h, e, m_, av in (("jour_%d" % i, L_, 1.25, .10, fen if i in (2, 3) else mat("sombre"), .015), ("appui_%d" % i, L_ + .30, .10, .30, mat("beton"), .08), ("joue_g%d" % i, .09, 1.30, .24, mat("tour"), .07), ("joue_d%d" % i, .09, 1.30, .24, mat("tour"), .07), ("linteau_%d" % i, L_ + .26, .10, .30, mat("tour"), .08)):
                dx = {"joue_g": -(L_ / 2 + .045), "joue_d": L_ / 2 + .045}.get(nom[:6], 0); dz = {"appui_": -.67, "lintea": .67}.get(nom[:6], 0); b = box(nom, (l, e, h), (0, 0, 0), m_, .012 if res == "haut" else 0); b.rotation_euler[2] = -a + math.pi; b.location = (ux * (R + av) - uy * dx * -1, uy * (R + av) - ux * dx, zz + dz); O.append(b)
        a = cap_porte; R = rz(pied + 1.1); ux, uy = math.sin(a), math.cos(a)
        for nom, t_, d_, dz, m_ in (("porte", (1.05, .10, 2.20), .03, 1.12, mat("bleu")), ("cadre_porte", (1.35, .30, 2.42), -.06, 1.20, mat("beton")), ("auvent", (1.9, 1.0, .10), .40, 2.55, mat("sombre")), ("seuil", (1.8, 1.0, .16), .40, -.02, mat("beton"))): b = box(nom, t_, (ux * (R + d_), uy * (R + d_), pied + dz), m_, .012); b.rotation_euler[2] = -a + math.pi; O.append(b)
    for x in O: x.parent = r
    l = lampe("POINT", (0, 0, H), feu, K.BLANC, "feu", .45); l.parent = r; cache = bpy.data.collections.new("sans_feu")
    for x in O:
        if x.name.split(".")[0] in ("dome", "murette", "montants", "vitrage", "socle", "garde_corps", "galerie", "paratonnerre"): cache.objects.link(x)
    for x in rot.children: cache.objects.link(x) if x.name not in cache.objects else None
    if len(cache.objects):
        l.light_linking.receiver_collection = cache
        for q in cache.collection_objects: q.light_linking.link_state = "EXCLUDE"
        l2 = lampe("POINT", (0, 0, H), feu * .035, K.BLANC, "feu_lanterne", .45); l2.parent = r; seul = bpy.data.collections.new("lanterne_seule"); [seul.objects.link(x) for x in cache.objects]; l2.light_linking.receiver_collection = seul
    pieds = []
    if fut:
        for i, a in enumerate((math.radians(150), math.radians(205), math.radians(262))): q = lampe("SPOT", (math.sin(a) * 7.4, math.cos(a) * 7.4, pied + .45), fut * (1.0, .8, .7)[i], K.CHAUD, "fut_%d" % i, .12, (math.sin(a) * .6, math.cos(a) * .6, pied + 24.0), 46, 1.0); q.parent = r; pieds.append(q)
    if temps:
        for f in range(0, images + 2): rot.rotation_euler[2] = -K.angle(temps(f)); rot.keyframe_insert("rotation_euler", index=2, frame=f)
    return dict(racine=r, optique=rot, feu=l, pieds=pieds, F=(loc[0], loc[1], H), objets=O)
# ---------------------------------------------------------------- la maison du phare
def texte(txt, police, em, x, y, z, m, ep=.11, biseau=.012, nom="texte", chasse=1.0, res=10, larg=None):
    """lettres de métal debout, face au sud ; (x, z) : début de la ligne de base ; y : plan arrière des lettres ; larg : largeur voulue de l'encre (m), qui commande alors la taille"""
    c = bpy.data.curves.new(nom, "FONT"); c.body, c.size, c.font = txt, em, bpy.data.fonts.load(police, check_existing=True); c.extrude, c.bevel_depth, c.bevel_resolution, c.resolution_u, c.offset = ep / 2 - biseau, biseau, 2, res, -biseau; c.space_character = chasse; c.align_x, c.align_y = "LEFT", "BOTTOM_BASELINE"; c.materials.append(m)
    o = link(bpy.data.objects.new(nom, c)); o.rotation_euler[0] = math.radians(90)
    if larg:
        for _ in range(3): bpy.context.view_layer.update(); X_ = [v[0] for v in o.bound_box]; c.size *= larg / (max(X_) - min(X_))
        bpy.context.view_layer.update(); x -= min(v[0] for v in o.bound_box)
    o.location = (x, y - ep / 2, z); return o
NOM, LIGNE = "BGFIBourse", "La société de bourse du groupe BGFIBank"
def maison(loc, res="haut", W_nom=300., W_ligne=70., lampes=(15, 18), Lg=34.4, H=7.4, zc=6.66, aile=9.0, noms=True):
    """loc : coin gauche de la façade, au sol. Rend dict(corniche=[lampes du nom], ligne=[lampes de la ligne du dessous], interieur=[…], P_corniche, P_ligne : positions (n, 3))"""
    X, Y, Z = loc; B = lambda nom, x0, x1, y0, y1, z0, z1, m, bi=.02: box(nom, (x1 - x0, y1 - y0, z1 - z0), (X + (x0 + x1) / 2, Y + (y0 + y1) / 2, Z + (z0 + z1) / 2), mat(m) if isinstance(m, str) else m, bi if res == "haut" else 0); prof = 9.0; av = 1.30; re = .30
    B("mur_g", 0, .85, 0, prof, -.4, zc, "beton"); B("mur_d", Lg - .85, Lg, 0, prof, -.4, zc, "beton"); B("soubassement", .85, Lg - .85, 0.02, 1.2, -.4, .62, "beton"); B("corniche", -.25, Lg + .25, -av + re, prof + .2, zc, H, "beton", .03); B("couvertine", -.30, Lg + .30, -av + re - .05, prof + .25, H, H + .06, "sombre", .01)
    pn = B("panneau", .85, Lg - .85, re, re + .4, .62, zc, "panneau", 0); B("tablette", .85, Lg - .85, re - .62, re, 2.82, 2.93, "beton", .012); B("fond", .85, Lg - .85, prof - .4, prof, -.4, zc, "beton", 0); B("gorge", .85, Lg - .85, re - av + .12, re - av + .20, zc - .10, zc, "sombre", 0)
    out = dict(corniche=[], ligne=[], interieur=[], P_corniche=[], P_ligne=[], P_int=[])
    if noms and res != "loin":
        t1 = texte(NOM, K.TENOR, 4.65, X + 1.74, Y + re - .16, Z + 3.25, mat("lettres"), .13, .014, "nom", 1.0, larg=25.0); t2 = texte(LIGNE, K.LATO, 1.70, X + 1.74, Y + re - .13, Z + 1.13, mat("lettres"), .08, .008, "ligne", 1.0, larg=Lg - 3.48); out["textes"] = (t1, t2)
    # les deux rangs de petites lampes : sous la corniche (le nom), sous la tablette (la ligne du dessous)
    em, k = emis("lampe_chaude", K.CHAUD, 30.0), 0
    for cle, n, z_, y_, watts, vise, cone in (("corniche", lampes[0], zc - .16, re - av + .34, W_nom, (re, 3.45), 118), ("ligne", lampes[1], 2.72, re - .50, W_ligne, (re, 1.35), 128)):
        for i in range(n):
            x_ = 1.75 + (Lg - 3.5) * i / (n - 1); p = (X + x_, Y + y_, Z + z_); q = (X + x_, Y + vise[0], Z + vise[1]); l = lampe("SPOT", (p[0], p[1], p[2] - .05), watts, K.CHAUD, "%s_%02d" % (cle, i), .06, q, cone, 1.0); out[cle].append(l); out["P_" + cle].append((p[0], p[1], p[2] - .05))
            if res == "haut": c_ = revol("douille_%s_%02d" % (cle, i), [(.045, .11), (.055, .10), (.060, -.02), (.052, -.02)], mat("sombre"), 12, 40); c_.location = p
    # aile basse, à droite : la porte et la grande fenêtre éclairée
    if aile and res != "loin":
        x0 = Lg; y0 = 1.7; h = 3.55; B("aile_toit", x0, x0 + aile, y0 - .55, prof, h - .32, h, "beton", .02); B("aile_couv", x0, x0 + aile + .05, y0 - .60, prof, h, h + .05, "sombre", .01); B("aile_g", x0, x0 + .75, y0, y0 + .3, -.4, h - .32, "beton"); B("aile_m", x0 + 1.95, x0 + 2.55, y0, y0 + .3, -.4, h - .32, "beton"); B("aile_all", x0 + 2.55, x0 + aile - .8, y0, y0 + .3, -.4, .80, "beton"); B("aile_d", x0 + aile - .8, x0 + aile, y0, y0 + .3, -.4, h - .32, "beton"); B("aile_imp", x0 + .75, x0 + 1.95, y0, y0 + .3, 2.35, h - .32, "beton")
        B("porte", x0 + .85, x0 + 1.85, y0 + .12, y0 + .18, 0, 2.28, "bleu", .008); B("poignee", x0 + 1.66, x0 + 1.70, y0 + .06, y0 + .12, .8, 1.5, "inox", .005); B("aile_fond", x0, x0 + aile, y0 + 4.2, y0 + 4.4, -.4, h, material("mur_int", (.62, .58, .50), .9), 0); B("aile_cote", x0 + aile - .3, x0 + aile, y0, prof, -.4, h, "beton", 0); B("sol_int", x0, x0 + aile, y0, prof, -.4, -.02, material("sol_int", (.20, .15, .10), .6), 0)
        S = []; xa, xb = x0 + 2.55, x0 + aile - .8; za, zb = .80, h - .32
        for x_ in np.linspace(xa + .03, xb - .03, 5): S.append(((X + x_, Y + y0 + .15, Z + za), (X + x_, Y + y0 + .15, Z + zb), .028))
        for z_ in (za + .03, zb - .03): S.append(((X + xa, Y + y0 + .15, Z + z_), (X + xb, Y + y0 + .15, Z + z_), .028))
        tubes("chassis", S, mat("sombre"), 4); mesh("vitre_aile", [(X + xa, Y + y0 + .15, Z + za), (X + xb, Y + y0 + .15, Z + za), (X + xb, Y + y0 + .15, Z + zb), (X + xa, Y + y0 + .15, Z + zb)], [(0, 1, 2, 3)], mat("vitre")); B("table", x0 + 3.2, x0 + 6.0, y0 + 1.6, y0 + 2.5, .72, .78, material("bois_table", (.18, .10, .05), .5), .01); B("meuble", x0 + 6.4, x0 + 7.6, y0 + 3.6, y0 + 4.15, 0, 1.9, material("bois_meuble", (.12, .07, .035), .6), .01)
        for i in range(9): B("livre_%d" % i, x0 + 6.5 + i * .115, x0 + 6.59 + i * .115, y0 + 3.55, y0 + 3.75, 1.20, 1.42 + .05 * ((i * 7) % 3), material("dos_%d" % i, ((.20, .30, .12)[i % 3], (.14, .22, .20)[(i + 1) % 3], (.10, .30, .34)[(i * 2) % 3]), .7), 0)
        l = lampe("POINT", (X + x0 + 4.6, Y + y0 + 2.0, Z + 2.15), 55., K.CHAUD, "int_0", .12); out["interieur"].append(l); out["P_int"].append(tuple(l.location)); s_ = revol("abat_jour", [(.05, .16), (.22, -.04), (.21, -.05)], material("abat_jour", (.75, .66, .50), .8, 0, Emission_Color=(*K.CHAUD, 1), Emission_Strength=1.4), 24, 40); s_.location = (X + x0 + 4.6, Y + y0 + 2.0, Z + 2.25); tubes("fil", [((X + x0 + 4.6, Y + y0 + 2.0, Z + 2.4), (X + x0 + 4.6, Y + y0 + 2.0, Z + h - .3), .006)], mat("sombre"), 4)
        l = lampe("SPOT", (X + x0 + 1.35, Y + y0 - .30, Z + h - .42), 26., K.CHAUD, "porte_0", .05, (X + x0 + 1.35, Y + y0 - .1, Z), 130, 1.0); out["interieur"].append(l); out["P_int"].append(tuple(l.location))
    for c in ("P_corniche", "P_ligne", "P_int"): out[c] = np.array(out[c]).reshape(-1, 3)
    return out
def positions_maison(loc, lampes=(15, 18), Lg=34.4):
    """les mêmes positions, sans Blender (utile en finition) : (corniche, ligne)"""
    raise NotImplementedError("voir bf_a06_commun.py")
# ---------------------------------------------------------------- rochers et quai
def rochers(nom, pts, tailles, graine=1, n=9):
    """enrochement : blocs anguleux un peu émoussés, semés aux points pts (N, 3) ; tailles : rayon moyen (m)"""
    rng = np.random.default_rng(graine); O = []
    for i in range(n):
        q = rng.normal(size=(15, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True); q *= rng.uniform(.72, 1.0, (15, 1)) * np.array([1.0, rng.uniform(.68, .95), rng.uniform(.55, .80)]); bm = bmesh.new()
        for v in q: bm.verts.new(v)
        r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in r["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS"); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(14), verts=bm.verts, edges=bm.edges); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.075, segments=2, profile=.6, affect="EDGES"); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
        k = rng.normal(size=(9, 3)) * np.array([[1.6]] * 4 + [[4.0]] * 5); ph = rng.uniform(0, 6.28, 9); am = np.array([.045] * 4 + [.014] * 5)
        for v in bm.verts: c = np.array(v.co); v.co = Vector(c * (1 + float((am * np.sin(k @ c + ph)).sum())))
        me = bpy.data.meshes.new("%s_%d" % (nom, i)); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38)); me.materials.append(mat("roche")); O.append(bpy.data.objects.new(me.name, me))
    N = len(pts); return scatter(nom, O, np.asarray(pts, float), rng.uniform(-.55, .55, (N, 3)) + np.c_[np.zeros((N, 2)), rng.uniform(0, 6.28, N)], np.asarray(tailles)[:, None] * rng.uniform(.82, 1.2, (N, 3)), rng.integers(0, n, N))
