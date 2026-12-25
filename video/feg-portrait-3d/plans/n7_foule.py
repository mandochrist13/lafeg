"""n7_foule.py : les personnages du plan n7 dans Blender (maillages de lib/n7/gens_*.npz, matières, vie, semis par instances)."""
import bpy, os, math, numpy as np
from b3d import *
import n7_tetes as TE
N7 = os.path.join(LIB, "n7"); CLES = ["tete_g", "tete_d", "tete_b", "buste_g", "buste_d", "poids", "souffle", "geste"]
TAILLE = {0: 1.76, 1: 1.72, 2: 1.81, 3: 1.70, 4: 1.78, 5: 1.74, 6: 1.79, 7: 1.77, 8: 1.73, 9: 1.75, 10: 1.69, 11: 1.82, 12: 1.76, 13: 1.71, 14: 1.72, 15: 1.75, 16: 1.65, 17: 1.61, 18: 1.69, 19: 1.63, 20: 1.68, 21: 1.60, 22: 1.66, 23: 1.70}
TERRE = (.235, .090, .043)                                                      # poussière de latérite


class Nd:
    """petit écrivain de nœuds : n = Nd(matière) ; n.mix(...), n.bruit(...)"""
    def __init__(s, m): s.m = m; s.nt = m.node_tree; s.N, s.L = s.nt.nodes, s.nt.links; s.p = principled(m)
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.L.new(v, sock)
        elif isinstance(v, (tuple, list)) and sock.type == "RGBA" and len(v) == 3: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(s, op, a, b=0., c=None, clamp=False):
        n = s.N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp; s.put(n.inputs[0], a); s.put(n.inputs[1], b)
        if c is not None: s.put(n.inputs[2], c)
        return n.outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        n = s.N.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode; s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def rampe(s, v, a, b, c=0., d=1., doux=True):
        n = s.N.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP" if doux else "LINEAR"; s.put(n.inputs[0], v)
        for k, x in ((1, a), (2, b), (3, c), (4, d)): s.put(n.inputs[k], x)
        return n.outputs[0]
    def bruit(s, vec, ech, det=3., rug=.55, w=None):
        n = s.N.new("ShaderNodeTexNoise")
        if w is not None: a, c = s.N.new("ShaderNodeVectorMath"), s.N.new("ShaderNodeCombineXYZ"); s.put(c.inputs[0], w); s.put(c.inputs[1], w); s.L.new(vec, a.inputs[0]); s.L.new(c.outputs[0], a.inputs[1]); vec = a.outputs[0]      # décalage par personne (moins cher qu'un bruit à quatre dimensions)
        s.put(n.inputs["Vector"], vec); n.inputs["Scale"].default_value = ech; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = rug; return n.outputs[0]
    def attr(s, nom, inst=False): n = s.N.new("ShaderNodeAttribute"); n.attribute_type = "INSTANCER" if inst else "GEOMETRY"; n.attribute_name = nom; return n
    def xyz(s, v): n = s.N.new("ShaderNodeSeparateXYZ"); s.L.new(v, n.inputs[0]); return n.outputs
    def img(s, ch, vec=None, data=True, ext="REPEAT", inter="Linear"):
        n = s.N.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(ch, check_existing=True); n.extension = ext; n.interpolation = inter
        if data: n.image.colorspace_settings.name = "Non-Color"
        if vec is not None: s.L.new(vec, n.inputs[0])
        return n
    def bosse(s, h, dist, force=1., nor=None):
        n = s.N.new("ShaderNodeBump"); n.inputs["Strength"].default_value = force; s.put(n.inputs["Distance"], dist); s.L.new(h, n.inputs["Height"])
        if nor is not None: s.L.new(nor, n.inputs["Normal"])
        return n.outputs[0]
    def alea(s): return s.N.new("ShaderNodeObjectInfo").outputs["Random"]
    def obj(s): return s.N.new("ShaderNodeTexCoord").outputs["Object"]


def poussiere(n, col, rp, haut=.42, fort=.55, dessus=.08):
    """latérite : bas des jambes et souliers, un voile sur ce qui regarde le ciel"""
    z = n.xyz(rp)[2]; b = n.bruit(rp, 9., 3., w=n.math("MULTIPLY", n.alea(), 40.)); bas = n.math("MULTIPLY", n.rampe(n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", b, .5), .60)), haut, .02, 0., fort), n.rampe(n.math("FRACT", n.math("MULTIPLY", b, 4.)), .0, .9, .55, 1.))
    col = n.mix(bas, col, TERRE); up = n.xyz(n.N.new("ShaderNodeNewGeometry").outputs["Normal"])[2]; return n.mix(n.math("MULTIPLY", n.rampe(up, .35, .95), n.rampe(b, .40, .66, 0., dessus * 2)), col, TERRE)


def froisse(n, rp, r, etire, ech=8.):
    """plis de toile : creux fins et nets le long des lignes de niveau d'un bruit étiré, plus une ondulation douce → hauteur 0..1"""
    mp = n.N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = etire; mp.inputs["Rotation"].default_value = (.35, .5, .3); n.L.new(rp, mp.inputs["Vector"]); q = n.bruit(mp.outputs[0], ech, 2., .55, r); creux = n.rampe(n.math("ABSOLUTE", n.math("SUBTRACT", q, .5)), .0, .085); return n.math("ADD", n.math("MULTIPLY", creux, .42), n.math("MULTIPLY", q, .58))


def m_tissu(nom, habit, canal):
    m = material(nom, (.2, .2, .2), .88, Sheen_Weight=.12, Specular_IOR_Level=.25); n = Nd(m); rp = n.attr("rp").outputs["Vector"]; uv = n.N.new("ShaderNodeTexCoord").outputs["UV"]
    c = n.attr(canal, True).outputs["Color"]; r = n.math("MULTIPLY", n.alea(), 60.); ao = n.img("%s/tex/%s_ao.jpg" % (N7, habit), uv).outputs[0]; v = n.bruit(rp, 3.2, 3., .6, r); f = n.bruit(rp, 46., 1., .6, r)
    c = n.mix(1., c, n.mix(n.rampe(v, .30, .72), (.70, .72, .76), (1.16, 1.12, 1.06)), "MULTIPLY"); c = n.mix(1., c, n.mix(f, (.86, .86, .86), (1.12, 1.12, 1.12)), "MULTIPLY"); c = n.mix(.9, c, ao, "MULTIPLY")
    if canal == "c_haut": c = imprime(n, c, rp)
    if canal == "c_haut":                                                            # chemises rayées ou à carreaux, dos mouillé de sueur
        a = n.alea(); a2 = n.math("FRACT", n.math("MULTIPLY", a, 17.3)); ux, uy, _ = n.xyz(uv); on = lambda q: n.rampe(n.math("SINE", n.math("MULTIPLY", q, 34 * math.tau)), .15, .45); fx, fy = on(ux), on(uy); motif = n.math("MULTIPLY", n.math("ADD", n.math("MULTIPLY", fx, .5), n.math("MULTIPLY", fy, n.math("MULTIPLY", n.math("GREATER_THAN", a2, .91), .5))), n.math("GREATER_THAN", a2, .80))
        c = n.mix(n.math("MULTIPLY", motif, .62), c, n.mix(1., c, (.30, .34, .42), "MULTIPLY")); x, y, z = n.xyz(rp); dos = n.math("MULTIPLY", n.math("MULTIPLY", n.rampe(n.math("ABSOLUTE", x), .15, .03), n.rampe(y, -.02, .05)), n.math("MULTIPLY", n.rampe(z, 1.02, 1.22), n.rampe(z, 1.52, 1.40))); a3 = n.math("FRACT", n.math("MULTIPLY", a, 31.7))
        c = n.mix(n.math("MULTIPLY", n.rampe(n.math("MULTIPLY", dos, n.math("ADD", v, .45)), .42, .60), n.math("MULTIPLY", n.math("GREATER_THAN", a3, .52), .42)), c, n.mix(1., c, (.45, .45, .48), "MULTIPLY"))
    c = poussiere(n, c, rp, .46 if canal == "c_bas" else .10); n.L.new(c, n.p.inputs["Base Color"])
    nm = n.N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 2.0; n.L.new(n.img("%s/tex/%s_nor.jpg" % (N7, habit), uv).outputs[0], nm.inputs["Color"])
    n.L.new(n.bosse(froisse(n, rp, r, (.55, .55, 1.5) if canal == "c_bas" else (1.15, 1., .5)), .011, .9, nm.outputs[0]), n.p.inputs["Normal"]); return m


def m_gilet():
    m = material("gilet", (.8, .3, .05), .72, Sheen_Weight=.1); n = Nd(m); rp = n.attr("rp").outputs["Vector"]; x, y, z = n.xyz(rp); ax = n.math("ABSOLUTE", x); r = n.math("MULTIPLY", n.alea(), 60.)
    bande = lambda v, c, w: n.rampe(n.math("ABSOLUTE", n.math("SUBTRACT", v, c)), w, w - .004)
    zz = n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", n.bruit(rp, 7., 2., .5, r), .5), .020)); h = n.math("MAXIMUM", bande(zz, 1.035, .027), bande(zz, 1.185, .027)); vert = n.math("MULTIPLY", bande(ax, .118, .026), n.rampe(z, 1.19, 1.21)); b = n.math("MAXIMUM", h, vert)
    lis = n.math("MULTIPLY", n.math("MAXIMUM", n.math("MAXIMUM", bande(zz, 1.035, .040), bande(zz, 1.185, .040)), n.math("MULTIPLY", bande(ax, .118, .038), n.rampe(z, 1.19, 1.21))), n.math("SUBTRACT", 1., b))
    c = n.attr("c_gilet", True).outputs["Color"]; v = n.bruit(rp, 4.5, 3., .6, r); c = n.mix(1., c, n.mix(n.rampe(v, .28, .74), (.66, .66, .68), (1.10, 1.08, 1.05)), "MULTIPLY"); c = n.mix(n.math("MULTIPLY", lis, .55), c, (.16, .16, .15))
    zip_ = n.math("MULTIPLY", n.rampe(ax, .007, .004), n.rampe(y, -.02, -.05)); c = n.mix(n.math("MULTIPLY", zip_, .8), c, (.03, .03, .03)); c = n.mix(b, c, n.mix(v, (.27, .28, .28), (.50, .51, .50)))
    n.L.new(poussiere(n, c, rp, .1, .8, .14), n.p.inputs["Base Color"]); n.L.new(n.rampe(b, 0., 1., .74, .34), n.p.inputs["Roughness"])
    n.L.new(n.bosse(froisse(n, rp, r, (.7, .7, 1.25), 6.5), .022, .85), n.p.inputs["Normal"]); return m


def m_casque():
    m = material("casque", (.8, .6, .1), .36, Coat_Weight=.22, Coat_Roughness=.14); n = Nd(m); rp = n.attr("rp").outputs["Vector"]; r = n.math("MULTIPLY", n.alea(), 80.); c = n.attr("c_casque", True).outputs["Color"]
    a, b, d = n.bruit(rp, 9., 3., .62, r), n.bruit(rp, 34., 3., .7, r), n.bruit(rp, 3.0, 1., .5, r); c = n.mix(1., c, n.mix(d, (.80, .80, .80), (1.12, 1.10, 1.06)), "MULTIPLY")
    c = n.mix(n.rampe(b, .60, .72, 0., .55), c, (.42, .40, .36)); c = n.mix(n.rampe(a, .46, .74, 0., .42), c, TERRE); c = n.mix(n.rampe(b, .33, .27, 0., .6), c, (.10, .07, .05)); n.L.new(c, n.p.inputs["Base Color"])      # éraflures, poussière rouge, traces de doigts
    n.L.new(n.math("ADD", n.rampe(a, .35, .75, .24, .58), 0.), n.p.inputs["Roughness"]); n.L.new(n.rampe(a, .4, .65, .28, .0), n.p.inputs["Coat Weight"]); return m


def m_peau():
    m = material("peau", (.08, .045, .028), .5, Specular_IOR_Level=.45); n = Nd(m); rp = n.attr("rp").outputs["Vector"]; x, y, z = n.xyz(rp); c = n.attr("c_peau", True).outputs["Color"]; b = n.bruit(rp, 30., 4., .6)
    c = n.mix(1., c, n.mix(b, (.80, .78, .76), (1.18, 1.16, 1.12)), "MULTIPLY"); che = n.math("MULTIPLY", n.rampe(n.math("ADD", z, n.math("MULTIPLY", b, .012)), 1.578, 1.592), n.rampe(y, -.022, -.002)); c = n.mix(che, c, (.010, .008, .007)); n.L.new(c, n.p.inputs["Base Color"]); n.L.new(n.rampe(b, .3, .7, .42, .62), n.p.inputs["Roughness"]); return m


def matieres():
    H = {}; mats = {"gilet": m_gilet(), "casque": m_casque(), "peau": m_peau(), "cheveux": material("cheveux", (.012, .009, .008), .55, Specular_IOR_Level=.4), "papier": material("papier", (.52, .50, .45), .8), "noir": material("noir", (.03, .028, .026), .5)}
    s = material("soulier", (.020, .015, .012), .55); n = Nd(s); n.L.new(poussiere(n, n.mix(n.rampe(n.alea(), .55, .60), (.018, .015, .013), (.060, .032, .016)), n.attr("rp").outputs["Vector"], .20, .62, .16), n.p.inputs["Base Color"]); mats["soulier"] = s
    def tissu(h, c):
        if (h, c) not in H: H[h, c] = m_tissu("%s_%s" % (h, c), h, c)
        return H[h, c]
    return mats, tissu


_npz = {}
def charge(i):
    if i not in _npz: _npz[i] = {k: v for k, v in np.load(N7 + "/gens_%02d.npz" % i).items()}
    return _npz[i]


def personne(i, nom, mats, tissu, cles=True):
    """un objet Blender pour la variante i, avec ses formes clés"""
    d = charge(i); k = TAILLE[i] / float(d["h"]); v = d["v"] * k; v[:, 2] -= v[:, 2].min(); me = bpy.data.meshes.new(nom); nv, nl, nf = len(v), len(d["li"]), len(d["ls"]); h = str(d["habit"])
    me.vertices.add(nv); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(nl); me.loops.foreach_set("vertex_index", d["li"].astype(np.int32)); me.polygons.add(nf); me.polygons.foreach_set("loop_start", d["ls"].astype(np.int32))
    me.update(calc_edges=True); me.uv_layers.new(name="UVMap").data.foreach_set("uv", d["uv"].ravel()); me.attributes.new("rp", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", d["rp"].ravel())
    for m in (mats["peau"], tissu(h, "c_haut"), tissu(h, "c_bas"), mats["gilet"], mats["soulier"], mats["casque"], mats["cheveux"], mats["papier"], mats["noir"]): me.materials.append(m)
    mt = d["mt"].astype(np.int32).copy(); cz = np.add.reduceat(d["rp"][d["li"], 2], d["ls"]) / d["lt"]; mt[(mt == 1) & (cz < .70)] = 2; me.polygons.foreach_set("material_index", mt); me.polygons.foreach_set("use_smooth", np.ones(nf, bool)); me.update(); o = bpy.data.objects.new(nom, me)
    if cles:
        o.shape_key_add(name="base")
        for q, c in enumerate(CLES): s = o.shape_key_add(name=c); s.data.foreach_set("co", (v + d["d"][q].astype(np.float32) * k).astype(np.float32).ravel()); s.slider_min = -1.; s.slider_max = 1.5
    return o


def semer(nom, objs, P, rz, ech, num, couleurs, bouge=None):
    """instances aux points P (N, 3) ; couleurs : {attribut : (N, 3)} lues par les matières (attribut d'instance)"""
    src = bpy.data.collections.new(nom + "_src")
    for i, o in enumerate(objs): o.name = "%s_%03d" % (nom, i); src.objects.link(o)
    n = len(P); me = bpy.data.meshes.new(nom); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.c_[np.zeros((n, 2)), rz].astype(np.float32).ravel()); me.attributes.new("ech", "FLOAT", "POINT").data.foreach_set("value", np.asarray(ech, np.float32)); me.attributes.new("num", "INT", "POINT").data.foreach_set("value", np.asarray(num, np.int32))
    for k, c in couleurs.items(): me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(c, np.float32).ravel())
    o = link(bpy.data.objects.new(nom, me)); g = bpy.data.node_groups.new(nom, "GeometryNodeTree")
    for d in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry")
    N, L = g.nodes, g.links; i_, out = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); col = N.new("GeometryNodeCollectionInfo"); col.inputs["Collection"].default_value = src; col.inputs["Separate Children"].default_value = True; col.inputs["Reset Children"].default_value = True
    ins = N.new("GeometryNodeInstanceOnPoints"); ins.inputs["Pick Instance"].default_value = True; e2r = N.new("FunctionNodeEulerToRotation")
    def attr(key, typ): a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = key; return a.outputs["Attribute"]
    L.new(i_.outputs[0], ins.inputs["Points"]); L.new(col.outputs[0], ins.inputs["Instance"]); L.new(attr("num", "INT"), ins.inputs["Instance Index"]); L.new(attr("rot", "FLOAT_VECTOR"), e2r.inputs[0]); L.new(e2r.outputs[0], ins.inputs["Rotation"]); L.new(attr("ech", "FLOAT"), ins.inputs["Scale"]); L.new(ins.outputs[0], out.inputs[0])
    o.modifiers.new("semis", "NODES").node_group = g; return o


# ------------------------------------------------------------------ garde-robe par bande (valeurs linéaires)
PEAUX = np.array([(.095, .050, .030), (.062, .034, .021), (.135, .076, .046), (.044, .025, .017), (.110, .062, .040), (.078, .043, .028)])
CASQUES = np.array([(.006, .230, .072), (.730, .430, .004), (.016, .110, .560)])
HAUTS = [np.array([(.018, .105, .050), (.028, .150, .062), (.050, .092, .040), (.020, .080, .060), (.26, .25, .22), (.030, .120, .045)]), np.array([(.50, .33, .060), (.42, .33, .16), (.62, .41, .030), (.38, .27, .10), (.70, .47, .035), (.13, .12, .115)]), np.array([(.026, .080, .31), (.020, .052, .20), (.045, .130, .40), (.11, .17, .29), (.30, .33, .38), (.032, .100, .36)])]
BAS = [np.array([(.022, .070, .040), (.045, .062, .038), (.080, .085, .062), (.024, .036, .042)]), np.array([(.20, .15, .075), (.11, .10, .085), (.055, .062, .080), (.26, .19, .085)]), np.array([(.022, .058, .21), (.018, .038, .115), (.028, .078, .27), (.045, .060, .095)])]
GILETS = [(np.array([(.26, .58, .020), (.030, .40, .070), (.84, .19, .010)]), (.46, .46, .08)), (np.array([(.84, .53, .005), (.86, .22, .008), (.62, .62, .015)]), (.74, .15, .11)), (np.array([(.026, .150, .66), (.045, .22, .70), (.84, .19, .010)]), (.60, .34, .06))]


def habiller(bande, rng):
    n = len(bande); C = {k: np.zeros((n, 3)) for k in ("c_haut", "c_bas", "c_gilet", "c_casque", "c_peau")}; v = lambda s: np.exp(rng.normal(0, s, (n, 1)))
    C["c_peau"] = PEAUX[rng.integers(len(PEAUX), size=n)] * v(.10); C["c_casque"] = CASQUES[bande] * v(.10) * np.exp(rng.normal(0, .06, (n, 3)))
    for b in range(3): k = bande == b; q = int(k.sum()); C["c_haut"][k] = HAUTS[b][rng.integers(len(HAUTS[b]), size=q)]; C["c_bas"][k] = BAS[b][rng.integers(len(BAS[b]), size=q)]; C["c_gilet"][k] = GILETS[b][0][rng.choice(3, q, p=GILETS[b][1])]
    C["c_haut"] *= v(.18); C["c_bas"] *= v(.18); C["c_gilet"] *= v(.12); return {k: np.clip(c, 0, .92) for k, c in C.items()}


# ------------------------------------------------------------------ les familles (plans/n7_familles.py, maillages lib/n7/p_<nom>.npz)
def imprime(n, c, rp):
    """étoffe imprimée : ronds cernés ou rayures, couleur du motif et force données par personne (attributs c_motif et motif)"""
    mo = n.xyz(n.attr("motif", True).outputs["Vector"]); c2 = n.attr("c_motif", True).outputs["Color"]; vo = n.N.new("ShaderNodeTexVoronoi"); vo.feature = "F1"; n.L.new(rp, vo.inputs["Vector"]); n.L.new(mo[1], vo.inputs["Scale"]); vo.inputs["Randomness"].default_value = .35; d = vo.outputs["Distance"]
    rond = n.math("MAXIMUM", n.rampe(d, .17, .11), n.math("MULTIPLY", n.rampe(d, .27, .32), n.rampe(d, .45, .40))); x, y, z = n.xyz(rp); raie = n.rampe(n.math("SINE", n.math("MULTIPLY", z, n.math("MULTIPLY", mo[1], 6.2832 * .55))), .0, .5); return n.mix(n.math("MULTIPLY", mo[0], n.mix(mo[2], rond, raie)), c, c2)


def m_etoffe(nom, canal, plis, motif=False, bas=.0):
    """étoffe sans carte MakeHuman : jupes, foulards, porte-bébé, vêtements des petits"""
    m = material(nom, (.2, .2, .2), .86, Sheen_Weight=.14, Specular_IOR_Level=.25); n = Nd(m); rp = n.attr("rp").outputs["Vector"]; c = n.attr(canal, True).outputs["Color"]; r = n.math("MULTIPLY", n.alea(), 60.); v, f = n.bruit(rp, 3.6, 3., .6, r), n.bruit(rp, 46., 1., .6, r)
    if motif: c = imprime(n, c, rp)
    c = n.mix(1., c, n.mix(n.rampe(v, .30, .72), (.72, .73, .77), (1.14, 1.11, 1.06)), "MULTIPLY"); c = n.mix(1., c, n.mix(f, (.88, .88, .88), (1.10, 1.10, 1.10)), "MULTIPLY")
    if bas: c = poussiere(n, c, rp, bas, .45, .06)
    n.L.new(c, n.p.inputs["Base Color"]); n.L.new(n.bosse(froisse(n, rp, r, plis), .010, .8), n.p.inputs["Normal"]); return m


def matieres_familles():
    mats, _ = matieres(); H = {}; mats["autre"] = m_etoffe("autre", "c_autre", (1., 1., .8)); mats["jupe"] = m_etoffe("jupe", "c_jupe", (1.5, 1.5, .30), True, .30); mats["petit_bas"] = material("petit_bas", (.035, .050, .095), .9); b = material("canne", (.16, .075, .030), .5); mats["canne"] = b
    def tissu(h, c):
        if (h, c) not in H: H[h, c] = m_tissu("%s_%s" % (h, c), h, c)
        return H[h, c]
    return mats, tissu


def proche(nom, mats, tissu, cles=True, angle=0., large=None):
    """un objet Blender pour une personne des familles ; pieds au sol, mètres, face au soleil pour un angle nul"""
    d = dict(np.load(N7 + "/p_%s.npz" % nom)); v, d_ = TE.reprendre(d, angle, large, nom); me = bpy.data.meshes.new(nom); nv, nl, nf = len(v), len(d["li"]), len(d["ls"]); h = str(d["habit"])
    me.vertices.add(nv); me.vertices.foreach_set("co", v.ravel()); me.loops.add(nl); me.loops.foreach_set("vertex_index", d["li"].astype(np.int32)); me.polygons.add(nf); me.polygons.foreach_set("loop_start", d["ls"].astype(np.int32)); me.update(calc_edges=True); me.uv_layers.new(name="UVMap").data.foreach_set("uv", d["uv"].ravel()); me.attributes.new("rp", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", d["rp"].ravel())
    for m in (mats["peau"], tissu(h, "c_haut"), tissu(h, "c_bas"), mats["gilet"], mats["soulier"], mats["casque"], mats["cheveux"], mats["papier"], mats["canne"], mats["autre"], mats["jupe"], mats["petit_bas"]): me.materials.append(m)
    me.polygons.foreach_set("material_index", d["mt"].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(nf, bool)); me.update(); o = bpy.data.objects.new(nom, me)
    if cles:
        o.shape_key_add(name="base")
        for q, c in enumerate(d["cles"]): s = o.shape_key_add(name=str(c)); s.data.foreach_set("co", (v + d_[q]).ravel()); s.slider_min = -1.; s.slider_max = 1.5
    return o


CASQ = np.array([(.78, .78, .74), (.74, .44, .006), (.82, .17, .008), (.016, .115, .56), (.008, .235, .075)]); PCASQ = (.36, .30, .13, .13, .08)
VESTE = np.array([(.84, .20, .010), (.62, .62, .015), (.30, .58, .020), (.84, .53, .005)])
CLAIR = {"blanc": (.64, .62, .56), "creme": (.60, .52, .36), "ciel": (.17, .32, .52), "marine": (.020, .038, .13), "ocre": (.50, .28, .05), "brique": (.36, .075, .030), "canard": (.015, .19, .20), "gris": (.20, .20, .20), "olive": (.105, .12, .042), "rose": (.56, .17, .22), "jaune": (.66, .46, .06), "indigo": (.030, .050, .23), "emeraude": (.012, .17, .085), "bordeaux": (.21, .016, .030), "moutarde": (.55, .30, .025), "corail": (.60, .14, .075), "turquoise": (.018, .27, .29), "violet": (.125, .032, .21), "orange": (.66, .21, .020), "jean": (.040, .070, .15), "kaki": (.17, .13, .070), "sable": (.34, .24, .13), "noir": (.030, .030, .034)}
TENUES = {  # (haut, bas, jupe, autre, (couleur du motif, force, échelle, rayures)) des personnes du cadre final
    "parents_pere": ("ciel", "marine", None, None, None), "parents_fille": ("jaune", None, "jaune", None, ("corail", .85, 15, 0)), "parents_mere": ("emeraude", None, "emeraude", None, ("creme", .8, 11, 0)),
    "bebe_garcon": ("corail", "jean", None, None, None), "bebe_pere": ("olive", "kaki", None, None, None), "bebe_mere": ("creme", None, "indigo", "orange", ("ciel", .8, 9, 0)),
    "epaules_fille": ("blanc", "jean", None, None, None), "epaules_pere": ("gris", "marine", None, "turquoise", None), "epaules_mere": ("bordeaux", None, "bordeaux", None, ("rose", .6, 8, 0)),
    "canne_mamie": ("blanc", None, "violet", "moutarde", ("jaune", .7, 8, 0)), "canne_mere": ("marine", "marine", None, None, None), "canne_petit": ("jaune", "kaki", None, None, None),
    "attente_pere": ("brique", "kaki", None, None, None), "attente_mere": ("turquoise", None, "turquoise", None, ("blanc", .55, 13, 0)),
    "pepe_pere": ("blanc", "indigo", None, None, None), "pepe_petit": ("rose", None, "rose", None, ("blanc", .7, 16, 0)), "pepe_pepe": ("ciel", "sable", None, "sable", None), "pepe_fille": ("orange", "marine", None, None, None),
    "signe_mere": ("corail", None, "corail", "blanc", ("bordeaux", .75, 10, 0)), "signe_pere": ("canard", "marine", None, None, None), "signe_garcon": ("blanc", "marine", None, None, None),
    "ouvriere_petite": ("turquoise", None, "turquoise", None, ("jaune", .7, 16, 0)), "ouvriere_mere": ("blanc", "marine", None, None, None), "ouvriere_fils": ("brique", "jean", None, None, None),
    "bras_ado": ("indigo", "sable", None, None, None), "bras_pere": ("sable", "marine", None, "corail", None), "bras_mere": ("moutarde", "jean", None, None, None),
    "escalier_pere": ("olive", "jean", None, None, None), "escalier_ado": ("blanc", None, "canard", None, ("blanc", .0, 10, 0)), "escalier_garcon": ("orange", "kaki", None, None, None), "escalier_petite": ("ciel", None, "ciel", None, ("blanc", .8, 15, 0)),
    "couple_lui": ("marine", "jean", None, None, None), "couple_elle": ("orange", None, "orange", None, ("jaune", .7, 10, 1)), "ensemble_elle": ("ciel", "marine", None, None, None), "ensemble_petite": ("blanc", None, "blanc", None, ("corail", .8, 14, 0)), "ensemble_lui": ("olive", "kaki", None, None, None)}
FRANCS = ("ocre", "canard", "rose", "jaune", "indigo", "emeraude", "bordeaux", "moutarde", "corail", "turquoise", "violet", "orange", "brique")      # jupes de la foule : jamais grises
TENTES = np.array([(.095, .050, .030), (.062, .034, .021), (.135, .076, .046), (.044, .025, .017), (.110, .062, .040), (.078, .043, .028)])


def vetir(noms, final, loin, rng):
    """couleurs de chaque personne ; final : tenue choisie à la main ; loin (0..1) : teintes plus sourdes, pour que l'œil ne voie d'abord que les casques"""
    n = len(noms); C = {k: np.zeros((n, 3)) for k in ("c_haut", "c_bas", "c_gilet", "c_casque", "c_peau", "c_jupe", "c_autre", "c_motif", "motif")}; L = list(CLAIR); v = lambda s: math.exp(rng.normal(0, s)); ic = -1
    for i, nom in enumerate(noms):
        T = TENUES[nom]; vif = 1. if final[i] else 1 - .45 * loin[i]; h, b, j, a, m = T
        if not final[i]: h = L[rng.integers(22)]; b = ("jean", "marine", "kaki", "sable", "noir", "olive")[rng.integers(6)]; a = L[rng.integers(22)]; m = (L[rng.integers(22)], float(rng.choice([0, 0, .7, .85])), rng.uniform(7, 16), float(rng.random() < .3)); j = h if j == T[0] or j is None else L[rng.integers(22)]; j = j if j in FRANCS else FRANCS[rng.integers(len(FRANCS))]
        q = lambda c, s=.12: np.array(CLAIR[c]) * v(s) * vif if c else np.array((.1, .1, .1)); C["c_haut"][i] = q(h); C["c_bas"][i] = q(b, .15); C["c_jupe"][i] = C["c_haut"][i] if j == h else q(j) * (1. if final[i] else (1 - .15 * loin[i]) / vif); C["c_autre"][i] = q(a); C["c_motif"][i] = np.array(CLAIR[m[0]]) * vif if m else 0; C["motif"][i] = (m[1], m[2], m[3]) if m else (0, 10, 0)
        k = int(rng.choice(5, p=PCASQ)); k = k if k != ic else int(rng.choice(5, p=PCASQ)); ic = k; C["c_casque"][i] = CASQ[k] * v(.07); C["c_gilet"][i] = VESTE[rng.choice(4, p=(.42, .26, .16, .16))] * v(.08) * (1 - .35 * loin[i]); C["c_peau"][i] = TENTES[rng.integers(6)] * v(.10)
    return {k: np.clip(c, 0, .92) if k != "motif" else c for k, c in C.items()}
