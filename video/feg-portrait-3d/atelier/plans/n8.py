"""Plan n8 « La maquette » : Libreville en bois au 1/1000. Trois vues coupées sur les mots : carrefour Acaé, échangeur du Camp de Gaulle, front de mer.
Les pièces viennent des vraies cartes (plans/n8_prep.py → lib/n8_donnees). Chaque maquette est posée à part dans la scène (n8_commun.SITE) ; on ne construit que celles des images demandées."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"), os.path.dirname(os.path.abspath(__file__))]
from b3d import *
import bmesh, mathutils, numpy as np, n8_commun as C
K, DON = C.K, LIB+"/n8_donnees"
A = parse(); FR = [int(x) for x in A.still.split(",")] if A.still else list(range(int(A.frames.split("-")[0]), int(A.frames.split("-")[1])+1)) if A.frames else [1]; VU = sorted(os.environ["N8_VUES"]) if os.environ.get("N8_VUES") else sorted({C.vue(f) for f in FR})
S = reset(); rng = np.random.default_rng(80)
# ================================================================ petits outils de nœuds
def nd(nt, typ, ent=None, **pr):
    n = nt.nodes.new(typ)
    for k, v in pr.items(): setattr(n, k, v)
    for k, v in (ent or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def ma(nt, op, a, b=0.0, c=0.0): return nd(nt, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op).outputs[0]
def mel(nt, f, a, b, mode="MIX"): q = lambda v: (*v, 1) if isinstance(v, (tuple, list)) and len(v) == 3 else v; return nd(nt, "ShaderNodeMix", {0: f, 6: q(a), 7: q(b)}, data_type="RGBA", blend_type=mode).outputs[2]
def bruit(nt, vec, sc, det=2.0, ru=.5, dis=0.0): return nd(nt, "ShaderNodeTexNoise", {"Vector": vec, "Scale": sc, "Detail": det, "Roughness": ru, "Distortion": dis}).outputs[0]
def rampe(nt, x, a, b, c=0.0, d=1.0): return nd(nt, "ShaderNodeMapRange", {0: x, 1: a, 2: b, 3: c, 4: d}, clamp=True).outputs[0]
def neuf(nom): m = bpy.data.materials.new(nom); m.use_nodes = True; return m, m.node_tree, principled(m)
def image(nt, vec, aid, cle, data=False):
    t = nd(nt, "ShaderNodeTexImage", {0: vec}); t.image = bpy.data.images.load(tex_files(aid)[cle], check_existing=True)
    if data: t.image.colorspace_settings.name = "Non-Color"
    return t.outputs[0]
def relief(nt, h, dist, nor=None, force=1.0): e = {"Height": h, "Distance": dist, "Strength": force}; e.update({"Normal": nor} if nor else {}); return nd(nt, "ShaderNodeBump", e).outputs[0]
# ================================================================ matières
def fil(nom, aid, size=.42, teinte=(1, 1, 1), rug=(.40, .20), uv=False, vernis=.0, tranche=None, grain=1.0, sature=1.0, pore=.35, feuille=0.0, calme=0.0):
    """bois en long : photo de placage ; uv : pièces massives (coordonnées en mètres réels, ton propre à chaque pièce) ; sinon plaque plane, fil donné par la couleur de l'objet.
    tranche : ce qu'on voit sur les côtés d'une plaque (« brule » : découpe laser ; « plis » : contreplaqué ; « lame » : lamellé)."""
    m, nt, p = neuf(nom); geo = nd(nt, "ShaderNodeNewGeometry")
    if uv: v = nd(nt, "ShaderNodeMapping", {0: nd(nt, "ShaderNodeUVMap", uv_map="UV").outputs[0], 3: (K/size,)*3}).outputs[0]
    else:
        oi = nd(nt, "ShaderNodeObjectInfo"); co = nd(nt, "ShaderNodeSeparateColor", {0: oi.outputs["Color"]}); r = nd(nt, "ShaderNodeVectorRotate", {"Vector": nd(nt, "ShaderNodeTexCoord").outputs["Object"], "Angle": ma(nt, "MULTIPLY", co.outputs[0], math.tau)}, rotation_type="Z_AXIS").outputs[0]
        v = nd(nt, "ShaderNodeVectorMath", {0: nd(nt, "ShaderNodeVectorMath", {0: r, 1: (1/size,)*3}, operation="MULTIPLY").outputs[0], 1: nd(nt, "ShaderNodeCombineXYZ", {0: ma(nt, "MULTIPLY", oi.outputs["Random"], 37.0), 1: ma(nt, "MULTIPLY", oi.outputs["Random"], 91.0)}).outputs[0]}, operation="ADD").outputs[0]
    c = image(nt, v, aid, "diff"); c = mel(nt, calme, c, (.421, .304, .208)) if calme else c; c = mel(nt, 1.0, c, teinte, "MULTIPLY"); g = nd(nt, "ShaderNodeRGBToBW", {0: c}).outputs[0]      # calme : part de la teinte moyenne du frêne
    po = rampe(nt, bruit(nt, nd(nt, "ShaderNodeMapping", {0: v, 3: (150*size, 2700*size, 1)}).outputs[0], 1.0, 2.0, .55), .56, .70); c = mel(nt, ma(nt, "MULTIPLY", po, pore), c, mel(nt, 1.0, c, (.42, .34, .28), "MULTIPLY")); g = ma(nt, "SUBTRACT", g, ma(nt, "MULTIPLY", po, pore*.5))      # pores : tirets d'un demi-millimètre, à l'échelle vraie
    if feuille:                                                             # feuilles de placage jointives, chacune son ton
        y = ma(nt, "DIVIDE", ma(nt, "MULTIPLY", nd(nt, "ShaderNodeSeparateXYZ", {0: v}).outputs[1], size), feuille); k = nd(nt, "ShaderNodeTexWhiteNoise", {"W": ma(nt, "FLOOR", y)}, noise_dimensions="1D").outputs[0]; c = nd(nt, "ShaderNodeHueSaturation", {"Value": ma(nt, "ADD", .86, ma(nt, "MULTIPLY", k, .28)), "Color": c}).outputs[0]; c = mel(nt, ma(nt, "MULTIPLY", ma(nt, "LESS_THAN", ma(nt, "FRACT", y), .00022/feuille), .75), c, (.02, .012, .008))
    if sature != 1: c = nd(nt, "ShaderNodeHueSaturation", {"Saturation": sature, "Color": c}).outputs[0]
    if uv:
        t = nd(nt, "ShaderNodeSeparateXYZ", {0: nd(nt, "ShaderNodeAttribute", attribute_name="ton").outputs["Vector"]}); c = nd(nt, "ShaderNodeHueSaturation", {"Hue": ma(nt, "ADD", ma(nt, "MULTIPLY", ma(nt, "SUBTRACT", t.outputs[1], 1.0), .30), .5), "Value": t.outputs[0], "Color": c}).outputs[0]
    pos = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; sale = bruit(nt, pos, 38.0, 4.0, .6); c = mel(nt, 1.0, c, mel(nt, rampe(nt, sale, .30, .70), (.80, .77, .74), (1.05, 1.05, 1.05)), "MULTIPLY")      # patine, traces de doigts
    ru = ma(nt, "ADD", rug[0], ma(nt, "MULTIPLY", rampe(nt, sale, .3, .75), rug[1])); no = relief(nt, g, .00022*grain)
    if tranche:
        nz = ma(nt, "ABSOLUTE", nd(nt, "ShaderNodeSeparateXYZ", {0: geo.outputs["True Normal"]}).outputs[2]); cote = rampe(nt, nz, .60, .25); z = nd(nt, "ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}).outputs[2]; xy = nd(nt, "ShaderNodeVectorMath", {0: geo.outputs["Position"], 1: (260, 260, 1400)}, operation="MULTIPLY").outputs[0]
        if tranche == "brule": b = mel(nt, rampe(nt, bruit(nt, xy, 1.0, 3.0), .32, .72), (.020, .010, .006), (.16, .075, .034))
        elif tranche == "plis": b = mel(nt, rampe(nt, ma(nt, "PINGPONG", ma(nt, "MULTIPLY", z, 1/.00046), 1.0), .40, .60), (.26, .165, .090), (.66, .51, .34))
        elif tranche == "gros":                                            # contreplaqué de socle vu de près : plis de 1,2 à 1,9 mm, un sur deux en bois de bout, joints de colle fins et irréguliers
            q = nd(nt, "ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}); l_ = nd(nt, "ShaderNodeCombineXYZ", {0: q.outputs[0], 1: q.outputs[1]}).outputs[0]; onde = ma(nt, "SUBTRACT", bruit(nt, l_, 9.0, 2.0, .5), .5); inegal = ma(nt, "SUBTRACT", bruit(nt, nd(nt, "ShaderNodeCombineXYZ", {2: ma(nt, "MULTIPLY", z, 1/.0031)}).outputs[0], 1.0, 0.0), .5)
            k = ma(nt, "ADD", ma(nt, "MULTIPLY", z, 1/.00155), ma(nt, "ADD", ma(nt, "MULTIPLY", onde, .34), ma(nt, "MULTIPLY", inegal, 1.5))); n_ = ma(nt, "FLOOR", k); fr = ma(nt, "FRACT", k); pair = ma(nt, "MODULO", ma(nt, "ABSOLUTE", n_), 2.0); ton = nd(nt, "ShaderNodeTexWhiteNoise", {"W": n_}, noise_dimensions="1D").outputs[0]
            long_ = bruit(nt, nd(nt, "ShaderNodeMapping", {0: geo.outputs["Position"], 3: (45, 45, 5200)}).outputs[0], 1.0, 3.0, .6); debout = bruit(nt, nd(nt, "ShaderNodeMapping", {0: geo.outputs["Position"], 3: (3600, 3600, 1500)}).outputs[0], 1.0, 2.0, .7); fibre = mel(nt, pair, rampe(nt, long_, .30, .70, .80, 1.10), rampe(nt, debout, .30, .70, .70, 1.12))
            b = mel(nt, pair, (.60, .47, .32), (.51, .39, .26)); b = mel(nt, 1.0, b, fibre, "MULTIPLY"); b = nd(nt, "ShaderNodeHueSaturation", {"Value": ma(nt, "ADD", .86, ma(nt, "MULTIPLY", ton, .26)), "Color": b}).outputs[0]
            colle = ma(nt, "MULTIPLY", rampe(nt, ma(nt, "ABSOLUTE", ma(nt, "SUBTRACT", fr, .5)), .455, .485), rampe(nt, bruit(nt, l_, 420.0, 3.0, .65), .34, .62, .10, .75)); b = mel(nt, colle, b, (.17, .105, .060))
        else: b = mel(nt, rampe(nt, ma(nt, "FRACT", ma(nt, "MULTIPLY", z, 1/.00042)), .0, .22), mel(nt, 1.0, c, (.42, .34, .27), "MULTIPLY"), c)
        c = mel(nt, cote, c, b); ru = ma(nt, "ADD", ru, ma(nt, "MULTIPLY", cote, .18))
    nt.links.new(c, p.inputs["Base Color"]); nt.links.new(ru, p.inputs["Roughness"]); nt.links.new(no, p.inputs["Normal"])
    if vernis: p.inputs["Coat Weight"].default_value = vernis; p.inputs["Coat Roughness"].default_value = .16
    return m
def bout(nom, clair, sombre):
    """bois de bout : cernes, pores, traits de scie."""
    m, nt, p = neuf(nom); u = nd(nt, "ShaderNodeVectorMath", {0: nd(nt, "ShaderNodeUVMap", uv_map="UV").outputs[0], 1: (1, 1, 1)}, operation="MULTIPLY").outputs[0]; t = nd(nt, "ShaderNodeSeparateXYZ", {0: nd(nt, "ShaderNodeAttribute", attribute_name="ton").outputs["Vector"]})
    w = nd(nt, "ShaderNodeTexWave", {"Vector": u, "Scale": .20, "Distortion": 2.2, "Detail": 2.0, "Detail Scale": .5, "Detail Roughness": .6}, wave_type="RINGS", rings_direction="Z", wave_profile="SAW").outputs[1]
    po = bruit(nt, u, 5.5, 2.0, .7); s = nd(nt, "ShaderNodeSeparateXYZ", {0: u}); tr = bruit(nt, nd(nt, "ShaderNodeCombineXYZ", {0: ma(nt, "MULTIPLY", s.outputs[0], .10), 1: ma(nt, "MULTIPLY", s.outputs[1], 4.5)}).outputs[0], 1.0, 3.0, .65)
    c = mel(nt, ma(nt, "MULTIPLY", w, .75), clair, sombre); c = mel(nt, ma(nt, "MULTIPLY", rampe(nt, po, .55, .72), .55), c, tuple(x*.45 for x in sombre)); c = mel(nt, 1.0, c, mel(nt, rampe(nt, tr, .3, .7), (.72, .70, .68), (1.12, 1.12, 1.12)), "MULTIPLY"); c = nd(nt, "ShaderNodeHueSaturation", {"Value": t.outputs[0], "Color": c}).outputs[0]
    nt.links.new(c, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .62; nt.links.new(relief(nt, tr, .00012), p.inputs["Normal"]); return m
def laiton(nom, rug=.27, c=(.84, .61, .31)):
    m, nt, p = neuf(nom); q = bruit(nt, nd(nt, "ShaderNodeNewGeometry").outputs["Position"], 420.0, 3.0, .6); nt.links.new(mel(nt, rampe(nt, q, .35, .75), c, (c[0]*.62, c[1]*.52, c[2]*.42)), p.inputs["Base Color"]); p.inputs["Metallic"].default_value = 1.0; nt.links.new(rampe(nt, q, .3, .8, rug-.07, rug+.16), p.inputs["Roughness"]); return m
def brosse(nom, c=(.84, .55, .21)):
    """laiton brossé en long (repère de l'objet) : le reflet s'étire en travers des rayures ; un peu de patine."""
    m, nt, p = neuf(nom); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; b = bruit(nt, nd(nt, "ShaderNodeMapping", {0: q, 3: (110, 15000, 110)}).outputs[0], 1.0, 3.0, .6); t = bruit(nt, q, 120.0, 4.0, .6); nt.links.new(mel(nt, rampe(nt, t, .40, .85), c, (c[0]*.80, c[1]*.72, c[2]*.62)), p.inputs["Base Color"]); p.inputs["Metallic"].default_value = 1.0
    nt.links.new(ma(nt, "ADD", rampe(nt, b, .3, .7, .25, .33), rampe(nt, t, .4, .85, 0, .10)), p.inputs["Roughness"]); p.inputs["Anisotropic"].default_value = .75; nt.links.new(nd(nt, "ShaderNodeVectorTransform", {0: (0, 1, 0)}, vector_type="VECTOR", convert_from="OBJECT", convert_to="WORLD").outputs[0], p.inputs["Tangent"]); return m
def resine(nom, amp=.00010, ech=60.0, rug=.035, col=(.0035, .0090, .0130)):
    """résine sombre coulée, à peine ondulée."""
    m, nt, p = neuf(nom); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; b = ma(nt, "ADD", bruit(nt, nd(nt, "ShaderNodeMapping", {0: q, 2: (0, 0, .5), 3: (1, .42, 1)}).outputs[0], ech, 2.0, .45, .4), ma(nt, "MULTIPLY", bruit(nt, q, ech*3.7, 1.5, .5), .16)); p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rug; p.inputs["IOR"].default_value = 1.50; nt.links.new(relief(nt, b, amp), p.inputs["Normal"]); return m
M = {}
def flocage(m):
    """pelouse : le fil du bois à peine visible sous un flocage ras, irrégulier."""
    nt = m.node_tree; p = principled(m); c, no = p.inputs["Base Color"].links[0].from_socket, p.inputs["Normal"].links[0].from_socket; q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; g, n, t = bruit(nt, q, 900.0, 3.0, .7), bruit(nt, q, 2600.0, 2.0, .6), bruit(nt, q, 55.0, 3.0, .6)
    c = mel(nt, .62, c, (.155, .168, .086)); c = mel(nt, 1.0, c, mel(nt, rampe(nt, g, .32, .68), (.74, .76, .74), (1.20, 1.18, 1.10)), "MULTIPLY"); c = mel(nt, 1.0, c, mel(nt, rampe(nt, t, .34, .66), (.86, .90, .92), (1.12, 1.08, .98)), "MULTIPLY")
    nt.links.new(c, p.inputs["Base Color"]); nt.links.new(relief(nt, ma(nt, "ADD", ma(nt, "MULTIPLY", g, .6), ma(nt, "MULTIPLY", n, .4)), .00030, no), p.inputs["Normal"]); return m
def tourne(P):
    """vues A et B : chaque plaque de sol et chaque pelouse a son propre sens de fil, comme des pièces découpées dans des chutes."""
    r = np.random.default_rng(58)
    for d in P:
        if d["m"] == "vert": d.update(m="pelouse", fil=r.uniform(0, math.pi))
        elif d["m"] in ("sol0", "sol1", "sol2", "nu"): d.update(m=d["m"]+"_doux", fil=math.radians(r.choice((0, 24, -31, 90, 63))+r.normal(0, 7)))
    return P
def matieres():
    doux = dict(pore=float(os.environ.get("PORE", .22)), grain=float(os.environ.get("FIL", .45)), calme=float(os.environ.get("CALME", .45))); [M.update({n+"_doux": fil(n+"_doux", "ash_veneer", z, t, (.46, .16), tranche="plis", feuille=f, **doux)}) for n, z, t, f in (("sol0", .44, (1.06, 1.30, 1.40), .19), ("sol1", .44, (1.14, 1.39, 1.50), .19), ("sol2", .44, (1.21, 1.48, 1.59), .19), ("nu", .60, (.92, 1.11, 1.20), .21))]      # sols des vues A et B : pores fins, sans rainures de tôle ondulée
    sol = lambda n, t: fil(n, "ash_veneer", .44, t, (.46, .16), tranche="plis", pore=.75, grain=1.3, feuille=.19); rue = lambda n: fil(n, "ash_veneer", .50, (.78, .82, .88), (.48, .16), tranche="plis", pore=.7)
    M.update(socle=rue("socle"), marche=rue("marche"), quai=rue("quai"), sol0=sol("sol0", (1.06, 1.30, 1.40)), sol1=sol("sol1", (1.14, 1.39, 1.50)), sol2=sol("sol2", (1.21, 1.48, 1.59)),
             nu=fil("nu", "ash_veneer", .60, (.92, 1.11, 1.20), (.46, .16), tranche="plis", pore=.7, feuille=.21), blanc=fil("blanc", "white_maple_veneer", .45, (1.08, 1.14, 1.28), (.50, .18), tranche="lame", grain=.8, pore=.15),
             erable=fil("erable", "white_maple_veneer", .45, (1.0, 1.0, 1.02), (.36, .18), vernis=.10, tranche="lame", grain=.8, pore=.26), erable2=fil("erable2", "white_maple_veneer", .40, (.93, .86, .76), (.36, .18), vernis=.10, tranche="lame", grain=.8, pore=.26), vert=fil("vert", "ash_veneer", .40, (.40, .60, .44), (.55, .2), tranche="lame", pore=.6), pelouse=flocage(fil("pelouse", "ash_veneer", .40, (.40, .60, .44), (.60, .2), tranche="lame", pore=.15, grain=.5)),
             resine=resine("resine", .00006, 90.0), resine2=resine("resine2", .00016, 170.0, .04, (.006, .022, .030)), laiton=laiton("laiton"), laiton2=brosse("laiton2"), socle1=fil("socle1", "ash_veneer", .44, (1.06, 1.30, 1.40), (.46, .16), tranche="gros", pore=.75, grain=1.3), socle2=fil("socle2", "ash_veneer", .44, (1.14, 1.39, 1.50), (.46, .16), tranche="gros", pore=.75, grain=1.3), uni=fil("uni", "white_maple_veneer", .30, (1.02, 1.02, 1.06), (.42, .18), uv=True, grain=.8, pore=.20), brulure=material("brulure", (.085, .045, .022), .7), rail=fil("rail", "white_maple_veneer", .45, (1.0, 1.0, 1.0), (.36, .18), uv=True, vernis=.10, tranche="lame", grain=.8, pore=.26),
             b0=fil("b0", "white_maple_veneer", .42, (.86, .84, .82), uv=True, pore=.35), b2=fil("b2", "ash_veneer", .42, (1.22, 1.40, 1.46), uv=True, pore=.7), b4=fil("b4", "white_maple_veneer", .42, (.70, .60, .50), uv=True, pore=.5), b1=bout("b1", (.58, .47, .33), (.40, .30, .19)), b3=bout("b3", (.50, .39, .27), (.33, .235, .145)), b5=bout("b5", (.44, .31, .20), (.29, .185, .11)))
def lichen(nom, a, b):
    """lichen séché et teint : mat, ton inégal d'une touffe à l'autre et dans la touffe."""
    m, nt, p = neuf(nom); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; r = nd(nt, "ShaderNodeObjectInfo").outputs["Random"]; t = nd(nt, "ShaderNodeSeparateXYZ", {0: nd(nt, "ShaderNodeAttribute", attribute_name="ton").outputs["Vector"]})
    c = mel(nt, rampe(nt, bruit(nt, q, 2.6, 3.0, .6), .34, .66), a, b); c = nd(nt, "ShaderNodeHueSaturation", {"Hue": ma(nt, "ADD", .475, ma(nt, "MULTIPLY", r, .05)), "Saturation": ma(nt, "ADD", .75, ma(nt, "MULTIPLY", r, .4)), "Value": ma(nt, "MULTIPLY", t.outputs[0], ma(nt, "ADD", .74, ma(nt, "MULTIPLY", r, .5))), "Color": c}).outputs[0]
    nt.links.new(c, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .95; p.inputs["Specular IOR Level"].default_value = .15; return m
# ================================================================ pièces
def plaque(d, o):
    cu = bpy.data.curves.new("pl", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; h = (d["z1"]-d["z0"])*K; b = min(d["b"]*K, h*.42); cu.extrude = h/2-b; cu.bevel_depth = b; cu.bevel_resolution = 1; cu.offset = -b
    for r in d["a"]:
        s = cu.splines.new("POLY"); n = len(r); s.points.add(n-1); q = np.ones((n, 4), np.float32); q[:, :2] = np.array(r, np.float32)*K; q[:, 2] = 0; s.points.foreach_set("co", q.ravel()); s.use_cyclic_u = True; s.use_smooth = False
    cu.materials.append(M[d["m"]]); ob = link(bpy.data.objects.new("pl_"+d["m"], cu)); ob.location = (o[0], o[1], (d["z0"]+d["z1"])/2*K); ob.color = ((d["fil"]/math.tau) % 1.0, 0, 0, 1); return ob
def maille(nom, V, L, St, N, mats, mi=None, uv=None, ton=None, lisse=False):
    me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set("vertex_index", np.asarray(L, np.int32)); me.polygons.add(len(St)); me.polygons.foreach_set("loop_start", np.asarray(St, np.int32)); me.update(calc_edges=True)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    if uv is not None: me.uv_layers.new(name="UV").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if ton is not None: me.attributes.new("ton", "FLOAT_VECTOR", "FACE").data.foreach_set("vector", np.asarray(ton, np.float32).ravel())
    if lisse: me.polygons.foreach_set("use_smooth", [True]*len(St))
    return bpy.data.objects.new(nom, me)
def blocs(z, o):
    V = z["V"].astype(np.float32)*K; ob = link(maille("blocs", V, z["L"], z["S"], z["N"], [M["b%d" % i] for i in range(6)], z["M"], z["U"], z["T"])); ob.location = (*o, 0); return ob
def balaye(nom, P, sec, mat, o, ferme=True, bouts=True):
    """profil (latéral, vertical) tiré le long d'un chemin ; fil du bois dans la longueur."""
    P = np.asarray(P, float); d = np.gradient(P[:, :2], axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], -1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = len(sec); k = len(P); V = np.zeros((k, m, 3))
    for j, (a, b) in enumerate(sec): V[:, j, :2] = P[:, :2]+n*a; V[:, j, 2] = P[:, 2]+b
    L, U = [], []
    for j in range(m if ferme else m-1):
        jj = (j+1) % m; hz = abs(sec[jj][1]-sec[j][1]) > abs(sec[jj][0]-sec[j][0]); va, vb = (sec[j][1]+40, sec[jj][1]+40) if hz else (sec[j][0], sec[jj][0]); i = np.arange(k-1); L.append(np.stack([i*m+j, (i+1)*m+j, (i+1)*m+jj, i*m+jj], -1)); U.append(np.stack([np.stack([s[:-1], np.full(k-1, va)], -1), np.stack([s[1:], np.full(k-1, va)], -1), np.stack([s[1:], np.full(k-1, vb)], -1), np.stack([s[:-1], np.full(k-1, vb)], -1)], 1))
    L = np.concatenate(L).reshape(-1); U = np.concatenate(U).reshape(-1, 2); St = np.arange(0, len(L), 4); N = np.full(len(St), 4)
    if bouts and ferme: L = np.r_[L, np.arange(m), (k-1)*m+np.arange(m)[::-1]]; U = np.r_[U, np.array(sec), np.array(sec)[::-1]]; St = np.r_[St, St[-1]+4, St[-1]+4+m]; N = np.r_[N, m, m]
    ob = link(maille(nom, V.reshape(-1, 3)*K, L, St, N, [mat], None, U+rng.random(2)*400, np.tile([1, 1, .5], (len(St), 1)))); ob.location = (*o, 0); return ob
def bmo(nom, mat, *pieces, lisse=False):
    """objet fait de boîtes et de tiges : ("b", centre, taille, biseau, resserré) | ("t", a, b, rayon, côtés) | ("s", centre, rayon, écrasé)."""
    bm = bmesh.new()
    for p in pieces:
        if p[0] == "b":
            r = bmesh.ops.create_cube(bm, size=1.0); vs = r["verts"]
            for v in vs: top = v.co.z > 0; v.co = Vector((v.co.x*p[2][0]*(p[4] if top and len(p) > 4 else 1), v.co.y*p[2][1]*(p[4]*.5+.5 if top and len(p) > 4 else 1), v.co.z*p[2][2]))+Vector(p[1])
            if p[3]: bmesh.ops.bevel(bm, geom=list({e for v in vs for e in v.link_edges}), offset=p[3], segments=2, affect="EDGES", profile=.6)
        elif p[0] == "t":
            a, b = Vector(p[1]), Vector(p[2]); d = b-a; bmesh.ops.create_cone(bm, cap_ends=True, segments=p[4] if len(p) > 4 else 8, radius1=p[3], radius2=p[5] if len(p) > 5 else p[3], depth=d.length, matrix=Matrix.Translation((a+b)/2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
        else:
            r = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=p[2]); 
            for v in r["verts"]: v.co = Vector((v.co.x, v.co.y, v.co.z*p[3]))+Vector(p[1])
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    if lisse: me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
    return bpy.data.objects.new(nom, me)
def poseuv(ob, k=K, ton=(.96, 1, .5)):
    """coordonnées du bois (mètres réels) par projection selon la face, pour les pièces faites de boîtes ; k : unité du maillage."""
    me = ob.data; n = len(me.loops); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)/k; vi = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", vi); m = len(me.polygons); no = np.empty(m*3, np.float32); me.polygons.foreach_get("normal", no); no = np.abs(no.reshape(-1, 3)); tot = np.empty(m, np.int32); me.polygons.foreach_get("loop_total", tot); ax = np.repeat(no.argmax(1), tot); P = co[vi]; o = rng.random(2)*300
    uv = np.where((ax == 2)[:, None], P[:, [0, 1]], np.where((ax == 1)[:, None], P[:, [0, 2]], P[:, [1, 2]])); me.uv_layers.new(name="UV").data.foreach_set("uv", (uv+o).astype(np.float32).ravel()); me.attributes.new("ton", "FLOAT_VECTOR", "FACE").data.foreach_set("vector", np.tile(np.float32(ton), m))
def joint(nom, obs):
    """réunit des objets (matières différentes) en un seul maillage."""
    bm = bmesh.new(); mats = []; me = bpy.data.meshes.new(nom)
    for o in obs:
        m = o.data.materials[0]; mats += [] if m in mats else [m]; k = mats.index(m); a = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[a:]: f.material_index = k
    bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; return bpy.data.objects.new(nom, me)
def touffe(k, mat, n=520):
    """houppier de lichen : des lobes inégaux couverts de brins et de miettes ; rayon 1, posé sur sa tige."""
    r = np.random.default_rng(100+k); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); B = np.array([v.co for v in bm.verts]); Fa = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    nl = int(r.integers(5, 9)); lo = r.normal(0, 1, (nl, 3)); lo /= np.linalg.norm(lo, axis=1)[:, None]; lo = lo*r.uniform(.25, .62, (nl, 1))*[1, 1, .80]; rl = r.uniform(.28, .52, nl); i = r.choice(nl, n, p=rl**2/(rl**2).sum()); d = r.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = lo[i]+d*rl[i][:, None]*r.uniform(.62, 1.08, (n, 1))
    V, L, T = [], [], []
    for j in range(n):
        a = d[j]; u = np.cross(a, [.3, .5, .8]); u /= np.linalg.norm(u); w = np.cross(a, u); s_ = .062*math.exp(r.normal(0, .38)); q = B*(1+r.normal(0, .30, (len(B), 1))); V.append(P[j]+s_*(q[:, :1]*u+q[:, 1:2]*w*r.uniform(.6, 1.2)+q[:, 2:]*a*r.uniform(1.0, 2.3))); L.append(Fa+j*len(B)); T.append(np.tile([(.62+.45*min(1, max(0, (P[j, 2]+.7)/1.3)))*r.uniform(.8, 1.2), 1, 1], (len(Fa), 1)))
    V = np.concatenate(V); V[:, 2] += 1.12; L = np.concatenate(L); return maille("touffe", V, L.ravel(), np.arange(0, L.size, 3), None, [mat], None, None, np.concatenate(T))
def ramure(k):
    """arbre à nu : fil de laiton torsadé dont les brins s'ouvrent."""
    r = np.random.default_rng(300+k); T = [("t", (0, 0, -.5), (0, 0, .75), .075, 7)]
    for a in np.arange(9)*2.4+r.random():
        e = r.uniform(.35, 1.05); p0 = Vector((0, 0, r.uniform(.45, .80))); p1 = p0+Vector((math.cos(a)*math.sin(e), math.sin(a)*math.sin(e), math.cos(e)))*r.uniform(.45, .65); T.append(("t", tuple(p0), tuple(p1), .038, 5))
        for g in (-.45, .5): b = a+g; e2 = e+r.uniform(-.3, .3); T.append(("t", tuple(p1), tuple(p1+Vector((math.cos(b)*math.sin(e2), math.sin(b)*math.sin(e2), math.cos(e2)))*r.uniform(.4, .75)), .024, 5))
    return bmo("ramure", M["laiton"], *T, lisse=True)
def arbres(z, o, nom, garde=1.0):
    """houppiers de lichen piqués sur une tige de laiton, tailles et verts variés, quelques-uns à nu ; garde : part des emplacements plantés."""
    T = z["arbres"]
    if not len(T): return
    r = np.random.default_rng(21); T = T[r.random(len(T)) < (garde(T) if callable(garde) else garde)]; q = C.PLAQUES[nom]; c, s_ = math.cos(math.radians(q["cap"])), math.sin(math.radians(q["cap"])); dx, dy = T[:, 0]*K-q["c"][0], T[:, 1]*K-q["c"][1]; lo, av = np.abs(dx*c-dy*s_), dx*s_+dy*c; T = T[(lo > q["L"]/2+.006) | (av > .016) | (av < -.16)]
    V = [((.190, .270, .100), (.105, .160, .055)), ((.310, .350, .130), (.180, .220, .070)), ((.440, .470, .290), (.290, .330, .180)), ((.330, .270, .095), (.190, .165, .055))]; obs = []
    for i, (a, b) in enumerate(V):
        m = lichen("lichen%d" % i, a, b); tige = bmo("t", M["laiton"], ("t", (0, 0, -.5), (0, 0, .75), .07, 7), lisse=True)
        for k in range(2):
            h = touffe(i*2+k, m); ti = tige.copy(); ti.data = tige.data.copy(); me = h.data; n0, l0, p0 = len(me.vertices), len(me.loops), len(me.polygons); bm = bmesh.new(); bm.from_mesh(me); a0 = len(bm.faces); bm.from_mesh(ti.data); bm.faces.ensure_lookup_table(); [setattr(f_, "material_index", 1) for f_ in bm.faces[a0:]]; bm.to_mesh(me); bm.free(); me.materials.append(M["laiton"]); obs.append(h)
    if nom == "a": T[np.hypot(T[:, 0]+94.08, T[:, 1]-9.21) < .5, 2] = -400.0      # un arbre de laiton nu, seul au ras du bord gauche (images 1 à 18), dont le reflet vacillait : rangé sous la table, sans toucher aux tirages au sort des autres
    obs += [ramure(k) for k in range(2)]; n = len(T); pk = r.choice(10, n, p=(.16, .16, .15, .15, .10, .10, .05, .05, .04, .04)); sc = T[:, 3]*K*np.exp(r.normal(.06, .26, n)); scatter("arb"+nom, obs, np.c_[T[:, 0]*K+o[0], T[:, 1]*K+o[1], T[:, 2]*K], np.c_[r.normal(0, .08, (n, 2)), r.random(n)*6.28], np.c_[sc*r.uniform(.85, 1.15, n), sc*r.uniform(.85, 1.15, n), sc*r.uniform(.85, 1.2, n)], pk); print("INFO arbres", nom, n)
def autos(z, o, nom):
    q = z["autos"]
    if not len(q): return
    a = bmo("berline", M["laiton"], ("b", (0, 0, .58), (4.35, 1.74, .72), .16), ("b", (-.15, 0, 1.17), (2.35, 1.52, .56), .15, .74)); b = bmo("utilitaire", M["laiton"], ("b", (0, 0, .62), (4.6, 1.8, .80), .15), ("b", (-.45, 0, 1.36), (3.3, 1.66, .74), .14, .90)); c = bmo("pick-up", M["laiton"], ("b", (0, 0, .64), (4.9, 1.78, .72), .13), ("b", (.35, 0, 1.28), (1.7, 1.56, .62), .13, .80))
    for ob in (a, b, c): ob.data.transform(Matrix.Diagonal((1.12, 1.12, 1.12, 1)))
    P = np.c_[q[:, 0]*K+o[0], q[:, 1]*K+o[1], q[:, 2]*K]; scatter("autos"+nom, [a, b, c], P, q[:, 3], np.full(len(q), K), q[:, 4].astype(int))
def lampadaires(z, o, nom):
    q = z["mats"]
    for t in (1, 2):
        m = q[q[:, 5] == t] if len(q) else q
        if not len(m): continue
        pc = [("t", (0, 0, -.5), (0, 0, 1.0), .0165, 8), ("t", (0, 0, -.02), (0, 0, .035), .042, 10)]
        for sg in ((1, -1) if t == 2 else (1,)): pc += [("t", (0, 0, .995), (sg*.21, 0, 1.03), .0125, 6), ("b", (sg*.235, 0, 1.028), (.085, .036, .016), .004)]
        ob = bmo("mat", M["laiton"], *pc); r = np.random.default_rng(4); scatter("mats%s%d" % (nom, t), [ob], np.c_[m[:, 0]*K+o[0], m[:, 1]*K+o[1], m[:, 2]*K], np.c_[r.normal(0, .02, (len(m), 2)), m[:, 4]], m[:, 3]*K)
def marques(z, o):
    """marquage au sol brûlé au laser."""
    V = z["marques"].astype(np.float64)
    if len(V): V = V*K; V[..., 0] += o[0]; V[..., 1] += o[1]; link(quads("marques", V, M["brulure"]))
def sciure(o, c, R, n, z0, haut=None):
    """sciure et poussière : miettes de bois clair, fibres."""
    r = np.random.default_rng(17); P = np.c_[c[0]+r.normal(0, R*.5, n), c[1]+r.normal(0, R*.5, n)]; z = np.array([z0(*p) if callable(z0) else z0 for p in P]); L = .10*np.exp(r.normal(0, .55, n)); W = L*r.uniform(.25, .9, n); a = r.random(n)*6.28; t = r.normal(0, .35, (n, 2)); V = np.zeros((n, 4, 3))
    for k, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): X, Y = x*L, y*W; V[:, k, 0] = P[:, 0]+X*np.cos(a)-Y*np.sin(a); V[:, k, 1] = P[:, 1]+X*np.sin(a)+Y*np.cos(a); V[:, k, 2] = z+.07+X*t[:, 0]+Y*t[:, 1]
    V *= K; V[..., 0] += o[0]; V[..., 1] += o[1]; link(quads("sciure", V, material("sciure", (.62, .47, .31), .8)))
def crayon(o, pointe, queue, z, coul=(.010, .013, .020), lg=None):
    """crayon hexagonal laqué, taillé au couteau ; pointe et queue en mm de maquette."""
    a, b = Vector((*pointe, 0))*K, Vector((*queue, 0))*K; L = (b-a).length if lg is None else lg*K; n = 48; R0 = .00355; V, F, Mi = [], [], []; hx = [R0/math.cos(((k/n*math.tau+math.pi/6) % (math.pi/3))-math.pi/6) for k in range(n)]; pente = .0040/.021; ang = [k/n*math.tau for k in range(n)]
    an = [[(.0002, .00022)]*n, [(.0042, .00100)]*n, [(.0042, .00103)]*n, [(.0042+(h-.00103)/pente, h) for h in hx], [(.0042+(h-.00103)/pente+.0004, h+.00005) for h in hx], [(L, h+.00005) for h in hx], [(L, h*.5) for h in hx]]
    for q in an: V += [(x, rr*math.cos(t), rr*math.sin(t)) for (x, rr), t in zip(q, ang)]
    for i in range(len(an)-1):
        for k in range(n): F.append((i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k)); Mi.append((0, 0, 1, 2, 2, 1)[i])
    F.append(tuple(range(n))); Mi.append(0); ob = mesh("crayon", V, F); [ob.data.materials.append(m) for m in (material("mine", (.035, .036, .040), .32, .35), material("cedre", (.46, .27, .15), .62), material("laque", coul, .22, 0, Coat_Weight=.6, Coat_Roughness=.06))]; ob.data.polygons.foreach_set("material_index", Mi)
    d = (b-a).normalized(); ob.location = Vector((*o, z*K+R0))+a; ob.rotation_euler = (.12, 0, math.atan2(d.y, d.x)); return ob
def reglet(o, p, q, z, larg=19.0):
    """réglet d'acier gravé, sans chiffres."""
    a, b = Vector((*p, 0))*K, Vector((*q, 0))*K; L = (b-a).length; m, nt, pr = neuf("acier"); c = nd(nt, "ShaderNodeSeparateXYZ", {0: nd(nt, "ShaderNodeTexCoord").outputs["Object"]}); x = ma(nt, "MULTIPLY", c.outputs[0], 1000.0); y = ma(nt, "ADD", ma(nt, "MULTIPLY", c.outputs[1], 1000.0), larg/2); T = None
    for pas_, ep, h in ((1.0, .10, 3.2), (5.0, .026, 4.8), (10.0, .015, 6.6)): t = ma(nt, "MULTIPLY", ma(nt, "LESS_THAN", ma(nt, "FRACT", ma(nt, "DIVIDE", x, pas_)), ep), ma(nt, "LESS_THAN", y, h)); T = t if T is None else ma(nt, "MAXIMUM", T, t)
    br = bruit(nt, nd(nt, "ShaderNodeMapping", {0: nd(nt, "ShaderNodeTexCoord").outputs["Object"], 3: (30, 5200, 30)}).outputs[0], 1.0, 3.0); nt.links.new(mel(nt, T, mel(nt, br, (.50, .51, .53), (.66, .67, .69)), (.02, .02, .022)), pr.inputs["Base Color"]); pr.inputs["Metallic"].default_value = 1.0; nt.links.new(rampe(nt, br, .3, .7, .20, .36), pr.inputs["Roughness"])
    ob = box("reglet", (L, larg*K, .8*K), (0, 0, 0), m, .00012, 2); ob.location = Vector((*o, (z+.45)*K))+(a+b)/2; d = b-a; ob.rotation_euler = (0, 0, math.atan2(d.y, d.x)); return ob
def cartouche(v):
    """plaque de laiton gravée et noircie, posée sur un pupitre d'érable."""
    q = C.PLAQUES[v]; o = C.SITE[v]; L, l, e, inc = q["L"], q["l"], .0011, math.radians(q["inc"]); G = C.GRAVURE; hc = (G["cap"], G["cap"]*G["etat"]); bl = l*G["blanc"]; yl = ((hc[1]+bl)/2, -(hc[0]+bl)/2); noir = material("gravure", (.012, .009, .007), .55); fo = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"); pl = box("plaque_"+v, (L, l, e), (0, 0, 0), None, .00016, 2); pl.modifiers[0].harden_normals = False; pl.data.polygons.foreach_set("use_smooth", [False]*6); pl.data.materials.append(M["laiton2"]); pl.data.materials.append(noir); T = []
    for i, t in enumerate(q["txt"]):
        cu = bpy.data.curves.new("txt", "FONT"); cu.body = t; cu.font = fo; cu.align_x, cu.align_y = "CENTER", "CENTER"; cu.space_character = G["espace"][i]; cu.extrude = .00030; cu.size = 1.0; ob = link(bpy.data.objects.new("txt", cu)); bpy.context.view_layer.update(); k = hc[i]/.503; assert ob.dimensions.x*k < L*.90, "gravure trop longue : "+t; cu.size = k; ob.location = (0, yl[i], e/2); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(ob.matrix_world); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(M["laiton2"]); me.materials.append(noir); me.polygons.foreach_set("material_index", [1]*len(me.polygons)); bpy.data.objects.remove(ob); T.append(link(bpy.data.objects.new("gravure", me)))
    for t in T: t.hide_render = True; t.display_type = "WIRE"; m = pl.modifiers.new("gravure", "BOOLEAN"); m.operation, m.solver, m.object = "DIFFERENCE", "EXACT", t
    ca = math.radians(q["cap"]); u = Matrix(((math.cos(ca), math.sin(ca), 0, 0), (-math.sin(ca), math.cos(ca), 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))); z0 = {"a": .6, "b": .6, "c": 0.0}[v]*K; W = Matrix.Translation((q["c"][0]+o[0], q["c"][1]+o[1], z0)) @ u; hb, ha = .0012, .0012+l*math.sin(inc); y0, y1 = -l/2*math.cos(inc), l/2*math.cos(inc); a = L/2-.0008
    pu = mesh("pupitre", [(-a, y0+.0006, 0), (a, y0+.0006, 0), (a, y1-.0004, 0), (-a, y1-.0004, 0), (-a, y0+.0006, hb), (a, y0+.0006, hb), (a, y1-.0004, ha), (-a, y1-.0004, ha)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M["b0"]); poseuv(pu, K); pu.matrix_world = W
    P = W @ Matrix.Translation((0, 0, (hb+ha)/2+e/2/math.cos(inc))) @ Matrix.Rotation(inc, 4, "X"); pl.matrix_world = P
    for t in T: t.parent = pl; t.matrix_parent_inverse = Matrix(); t.matrix_basis = Matrix()
    for sx in (-1, 1): s_ = bmo("clou", M["laiton"], ("s", (sx*(L/2-.0016), 0, e/2), .00052, .42), lisse=True); s_.matrix_world = P; link(s_)
# ================================================================ lumière : la fenêtre au crépuscule, puis la lampe
def lampe(v, loc, cible, E, ray=.026, ouv=95, doux=.75, coul=(1.0, .81, .59)):
    l = bpy.data.lights.new("lampe_"+v, "SPOT"); l.color = coul; l.shadow_soft_size = ray; l.spot_size = math.radians(ouv); l.spot_blend = doux; l.energy = E; o = link(bpy.data.objects.new("lampe_"+v, l)); x, y = C.SITE[v]; loc = Vector((loc[0]+x, loc[1]+y, loc[2])); o.location = loc; o.rotation_euler = (Vector((cible[0]+x, cible[1]+y, cible[2]))-loc).to_track_quat("-Z", "Y").to_euler(); return o
def fenetre(v, loc, cible, w, h, E, coul=(.28, .54, 1.0), reflet=True):
    x, y = C.SITE[v]; o = area((loc[0]+x, loc[1]+y, loc[2]), (cible[0]+x, cible[1]+y, cible[2]), w, E, coul, "fenetre_"+v, size_y=h); o.visible_glossy = reflet; return o
def carte(nom, loc, cible, w, h, L, coul=(1, 1, 1), droite=(1, 0, 0)):
    """panneau qui n'existe que dans les reflets des métaux et des vernis ; L : luminance ; droite : sens de la largeur."""
    loc, cible = Vector(loc), Vector(cible); z = (loc-cible).normalized(); x = Vector(droite); x = (x-z*x.dot(z)).normalized(); o = area(loc, cible, w, L*4*w*h, coul, nom, size_y=h); o.rotation_euler = Matrix((x, z.cross(x), z)).transposed().to_euler(); o.visible_diffuse = o.visible_camera = o.visible_transmission = False; return o
def miroir(P, N, cam): V = (cam-P).normalized(); return (2*N.dot(V)*N-V).normalized()
def eclat(v, f, L, L2, dev, coul=(1.0, .90, .76), w=.11):
    """ce que la plaque de laiton renvoie vers la caméra : une bande claire décalée de dev le long de la plaque, sur un fond doux."""
    q = C.PLAQUES[v]; ca, inc = math.radians(q["cap"]), math.radians(q["inc"]); av, dr = Vector((math.sin(ca), math.cos(ca), 0)), Vector((math.cos(ca), -math.sin(ca), 0)); c = C.camera(f, v); o = Vector((*C.SITE[v], 0)); P = Vector((*q["c"], .004)); d = miroir(P, Vector((0, 0, math.cos(inc)))-av*math.sin(inc), Vector(c["p"]))
    carte("eclat_"+v, P+o+d*.85+dr*dev, P+o, w, .7, L, coul, dr); carte("fond_"+v, P+o+d*.95+dr*dev*.5, P+o, .8, .9, L2, coul, dr)
def plafond(v, E0, E1, L=.10):
    """rebonds du plafond clair de l'atelier : bleu de la fenêtre, chaud de la lampe ; dans les reflets, un plafond sombre (L)."""
    x, y = C.SITE[v]; O = [area((x, y, 1.9), (x, y, 0), 2.4, E0, (.32, .56, 1.0), "plafond_"+v)]
    if E1: O.append(area((x-.3, y-.2, 1.88), (x, y, 0), 1.6, E1, (1.0, .80, .60), "rebond_"+v))
    for o in O: o.visible_glossy = False
    if L: carte("plafond_reflet_"+v, (x, y, 2.0), (x, y, 0), 2.6, 2.6, L, (.52, .70, 1.0))
def monde():
    w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); e = nd(nt, "ShaderNodeTexEnvironment", {0: nd(nt, "ShaderNodeTexCoord").outputs["Generated"]}); e.image = bpy.data.images.load(DON+"/ciel.hdr"); bg = nd(nt, "ShaderNodeBackground", {0: e.outputs[0], 1: 1.0}); nd(nt, "ShaderNodeOutputWorld", {0: bg.outputs[0]}); return bg
def charge(v): return json.load(open(DON+"/%s.json" % v)), np.load(DON+"/%s.npz" % v)
matieres(); FOND = monde()
# ================================================================ A
def vue_a():
    o = C.SITE["a"]; d, z = charge("a"); [plaque(p, o) for p in tourne(d["plaques"])]; blocs(z, o); arbres(z, o, "a", lambda T: np.where(T[:, 4] == 0, .52, .34)); autos(z, o, "a"); lampadaires(z, o, "a"); marques(z, o); sciure(o, (10, -15), 120, 900, .6)
    cartouche("a"); fenetre("a", (1.27, .80, .80), (0, 0, 0), 1.5, 1.1, 8.0); plafond("a", 2.2, 1.0); lampe("a", (-.15, .20, .40), (.006, -.002, 0), 18.0, ouv=40, doux=1.0); eclat("a", 15, .80, .20, -.05)
PILES = (17.5, 35.5, 57.5, 90.0, 122.5)                                     # dix rangées, de part et d'autre du milieu ; culées à 158 m
PORTEE = PILES[0]                                                          # demi-longueur de la travée du milieu (m réels)
PROFIL = lambda w, e, c=.10: [(-w+c, -e), (w-c, -e), (w, -e+c), (w, -c), (w-c, 0), (-w+c, 0), (-w, -c), (-w, -e+c)]
def garde(w): return [[(a-.16, -.25), (a+.16, -.25), (a+.16, .85), (a+.11, .90), (a-.11, .90), (a-.16, .85)] for a in (-(w-.02), w-.02)]
TERRE = PROFIL(.34, .75, .06)
def ouvrage(P, r, o):
    w, e = r["w"]/2, r["e"]; balaye("tablier", P, PROFIL(w, e), M["rail"], o); [balaye("parapet", P, g, M["laiton"], o) for g in garde(w)]; Q = P.copy(); Q[:, 2] += .74; balaye("terre-plein", Q, TERRE, M["rail"], o)
def passerelle(u, A, o):
    """passerelle piétonne au-dessus de la rampe et des contre-allées ; une tour d'ascenseur et un escalier à chaque bout."""
    ex, ey = A["ex"], A["ey"]; c = ex*u; H = float(np.interp(u, A["u"], A["z"]))+6.6; P = np.array([(*(c+ey*v), H) for v in np.linspace(-29, 29, 13)]); balaye("passerelle", P, PROFIL(1.7, .8), M["rail"], o); [balaye("garde-corps", P, g, M["laiton"], o) for g in garde(1.7)]; a = math.atan2(ex[1], ex[0])
    for sg in (-1, 1):
        t = bmo("tour", M["rail"], ("b", (0, sg*31.4, (H+4.4)/2), (4.4, 4.4, H+4.4), .14)); poseuv(t, 1.0); v = bmo("vitrage", M["laiton"], ("b", (0, sg*31.4, H+4.5), (4.9, 4.9, .35), .05), *[("t", (x, sg*13.2, 0), (x, sg*13.2, H-.7), .28, 8) for x in (-1.0, 1.0)]); n = 16; e = bmo("escalier", M["rail"], *[("b", (3.4+i*.95, sg*29.6, (H-.3)*(1-(i+.5)/n)), (1.0, 2.4, .42), 0) for i in range(n)]); poseuv(e, 1.0)
        for ob in (t, v, e): ob.data.transform(Matrix.Diagonal((K, K, K, 1))); ob.location = (c[0]*K+o[0], c[1]*K+o[1], .6*K); ob.rotation_euler[2] = a; link(ob)
def vue_b():
    o = C.SITE["b"]; d, z = charge("b"); z = {k: z[k] for k in z.files}; A = np.load(DON+"/b_axe.npz"); u, axe, ex = A["u"], np.c_[A["axe"], A["z"]], A["ex"]; [plaque(p, o) for p in tourne(d["plaques"])]; blocs(z, o); arbres(z, o, "b"); palmiers(np.load(DON+"/b_palmiers.npy"), o)
    au = lambda q: (q[..., 0]*ex[0]+q[..., 1]*ex[1]); haut = lambda q: q[..., 2] > 4; q = z["autos"]; z["autos"] = q[~(haut(q) & (np.abs(au(q)) < PORTEE+3))]; q = z["mats"]; z["mats"] = q[~(haut(q) & (np.abs(au(q)) < PORTEE+1))]; autos(z, o, "b"); lampadaires(z, o, "b"); q = z["marques"]; c_ = q.mean(1); z["marques"] = q[~(haut(c_) & (np.abs(au(c_)) < PORTEE+1.8))]; marques(z, o); sciure(o, (20, -40), 170, 1100, .6)
    r = d["rubans"][0]; P = np.array(r["p"]); s = au(P[:, :2]); w, e = r["w"]/2, r["e"]; at = lambda x: np.array([np.interp(x, s, P[:, i]) for i in range(3)])
    ouvrage(np.vstack([P[s < -PORTEE-.01], at(-PORTEE)]), r, o); ouvrage(np.vstack([at(PORTEE), P[s > PORTEE+.01]]), r, o); piece(at(0), at(PORTEE)-at(-PORTEE), r, o)      # la travée du milieu manque : c'est elle qu'on vient poser
    for sg in (-1, 1): V = P[(s*sg >= 157) & (s*sg < 304)].copy(); V[:, 2] += .02-e; k = V[:, 2] > .75; mur(V[k], w-.35, o); [balaye("bandeau", np.c_[P[(s*sg >= 157) & (s*sg < 290)][:, :2]+A["ey"]*q_*(w-.30), P[(s*sg >= 157) & (s*sg < 290)][:, 2]-e], [(-.12, -.45), (.12, -.45), (.12, 0), (-.12, 0)], M["blanc"], o) for q_ in (-1, 1)]
    for x in PILES:
        for sg in (-1, 1): p = at(sg*x); pile(p, ex, p[2]-e, w, 1, o)
    [passerelle(x, A, o) for x in (-214, 214)]
    crayon(o, (45, 108), (150, 206), 2.2); reglet(o, (74, 96), (196, 204), 2.3); cartouche("b"); brucelles()
    fenetre("b", (-.42, 1.55, .72), (0, 0, 0), 1.5, 1.1, 10.0); plafond("b", 2.8, .6); lampe("b", (-.37, -.20, .33), (-.060, -.030, 0), 32.0, ouv=50, doux=1.0); eclat("b", 50, .60, .17, -.09)
GESTE = {}
def piece(p, d, r, o):
    """la dernière travée : tablier d'érable, garde-corps de laiton ; repère : milieu de la chaussée, x le long de l'ouvrage."""
    a = math.atan2(d[1], d[0]); L = PORTEE-.22; X = np.array([(x, 0, 0) for x in np.linspace(-L, L, 9)]); w, e = r["w"]/2, r["e"]; t = balaye("travee", X, PROFIL(w, e), M["rail"], (0, 0))
    for g in garde(w): q = balaye("parapet_travee", X, g, M["laiton"], (0, 0)); q.parent = t
    Q = X.copy(); Q[:, 2] += .74; q = balaye("terre-plein_travee", Q, TERRE, M["rail"], (0, 0)); q.parent = t
    q = quads("marques_travee", np.array([[(x, v-.085, .012), (x+3, v-.085, .012), (x+3, v+.085, .012), (x, v+.085, .012)] for v in (-5.1, 5.1) for x in (-14.5, -6.5, 1.5, 9.5)])*K, M["brulure"]); link(q); q.parent = t
    t.rotation_mode = "QUATERNION"; GESTE.update(piece=t, base=Matrix.Translation((p[0]*K+o[0], p[1]*K+o[1], p[2]*K)) @ Matrix.Rotation(a, 4, "Z"), w=w)
def axes():
    """repère de la pince dans celui de la travée : écartement, largeur, axe (de la pointe au talon)."""
    z = Vector((math.tan(math.radians(C.PINCE_ANGLE)), math.tan(math.radians(C.PINCE_DEVERS)), 1)).normalized(); x = Vector((0, 1, 0)); x = (x-z*z.y).normalized(); return x, z.cross(x), z
def brucelles():
    """pince brucelles d'acier, 160 mm : deux branches bombées, soudées au talon ; les pointes serrent le garde-corps de la travée. Repère : x = écartement, z = vers le talon (0)."""
    m, nt, p = neuf("inox"); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; t = bruit(nt, q, 70.0, 4.0, .6); nt.links.new(mel(nt, rampe(nt, t, .40, .80), (.66, .67, .69), (.52, .53, .55)), p.inputs["Base Color"]); p.inputs["Metallic"].default_value = 1.0; nt.links.new(rampe(nt, t, .35, .80, .20, .32), p.inputs["Roughness"])
    T = np.r_[np.arange(0, 12, .4), np.arange(12, 158, .55), 158.0]; f = lambda k: np.interp(T, *zip(*k)); lis = lambda y: np.convolve(np.pad(y, 9, "edge"), np.ones(19)/19, "valid"); X0, W, E = lis(f([(0, .17), (5, .24), (22, 1.7), (52, 4.7), (84, 6.3), (112, 5.0), (146, .6), (158, .02)])), lis(f([(0, .26), (5, .40), (26, 1.35), (58, 3.2), (82, 4.0), (112, 4.1), (150, 3.8), (158, 3.2)])), lis(f([(0, .30), (10, .55), (40, 1.0), (80, 1.3), (158, 1.3)])); X0[:5] = .17; G = np.where((T > 62) & (T < 97), .18*(np.abs(((T-62)/2.4) % 1-.5)*2-.5), 0); n = len(T); GESTE["bras"] = []
    for sg in (-1, 1):
        V, F = [], []
        def bande(P):                                                       # une bande lisse de la pointe au talon ; bandes voisines séparées : arêtes vives
            k, o = P.shape[1], len(V); V.extend((sg*x*K, y*K, z*K) for x, y, z in P.reshape(-1, 3)); q_ = [(o+i*k+a, o+i*k+a+1, o+(i+1)*k+a+1, o+(i+1)*k+a) for i in range(n-1) for a in range(k-1)]; F.extend(q_ if sg > 0 else [c[::-1] for c in q_])
        z = T-158; u = np.linspace(-1, 1, 11); dehors = np.stack([X0[:, None]+(E+G)[:, None]*(.62+.38*(1-u**2)), W[:, None]*u, np.repeat(z[:, None], 11, 1)], -1); w1 = W*.90; dedans = np.stack([np.repeat(X0[:, None], 2, 1), np.stack([w1, -w1], 1), np.repeat(z[:, None], 2, 1)], -1); cote = lambda s_: np.stack([np.stack([X0+(E+G)*.62, X0+E*.16, X0], 1), np.stack([s_*W, s_*W, s_*w1], 1), np.repeat(z[:, None], 3, 1)], -1)
        bande(dehors); bande(cote(1)); bande(dedans); bande(cote(-1)[:, ::-1])
        for i in (0, n-1): o_ = len(V); R = [(sg*x*K, y*K, zz*K) for x, y, zz in np.vstack([dehors[i], dedans[i]])]; V.extend(R); c = tuple(range(o_, o_+len(R))); F.append(c if (i == 0) == (sg < 0) else c[::-1])
        ob = mesh("branche", V, F, m, True); ob.rotation_mode = "QUATERNION"; GESTE["bras"].append((sg, ob))
    B = GESTE["base"]; ex, _, ez = axes(); P = B @ (Vector((0, -(GESTE["w"]-.02), .3))*K+ez*.045); N = (B.to_3x3() @ -ex).normalized(); d = miroir(P, N, Vector(C.camera(50, "b")["p"])+Vector((*C.SITE["b"], 0))); print("INFO reflet de la pince : hauteur %.1f degres, cap %.0f" % (math.degrees(math.asin(d.z)), math.degrees(math.atan2(d.x, d.y)) % 360)); carte("eclat_pince", P+d*.75, P, .26, .30, 1.0, (.80, .90, 1.0), (d.y, -d.x, 0))
def geste(f):
    if not GESTE: return
    pc, to, ouv = C.pince(f); rep = lambda q: GESTE["base"] @ Matrix.Translation((q[0]*K, q[1]*K, q[2]*K)) @ Matrix.Rotation(math.radians(q[3]), 4, "Z") @ Matrix.Rotation(math.radians(q[4]), 4, "Y"); W = rep(pc); t = GESTE["piece"]; t.location, t.rotation_quaternion = W.to_translation(), W.to_quaternion()
    T = rep(to) @ Matrix.Translation((0, -(GESTE["w"]-.02)*K, .30*K)) @ Matrix(axes()).transposed().to_4x4() @ Matrix.Translation((0, 0, 158*K))
    for sg, ob in GESTE["bras"]: Q = T @ Matrix.Rotation(-sg*ouv/158.0, 4, "Y"); ob.location, ob.rotation_quaternion = Q.to_translation(), Q.to_quaternion()
def mur(V, w, o):
    """culée : prisme plein du sol au tablier."""
    n = len(V); d = np.gradient(V[:, :2], axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; q = np.stack([-d[:, 1], d[:, 0]], -1); G, D = V.copy(), V.copy(); G[:, :2] += q*w; D[:, :2] -= q*w; g0, d0 = G.copy(), D.copy(); g0[:, 2] = d0[:, 2] = .3; X = np.concatenate([G, g0, D, d0]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(V[:, :2], axis=0).T))]; F, U = [], []
    for i in range(n-1): F += [(i, i+1, n+i+1, n+i), (2*n+i+1, 2*n+i, 3*n+i, 3*n+i+1)]; U += [(s[i], G[i, 2]), (s[i+1], G[i+1, 2]), (s[i+1], .3), (s[i], .3), (s[i+1], D[i+1, 2]), (s[i], D[i, 2]), (s[i], .3), (s[i+1], .3)]
    F += [(0, n, 3*n, 2*n), (n-1, 2*n+n-1, 3*n+n-1, n+n-1)]; U += [(0, 0), (0, 1), (1, 1), (1, 0)]*2; L = np.array(F).ravel(); ob = link(maille("culee", X*K, L, np.arange(0, len(L), 4), None, [M["rail"]], None, U, np.tile([.93, 1, .5], (len(F), 1)))); ob.location = (*o, 0)
def pile(p, d, h, w, typ, o):
    """une rangée : chevêtre d'érable sur quatre fûts tournés."""
    a = math.atan2(d[1], d[0]); c = bmo("chevetre", M["rail"], ("b", (0, 0, h-.62), (1.7, w*1.80, 1.24), .12), ("b", (0, 0, .75), (2.2, w*1.62, .5), .08)); poseuv(c, 1.0); t = bmo("futs", M["rail"], *[("t", (0, y*w, .4), (0, y*w, h-1.1), .62, 18) for y in (-.72, -.24, .24, .72)]); poseuv(t, 1.0, (.90, 1, .5))
    for ob in (c, t): ob.data.transform(Matrix.Diagonal((K, K, K, 1))); ob.location = (p[0]*K+o[0], p[1]*K+o[1], 0); ob.rotation_euler[2] = a; link(ob)
# ================================================================ C
def resine_mer(o):
    """mer de résine : une couche claire sur le fond de bois teinté près du rivage, sombre au large ; fond en gradins (courbes de profondeur)."""
    m, nt, p = neuf("mer"); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; im = nd(nt, "ShaderNodeTexImage", {0: nd(nt, "ShaderNodeMapping", {0: q, 1: (900/1400, 700/1400, 0), 3: (1/1.4, 1/1.4, 1)}).outputs[0]}, extension="EXTEND"); im.image = bpy.data.images.load(DON+"/c_fond.png"); im.image.colorspace_settings.name = "Non-Color"; dm = ma(nt, "MULTIPLY", im.outputs[0], 255.0)
    dm = ma(nt, "ADD", dm, ma(nt, "MULTIPLY", ma(nt, "SUBTRACT", bruit(nt, q, 26.0, 3.0), .5), 16.0)); g = ma(nt, "ADD", ma(nt, "MULTIPLY", rampe(nt, dm, 7, 9), .34), ma(nt, "ADD", ma(nt, "MULTIPLY", rampe(nt, dm, 21, 24), .33), ma(nt, "MULTIPLY", rampe(nt, dm, 44, 48), .33)))
    c = mel(nt, g, (.050, .070, .062), (.0030, .0085, .0125)); nt.links.new(c, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .03; p.inputs["IOR"].default_value = 1.5
    v = nd(nt, "ShaderNodeMapping", {0: q, 2: (0, 0, math.radians(28)), 3: (1, .34, 1)}).outputs[0]; h = ma(nt, "ADD", bruit(nt, v, 46.0, 2.0, .45, .3), ma(nt, "MULTIPLY", bruit(nt, v, 190.0, 1.5, .5), .13)); nt.links.new(relief(nt, h, .00030), p.inputs["Normal"]); return m
def ossature(c, o):
    """immeuble en chantier : planchers d'érable, poteaux de laiton, noyau plein."""
    la, lb, H = c["la"], c["lb"], 3.3; nz = c["nv"]; z0 = c["z"]; f = []; g = []; r = np.random.default_rng(int(la*10))
    for k in range(nz+1): f.append(("b", (r.normal(0, .08), r.normal(0, .08), k*H+.2), (la+1.2, lb+1.2, .46), .07))
    for x in np.linspace(-la/2+1, la/2-1, max(3, round(la/7.5)+1)):
        for y in np.linspace(-lb/2+1, lb/2-1, 4): g.append(("t", (x, y, 0), (x, y, nz*H+(r.uniform(.5, 2.4) if r.random() < .6 else .2)), .26, 6))
    a = bmo("planchers", M["rail"], *f, ("b", (0, 0, (nz*H+4)/2), (6.8, 6.0, nz*H+4), .1)); b = bmo("poteaux", M["laiton"], *g)
    poseuv(a, 1.0)
    for ob in (a, b): ob.data.transform(Matrix.Diagonal((K, K, K, 1))); ob.location = (c["c"][0]*K+o[0], c["c"][1]*K+o[1], z0*K); ob.rotation_euler[2] = math.radians(c["a"]); link(ob)
def grue(g, o):
    """grue de laiton, treillis soudé au fil."""
    x, y, z, h, cap, lf = (float(q) for q in g[:6]); T = []; t = lambda a, b, r=.12: T.append(("t", a, b, r, 5)); w = 1.0
    for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)): t((sx*w, sy*w, 0), (sx*w, sy*w, h+2), .17)
    n = int(h/2.4)
    for k in range(n):
        a, b = k*h/n, (k+1)*h/n; s = 1 if k % 2 else -1
        for i in range(4): p, q = [((1, 1), (1, -1), (-1, -1), (-1, 1))[(i+j) % 4] for j in (0, 1)]; p, q = (p, q) if s > 0 else (q, p); t((p[0]*w, p[1]*w, a), (q[0]*w, q[1]*w, b), .085)
    for sg, L in ((1, lf), (-1, 14.0)):
        nn = max(3, int(L/3.0))
        for sy in (-.75, .75): t((0, sy, h+.6), (sg*L, sy, h+.6), .13)
        t((0, 0, h+2.1), (sg*L, 0, h+(1.5 if sg > 0 else .9)), .13)
        for k in range(nn): a, b = sg*k*L/nn, sg*(k+1)*L/nn; [(t((a, sy, h+.6), ((a+b)/2, 0, h+2.0), .075), t(((a+b)/2, 0, h+2.0), (b, sy, h+.6), .075)) for sy in (-.75, .75)]
    t((0, 0, h), (0, 0, h+7.6), .22); t((0, 0, h+7.4), (lf*.62, 0, h+1.9), .08); t((0, 0, h+7.4), (-13, 0, h+1.5), .08); T.append(("b", (-12.6, 0, h-.4), (2.6, 1.7, 2.4), .1)); T.append(("b", (.9, 1.3, h-.3), (1.5, 1.3, 2.0), .1)); t((lf*.7, 0, h+.6), (lf*.7, 0, h*.55), .05)
    ob = bmo("grue", M["laiton"], *T); ob.data.transform(Matrix.Diagonal((K, K, K, 1))); ob.location = (x*K+o[0], y*K+o[1], z*K); ob.rotation_euler[2] = math.radians(cap); link(ob)
def palmiers(Q, o):
    """cocotiers de laiton gravé : palmes découpées dans une feuille, stipe en fil."""
    r = np.random.default_rng(12); V, F = [], []; T = []; vv = lambda p: Vector((p[0], p[1], p[2]))
    for x, y, z, h, inc, vers in Q:
        a = math.radians(vers); s = h*math.tan(math.radians(inc)); di = Vector((math.cos(a), math.sin(a), 0)); base = Vector((x, y, z)); P = [base+di*s*(t_**1.8)+Vector((0, 0, h*t_)) for t_ in (0, .33, .67, 1)]
        for i in range(3): T.append(("t", tuple(P[i]), tuple(P[i+1]), .27-.05*i, 6, .22-.05*i))
        S_ = P[-1]; e = h/14.0; n = int(r.integers(9, 13)); a0 = r.random()*6.28
        for k in range(n):
            b = a0+k*math.tau/n+r.normal(0, .12); L = e*r.uniform(4.3, 5.9); u0 = r.uniform(.30, 1.10); dd = Vector((math.cos(b), math.sin(b), 0)); nn = Vector((-dd.y, dd.x, 0)); q = lambda t_: S_+dd*L*t_*(1-.12*t_*t_)+Vector((0, 0, L*(u0*t_-1.05*t_*t_))); m = 11
            for j in range(m):
                t0, t1 = (j+.15)/m, (j+.85)/m; p0, p1 = q(t0), q(t1); lg = L*.30*math.sin(math.pi*(.12+.86*(t0+t1)/2))**.8
                i0 = len(V); V += [p0-nn*.05, p1-nn*.05, p1+nn*.05, p0+nn*.05]; F.append((i0, i0+1, i0+2, i0+3))
                for sg in (-1, 1): i0 = len(V); V += [p0, p1, p1+nn*sg*lg+(p1-p0)*.9-Vector((0, 0, lg*.42)), p0+nn*sg*lg*.94+(p1-p0)*.9-Vector((0, 0, lg*.42))]; F.append((i0, i0+1, i0+2, i0+3))
    ob = mesh("palmes", [v*K for v in V], F, laiton("palme", .36, (.66, .47, .20))); ob.location = (*o, 0); st = bmo("stipes", M["laiton"], *T, lisse=True); st.data.transform(Matrix.Diagonal((K, K, K, 1))); st.location = (*o, 0); link(st)
def pirogue(p, cap, lg, o):
    """pirogue taillée dans le noyer, fanal de laiton."""
    n, V, F = 15, [], []; W, H = .62, .95
    for i in range(n):
        t = i/(n-1)*2-1; w = W*(1-abs(t)**2.6)**.8+.02; zq = H*(.62+.38*abs(t)**2.2); x = t*lg/2; pr = [(-w, zq), (-w*.86, zq*.42), (-w*.40, -.12), (w*.40, -.12), (w*.86, zq*.42), (w, zq), (w*.80, zq), (w*.66, zq*.46), (w*.28, .10), (-w*.28, .10), (-w*.66, zq*.46), (-w*.80, zq)]; V += [(x, a, b) for a, b in pr]
    m = 12
    for i in range(n-1): F += [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for j in range(m)]
    F += [tuple(range(m))[::-1], tuple((n-1)*m+j for j in range(m))]; ob = mesh("pirogue", [tuple(c*K for c in v) for v in V], F, fil("noyer", "black_walnut_veneer_01", .12, (.62, .46, .36), (.35, .2)), True); b = bmo("bancs", M["rail"], *[("b", (x, 0, .62), (.34, 1.02, .10), .02) for x in (-2.6, -.4, 2.2)], ("t", (3.4, 0, .1), (3.4, 0, 2.5), .05, 6)); poseuv(b, 1.0); b.data.transform(Matrix.Diagonal((K, K, K, 1))); fe = bmo("fanal", material("fanal", (1, .7, .4), .3, 0.0, Emission_Color=(1.0, .60, .27, 1), Emission_Strength=26.0), ("s", (3.4, 0, 2.62), .17, 1.0), lisse=True); fe.data.transform(Matrix.Diagonal((K, K, K, 1)))
    for q in (ob, b, fe): q.location = (p[0]*K+o[0], p[1]*K+o[1], 0); q.rotation_euler[2] = math.radians(cap); 
    link(b); link(fe)
def pierres(n, graine, mat, sub=4):
    """blocs de granit cassés : quelques plans de coupe francs sur une forme inégale."""
    r = np.random.default_rng(graine); O = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=.5); N = r.normal(0, 1, (11, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; d = r.uniform(.27, .44, 11); e = r.uniform(.8, 1.35, 3)
        for v in bm.verts:
            p = np.array(v.co)
            for a, b in zip(N, d): p = p-a*max(0, p@a-b)
            q = Vector(p*e); v.co = q+mathutils.noise.noise_vector(q*5+Vector((i*7, 0, 0)))*.030+mathutils.noise.noise_vector(q*17+Vector((0, i*5, 0)))*.010
        me = bpy.data.meshes.new("granit"); bm.to_mesh(me); bm.free(); me.materials.append(mat); O.append(bpy.data.objects.new("granit", me))
    return O
def granit():
    """granit : mouchetures noires et blanches, ton propre à chaque bloc, quelques cassures brillantes, pied sombre et mouillé au contact de la résine."""
    m = pbr("granit", "rock_surface", 1.3, "Object", 1.3, tint=(1.6, 1.64, 1.68), blend=.3); nt = m.node_tree; p = principled(m); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; al = nd(nt, "ShaderNodeObjectInfo").outputs["Random"]; geo = nd(nt, "ShaderNodeNewGeometry"); c = p.inputs["Base Color"].links[0].from_socket
    c = mel(nt, 1.0, c, mel(nt, rampe(nt, bruit(nt, q, 9.0, 2.0, .6), .36, .64), (.80, .80, .82), (1.24, 1.21, 1.16)), "MULTIPLY"); n1, n2 = bruit(nt, q, 27.0, 1.5, .6), bruit(nt, nd(nt, "ShaderNodeVectorMath", {0: q, 1: (3.1, 7.7, 5.3)}, operation="ADD").outputs[0], 31.0, 1.5, .6)
    c = mel(nt, ma(nt, "MULTIPLY", rampe(nt, n1, .56, .62), .78), c, (.018, .018, .021)); c = mel(nt, ma(nt, "MULTIPLY", rampe(nt, n2, .57, .63), .70), c, (.50, .48, .45)); c = nd(nt, "ShaderNodeHueSaturation", {"Value": rampe(nt, al, 0, 1, .74, 1.22), "Color": c}).outputs[0]
    f = nd(nt, "ShaderNodeVectorMath", {0: nd(nt, "ShaderNodeVectorMath", {0: geo.outputs["True Normal"], 1: (2.3, 2.3, 2.3)}, operation="MULTIPLY").outputs[0], 1: nd(nt, "ShaderNodeCombineXYZ", {0: ma(nt, "MULTIPLY", al, 17.0)}).outputs[0]}, operation="ADD").outputs[0]; k = rampe(nt, bruit(nt, f, 1.0, 0.0), .50, .60); ru = ma(nt, "SUBTRACT", .74, ma(nt, "MULTIPLY", k, .40)); z = nd(nt, "ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}).outputs[2]
    eau = rampe(nt, ma(nt, "ADD", ma(nt, "MULTIPLY", z, 200.0), ma(nt, "MULTIPLY", ma(nt, "SUBTRACT", bruit(nt, q, 5.0, 2.0), .5), .5)), 2.45, 2.95, 1.0, 0.0); c = mel(nt, 1.0, c, mel(nt, eau, (1, 1, 1), (.26, .27, .29)), "MULTIPLY"); ru = ma(nt, "SUBTRACT", ru, ma(nt, "MULTIPLY", eau, ma(nt, "SUBTRACT", ru, .22)))
    nt.links.new(c, p.inputs["Base Color"]); nt.links.new(ru, p.inputs["Roughness"]); return m
def patine(mat, t):
    """la même matière, teinte par t."""
    m = mat.copy(); nt = m.node_tree; p = principled(m); l = p.inputs["Base Color"].links[0]; c = mel(nt, 1.0, l.from_socket, t, "MULTIPLY"); nt.links.new(c, p.inputs["Base Color"]); return m
def rivage(o):
    """petite maquette de détail au 1/200, posée devant la ville : enrochements de granit, escalier, promenade, gazon, cocotiers de laiton, bancs, jeu, voitures. Repère : mètres réels, x le long du rivage (bout droit = 25), y vers la terre."""
    q = C.DETAIL; E = 5*K; ca = math.radians(q["cap"]); W = Matrix.Translation((q["c"][0]+o[0], q["c"][1]+o[1], 0)) @ Matrix.Rotation(-ca, 4, "Z") @ Matrix.Translation((-25*E, 0, 0)); S_ = W @ Matrix.Diagonal((E, E, E, 1)); r = np.random.default_rng(31); xs = np.linspace(-25, 25, 41); riv = lambda x: 5.9+.45*np.sin(x*.21+1.0)+.25*np.sin(x*.55)
    def pl(P, z0, z1, m, b=.03):                                            # plaque découpée : contour en mètres réels, cotes en mètres réels
        ob = plaque(dict(a=[[(x*5, y*5) for x, y in P]], z0=z0*5, z1=z1*5, b=b*5, m=m, fil=0.0), (0, 0)); ob.matrix_world = W @ Matrix.Translation((0, 0, (z0+z1)/2*E)); return ob
    def ps(ob, bois=False): (poseuv(ob, .2) if bois else None); ob.matrix_world = S_; link(ob); return ob
    ruban = lambda a, b: [(x, riv(x)+a) for x in xs]+[(x, riv(x)+b) for x in xs[::-1]]
    pl([(-25, 0), (25, 0), (25, 20), (-25, 20)], 0, 1.9, "socle1", .06); pl([(-24.9, .1), (24.9, .1), *[(x, riv(x)+.6) for x in xs[::-1]]], 1.9, 2.25, "resine2", .05); pl([(x, riv(x)) for x in xs]+[(25, 20), (-25, 20)], 1.9, 4.45, "socle2", .05)
    pl(ruban(.15, .42), 4.45, 4.86, "blanc", .04); pl(ruban(.42, 3.45), 4.45, 4.62, "blanc", .02); pl(ruban(3.45, 3.56), 4.45, 4.72, "laiton", .01); pl(ruban(3.6, 8.4), 4.45, 4.66, "vert", .03); pl([(x, riv(x)+8.6) for x in xs]+[(24.9, 19.9), (-24.9, 19.9)], 4.45, 4.58, "erable2", .02)
    J = [[(x-.03, riv(x)+.45, 4.632), (x+.03, riv(x)+.45, 4.632), (x+.03, riv(x)+3.42, 4.632), (x-.03, riv(x)+3.42, 4.632)] for x in np.arange(-24, 25, 1.5)]+[[(x-.05, 15.1, 4.592), (x+.05, 15.1, 4.592), (x+.05, 19.6, 4.592), (x-.05, 19.6, 4.592)] for x in np.arange(-22, 25, 2.7)]; ps(quads("joints", np.array(J), M["brulure"]))
    xe = 12.2; ye = float(riv(xe)); ps(bmo("contremarches", M["b4"], *[("b", (xe, ye+.25-.42*i, (4.52-.34*i+1.9)/2), (3.4, .43, 4.52-.34*i-1.9), .008) for i in range(7)]), True); ps(bmo("escalier", M["uni"], *[("b", (xe, ye+.20-.42*i, 4.565-.34*i), (3.4, .56, .11), .022) for i in range(7)], *[("b", (xe+a*1.85, ye-1.2, 3.1), (.28, 3.2, 2.4), .03) for a in (-1, 1)]), True); pl([(xe-3.4, ye-4.4), (xe+3.6, ye-4.2), (xe+3.0, ye-1.4), (xe-2.8, ye-1.2)], 2.2, 2.36, "erable2", .05)
    pm = granit(); g = pierres(9, 5, pm); P, Z = [], []
    for ligne, (dy, z, t) in enumerate(((-3.7, 2.35, 1.35), (-2.75, 2.75, 1.7), (-1.85, 3.25, 1.8), (-1.0, 3.8, 1.75), (-.25, 4.25, 1.35))):
        for x in np.arange(-24.3, 24.6, t*.92):
            x += r.normal(0, .16)+ligne*.4; y = float(riv(x))+dy+r.normal(0, .16)
            if abs(x-xe) < 2.3+.45*(dy < -2) or abs(x) > 24.6: continue
            P.append(S_ @ Vector((x, y, z+r.normal(0, .10)))); Z.append(t*r.uniform(.82, 1.22)*E)
    scatter("enrochements", g, np.array(P), r.random((len(P), 3))*6.28, np.array(Z))
    PA = [(x+r.normal(0, .5), float(riv(x))+y+r.normal(0, .2), 4.6, h, r.uniform(3, 11), r.uniform(150, 330)) for x, y, h in ((-19, 4.4, 10), (-11, 7.6, 11.5), (-5.5, 4.3, 9.4), (.8, 7.4, 11.8), (5.4, 4.4, 9.8), (10.6, 7.2, 11.0), (16.6, 4.5, 9.0), (19.6, 7.6, 10.4))]
    n0 = len(bpy.context.scene.collection.objects); palmiers(PA, (0, 0)); [setattr(ob, "matrix_world", W @ Matrix.Scale(5.0, 4)) for ob in list(bpy.context.scene.collection.objects)[n0:]]
    for x in (-16, -8, 2.8, 8.2, 18.2): y = float(riv(x))+3.05; ps(bmo("banc", M["rail"], ("b", (x, y, 5.06), (1.9, .46, .09), .015), ("b", (x, y+.24, 5.36), (1.9, .07, .42), .015)), True); ps(bmo("pieds", M["laiton"], *[("b", (x+a, y, 4.82), (.08, .40, .42), .01) for a in (-.7, .7)]))
    x, y = 14.6, float(riv(14.6))+6.0; ps(bmo("jeu", M["laiton"], *[("t", (x+a, y+b, 4.6), (x+a, y, 7.0), .055, 8) for a in (-1.5, 1.5) for b in (-.8, .8)], ("t", (x-1.6, y, 7.0), (x+1.6, y, 7.0), .055, 8), *[("t", (x+a, y, 7.0), (x+a, y-.1, 5.25), .022, 5) for a in (-.95, -.45, .45, .95)])); ps(bmo("sieges", M["b4"], *[("b", (x+a, y-.1, 5.22), (.6, .26, .06), .01) for a in (-.7, .7)]), True)
    # quatre voitures dans le champ, jamais deux pareilles : (place, recul, cap, longueur, hauteur, pavillon : longueur et place, bois)
    verre = material("vitrage", (.010, .012, .015), .10); pneu = material("pneu", (.020, .018, .016), .6)
    for x, y, cap, lg, ht, lp, dp, bois in ((22.55, 17.5, 94, 4.25, 1.44, 2.30, -.20, M["b0"]), (17.45, 16.7, 4, 4.55, 1.40, 2.45, -.25, M["b4"]), (11.95, 17.2, 84, 3.70, 1.56, 2.35, -.35, M["laiton"]), (8.75, 17.6, 91, 4.70, 1.82, 3.10, -.55, M["b0"])):
        q = S_ @ Matrix.Translation((x, y, 4.58)) @ Matrix.Rotation(math.radians(cap), 4, "Z"); hc = .84; hv = ht-hc-.07; ro = [-lg*.31, lg*.32]; lt = lp*.80
        a = bmo("caisse", bois, ("b", (0, 0, .43), (lg, 1.76, .42), .12), ("b", (0, 0, .70), (lg*.97, 1.70, .30), .11, .93), ("b", (dp, 0, ht-.05), (lt, 1.34, .10), .045), ("b", (dp-.05, 0, hc+hv/2), (.10, 1.555, hv), 0, .80)); poseuv(a, .2)
        b = bmo("vitres", verre, ("b", (dp, 0, hc+hv/2), (lp, 1.54, hv+.02), .03, .80), *[("b", (sg*(lg/2-.01), 0, .38), (.06, 1.34, .13), .02) for sg in (-1, 1)])
        c = bmo("roues", pneu, *[("t", (u_, sg*.72, .33), (u_, sg*.90, .33), .33, 28) for u_ in ro for sg in (-1, 1)]); e = bmo("moyeux", M["laiton"], *[("t", (u_, sg*.89, .33), (u_, sg*.92, .33), .17, 20) for u_ in ro for sg in (-1, 1)], *[("s", (sg*(lg/2-.03), v_, .63), .10, .8) for sg in (-1, 1) for v_ in (-.62, .62)])
        for ob in (a, b, c, e): ob.matrix_world = q; link(ob)
def vue_c():
    a_ = math.radians(C.P4_CAP); o = C.SITE["c"]; d, z = charge("c"); P = json.load(open(DON+"/c_plus.json")); M0 = dict(M); M.update({k: patine(M[k], (.70, .58, .46)) for k in ("sol0", "sol1", "sol2", "quai", "marche", "b0", "b1", "b2", "b3", "b4", "b5", "erable")}); [plaque(p, o) for p in d["plaques"]]; blocs(z, o); arbres(z, o, "c", lambda T: np.where(np.hypot(T[:, 0]+790, T[:, 1]-470) < 700, .45, .8)); autos(z, o, "c"); lampadaires(z, o, "c"); [ossature(c, o) for c in P["chantiers"]]; [grue(g, o) for g in np.load(LIB+"/p4_donnees/semis.npz")["grues"]]; n0 = len(bpy.context.scene.collection.objects); palmiers(np.load(DON+"/c_palmiers.npy"), o); [setattr(ob, "visible_glossy", False) for ob in list(bpy.context.scene.collection.objects)[n0:]]; pirogue(*C.PIROGUE, o)
    mesh("mer", [tuple(Vector(C.P4_P0[:2]+(0,))+Vector((math.sin(a_), math.cos(a_), 0))*x+Vector((math.cos(a_), -math.sin(a_), 0))*y) for x, y in ((-1.5, -4), (-1.5, 4), (2.735, 4), (2.735, -4))], [(0, 1, 2, 3)], resine_mer(o)).location = (*o, 0)
    M.update(M0); rivage(o); cartouche("c"); fenetre_c(o); fenetre("c", (.55, -.45, .75), (-.25, .25, 0), 1.5, .9, 14.0, (.34, .52, 1.0), False); fenetre("c", (-1.25, 1.0, .55), (-.45, .35, 0), 1.2, .9, 3.0, (.42, .58, 1.0), False); plafond("c", 14.0, 0, 0); eclat("c", 80, .42, .16, -.03, (1.0, .95, .88)); LUEUR.append((lampe("c", (-.06, .50, .33), (-.31, .39, 0), 9.5), 9.5)); LUEUR.append((lampe("c", (-.62, 1.02, .36), (-.520, .490, .02), 5.0, ouv=34, doux=1.0), 5.0))
LUEUR = []                                                                 # la lampe restée loin à gauche : elle s'éteint d'elle-même pendant la descente
def fenetre_c(o):
    """au bout de la table : baguette de noyer, puis les montants de la fenêtre (très flous), devant le ciel du plan 4."""
    a = math.radians(C.P4_CAP); av, dr = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0)); p0 = Vector((C.P4_P0[0]+o[0], C.P4_P0[1]+o[1], 0)); rz = math.atan2(dr.y, dr.x); m = material("montant", (.020, .021, .024), .5)
    for d, l, L, h, z in ((2.74, .03, 7.0, .0108, .0054), (2.95, .06, 7.0, .05, -.035)): b = box("baguette", (L, l, h), tuple(p0+av*d+Vector((0, 0, z))), M["socle"], .002); b.rotation_euler[2] = rz
    for x in (1.21,): b = box("montant", (.050, .045, 3.0), tuple(p0+av*3.0+dr*x+Vector((0, 0, 1.45))), m, .003); b.rotation_euler[2] = rz
for v in VU: globals()["vue_"+v]()
# ================================================================ caméra et image
cam = camera(85, 8.0, clip=(.004, 60))                                      # le ciel de la fenêtre est calculé par Cycles : les silhouettes floues restent propres
def animate(f):
    v = VU[0] if len(VU) == 1 else C.vue(f); c = C.camera(f, v); x, y = C.SITE[v]; p = (c["p"][0]+x, c["p"][1]+y, c["p"][2]); q = (c["q"][0]+x, c["q"][1]+y, c["q"][2]); n = c["net"]; n = n if isinstance(n, float) else (n[0]+x, n[1]+y, n[2]); aim(cam, p, q, c["foc"], n, c["roulis"], .35 if v != "c" else .35*max(0, min(1, (104-f)/20)), f)
    cam.data.dof.aperture_fstop = c["n"]; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    geste(f)
    for l, E in LUEUR: l.data.energy = E*C.lueur(f); l.data.keyframe_insert("energy", frame=f)
    FOND.inputs[1].default_value = 1.0 if v == "c" else .25; FOND.inputs[1].keyframe_insert("default_value", frame=f)
run("n8", C.LAST, animate, [cam]+([GESTE["piece"]]+[ob for _, ob in GESTE["bras"]] if GESTE else []), blur=.5 if len(VU) == 1 or os.environ.get("N8_FLOU") else 0.0, bounces=(5, 3, 3, 1, 4), clamp_indirect=4.0)
