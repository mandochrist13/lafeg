"""Plan n8 « La maquette » : Libreville en bois au 1/1000. Trois vues coupées sur les mots : carrefour Acaé, échangeur du Camp de Gaulle, front de mer.
Les pièces viennent des vraies cartes (plans/n8_prep.py → lib/n8_donnees). Chaque maquette est posée à part dans la scène (n8_commun.SITE) ; on ne construit que celles des images demandées."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"), os.path.dirname(os.path.abspath(__file__))]
from b3d import *
import bmesh, numpy as np, n8_commun as C
K, DON = C.K, LIB+"/n8_donnees"
A = parse(); FR = [int(x) for x in A.still.split(",")] if A.still else list(range(int(A.frames.split("-")[0]), int(A.frames.split("-")[1])+1)) if A.frames else [1]; VU = sorted({C.vue(f) for f in FR})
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
def fil(nom, aid, size=.42, teinte=(1, 1, 1), rug=(.40, .20), uv=False, vernis=.0, tranche=None, grain=1.0, sature=1.0):
    """bois en long : photo de placage ; uv : pièces massives (coordonnées en mètres réels, ton propre à chaque pièce) ; sinon plaque plane, fil donné par la couleur de l'objet.
    tranche : ce qu'on voit sur les côtés d'une plaque (« brule » : découpe laser ; « plis » : contreplaqué ; « lame » : lamellé)."""
    m, nt, p = neuf(nom); geo = nd(nt, "ShaderNodeNewGeometry")
    if uv: v = nd(nt, "ShaderNodeMapping", {0: nd(nt, "ShaderNodeUVMap", uv_map="UV").outputs[0], 3: (K/size,)*3}).outputs[0]
    else:
        oi = nd(nt, "ShaderNodeObjectInfo"); co = nd(nt, "ShaderNodeSeparateColor", {0: oi.outputs["Color"]}); r = nd(nt, "ShaderNodeVectorRotate", {"Vector": nd(nt, "ShaderNodeTexCoord").outputs["Object"], "Angle": ma(nt, "MULTIPLY", co.outputs[0], math.tau)}, rotation_type="Z_AXIS").outputs[0]
        v = nd(nt, "ShaderNodeVectorMath", {0: nd(nt, "ShaderNodeVectorMath", {0: r, 1: (1/size,)*3}, operation="MULTIPLY").outputs[0], 1: nd(nt, "ShaderNodeCombineXYZ", {0: ma(nt, "MULTIPLY", oi.outputs["Random"], 37.0), 1: ma(nt, "MULTIPLY", oi.outputs["Random"], 91.0)}).outputs[0]}, operation="ADD").outputs[0]
    c = image(nt, v, aid, "diff"); c = mel(nt, 1.0, c, teinte, "MULTIPLY"); g = nd(nt, "ShaderNodeRGBToBW", {0: c}).outputs[0]
    if sature != 1: c = nd(nt, "ShaderNodeHueSaturation", {"Saturation": sature, "Color": c}).outputs[0]
    if uv:
        t = nd(nt, "ShaderNodeSeparateXYZ", {0: nd(nt, "ShaderNodeAttribute", attribute_name="ton").outputs["Vector"]}); c = nd(nt, "ShaderNodeHueSaturation", {"Hue": ma(nt, "ADD", ma(nt, "MULTIPLY", ma(nt, "SUBTRACT", t.outputs[1], 1.0), .30), .5), "Value": t.outputs[0], "Color": c}).outputs[0]
    pos = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; sale = bruit(nt, pos, 38.0, 4.0, .6); c = mel(nt, 1.0, c, mel(nt, rampe(nt, sale, .30, .70), (.80, .77, .74), (1.05, 1.05, 1.05)), "MULTIPLY")      # patine, traces de doigts
    ru = ma(nt, "ADD", rug[0], ma(nt, "MULTIPLY", rampe(nt, sale, .3, .75), rug[1])); no = relief(nt, g, .00022*grain)
    if tranche:
        nz = ma(nt, "ABSOLUTE", nd(nt, "ShaderNodeSeparateXYZ", {0: geo.outputs["True Normal"]}).outputs[2]); cote = rampe(nt, nz, .60, .25); z = nd(nt, "ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}).outputs[2]; xy = nd(nt, "ShaderNodeVectorMath", {0: geo.outputs["Position"], 1: (260, 260, 1400)}, operation="MULTIPLY").outputs[0]
        if tranche == "brule": b = mel(nt, rampe(nt, bruit(nt, xy, 1.0, 3.0), .32, .72), (.020, .010, .006), (.16, .075, .034))
        elif tranche == "plis": b = mel(nt, rampe(nt, ma(nt, "PINGPONG", ma(nt, "MULTIPLY", z, 1/.0014), 1.0), .42, .58), (.20, .105, .05), (.46, .29, .16))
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
def resine(nom, amp=.00010, ech=60.0, rug=.035, col=(.0035, .0090, .0130)):
    """résine sombre coulée, à peine ondulée."""
    m, nt, p = neuf(nom); q = nd(nt, "ShaderNodeTexCoord").outputs["Object"]; b = ma(nt, "ADD", bruit(nt, nd(nt, "ShaderNodeMapping", {0: q, 2: (0, 0, .5), 3: (1, .42, 1)}).outputs[0], ech, 2.0, .45, .4), ma(nt, "MULTIPLY", bruit(nt, q, ech*3.7, 1.5, .5), .16)); p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rug; p.inputs["IOR"].default_value = 1.50; nt.links.new(relief(nt, b, amp), p.inputs["Normal"]); return m
M = {}
def matieres():
    M.update(socle=fil("socle", "black_walnut_veneer_01", .40, (.40, .33, .28), (.45, .2), tranche="plis"), sol0=fil("sol0", "okoume_veneer", .36, (.60, .47, .40), (.38, .2), tranche="brule"), sol1=fil("sol1", "okoume_veneer", .33, (.68, .55, .46), (.38, .2), tranche="brule"), sol2=fil("sol2", "okoume_veneer", .38, (.76, .62, .52), (.38, .2), tranche="brule"), marche=fil("marche", "okoume_veneer", .36, (.55, .42, .35), tranche="brule"),
             nu=fil("nu", "ash_veneer", .45, (.74, .66, .58), (.40, .2), tranche="brule"), quai=fil("quai", "okoume_veneer", .36, (.5, .4, .33), tranche="brule"),
             erable=fil("erable", "white_maple_veneer", .30, (1.0, .97, .92), (.33, .18), vernis=.10, tranche="lame", grain=.6), erable2=fil("erable2", "white_maple_veneer", .26, (.93, .84, .72), (.33, .18), vernis=.10, tranche="lame", grain=.6), vert=fil("vert", "ash_veneer", .22, (.26, .37, .20), (.48, .2), tranche="lame"),
             laiton=laiton("laiton"), resine=resine("resine"), rail=fil("rail", "white_maple_veneer", .30, (1.0, .97, .92), (.33, .18), uv=True, vernis=.10, tranche="lame", grain=.6),
             b0=fil("b0", "white_maple_veneer", .30, (.80, .68, .55), uv=True), b2=fil("b2", "okoume_veneer", .30, (.86, .74, .64), uv=True), b4=fil("b4", "cherry_veneer", .30, (.74, .58, .45), uv=True), b1=bout("b1", (.40, .29, .19), (.24, .155, .09)), b3=bout("b3", (.33, .185, .11), (.18, .092, .052)), b5=bout("b5", (.34, .175, .092), (.18, .080, .040)))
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
def joint(nom, obs):
    """réunit des objets (matières différentes) en un seul maillage."""
    bm = bmesh.new(); mats = []; me = bpy.data.meshes.new(nom)
    for o in obs:
        m = o.data.materials[0]; mats += [] if m in mats else [m]; k = mats.index(m); a = len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[a:]: f.material_index = k
    bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; return bpy.data.objects.new(nom, me)
def arbres(z, o, nom):
    """billes de bois tourné, piquées sur une tige de laiton."""
    T = z["arbres"]
    if not len(T): return
    for t in (0, 1):
        q = T[T[:, 4] == t]
        if not len(q): continue
        cs = [((.20, .27, .10), (.10, .15, .05)), ((.27, .31, .13), (.15, .18, .06)), ((.62, .47, .29), (.42, .28, .15))] if t == 0 else [((.36, .235, .135), (.20, .115, .06)), ((.24, .20, .10), (.13, .11, .05)), ((.46, .32, .19), (.28, .17, .09))]; obs = []
        for i, (a, b) in enumerate(cs):
            m = perle("perle%s%d%d" % (nom, t, i), a, b); obs.append(joint("arbre", [bmo("p", m, ("s", (0, 0, 1.30), 1.0, .94+.05*i), lisse=True), bmo("t", M["laiton"], ("t", (0, 0, -.5), (0, 0, .5), .075, 8), lisse=True)]))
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
def sciure(o, c, R, n, z0, haut=None):
    """sciure et poussière : miettes de bois clair, fibres."""
    r = np.random.default_rng(17); P = np.c_[c[0]+r.normal(0, R*.5, n), c[1]+r.normal(0, R*.5, n)]; z = np.array([z0(*p) if callable(z0) else z0 for p in P]); L = .10*np.exp(r.normal(0, .55, n)); W = L*r.uniform(.25, .9, n); a = r.random(n)*6.28; t = r.normal(0, .35, (n, 2)); V = np.zeros((n, 4, 3))
    for k, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): X, Y = x*L, y*W; V[:, k, 0] = P[:, 0]+X*np.cos(a)-Y*np.sin(a); V[:, k, 1] = P[:, 1]+X*np.sin(a)+Y*np.cos(a); V[:, k, 2] = z+.07+X*t[:, 0]+Y*t[:, 1]
    V *= K; V[..., 0] += o[0]; V[..., 1] += o[1]; link(quads("sciure", V, material("sciure", (.62, .47, .31), .8)))
# ================================================================ lumière : la fenêtre au crépuscule, puis la lampe
LAMPES = {}
def lampe(v, loc, cible, E, ray=.026, ouv=95, doux=.75, coul=(1.0, .66, .36)):
    l = bpy.data.lights.new("lampe_"+v, "SPOT"); l.color = coul; l.shadow_soft_size = ray; l.spot_size = math.radians(ouv); l.spot_blend = doux; l.energy = 0; o = link(bpy.data.objects.new("lampe_"+v, l)); x, y = C.SITE[v]; loc = Vector((loc[0]+x, loc[1]+y, loc[2])); o.location = loc; o.rotation_euler = (Vector((cible[0]+x, cible[1]+y, cible[2]))-loc).to_track_quat("-Z", "Y").to_euler(); LAMPES[v] = (o, E); return o
def fenetre(v, loc, cible, w, h, E, coul=(.26, .46, 1.0)):
    x, y = C.SITE[v]; o = area((loc[0]+x, loc[1]+y, loc[2]), (cible[0]+x, cible[1]+y, cible[2]), w, E, coul, "fenetre_"+v, size_y=h); return o
def monde():
    w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); e = nd(nt, "ShaderNodeTexEnvironment", {0: nd(nt, "ShaderNodeTexCoord").outputs["Generated"]}); e.image = bpy.data.images.load(DON+"/ciel.hdr"); bg = nd(nt, "ShaderNodeBackground", {0: e.outputs[0], 1: 1.0}); nd(nt, "ShaderNodeOutputWorld", {0: bg.outputs[0]}); return bg
def charge(v): return json.load(open(DON+"/%s.json" % v)), np.load(DON+"/%s.npz" % v)
matieres(); FOND = monde()
# ================================================================ A
def vue_a():
    o = C.SITE["a"]; d, z = charge("a"); [plaque(p, o) for p in d["plaques"]]; blocs(z, o); arbres(z, o, "a"); autos(z, o, "a"); lampadaires(z, o, "a"); sciure(o, (10, -15), 120, 900, .6)
    fenetre("a", (-1.15, .95, .80), (0, 0, 0), 1.5, 1.1, 5.0); lampe("a", (.30, .20, .36), (.022, -.018, 0), 6.0)
def vue_b():
    o = C.SITE["b"]; d, z = charge("b"); [plaque(p, o) for p in d["plaques"]]; blocs(z, o); arbres(z, o, "b"); autos(z, o, "b"); lampadaires(z, o, "b"); sciure(o, (0, -20), 160, 900, .6)
    for r in d["rubans"]:
        P, w, e = np.array(r["p"]), r["w"]/2, r["e"]; c = .10; balaye("tablier", P, [(-w+c, -e), (w-c, -e), (w, -e+c), (w, -c), (w-c, 0), (-w+c, 0), (-w, -c), (-w, -e+c)][::1], M["rail"], o)
        for sg in (-1, 1): a = sg*(w-.02); balaye("parapet", P, [(a-.16, -.25), (a+.16, -.25), (a+.16, .85), (a+.11, .90), (a-.11, .90), (a-.16, .85)], M["laiton"], o)
        bas = P[:, 2]-e < (3.0 if r["pil"] == 1 else 2.2); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]                      # culées pleines là où l'ouvrage est bas
        for seg in np.split(np.arange(len(P)), np.where(np.diff(bas.astype(int)) != 0)[0]+1):
            if bas[seg[0]] and len(seg) > 2: Q = P[seg]; hmin = .3; V = Q.copy(); V[:, 2] = Q[:, 2]-e+.02; mur(V, w-.55, o)
        pas = 27.0 if r["pil"] == 1 else 21.0; t = pas*.5
        while t < s[-1]:
            i = int(np.searchsorted(s, t)); i = min(i, len(P)-2); p = P[i]; h = p[2]-e
            if not bas[i] and abs(p[0]+4) > 7.5: pile(p, P[i+1]-P[i], h, w, r["pil"], o)
            t += pas
    fenetre("b", (.2, 1.6, .75), (0, 0, 0), 1.7, 1.1, 6.0); lampe("b", (-.30, .16, .34), (-.012, -.004, 0), 6.0)
def mur(V, w, o):
    """culée : prisme plein du sol au tablier."""
    n = len(V); d = np.gradient(V[:, :2], axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; q = np.stack([-d[:, 1], d[:, 0]], -1); G, D = V.copy(), V.copy(); G[:, :2] += q*w; D[:, :2] -= q*w; g0, d0 = G.copy(), D.copy(); g0[:, 2] = d0[:, 2] = .3; X = np.concatenate([G, g0, D, d0]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(V[:, :2], axis=0).T))]; F, U = [], []
    for i in range(n-1): F += [(i, i+1, n+i+1, n+i), (2*n+i+1, 2*n+i, 3*n+i, 3*n+i+1)]; U += [(s[i], G[i, 2]), (s[i+1], G[i+1, 2]), (s[i+1], .3), (s[i], .3), (s[i+1], D[i+1, 2]), (s[i], D[i, 2]), (s[i], .3), (s[i+1], .3)]
    F += [(0, n, 3*n, 2*n), (n-1, 2*n+n-1, 3*n+n-1, n+n-1)]; U += [(0, 0), (0, 1), (1, 1), (1, 0)]*2; L = np.array(F).ravel(); ob = link(maille("culee", X*K, L, np.arange(0, len(L), 4), None, [M["rail"]], None, U, np.tile([.93, 1, .5], (len(F), 1)))); ob.location = (*o, 0)
def pile(p, d, h, w, typ, o):
    a = math.atan2(d[1], d[0]); pc = [("b", (0, 0, h-.45), (1.5, w*1.55, .9), .10)]; f = [("t", (0, y, .1), (0, y, h-.4), .52, 14) for y in ((-w*.50, w*.50) if typ == 1 else (0,))]; c = bmo("chevetre", M["rail"], *pc); t = bmo("futs", M["laiton"], *f, lisse=False)
    for ob in (c, t): ob.data.transform(Matrix.Diagonal((K, K, K, 1))); ob.location = (p[0]*K+o[0], p[1]*K+o[1], 0); ob.rotation_euler[2] = a; link(ob)
    me = c.data; me.uv_layers.new(name="UV"); me.attributes.new("ton", "FLOAT_VECTOR", "FACE").data.foreach_set("vector", np.tile(np.float32([.95, 1, .5]), len(me.polygons)))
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
    a.data.uv_layers.new(name="UV"); a.data.attributes.new("ton", "FLOAT_VECTOR", "FACE").data.foreach_set("vector", np.tile(np.float32([.95, 1, .5]), len(a.data.polygons)))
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
            b = a0+k*math.tau/n+r.normal(0, .12); L = e*r.uniform(3.7, 5.0); u0 = r.uniform(.15, .85); dd = Vector((math.cos(b), math.sin(b), 0)); nn = Vector((-dd.y, dd.x, 0)); q = lambda t_: S_+dd*L*t_*(1-.12*t_*t_)+Vector((0, 0, L*(u0*t_-1.05*t_*t_))); m = 11
            for j in range(m):
                t0, t1 = (j+.15)/m, (j+.85)/m; p0, p1 = q(t0), q(t1); lg = L*.30*math.sin(math.pi*(.12+.86*(t0+t1)/2))**.8
                i0 = len(V); V += [p0-nn*.05, p1-nn*.05, p1+nn*.05, p0+nn*.05]; F.append((i0, i0+1, i0+2, i0+3))
                for sg in (-1, 1): i0 = len(V); V += [p0, p1, p1+nn*sg*lg+(p1-p0)*.9-Vector((0, 0, lg*.42)), p0+nn*sg*lg*.94+(p1-p0)*.9-Vector((0, 0, lg*.42))]; F.append((i0, i0+1, i0+2, i0+3))
    ob = mesh("palmes", [v*K for v in V], F, M["laiton"]); ob.location = (*o, 0); st = bmo("stipes", M["laiton"], *T, lisse=True); st.data.transform(Matrix.Diagonal((K, K, K, 1))); st.location = (*o, 0); link(st)
def pirogue(p, cap, lg, o):
    """pirogue taillée dans le noyer, fanal de laiton."""
    n, V, F = 15, [], []; W, H = .62, .95
    for i in range(n):
        t = i/(n-1)*2-1; w = W*(1-abs(t)**2.6)**.8+.02; zq = H*(.62+.38*abs(t)**2.2); x = t*lg/2; pr = [(-w, zq), (-w*.86, zq*.42), (-w*.40, -.12), (w*.40, -.12), (w*.86, zq*.42), (w, zq), (w*.80, zq), (w*.66, zq*.46), (w*.28, .10), (-w*.28, .10), (-w*.66, zq*.46), (-w*.80, zq)]; V += [(x, a, b) for a, b in pr]
    m = 12
    for i in range(n-1): F += [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for j in range(m)]
    F += [tuple(range(m))[::-1], tuple((n-1)*m+j for j in range(m))]; ob = mesh("pirogue", [tuple(c*K for c in v) for v in V], F, fil("noyer", "black_walnut_veneer_01", .12, (.62, .46, .36), (.35, .2)), True); b = bmo("bancs", M["rail"], *[("b", (x, 0, .62), (.34, 1.02, .10), .02) for x in (-2.6, -.4, 2.2)], ("t", (3.4, 0, .1), (3.4, 0, 2.5), .05, 6)); b.data.transform(Matrix.Diagonal((K, K, K, 1))); fe = bmo("fanal", material("fanal", (1, .7, .4), .3, 0.0, Emission_Color=(1.0, .60, .27, 1), Emission_Strength=26.0), ("s", (3.4, 0, 2.62), .17, 1.0), lisse=True); fe.data.transform(Matrix.Diagonal((K, K, K, 1)))
    for q in (ob, b, fe): q.location = (p[0]*K+o[0], p[1]*K+o[1], 0); q.rotation_euler[2] = math.radians(cap); 
    link(b); link(fe)
def vue_c():
    o = C.SITE["c"]; d, z = charge("c"); P = json.load(open(DON+"/c_plus.json")); [plaque(p, o) for p in d["plaques"]]; blocs(z, o); arbres(z, o, "c"); autos(z, o, "c"); lampadaires(z, o, "c"); [ossature(c, o) for c in P["chantiers"]]; [grue(g, o) for g in np.load(LIB+"/p4_donnees/semis.npz")["grues"]]; palmiers(np.load(DON+"/c_palmiers.npy"), o); pirogue(*C.PIROGUE, o)
    mesh("mer", [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], resine_mer(o)).location = (*o, 0)
    R = np.load(DON+"/c_rochers.npy"); r = np.random.default_rng(9); g = []; pm = pbr("pierre", "rock_surface", .02, "Object", .6, tint=(.62, .58, .54))
    for i in range(6):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.5)
        for v in bm.verts: k = v.co.normalized(); v.co *= 1+.22*math.sin(7*k.x+i*2.1)*math.cos(5*k.y+i)+.16*math.sin(9*k.z+3*i); v.co.z *= .72
        me = bpy.data.meshes.new("pierre"); bm.to_mesh(me); bm.free(); me.materials.append(pm); g.append(bpy.data.objects.new("pierre", me))
    n = len(R); scatter("rochers", g, np.c_[R[:, 0]*K+o[0], R[:, 1]*K+o[1], R[:, 2]*K], r.random((n, 3))*6.28, R[:, 3]*K*r.uniform(.8, 1.3, n))
    fenetre("c", (-1.3, .1, .9), (-.2, .3, 0), 1.6, 1.0, 1.5); lampe("c", (-.06, .50, .33), (-.31, .39, 0), 6.0)
for v in VU: globals()["vue_"+v]()
# ================================================================ caméra et image
cam = camera(85, 8.0, clip=(.004, 60)); S.render.film_transparent = True
def animate(f):
    c = C.camera(f); v = C.vue(f); x, y = C.SITE[v]; p = (c["p"][0]+x, c["p"][1]+y, c["p"][2]); q = (c["q"][0]+x, c["q"][1]+y, c["q"][2]); n = c["net"]; n = n if isinstance(n, float) else (n[0]+x, n[1]+y, n[2]); aim(cam, p, q, c["foc"], n, c["roulis"], .35 if v != "c" else .35*max(0, min(1, (104-f)/20)), f)
    cam.data.dof.aperture_fstop = c["n"]; cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    for w, (o, E) in LAMPES.items(): o.data.energy = E*C.lampe(f) if w == v else 0.0
    FOND.inputs[1].default_value = 1.0 if v == "c" else .10; FOND.inputs[1].keyframe_insert("default_value", frame=f)
run("n8", C.LAST, animate, [cam]+[o for o, _ in LAMPES.values()], bounces=(5, 3, 3, 1, 4), clamp_indirect=4.0)
