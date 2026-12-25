"""Plan n8 « La maquette » : Libreville en bois au 1/1000. Trois vues coupées sur les mots : carrefour Acaé, échangeur du Camp de Gaulle, front de mer.
Les pièces viennent des vraies cartes (plans/n8_prep.py → lib/n8_donnees). Chaque maquette est posée à part dans la scène (n8_commun.SITE) ; on ne construit que celles des images demandées."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"), os.path.dirname(os.path.abspath(__file__))]
from b3d import *
import bmesh, numpy as np, n8_commun as C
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
def fil(nom, aid, size=.42, teinte=(1, 1, 1), rug=(.40, .20), uv=False, vernis=.0, tranche=None, grain=1.0, sature=1.0, pore=.35, feuille=0.0):
    """bois en long : photo de placage ; uv : pièces massives (coordonnées en mètres réels, ton propre à chaque pièce) ; sinon plaque plane, fil donné par la couleur de l'objet.
    tranche : ce qu'on voit sur les côtés d'une plaque (« brule » : découpe laser ; « plis » : contreplaqué ; « lame » : lamellé)."""
    m, nt, p = neuf(nom); geo = nd(nt, "ShaderNodeNewGeometry")
    if uv: v = nd(nt, "ShaderNodeMapping", {0: nd(nt, "ShaderNodeUVMap", uv_map="UV").outputs[0], 3: (K/size,)*3}).outputs[0]
    else:
        oi = nd(nt, "ShaderNodeObjectInfo"); co = nd(nt, "ShaderNodeSeparateColor", {0: oi.outputs["Color"]}); r = nd(nt, "ShaderNodeVectorRotate", {"Vector": nd(nt, "ShaderNodeTexCoord").outputs["Object"], "Angle": ma(nt, "MULTIPLY", co.outputs[0], math.tau)}, rotation_type="Z_AXIS").outputs[0]
        v = nd(nt, "ShaderNodeVectorMath", {0: nd(nt, "ShaderNodeVectorMath", {0: r, 1: (1/size,)*3}, operation="MULTIPLY").outputs[0], 1: nd(nt, "ShaderNodeCombineXYZ", {0: ma(nt, "MULTIPLY", oi.outputs["Random"], 37.0), 1: ma(nt, "MULTIPLY", oi.outputs["Random"], 91.0)}).outputs[0]}, operation="ADD").outputs[0]
    c = image(nt, v, aid, "diff"); c = mel(nt, 1.0, c, teinte, "MULTIPLY"); g = nd(nt, "ShaderNodeRGBToBW", {0: c}).outputs[0]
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
        elif tranche == "plis": b = mel(nt, rampe(nt, ma(nt, "PINGPONG", ma(nt, "MULTIPLY", z, 1/.00046), 1.0), .40, .60), (.20, .105, .05), (.46, .29, .16))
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
def matieres():
    ply = lambda n, t: fil(n, "plywood", .34, t, (.46, .16), tranche="plis", pore=.25, grain=1.3, sature=.88); rue = lambda n: fil(n, "ash_veneer", .50, (.64, .60, .56), (.48, .16), tranche="plis", pore=.7)
    M.update(socle=rue("socle"), marche=rue("marche"), quai=rue("quai"), sol0=ply("sol0", (.86, .95, 1.10)), sol1=ply("sol1", (.97, 1.06, 1.22)), sol2=ply("sol2", (1.08, 1.17, 1.32)),
             nu=fil("nu", "ash_veneer", .60, (.60, .54, .49), (.46, .16), tranche="plis", pore=.7, feuille=.21),
             erable=fil("erable", "white_maple_veneer", .45, (1.0, .97, .92), (.36, .18), vernis=.10, tranche="lame", grain=.8, pore=.26), erable2=fil("erable2", "white_maple_veneer", .40, (.93, .84, .72), (.36, .18), vernis=.10, tranche="lame", grain=.8, pore=.26), vert=fil("vert", "ash_veneer", .40, (.25, .35, .20), (.50, .2), tranche="lame", pore=.6),
             resine=resine("resine", .00006, 90.0), laiton=laiton("laiton"), laiton2=brosse("laiton2"), brulure=material("brulure", (.085, .045, .022), .7), rail=fil("rail", "white_maple_veneer", .45, (1.0, .97, .92), (.36, .18), uv=True, vernis=.10, tranche="lame", grain=.8, pore=.26),
             b0=fil("b0", "white_maple_veneer", .42, (.80, .71, .60), uv=True, pore=.25), b2=fil("b2", "okoume_veneer", .42, (.74, .74, .72), uv=True, pore=.6, sature=.9), b4=fil("b4", "cherry_veneer", .42, (.60, .57, .56), uv=True, pore=.35, sature=.9), b1=bout("b1", (.40, .29, .19), (.24, .155, .09)), b3=bout("b3", (.31, .19, .12), (.17, .095, .056)), b5=bout("b5", (.28, .165, .095), (.15, .078, .042)))
def perle(nom, clair, sombre, rug=.45):
    """bille tournée : cernes autour de l'axe."""
    m, nt, p = neuf(nom); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; r = nd(nt, "ShaderNodeObjectInfo").outputs["Random"]; o = nd(nt, "ShaderNodeVectorMath", {0: q, 1: nd(nt, "ShaderNodeCombineXYZ", {0: ma(nt, "MULTIPLY", r, 9.0), 1: ma(nt, "MULTIPLY", r, 3.0), 2: ma(nt, "MULTIPLY", r, 17.0)}).outputs[0]}, operation="ADD").outputs[0]
    w = nd(nt, "ShaderNodeTexWave", {"Vector": o, "Scale": 1.1, "Distortion": 3.0, "Detail": 2.0, "Detail Scale": .7}, wave_type="RINGS", rings_direction="X", wave_profile="SAW").outputs[1]; c = mel(nt, ma(nt, "MULTIPLY", w, .8), clair, sombre); c = nd(nt, "ShaderNodeHueSaturation", {"Hue": ma(nt, "ADD", .485, ma(nt, "MULTIPLY", r, .03)), "Value": ma(nt, "ADD", .72, ma(nt, "MULTIPLY", r, .52)), "Color": c}).outputs[0]; nt.links.new(c, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rug; return m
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
POSES = {"b": [((-58, -58), (-226, -96), 7), ((-70, -78), (-262, -132), 14)]}                   # crayon et réglet : aucune bille dessous
def loin(T, nom):
    k = np.ones(len(T), bool)
    for a, b, R in POSES.get(nom, ()): a, b = np.array(a, float), np.array(b, float); t = np.clip(((T[:, :2]-a)@(b-a))/((b-a)@(b-a)), 0, 1); k &= np.hypot(*(T[:, :2]-a-t[:, None]*(b-a)).T) > R+T[:, 3]
    return T[k]
def arbres(z, o, nom):
    """billes de bois tourné, piquées sur une tige de laiton."""
    T = loin(z["arbres"], nom)
    if not len(T): return
    q = C.PLAQUES[nom]; c, s_ = math.cos(math.radians(q["cap"])), math.sin(math.radians(q["cap"])); dx, dy = T[:, 0]*K-q["c"][0], T[:, 1]*K-q["c"][1]; T = T[(np.abs(dx*c-dy*s_) > q["L"]/2+.004) | (np.abs(dx*s_+dy*c+.004) > q["l"]/2+.008)]
    for t in (0, 1):
        q = T[T[:, 4] == t]
        if not len(q): continue
        cs = [((.20, .27, .10), (.10, .15, .05)), ((.27, .31, .13), (.15, .18, .06)), ((.62, .47, .29), (.42, .28, .15))] if t == 0 else [((.36, .235, .135), (.20, .115, .06)), ((.24, .20, .10), (.13, .11, .05)), ((.46, .32, .19), (.28, .17, .09))]; obs = []
        for i, (a, b) in enumerate(cs):
            m = perle("perle%s%d%d" % (nom, t, i), a, b); obs.append(joint("arbre", [bmo("p", m, ("s", (0, 0, 1.18), 1.0, .90+.07*i), lisse=True), bmo("t", M["laiton"], ("t", (0, 0, -.5), (0, 0, .4), .10, 8), lisse=True)]))
        n = len(q); r = np.random.default_rng(n); P = np.c_[q[:, 0]*K+o[0], q[:, 1]*K+o[1], q[:, 2]*K]; scatter("arb%s%d" % (nom, t), obs, P, np.c_[r.normal(0, .05, (n, 2)), r.random(n)*6.28], q[:, 3]*K*r.uniform(.9, 1.1, n), r.choice(3, n, p=(.52, .36, .12) if t == 0 else (.5, .22, .28)))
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
    q = C.PLAQUES[v]; o = C.SITE[v]; L, l, e, inc = q["L"], q["l"], .0011, math.radians(q["inc"]); n = len(q["txt"]); noir = material("gravure", (.012, .009, .007), .55); fo = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"); pl = box("plaque_"+v, (L, l, e), (0, 0, 0), None, .00016, 2); pl.modifiers[0].harden_normals = False; pl.data.polygons.foreach_set("use_smooth", [False]*6); pl.data.materials.append(M["laiton2"]); pl.data.materials.append(noir); T = []
    for i, t in enumerate(q["txt"]):
        cu = bpy.data.curves.new("txt", "FONT"); cu.body = t; cu.font = fo; cu.align_x, cu.align_y = "CENTER", "CENTER"; cu.space_character = 1.10 if i == 0 else 1.28; cu.extrude = .00030; cu.size = 1.0; ob = link(bpy.data.objects.new("txt", cu)); bpy.context.view_layer.update(); w = ob.dimensions.x; k = min(L*(.86 if i == 0 else .20)/w, l*(.36 if n == 1 else .27)/.73); cu.size = k; ob.location = (0, (0 if n == 1 else (l*.17, -l*.24)[i]), e/2); bpy.context.view_layer.update()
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
def fenetre(v, loc, cible, w, h, E, coul=(.26, .46, 1.0), reflet=True):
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
    x, y = C.SITE[v]; O = [area((x, y, 1.9), (x, y, 0), 2.4, E0, (.30, .48, 1.0), "plafond_"+v)]
    if E1: O.append(area((x-.3, y-.2, 1.88), (x, y, 0), 1.6, E1, (1.0, .80, .60), "rebond_"+v))
    for o in O: o.visible_glossy = False
    if L: carte("plafond_reflet_"+v, (x, y, 2.0), (x, y, 0), 2.6, 2.6, L, (.52, .70, 1.0))
def monde():
    w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); e = nd(nt, "ShaderNodeTexEnvironment", {0: nd(nt, "ShaderNodeTexCoord").outputs["Generated"]}); e.image = bpy.data.images.load(DON+"/ciel.hdr"); bg = nd(nt, "ShaderNodeBackground", {0: e.outputs[0], 1: 1.0}); nd(nt, "ShaderNodeOutputWorld", {0: bg.outputs[0]}); return bg
def charge(v): return json.load(open(DON+"/%s.json" % v)), np.load(DON+"/%s.npz" % v)
matieres(); FOND = monde()
# ================================================================ A
def vue_a():
    o = C.SITE["a"]; d, z = charge("a"); [plaque(p, o) for p in d["plaques"]]; blocs(z, o); arbres(z, o, "a"); autos(z, o, "a"); lampadaires(z, o, "a"); marques(z, o); sciure(o, (10, -15), 120, 900, .6)
    cartouche("a"); fenetre("a", (1.27, .80, .80), (0, 0, 0), 1.5, 1.1, 13.0); plafond("a", 4.0, 3.0); lampe("a", (-.15, .20, .40), (.006, -.012, 0), 15.0, ouv=46, doux=1.0); eclat("a", 15, .80, .20, -.05)
PORTEE = 20.0                                                              # demi-longueur de la dernière travée (m réels)
PROFIL = lambda w, e, c=.10: [(-w+c, -e), (w-c, -e), (w, -e+c), (w, -c), (w-c, 0), (-w+c, 0), (-w, -c), (-w, -e+c)]
def garde(w): return [[(a-.16, -.25), (a+.16, -.25), (a+.16, .85), (a+.11, .90), (a-.11, .90), (a-.16, .85)] for a in (-(w-.02), w-.02)]
def ouvrage(P, r, o):
    w, e = r["w"]/2, r["e"]; balaye("tablier", P, PROFIL(w, e), M["rail"], o); [balaye("parapet", P, g, M["laiton"], o) for g in garde(w)]
def vue_b():
    o = C.SITE["b"]; d, z = charge("b"); z = {k: z[k] for k in z.files}; ax = np.load(DON+"/b_axe.npz"); axe = np.c_[ax["axe"], ax["z"]]; s0 = np.r_[0, np.cumsum(np.hypot(*np.diff(axe[:, :2], axis=0).T))]; u0 = s0[int(np.argmin(np.hypot(*axe[:, :2].T)))]; [plaque(p, o) for p in d["plaques"]]; blocs(z, o); arbres(z, o, "b")
    P1 = np.array(d["rubans"][1]["p"]); c0 = P1[int(np.argmin(np.hypot(*(P1[:, :2]-axe[int(np.argmin(np.hypot(*axe[:, :2].T))), :2]).T)))]; q = z["autos"]; z["autos"] = q[~((q[:, 2] > 5) & (np.hypot(q[:, 0]-c0[0], q[:, 1]-c0[1]) < PORTEE+4))]; q = z["mats"]; z["mats"] = q[np.hypot(q[:, 0], q[:, 1]) > 12]; autos(z, o, "b"); lampadaires(z, o, "b"); q = z["marques"]; c_ = q.mean(1); z["marques"] = q[~((c_[:, 2] > 5) & (np.hypot(c_[:, 0]-c0[0], c_[:, 1]-c0[1]) < PORTEE+1.6))]; marques(z, o); sciure(o, (20, -40), 170, 1100, .6)
    balaye("terre-plein", axe, PROFIL(.24, .7, .05), M["laiton"], o, bouts=False)
    for k, r in enumerate(d["rubans"]):
        P, w, e = np.array(r["p"]), r["w"]/2, r["e"]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if k == 1:                                                          # la travée du milieu manque : c'est elle qu'on vient poser
            sc = s[int(np.argmin(np.hypot(P[:, 0]-c0[0], P[:, 1]-c0[1])))]; a, b = sc-PORTEE, sc+PORTEE; at = lambda x: np.array([np.interp(x, s, P[:, i]) for i in range(3)]); ouvrage(np.vstack([P[s < a-.01], at(a)]), r, o); ouvrage(np.vstack([at(b), P[s > b+.01]]), r, o); piece(at(sc), at(b)-at(a), r, o); t0 = a
        else: ouvrage(P, r, o); t0 = s[int(np.argmin(np.hypot(P[:, 0]-c0[0], P[:, 1]-c0[1])))]-PORTEE if k == 0 else 10.5
        bas = P[:, 2]-e < (3.0 if r["pil"] == 1 else 2.2)                   # culées pleines là où l'ouvrage est bas
        for seg in np.split(np.arange(len(P)), np.where(np.diff(bas.astype(int)) != 0)[0]+1):
            if bas[seg[0]] and len(seg) > 2: V = P[seg].copy(); V[:, 2] += .02-e; mur(V, w-.55, o)
        pas = PORTEE if r["pil"] == 1 else 21.0; t = t0 % pas
        while t < s[-1]:
            i = min(int(np.searchsorted(s, t)), len(P)-2); p = np.array([np.interp(t, s, P[:, m]) for m in range(3)]); h = p[2]-e
            if not bas[i] and abs(p[0]+4) > 7.5: pile(p, P[i+1]-P[i], h, w, r["pil"], o)
            t += pas
    crayon(o, (-58, -58), (-226, -96), .6); reglet(o, (-70, -78), (-262, -132), .7); cartouche("b"); brucelles()
    fenetre("b", (-.42, 1.55, .72), (0, 0, 0), 1.5, 1.1, 18.0); plafond("b", 5.0, 2.0); lampe("b", (-.37, -.20, .33), (-.085, -.055, 0), 24.0, ouv=56, doux=1.0); eclat("b", 50, .60, .17, -.09)
GESTE = {}
def piece(p, d, r, o):
    """la dernière travée : tablier d'érable, garde-corps de laiton ; repère : milieu de la chaussée, x le long de l'ouvrage."""
    a = math.atan2(d[1], d[0]); L = PORTEE-.22; X = np.array([(x, 0, 0) for x in np.linspace(-L, L, 9)]); w, e = r["w"]/2, r["e"]; t = balaye("travee", X, PROFIL(w, e), M["rail"], (0, 0))
    for g in garde(w): q = balaye("parapet_travee", X, g, M["laiton"], (0, 0)); q.parent = t
    q = quads("marques_travee", np.array([[(x, -.085, .012), (x+3, -.085, .012), (x+3, .085, .012), (x, .085, .012)] for x in (-17.5, -9.5, -1.5, 6.5, 14.5)])*K, M["brulure"]); link(q); q.parent = t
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
    a = math.atan2(d[1], d[0]); pc = [("b", (0, 0, h-.45), (1.5, w*1.55, .9), .10)]; f = [("t", (0, y, .1), (0, y, h-.4), .52, 14) for y in ((-w*.50, w*.50) if typ == 1 else (0,))]; c = bmo("chevetre", M["rail"], *pc); poseuv(c, 1.0); t = bmo("futs", M["laiton"], *f, lisse=False)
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
def vue_c():
    a_ = math.radians(C.P4_CAP); o = C.SITE["c"]; d, z = charge("c"); P = json.load(open(DON+"/c_plus.json")); [plaque(p, o) for p in d["plaques"]]; blocs(z, o); arbres(z, o, "c"); autos(z, o, "c"); lampadaires(z, o, "c"); [ossature(c, o) for c in P["chantiers"]]; [grue(g, o) for g in np.load(LIB+"/p4_donnees/semis.npz")["grues"]]; palmiers(np.load(DON+"/c_palmiers.npy"), o); pirogue(*C.PIROGUE, o)
    mesh("mer", [tuple(Vector(C.P4_P0[:2]+(0,))+Vector((math.sin(a_), math.cos(a_), 0))*x+Vector((math.cos(a_), -math.sin(a_), 0))*y) for x, y in ((-1.5, -4), (-1.5, 4), (2.735, 4), (2.735, -4))], [(0, 1, 2, 3)], resine_mer(o)).location = (*o, 0)
    R = np.load(DON+"/c_rochers.npy"); r = np.random.default_rng(9); g = []; pm = pbr("pierre", "rock_surface", .02, "Object", .6, tint=(.62, .58, .54))
    for i in range(6):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5)
        for v in bm.verts: k = v.co.normalized(); v.co *= 1+.22*math.sin(7*k.x+i*2.1)*math.cos(5*k.y+i)+.16*math.sin(9*k.z+3*i); v.co.z *= .72
        me = bpy.data.meshes.new("pierre"); bm.to_mesh(me); bm.free(); me.materials.append(pm); g.append(bpy.data.objects.new("pierre", me))
    n = len(R); scatter("rochers", g, np.c_[R[:, 0]*K+o[0], R[:, 1]*K+o[1], R[:, 2]*K], r.random((n, 3))*6.28, R[:, 3]*K*r.uniform(.8, 1.3, n))
    cartouche("c"); fenetre_c(o); fenetre("c", (.55, -.45, .75), (-.25, .25, 0), 1.5, .9, 14.0, (.34, .52, 1.0), False); fenetre("c", (-1.25, 1.0, .55), (-.45, .35, 0), 1.2, .9, 3.0, (.42, .58, 1.0), False); plafond("c", 14.0, 0, 0); eclat("c", 80, .42, .16, -.03, (1.0, .95, .88)); LUEUR.append((lampe("c", (-.06, .50, .33), (-.31, .39, 0), 7.5), 7.5))
LUEUR = []                                                                 # la lampe restée loin à gauche : elle s'éteint d'elle-même pendant la descente
def fenetre_c(o):
    """au bout de la table : baguette de noyer, puis les montants de la fenêtre (très flous), devant le ciel du plan 4."""
    a = math.radians(C.P4_CAP); av, dr = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0)); p0 = Vector((C.P4_P0[0]+o[0], C.P4_P0[1]+o[1], 0)); rz = math.atan2(dr.y, dr.x); m = material("montant", (.020, .021, .024), .5)
    for d, l, L, h, z in ((2.74, .03, 7.0, .0108, .0054), (2.95, .06, 7.0, .05, -.035)): b = box("baguette", (L, l, h), tuple(p0+av*d+Vector((0, 0, z))), M["socle"], .002); b.rotation_euler[2] = rz
    for x in (-1.17, 1.21): b = box("montant", (.050, .045, 3.0), tuple(p0+av*3.0+dr*x+Vector((0, 0, 1.45))), m, .003); b.rotation_euler[2] = rz
for v in VU: globals()["vue_"+v]()
# ================================================================ caméra et image
cam = camera(85, 8.0, clip=(.004, 60))                                      # le ciel de la fenêtre est calculé par Cycles : les silhouettes floues restent propres
def animate(f):
    v = VU[0] if len(VU) == 1 else C.vue(f); c = C.camera(f, v); x, y = C.SITE[v]; p = (c["p"][0]+x, c["p"][1]+y, c["p"][2]); q = (c["q"][0]+x, c["q"][1]+y, c["q"][2]); n = c["net"]; n = n if isinstance(n, float) else (n[0]+x, n[1]+y, n[2]); aim(cam, p, q, c["foc"], n, c["roulis"], .35 if v != "c" else .35*max(0, min(1, (104-f)/20)), f)
    cam.data.dof.aperture_fstop = c["n"]; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    geste(f)
    for l, E in LUEUR: l.data.energy = E*C.lueur(f); l.data.keyframe_insert("energy", frame=f)
    FOND.inputs[1].default_value = 1.0 if v == "c" else .25; FOND.inputs[1].keyframe_insert("default_value", frame=f)
run("n8", C.LAST, animate, [cam]+([GESTE["piece"]]+[ob for _, ob in GESTE["bras"]] if GESTE else []), blur=.5 if len(VU) == 1 else 0.0, bounces=(5, 3, 3, 1, 4), clamp_indirect=4.0)
