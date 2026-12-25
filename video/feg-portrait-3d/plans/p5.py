"""Plan 5 : son nom en lettres de laiton massif sur un mur d'okoumé verni, dans le hall d'un siège, le soir ; les lettres s'allument une à une pendant que la voix le dit, puis leur lumière enfle et révèle la pièce ; le logo FEG à la fin. (24 i/s, 138 images)
Mesures, calendrier et caméra : p5_commun.py. Bois, laiton et logo préparés une fois pour toutes dans lib/p5/ par p5_bois.py et p5_logo.py."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
from b3d import *
import numpy as np, p5_commun as C5
from p5_commun import CAP1, CAP2, BASE1, BASE2, EP, RECUL, BISEAU
from mathutils.geometry import tessellate_polygon
S = reset(); rng = np.random.default_rng(55); P5 = os.path.join(LIB, "p5"); E_ = lambda k, d: float(os.environ.get(k, d)); LAST = C5.LAST

# ---------------------------------------------------------------- nœuds
S.render.use_texture_cache = S.render.use_auto_generate_texture_cache = not os.environ.get("SANS_TX")      # textures filtrées selon la distance : ni grouillement ni mémoire gaspillée
def tree(m): nt = m.node_tree; return nt, nt.nodes, nt.links, principled(m)
def node(nt, typ, inp=None, **pr):
    n = nt.nodes.new(typ)
    for k, v in pr.items(): setattr(n, k, v)
    for k, v in (inp or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def math_(nt, op, a, b=0., c=0., clamp=False): return node(nt, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
def ramp(nt, v, a, b, lo=0., hi=1.): return node(nt, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: lo, 4: hi}, clamp=True).outputs[0]
def mixc(nt, f, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v if k == 0 else (*v, 1)
    return n.outputs[2]
def image(nt, path, vec, data=True, ext="REPEAT"):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return node(nt, "ShaderNodeTexImage", {0: vec}, image=im, extension=ext).outputs[0]

# ---------------------------------------------------------------- okoumé verni satiné : placage photographié à fil continu (p5_bois.py) sous un vernis qui a sa propre planéité
def okoume():
    m = material("okoume_verni", (.49, .26, .12), .5); nt, N, L, p = tree(m); q = node(nt, "ShaderNodeSeparateXYZ", {0: node(nt, "ShaderNodeNewGeometry").outputs["Position"]}); x, z = q.outputs[0], q.outputs[2]
    uv = node(nt, "ShaderNodeCombineXYZ", {0: ramp(nt, x, -2.56-5.12, 2.56+5.12, -1, 2), 1: ramp(nt, z, -.80-2.048, 1.248+2.048, -1, 2)}).outputs[0]; col = image(nt, P5+"/bois_col.jpg", uv, False, "MIRROR"); fin = image(nt, P5+"/bois_fin.jpg", uv, True, "MIRROR")
    L.new(col, p.inputs["Base Color"]); loin = node(nt, "ShaderNodeCameraData").outputs["View Distance"]; pres = ramp(nt, loin, .8, 2.6, 1, .15); xz = lambda a, b: node(nt, "ShaderNodeCombineXYZ", {0: math_(nt, "MULTIPLY", x, a), 1: math_(nt, "MULTIPLY", z, b)}).outputs[0]
    # sous le vernis : fibres couchées, reflet moiré en rubans qui change avec l'angle (contrefil de l'okoumé)
    p.inputs["Roughness"].default_value = .46; p.inputs["Specular IOR Level"].default_value = .55; L.new(col, p.inputs["Specular Tint"]); p.inputs["Anisotropic"].default_value = .55; L.new(node(nt, "ShaderNodeCombineXYZ", {2: 1.}).outputs[0], p.inputs["Tangent"])
    ruban = node(nt, "ShaderNodeTexNoise", {"Vector": xz(.8, 11.), "Scale": 1., "Detail": 2.5, "Distortion": .4}).outputs[0]; b0 = node(nt, "ShaderNodeBump", {"Height": ruban, "Distance": E_("MOIRE", .0032), "Strength": 1.}); b1 = node(nt, "ShaderNodeBump", {"Height": fin, "Distance": .00010, "Strength": pres, "Normal": b0.outputs[0]}); L.new(b1.outputs[0], p.inputs["Normal"])
    # vernis satiné : légère ondulation, grain de pulvérisation, traces de doigts à peine visibles
    p.inputs["Coat Weight"].default_value = 1.; p.inputs["Coat IOR"].default_value = 1.5; doigts = math_(nt, "MULTIPLY", image(nt, P5+"/laiton_doigts.jpg", xz(4.3, 4.3)), ramp(nt, node(nt, "ShaderNodeTexNoise", {"Vector": xz(1.9, 2.6), "Scale": 1., "Detail": 1.}).outputs[0], .50, .66, .12, 1.))
    voile = node(nt, "ShaderNodeTexNoise", {"Vector": xz(2.3, 3.4), "Scale": 1., "Detail": 5.}).outputs[0]; L.new(math_(nt, "ADD", ramp(nt, voile, .3, .7, E_("VERNIS", .20)-.035, E_("VERNIS", .20)+.045), math_(nt, "MULTIPLY", doigts, .10)), p.inputs["Coat Roughness"])
    c0 = node(nt, "ShaderNodeBump", {"Height": node(nt, "ShaderNodeTexNoise", {"Vector": xz(7., 7.), "Scale": 1., "Detail": 1.5}).outputs[0], "Distance": .0011, "Strength": 1.}); c1 = node(nt, "ShaderNodeBump", {"Height": node(nt, "ShaderNodeTexNoise", {"Vector": xz(330., 330.), "Scale": 1., "Detail": 1.}).outputs[0], "Distance": .000018, "Strength": pres, "Normal": c0.outputs[0]})
    L.new(node(nt, "ShaderNodeBump", {"Height": fin, "Distance": .000028, "Strength": pres, "Normal": c1.outputs[0]}).outputs[0], p.inputs["Coat Normal"]); return m
BOIS = okoume()
# ---------------------------------------------------------------- laiton massif : faces planes, brossage horizontal très fin. Aucun relief : le brossage ne se voit que par l'étirement du reflet (anisotropie) et, de tout près, par de fines variations de rugosité.
def brass(name="laiton"):
    m = material(name, (.95, .635, .185), .2, 1.0); nt, N, L, p = tree(m); tcn = node(nt, "ShaderNodeTexCoord"); tc = tcn.outputs["Object"]; rnd = node(nt, "ShaderNodeObjectInfo").outputs["Random"]; q = node(nt, "ShaderNodeSeparateXYZ", {0: tc})
    off = math_(nt, "MULTIPLY", rnd, 7.31); vec = lambda s, k: node(nt, "ShaderNodeCombineXYZ", {0: math_(nt, "MULTIPLY_ADD", q.outputs[0], 1/s, math_(nt, "MULTIPLY", off, k)), 1: math_(nt, "MULTIPLY_ADD", math_(nt, "ADD", q.outputs[2], math_(nt, "MULTIPLY", q.outputs[1], .83)), 1/s, math_(nt, "MULTIPLY", off, k*1.7))}).outputs[0]
    near = ramp(nt, node(nt, "ShaderNodeCameraData").outputs["View Distance"], .45, 1.5, 1, 0)                 # les rayures fines s'effacent avec la distance (pas de grouillement)
    br = image(nt, P5+"/laiton_brosse.jpg", vec(.30, 1.0)); fi = image(nt, P5+"/laiton_doigts.jpg", vec(.24, 2.7)); large = node(nt, "ShaderNodeTexNoise", {"Vector": node(nt, "ShaderNodeVectorMath", {0: tc, 1: node(nt, "ShaderNodeCombineXYZ", {0: off, 1: off, 2: off}).outputs[0]}, operation="ADD").outputs[0], "Scale": 3.4, "Detail": 0.}).outputs[0]
    R0 = E_("RUG", .20); rug = math_(nt, "ADD", ramp(nt, large, .25, .75, R0-.035, R0+.045), math_(nt, "MULTIPLY", near, math_(nt, "ADD", math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", br, .5), .10), math_(nt, "MULTIPLY", fi, .035)))); L.new(rug, p.inputs["Roughness"])
    c = mixc(nt, ramp(nt, large, .3, .8, 0, .30), (.95, .635, .185), (.82, .500, .135)); c = mixc(nt, ramp(nt, q.outputs[1], -.045, .0, 0, .35), c, (.30, .22, .085))      # un peu plus terne vers le mur, là où le chiffon ne passe pas
    c = mixc(nt, 1., c, mixc(nt, ramp(nt, node(nt, "ShaderNodeSeparateXYZ", {0: tcn.outputs["Generated"]}).outputs[2], .02, .98), (E_("PIED", .74),)*3, (1., 1., 1.)), "MULTIPLY"); L.new(c, p.inputs["Base Color"])
    # reflet étiré en travers des rayures : à la verticale sur les faces, dans l'épaisseur sur les chants
    fc = ramp(nt, math_(nt, "ABSOLUTE", node(nt, "ShaderNodeSeparateXYZ", {0: node(nt, "ShaderNodeNewGeometry").outputs["True Normal"]}).outputs[1]), .55, .8); tg = node(nt, "ShaderNodeCombineXYZ", {1: math_(nt, "SUBTRACT", 1., fc), 2: fc}).outputs[0]
    p.inputs["Anisotropic"].default_value = E_("ANISO", .72); L.new(tg, p.inputs["Tangent"]); return m
BRASS = brass(); STEEL = material("inox", (.55, .52, .47), .34, 1.0)
WARM = (1., .81, .45)                                                 # diodes blanc très chaud, environ 2900 K
LAMPS = []                                                            # (nœud d'émission, puissance, fonction(f) → 0..1)
def opal(name, power, fn, couche):
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); lp = node(nt, "ShaderNodeLightPath"); v = node(nt, "ShaderNodeValue"); v.name = "puissance"
    e = node(nt, "ShaderNodeEmission", {"Color": (*WARM, 1), "Strength": math_(nt, "MULTIPLY", v.outputs[0], ramp(nt, lp.outputs["Is Camera Ray"], 0, 1, 1, .30))}); nt.links.new(e.outputs[0], o.inputs[0]); LAMPS.append((v.outputs[0], power, fn, couche)); return m

# ---------------------------------------------------------------- contours des lettres et extrusion
def outline(ch, font, cap, step=.0013):
    """contours (x, z) en mètres d'un caractère ; matière toujours à gauche du sens de parcours."""
    cu = bpy.data.curves.new("g", "FONT"); cu.body, cu.font, cu.size = ch, font, 1.; o = link(bpy.data.objects.new("g", cu)); dg = bpy.context.evaluated_depsgraph_get(); c2 = o.evaluated_get(dg).to_curve(dg); k = cap/CAPH[font.name]; out = []
    for sp in c2.splines:
        B = sp.bezier_points; pts = []
        for i in range(len(B)):
            a, b = B[i], B[(i+1) % len(B)]; p0, p1, p2, p3 = (np.array(v[:2])*k for v in (a.co, a.handle_right, b.handle_left, b.co)); L = np.linalg.norm(p3-p0); u = (p3-p0)/max(L, 1e-9); dev = max(abs(np.cross(np.r_[u, 0], np.r_[p1-p0, 0])[2]), abs(np.cross(np.r_[u, 0], np.r_[p2-p0, 0])[2])) if L > 1e-6 else 0
            n = 1 if dev < 1e-5 else max(4, int(math.ceil(L*1.1/step)))
            for t in np.arange(n)/n: pts.append((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3)
        pts = np.array(pts); out.append(pts[np.linalg.norm(pts-np.roll(pts, 1, 0), axis=1) > 1e-6])
    bpy.data.objects.remove(o); return orient(out)
def area2(p): return .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
def orient(polys):
    i = int(np.argmax([abs(area2(p)) for p in polys])); return [polys[i] if area2(polys[i]) > 0 else polys[i][::-1]]+[p if area2(p) < 0 else p[::-1] for j, p in enumerate(polys) if j != i]
def offset(p, d):
    """contour décalé de d vers la matière."""
    e = np.roll(p, -1, 0)-p; e /= np.linalg.norm(e, axis=1, keepdims=True); n1 = np.stack([-e[:, 1], e[:, 0]], 1); n0 = np.roll(n1, 1, 0); m = (n0+n1)/np.maximum(1+(n0*n1).sum(1), .22)[:, None]; return p+m*d
def simplify(p, eps):
    """Douglas-Peucker sur contour fermé."""
    def rec(a, b):
        if b <= a+1: return []
        q, r = p[a], p[b % len(p)]; u = r-q; l = np.hypot(*u)+1e-12; d = np.abs((p[a+1:b, 0]-q[0])*u[1]-(p[a+1:b, 1]-q[1])*u[0])/l; i = int(np.argmax(d))
        return rec(a, a+1+i)+[a+1+i]+rec(a+1+i, b) if d[i] > eps else []
    h = int(np.argmax(np.linalg.norm(p-p[0], axis=1))); return p[[0]+rec(0, h)+[h]+rec(h, len(p))]
class Solid:
    def __init__(s): s.V, s.F, s.N, s.M, s.B = [], [], [], [], []
    def ring(s, P, y, b=0.): i = len(s.V); s.V += [(q[0], y, q[1]) for q in P]; s.B += [b]*len(P); return i
    def face(s, idx, nrm, m): s.F.append(tuple(idx)); s.N += nrm; s.M.append(m)
    def cap(s, polys, starts, y_n, m):
        q = [[Vector((a[0], a[1], 0)) for a in P] for P in polys]; idx = [i0+j for P, i0 in zip(polys, starts) for j in range(len(P))]; flat = np.concatenate(polys)
        for t in tessellate_polygon(q):
            a, b, c = t; ar = (flat[b][0]-flat[a][0])*(flat[c][1]-flat[a][1])-(flat[c][0]-flat[a][0])*(flat[b][1]-flat[a][1])
            if abs(ar) < 1e-13: continue
            if (ar > 0) != (y_n < 0): a, b, c = a, c, b                # face tournée vers -y : sens direct vu de devant
            s.face((idx[a], idx[b], idx[c]), [(0, y_n, 0)]*3, m)
    def prism(s, polys, y0, y1, bev=0., m=0, inner=0., nb=4, back=True, bb=.0006, front=True):
        """y0 : dos (côté mur), y1 : face avant (y1 < y0)."""
        lv = [(0. if not bev else bb, y0, -45.)] if bev else []; lv = ([(bb, y0, -60.), (0., y0-bb, 0.)] if bev else [(0., y0, 0.)])+([(bev*(1-math.cos(a)), y1+bev*(1-math.sin(a)), math.degrees(a)) for a in np.linspace(0, math.pi/2, nb+1)] if bev else [(0., y1, 0.)])
        first, last, inn = [], [], []; Pin = []
        for P in polys:
            n = len(P); e = np.roll(P, -1, 0)-P; e /= np.linalg.norm(e, axis=1, keepdims=True); en = np.stack([e[:, 1], -e[:, 0]], 1); pn = np.roll(en, 1, 0); cr = (en*pn).sum(1) < math.cos(math.radians(24)); av = en+pn; av /= np.linalg.norm(av, axis=1, keepdims=True)
            na = np.where(cr[:, None], en, av); nb_ = np.where(np.roll(cr, -1)[:, None], en, np.roll(av, -1, 0))                    # normales au début et à la fin de chaque arête
            R = [s.ring(offset(P, d) if d else P, y) for d, y, _ in lv]; J = np.arange(n); K = np.roll(J, -1)
            for (r0, (_, _, t0)), (r1, (_, _, t1)) in zip(zip(R, lv), zip(R[1:], lv[1:])):
                c0, s0, c1, s1 = math.cos(math.radians(t0)), -math.sin(math.radians(t0)), math.cos(math.radians(t1)), -math.sin(math.radians(t1))
                for j in range(n): a, b = na[j], nb_[j]; s.face((r0+j, r0+K[j], r1+K[j], r1+j), [(a[0]*c0, s0, a[1]*c0), (b[0]*c0, s0, b[1]*c0), (b[0]*c1, s1, b[1]*c1), (a[0]*c1, s1, a[1]*c1)], m)
            first.append(R[0]); last.append(R[-1]); T = offset(P, lv[-1][0]) if lv[-1][0] else P; Pin.append(T)
            if inner:
                Q = offset(P, inner); r = s.ring(Q, y1, 1.); inn.append((Q, r))
                for j in range(n): s.face((R[-1]+j, R[-1]+K[j], r+K[j], r+j), [(0, -1, 0)]*4, m)
        if inner: s.cap([q for q, _ in inn], [r for _, r in inn], -1, m)
        elif front: s.cap(Pin, last, -1, m)
        if back: s.cap([offset(P, lv[0][0]) if lv[0][0] else P for P in polys], first, 1, m)
    def pin(s, x, z, r, y0, y1, m, n=14):
        P = np.stack([np.cos(np.arange(n)*math.tau/n), np.sin(np.arange(n)*math.tau/n)], 1)*r+np.array([x, z]); s.prism([P], y0, y1, 0., m, back=False)
    def build(s, name, mats, origin):
        o_ = np.array(origin); V = np.array(s.V)-o_; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], s.F)
        for q in mats: me.materials.append(q)
        me.polygons.foreach_set("material_index", s.M); me.polygons.foreach_set("use_smooth", [True]*len(s.F)); me.attributes.new("bord", "FLOAT", "POINT").data.foreach_set("value", np.array(s.B, np.float32)); me.update()
        me.normals_split_custom_set([Vector(n).normalized() for n in s.N]); o = link(bpy.data.objects.new(name, me)); o.location = origin; return o
def inside(polys, q):
    c = np.zeros(len(q), bool)
    for P in polys:
        a, b = P, np.roll(P, -1, 0)
        for (x0, z0), (x1, z1) in zip(a, b): k = (z0 > q[:, 1]) != (z1 > q[:, 1]); c ^= k & (q[:, 0] < (x1-x0)*(q[:, 1]-z0)/((z1-z0) or 1e-12)+x0)
    return c
def posts(polys, k, r):
    """points d'ancrage : bien au milieu des traits, loin les uns des autres."""
    A = np.concatenate(polys); lo, hi = A.min(0), A.max(0); q = lo+(hi-lo)*rng.random((900, 2)); q = q[inside(polys, q)]; d = np.min(np.linalg.norm(q[:, None]-A[None], axis=2), 1); D = d.copy()
    for P in polys: b = np.roll(P, -1, 0); u = b-P; l2 = (u*u).sum(1); t = np.clip(((q[:, None]-P[None])*u[None]).sum(2)/l2[None], 0, 1); D = np.minimum(D, np.min(np.linalg.norm(q[:, None]-(P[None]+t[..., None]*u[None]), axis=2), 1))
    q = q[D > D.max()*.80]; out = [q[int(np.argmin(q@np.array([.3, 1.])))]]
    while len(out) < k: out.append(q[int(np.argmax(np.min([np.linalg.norm(q-o, axis=1) for o in out], axis=0)))])
    return out

def mur():
    """panneaux de 2,50 x 1,25 m, arêtes cassées, joints creux de 5 mm à fond noir ; chacun posé avec son petit défaut d'aplomb."""
    j = C5.JOINT/2
    for i in range(-2, 3):
        for k in range(-1, 2):
            x0, x1 = C5.JOINT_X+(i-1)*C5.PANNEAU_L+j, C5.JOINT_X+i*C5.PANNEAU_L-j; z0, z1 = C5.JOINT_Z+k*C5.PANNEAU_H+j, C5.JOINT_Z+(k+1)*C5.PANNEAU_H-j; s = Solid(); s.prism([np.array([[x0, z0], [x1, z0], [x1, z1], [x0, z1]])], .019, 0., .0009, 0, 0., 3)
            o = s.build("panneau_%d_%d" % (i, k), [BOIS], ((x0+x1)/2, 0, (z0+z1)/2)); o.location.y += abs(rng.normal(0, .0003)); a = np.radians(rng.normal(0, .014, 2)); o.rotation_euler = (a[0], 0, a[1]); PANNEAUX.append(o)
    PANNEAUX.append(box("fond", (16, .02, 5), (2.5, .021, .5), material("fond", (.006, .005, .004), .9)))
PANNEAUX = []; mur()

FP = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"); BOLD, MED = (bpy.data.fonts.load(FP % w) for w in ("Bold", "Medium")); CAPH = {BOLD.name: 1., MED.name: 1.}
for f_ in (BOLD, MED): CAPH[f_.name] = (lambda p: p[:, 1].max()-p[:, 1].min())(np.concatenate(outline("H", f_, 1.)))
def layout(word, font, cap, air, prof=.22, tune={}):
    """approches optiques : même surface d'air entre deux lettres voisines (profondeur limitée), puis retouches à l'œil."""
    G = [outline(c, font, cap) for c in word]; h = (np.arange(60)+.5)/60*cap; side = []
    for g in G:
        lo, hi = np.full(60, 9.), np.full(60, -9.)
        for P in g:
            for (x0, z0), (x1, z1) in zip(P, np.roll(P, -1, 0)):
                k = (z0 > h) != (z1 > h); x = np.where(k, x0+(x1-x0)*(h-z0)/((z1-z0) or 1e-12), np.nan); lo = np.fmin(lo, x); hi = np.fmax(hi, x)
        side.append((lo, hi, np.concatenate(g)[:, 0].min(), np.concatenate(g)[:, 0].max()))
    X = [0.]
    for i in range(len(G)-1):
        a = np.minimum(side[i][3]-side[i][1], prof*cap); b = np.minimum(side[i+1][0]-side[i+1][2], prof*cap); v = np.minimum(a+b, prof*cap*1.35); gap = air*cap-v.mean()+tune.get(word[i:i+2], 0)*cap; gap = max(gap, .045*cap); X.append(X[-1]+side[i][3]+gap-side[i+1][2])
    x0, x1 = side[0][2], X[-1]+side[-1][3]; s = -(x0+x1)/2; return G, [x+s for x in X], x1-x0
def letter(name, polys, dx, z, cap, mats, posts_n, rec=RECUL, ep=EP, bev=BISEAU, inner=.006, ret=.005):
    P = [p+np.array([dx, z]) for p in polys]; A = np.concatenate(P); c = (A.min(0)+A.max(0))/2; s = Solid(); s.prism(P, -rec, -rec-ep, bev, 0, inner)
    Q = [simplify(offset(p, ret), .0004) for p in P]; s.prism(Q, -rec+.006, -rec-.0004, 0., 1, front=False)                # diffuseur opale collé au dos, en retrait du bord
    for x, y in posts(P, posts_n, .005): s.pin(x, y, .0045, .015, -rec-.0004, 2)
    o = s.build(name, mats, (c[0], 0, c[1])); a = np.radians(rng.normal(0, .16, 3)); o.rotation_euler = (a[0]*1.9, a[1]*.8, a[2]*1.9); o.location.y += rng.normal(0, .0006); o.location.z += rng.normal(0, .0005); return o, (float(A[:, 0].min()), float(A[:, 0].max()), float(c[0]), float(c[1]))
PW = E_("PUISSANCE", 4.8); INFO = {"noms": [], "logo": []}
G1, X1, W1 = layout(C5.NOM1, MED, CAP1, .40, tune={"N-": .02, "-C": .0}); G2, X2, W2 = layout(C5.NOM2, BOLD, CAP2, .235, tune={"UA": .0})
for li, (word, G, X, z, cap) in enumerate(((C5.NOM1, G1, X1, BASE1, CAP1), (C5.NOM2, G2, X2, BASE2, CAP2)), 1):
    for i, (ch, g, x) in enumerate(zip(word, G, X)):
        pw = PW*(1.0 if li == 2 else 1.12)*rng.uniform(.93, 1.07); lam = opal("opale_%d_%d" % (li, i), pw, lambda f, li=li, i=i: C5.lampe(li, i, f), "nom")
        _, q = letter("%s_%d" % (ch, i), g, x, z, cap, [BRASS, lam, STEEL], 1 if ch == "-" else 2 if li == 1 else 4 if ch in "KOA" else 3); INFO["noms"].append([li, i, ch, *q])
print("ALAIN-CLAUDE %.3f m, KOUAKOUA %.3f m, soit %.1f %% du cadre final" % (W1, W2, 100*W2/(C5.D2*36/C5.LENS))); assert abs(W2-C5.NOM_L) < .01

# ---------------------------------------------------------------- logo FEG : contours mesurés sur l'image officielle (p5_logo.py), globe, carte et sigle
LG = json.load(open(P5+"/logo.json")); k_ = C5.LOGO_L/LG["w"]; to = lambda p: np.stack([np.array(p)[:, 0]*k_-C5.LOGO_L/2, C5.LOGO_Z-np.array(p)[:, 1]*k_], 1); groups = {}
for q in LG["pieces"]:
    if q["kind"] == "mention": continue                                # 33 signes de 9 mm de haut : illisible à cette taille, voir p5.md
    P = orient([to(q["outer"])]+[to(h) for h in q["holes"]]); c = (np.concatenate(P).min(0)+np.concatenate(P).max(0))/2; key = ("p%d" % round((c[0]+C5.LOGO_L/2)/C5.LOGO_L*24)) if q["kind"] == "point" else q["kind"]+"%d" % len(groups)
    groups.setdefault(key, []).append((q["kind"], P, c))
for key, items in groups.items():
    cx = float(np.mean([c[0] for _, _, c in items])); u = clamp(cx/C5.LOGO_L+.5); lam = opal("opale_logo_"+key, PW*{"b": .30, "p": .42, "l": .75}[key[0]]*rng.uniform(.94, 1.06), lambda f, u=u: C5.lampe_logo(u, f), "logo%d" % min(C5.NL-1, int(u*C5.NL)))
    for kind, P, c in items:
        s = Solid(); r, e = C5.LOGO_RECUL, C5.LOGO_EP; big = kind != "bande"; s.prism(P, -r, -r-e, .0006 if big else .0004, 0, 0., 3, bb=.0003)
        Q = [simplify(offset(p, .0016 if big else .0007), .0002) for p in P]; s.prism(Q, -r+.0025, -r-.0002, 0., 1, front=False); s.pin(c[0], c[1], .002, .012, -r, 2, 8) if kind == "point" else [s.pin(x, y, .0022, .012, -r, 2, 8) for x, y in posts(P, 3, .002)]
        o = s.build("logo_"+key, [BRASS, lam, STEEL], (c[0], 0, c[1])); a = np.radians(rng.normal(0, .9 if kind == "point" else .15, 3)); o.rotation_euler = (a[0], 0, a[2]); o.location.y += rng.normal(0, .0003); INFO["logo"].append([key, float(c[0]), float(c[1]), u])
json.dump(INFO, open(P5+"/lettres.json", "w"))

# ---------------------------------------------------------------- le hall, le soir : pénombre bleue, baie vitrée au fond à droite. Aucune lampe de plafond : c'est le nom qui éclaire la pièce.
w = bpy.data.worlds.new("hall"); S.world = w; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); bg.inputs["Color"].default_value = (.055, .105, .22, 1); un = lambda f: 1.
LUMIERES = []                                                         # (lampe, puissance, fonction(f), couche)
def lum(o, power, fn, couche, diffuse=True, glossy=True, sur=None, ombre=None):
    """sur : objets éclairés ; ombre : objets qui font de l'ombre (par défaut, tous)."""
    o.visible_camera = False; o.visible_diffuse, o.visible_glossy = diffuse, glossy; LUMIERES.append((o, power, fn, couche))
    if sur: o.light_linking.receiver_collection = collection("recoit_"+o.name, sur)
    if ombre: o.light_linking.blocker_collection = collection("ombre_"+o.name, ombre)
    return o
LAMPS.append((bg.inputs["Strength"], E_("CIEL", .033), un, "nuit"))
lum(area((-3.4, -2.2, 2.9), (0, 0, 0), 2.4, 1., (.10, .30, 1.), "reste_de_jour"), E_("BLEU", 28.), un, "nuit")
PASSE = lum(area((-2.9, -1.15, .62), (-2.9, 0, .52), .10, 1., (1., .66, .36), "passage", spread=125, size_y=.7), E_("PASSAGE", 2.3), lambda f: C5.passage(f)[1], "passage")      # une lumière passe dehors, de gauche à droite : elle court sur les tranches et dans le vernis
lum(area((0, -1.50, .12), (0, 0, .10), 2.9, 1., (1., .81, .55), "lavis", size_y=.7), E_("LAVIS", 13.5), C5.lavis, "lavis", glossy=False, sur=PANNEAUX, ombre=PANNEAUX)      # la lumière du nom qui s'étale sur le bois : centrée sur lui, sans ombre portée des lettres
def carton(nom, coins, force, couleur, motif, fn=C5.piece, couche="piece"):
    """surface de la pièce éclairée par le nom : vue seulement en reflet (laiton, vernis, feuilles). motif(nt, x, y, z) → dégradé."""
    m = bpy.data.materials.new(nom); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); q = node(nt, "ShaderNodeSeparateXYZ", {0: node(nt, "ShaderNodeNewGeometry").outputs["Position"]}); v = node(nt, "ShaderNodeValue"); e = node(nt, "ShaderNodeEmission", {"Color": (*couleur, 1), "Strength": math_(nt, "MULTIPLY", v.outputs[0], motif(nt, *(q.outputs[i] for i in range(3))))}); nt.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"
    LAMPS.append((v.outputs[0], force*E_("PIECE", 1.75), fn, couche)); me = bpy.data.meshes.new(nom); me.from_pydata(coins, [], [(0, 1, 2, 3)]); me.materials.append(m); c = link(bpy.data.objects.new(nom, me)); c.visible_camera = c.visible_diffuse = c.visible_shadow = c.visible_transmission = False; return c
bosse = lambda nt, x, c, l: ramp(nt, math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", x, c)), 0, l, 1, 0)
def oppose(nt, x, y, z):
    """ce que les faces voient derrière la caméra : un mur éclairé par le nom, clair en haut, sombre en bas (KOUAKOUA reflète z = 0,48 à 1,17 m, ALAIN-CLAUDE 1,46 à 1,82), et un haut panneau vertical plus vif : son reflet glisse de gauche à droite sur les lettres pendant que la caméra recule."""
    v = math_(nt, "MULTIPLY", ramp(nt, z, .30, 1.25, E_("BAS", .10), 1.), ramp(nt, z, 1.7, 2.6, 1., .75)); pan = lambda c, l, f: math_(nt, "MULTIPLY", ramp(nt, math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", x, c)), l-.18, l+.18, 1, 0), f)
    return math_(nt, "MULTIPLY", v, math_(nt, "ADD", E_("FOND", 1.0), math_(nt, "ADD", pan(E_("PANX", 1.75), .56, E_("PAN", 1.05)), pan(-1.35, .30, .26))))
CARTONS = [carton("mur_oppose", [(-7, -7.4, .30), (7, -7.4, .30), (7, -7.4, 3.0), (-7, -7.4, 3.0)], 1., (1., .87, .64), oppose), carton("mur_bas", [(-7, -7.4, -1.7), (7, -7.4, -1.7), (7, -7.4, .30), (-7, -7.4, .30)], .09, (1., .87, .64), lambda nt, x, y, z: ramp(nt, z, -.6, .3, .6, 1.)),
           carton("face_logo", [(-.95, -7.39, -1.0), (.95, -7.39, -1.0), (.95, -7.39, .24), (-.95, -7.39, .24)], .95, (1., .87, .64), lambda nt, x, y, z: ramp(nt, math_(nt, "MULTIPLY_ADD", x, .25, z), -.75, -.05, .62, 1.05), C5.reflet_logo, "logo_face"),
           carton("plafond", [(-6, -.12, 2.5), (6, -.12, 2.5), (6, -4.6, 2.5), (-6, -4.6, 2.5)], E_("PLAFOND", 14.), (1., .86, .64), lambda nt, x, y, z: ramp(nt, y, -2.4, -.3, .05, 1.)),
           carton("mur_gauche", [(-5.2, -.4, -1.4), (-5.2, -4.4, -1.4), (-5.2, -4.4, 2.4), (-5.2, -.4, 2.4)], 5., (1., .86, .64), lambda nt, x, y, z: ramp(nt, z, -1.2, 1.2, .3, 1.)),
           carton("mur_droit", [(5.2, -.4, -1.4), (5.2, -4.4, -1.4), (5.2, -4.4, 2.4), (5.2, -.4, 2.4)], .5, (1., .86, .64), lambda nt, x, y, z: ramp(nt, z, -1.2, 1.2, .3, 1.))]
def baie():
    """fond du hall, vu seulement dans les 20 premières images, très flou : vitrage au crépuscule, montants, quelques lumières de la ville."""
    m = bpy.data.materials.new("baie"); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); q = node(nt, "ShaderNodeSeparateXYZ", {0: node(nt, "ShaderNodeNewGeometry").outputs["Position"]}); y, z = q.outputs[1], q.outputs[2]
    fy = math_(nt, "PINGPONG", math_(nt, "ADD", y, 40.3), .75); mont = math_(nt, "MULTIPLY", ramp(nt, fy, .035, .05), ramp(nt, math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", z, .95)), .03, .045)); col = mixc(nt, ramp(nt, z, -.6, 2.4), (.16, .31, .62), (.035, .085, .26)); v = node(nt, "ShaderNodeValue")
    e = node(nt, "ShaderNodeEmission", {"Color": col, "Strength": math_(nt, "MULTIPLY", v.outputs[0], ramp(nt, mont, 0, 1, .03, 1.))}); nt.links.new(e.outputs[0], o.inputs[0]); LAMPS.append((v.outputs[0], E_("BAIE", .28), un, "nuit")); return m
box("baie", (.02, 9., 4.2), (9.4, -5.1, .55), baie())
for k, (y, z, r, c, e) in enumerate(((-.9, -.32, .030, (1., .62, .30), 9.), (-1.75, -.47, .022, (1., .70, .42), 12.), (-2.35, -.22, .024, (1., .80, .60), 7.), (-3.3, -.42, .034, (1., .58, .26), 9.), (-4.4, -.55, .024, (1., .74, .50), 10.), (-5.1, -.28, .020, (.75, .88, 1.), 8.), (-1.25, .28, .016, (1., .85, .70), 6.))):
    m = bpy.data.materials.new("ville%d" % k); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); q = node(nt, "ShaderNodeEmission", {"Color": (*c, 1), "Strength": e*E_("VILLE", 1.)}); nt.links.new(q.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r, location=(9.2, y, z)); bpy.context.object.data.materials.append(m); bpy.context.object.visible_diffuse = False

# ---------------------------------------------------------------- plante verte en pot, floue, au bord droit : potted_plant_02 (Poly Haven, Rico Cilliers, CC0). Elle ne touche ni le nom ni le logo (bord gauche à 88 % de la largeur).
PL = ph_model("potted_plant_02", "1k"); PIED = link(bpy.data.objects.new("plante", None)); PLANTE = []
for n_, o in PL.items(): link(o); o.parent = PIED; PLANTE.append(o)
for m in {q.material for o in PLANTE for q in o.material_slots if q.material}: principled(m).inputs["Specular IOR Level"].default_value *= .45       # feuilles moins luisantes : la pièce ne les blanchit pas
PIED.location, PIED.rotation_euler, PIED.scale = (E_("PLX", .665), E_("PLY", -2.60), E_("PLZ", -.73)), (0, 0, math.radians(E_("PLR", 265.))), (E_("PLS", 1.),)*3
lum(area((.30, -.14, .16), (.70, -2.6, -.28), 1.5, 1., (1., .80, .55), "nom_plante", size_y=.35), E_("PLANTE", 16.), C5.lavis, "lavis", glossy=False, sur=PLANTE, ombre=PLANTE)      # la lumière du nom traverse les feuilles
lum(area((-.6, -6.2, 1.5), (.70, -2.6, -.24), 2.2, 1., (1., .86, .66), "piece_plante"), E_("PLANTE2", 7.), C5.piece, "piece", sur=PLANTE, ombre=PLANTE)

C = camera(lens=C5.LENS, fstop=C5.FSTOP)
def animate(f):
    loc, tgt, foc, roll, sh = C5.camera(f); aim(C, loc, tgt, focus=Vector(foc), roll=roll, shake=sh, f=f); e = C5.expo(f); PASSE.location = C5.passage(f)[0]
    for sock, power, fn, _ in LAMPS: sock.default_value = power*fn(f)*e; sock.keyframe_insert("default_value", frame=f)
    for o, power, fn, _ in LUMIERES: o.data.energy = power*fn(f)*e

# ---------------------------------------------------------------- calcul. Images 1 à 56 : calculées une à une. Ensuite la caméra finit de reculer de 2 % devant un mur plat, puis s'arrête à l'image 64 :
# chaque groupe de lampes est calculé seul, très proprement, à la position finale ; la lumière s'additionne : les images 52 à 138 sont des sommes pondérées, recalées, sans bruit ni grouillement.
# La plante est calculée à part avec sa transparence, groupe par groupe elle aussi ; un souffle d'air la fait bouger de quelques millimètres (déplacement dans l'image, elle est floue).
COUCHES = ["nuit", "nom", "lavis", "piece", "logo_face"]+["logo%d" % k for k in range(C5.NL)]; ZONE = {k: (-.62, .62, -.75, .28) for k in COUCHES[4:]}; BORD = .80     # ZONE : x0, x1, z0, z1 en mètres sur le mur ; BORD : début de la plante, part de la largeur
def exr_read(p):
    import OpenEXR
    with OpenEXR.File(p, separate_channels=True) as f: ch = {k: np.asarray(v.pixels, np.float32) for q in f.parts for k, v in q.channels.items() if "Noisy" not in k}
    g = lambda n, c: np.stack([next(v for k, v in ch.items() if k.endswith(n+"."+x)) for x in c], -1); return g("Combined", "RGBA"), g("Position", "XYZ")
def exr_write(p, rgb, pos):
    import OpenEXR
    ch = {"ViewLayer.Combined."+c: rgb[..., i].astype(np.float32).copy() for i, c in enumerate("RGB")}; ch["ViewLayer.Combined.A"] = np.ones(rgb.shape[:2], np.float32); ch.update({"ViewLayer.Position."+c: pos[..., i].astype(np.float32).copy() for i, c in enumerate("XYZ")})
    OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, ch).write(p+".tmp.exr"); os.replace(p+".tmp.exr", p)
def to_px(cam, P, w, h):
    M = np.array(cam["matrix"]); q = (P-M[:3, 3])@M[:3, :3]; z = -q[..., 2]; return (q[..., 0]/z*cam["fx"]+.5)*w-.5, h/2-q[..., 1]/z*cam["fx"]*w-.5
def warp(im, x, y):
    """échantillonnage bicubique (Catmull-Rom), exact quand les pixels tombent juste."""
    h, w = im.shape[:2]; x, y = np.where(np.abs(x-np.round(x)) < 2e-3, np.round(x), x), np.where(np.abs(y-np.round(y)) < 2e-3, np.round(y), y); xi, yi = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32); wt = lambda t: (((-.5*t+1)*t-.5)*t, (1.5*t-2.5)*t*t+1, ((-1.5*t+2)*t+.5)*t, (.5*t-.5)*t*t)
    wx, wy = wt((x-xi).astype(np.float32)), wt((y-yi).astype(np.float32)); out = np.zeros(x.shape+(im.shape[2],), np.float32); flat = im.reshape(-1, im.shape[2])
    for j in range(4):
        r = np.clip(yi+j-1, 0, h-1)*w; line = sum(flat[r+np.clip(xi+i-1, 0, w-1)]*wx[i][..., None] for i in range(4)); out += line*wy[j][..., None]
    return out
def plan_y(cam, W, H, y):
    """points du plan y = cste vus par chaque pixel."""
    ys, xs = np.mgrid[0:H, 0:W]; M = np.array(cam["matrix"]); d = np.stack([((xs+.5)/W-.5)/cam["fx"], -((ys+.5)-H/2)/W/cam["fx"], -np.ones((H, W))], -1)@M[:3, :3].T; o = M[:3, 3]; return o+d*((y-o[1])/d[..., 1])[..., None]
def brise(f, P):
    """déplacement (mètres) des feuilles : un souffle, plus en haut qu'au pied, sans période visible ; nul au moment du fondu avec les images calculées."""
    x, z = P[..., 0], P[..., 2]-PIED.location.z; t = (f-C5.HOLD1)/24; k = C5.smooth((f-C5.HOLD1)/30)*np.clip((z+.05)/.45, 0, 1.3)**1.4*E_("VENT", .0024); ph = 5.1*x+2.9*z
    return k*(np.sin(1.75*t+ph)+.5*np.sin(2.9*t+1.7*ph+1)), k*.55*(np.sin(1.45*t+1.6*ph+2)+.4*np.sin(2.6*t+2.1*ph))
def render_to(p, label):
    S.render.filepath = p[:-4]+"_part"; t = time.time(); c0 = sum(os.times()[:2])
    with turn(): t1 = time.time(); bpy.ops.render.render(write_still=True); t2 = time.time()
    os.replace(p[:-4]+"_part.exr", p); print("IMAGE p5 %s : %.1f s de calcul (%.0f s de processeur), %.1f s d'attente" % (label, t2-t1, sum(os.times()[:2])-c0, t1-t), flush=True)
def main():
    A = parse(); r = S.render; S.frame_start, S.frame_end = 1, LAST; bake([C]+[o for o, _, _, _ in LUMIERES], animate, 1, LAST); cycles(spp=A.spp, blur=E_("FLOU", .5), bounces=(4, 2, 3, 0, 4), clamp_indirect=3.); r.compositor_device = "CPU"; W, H = (int(x) for x in A.res.split("x")); r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    out = A.out or os.path.join(ROOT, "epreuves", "p5"); os.makedirs(out, exist_ok=True); a, b = (int(x) for x in A.frames.split("-")) if A.frames else (1, 1); fr = [int(x) for x in A.still.split(",")] if A.still else list(range(a, b+1, A.step))
    if A.save: bpy.ops.wm.save_as_mainfile(filepath=A.save)
    cj = os.path.join(out, "cams.json"); cams, FD = {}, {}
    for f in range(1, LAST+2): S.frame_set(f); cams[str(f)] = cam_info(S.camera, W, H); FD[f] = C.data.dof.focus_distance
    json.dump(cams, open(cj+".tmp", "w")); os.replace(cj+".tmp", cj); new = lambda p: A.force or A.still or not os.path.exists(p); K1 = C5.FIXE
    direct = [f for f in fr if A.still or f <= C5.HOLD1]; hold = [f for f in fr if not A.still and f > C5.HOLD0]
    for f in direct:
        p = os.path.join(out, ("%04d.exr" if f <= C5.HOLD0 or A.still else "direct_%04d.exr") % f)
        if new(p) and (f <= C5.HOLD0 or new(os.path.join(out, "%04d.exr" % f))): S.frame_set(f); render_to(p, str(f))
    hold = [f for f in hold if new(os.path.join(out, "%04d.exr" % f))]
    if not hold: return
    cd = os.path.join(out, "couches"); os.makedirs(cd, exist_ok=True); src = max(os.path.getmtime(os.path.join(H_, q)) for q in ("p5.py", "p5_commun.py")); vieux = lambda p: A.force or not os.path.exists(p) or os.path.getmtime(p) < src; r.use_motion_blur = False
    S.cycles.samples = int(A.spp*E_("COUCHES_X", 4)); S.frame_set(K1)
    for m in {q[0].id_data for q in LAMPS}: m.animation_data_clear()
    for o, _, _, _ in LUMIERES: o.data.animation_data_clear(); o.animation_data_clear()
    C.animation_data_clear(); C.data.animation_data_clear(); C.rotation_mode = "QUATERNION"; C.matrix_world = Matrix(cams[str(K1)]["matrix"]); C.data.dof.focus_distance = FD[K1]
    def allume(c):
        for sock, power, _, q in LAMPS: sock.default_value = power if q == c else 0.
        for o, power, _, q in LUMIERES: o.data.energy = power if q == c else 0.; o.hide_render = q != c
    # ---- couches de lumière sur le mur, sans la plante, cadre élargi de px et py pixels de chaque côté
    px, py = int(math.ceil(.008*W)), int(math.ceil(.012*H)); W2_, H2_ = W+2*px, H+2*py; r.resolution_x, r.resolution_y = W2_, H2_; C.data.lens = C5.LENS*W/W2_; cam = dict(cams[str(K1)], fx=cams[str(K1)]["fx"]*W/W2_); L_ = {}; ys, xs = np.mgrid[0:H2_, 0:W2_]
    for o in PLANTE: o.hide_render = True
    for c in COUCHES:
        p = os.path.join(cd, c+".exr"); z = ZONE.get(c)
        if z: (x0, x1), (y1, y0) = to_px(cam, np.array([[z[0], -.035, z[2]], [z[1], -.035, z[3]]]), W2_, H2_)
        if vieux(p):
            allume(c); r.use_border = bool(z); r.use_crop_to_border = False
            if z: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = max(0, x0/W2_), min(1, x1/W2_), max(0, 1-y1/H2_), min(1, 1-y0/H2_)
            render_to(p, "couche "+c)
        rgb, pos = exr_read(p); rgb = rgb[..., :3]
        if z:                                                         # bords de la zone fondus
            e = .10*W; g = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); m = np.ones((H2_, W2_), np.float32)
            for lim, dist in ((x0 > 0, (xs-x0)/e), (x1 < W2_, (x1-xs)/e), (y0 > 0, (ys-y0)/e), (y1 < H2_, (y1-ys)/e)): m = m*g(dist) if lim else m
            rgb = rgb*m[..., None]
        L_[c] = rgb
        if c == "nuit": POS = pos
    # ---- la plante seule, fond transparent, mêmes groupes de lampes (le logo ne l'éclaire pas assez pour se voir)
    r.use_border = False; r.resolution_x, r.resolution_y = W, H; r.film_transparent = True; C.data.lens = C5.LENS; PLR = {}
    for o in S.objects:
        if o.type == "MESH": o.visible_camera = o in PLANTE
    for o in PLANTE: o.hide_render = False
    for c in ("nuit", "nom", "lavis", "piece"):
        p = os.path.join(cd, "plante_%s.exr" % c)
        if vieux(p): allume(c); r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = BORD, 1., 0., 1.; render_to(p, "plante, couche "+c)
        PLR[c] = np.nan_to_num(exr_read(p)[0])
    r.film_transparent = False; r.use_border = False; yp = PIED.location.y; ck = cams[str(K1)]; xb = int(BORD*W)-int(.02*W)
    for f in hold:
        t = time.time(); cf = cams[str(f)]; x, y = to_px(cam, plan_y(cf, W, H, -.035), W2_, H2_); w_ = C5.poids(f); q = warp(np.concatenate([sum(w_[c]*L_[c] for c in COUCHES), POS], -1), x, y); res, pos = np.maximum(q[..., :3], 0), q[..., 3:]
        P = plan_y(cf, W, H, yp)[:, xb:]; dx, dz = brise(f, P); pl = warp(np.concatenate([sum(w_[c]*PLR[c][..., :3] for c in PLR), PLR["nom"][..., 3:4]], -1), *to_px(ck, P-np.stack([dx, 0*dx, dz], -1), W, H)); al = np.clip(pl[..., 3:4], 0, 1); res[:, xb:] = res[:, xb:]*(1-al)+np.maximum(pl[..., :3], 0)
        mx = clamp((f-C5.HOLD0)/(C5.HOLD1+1-C5.HOLD0))
        if mx < 1: res = res*mx+(1-mx)*exr_read(os.path.join(out, "direct_%04d.exr" % f))[0][..., :3]
        exr_write(os.path.join(out, "%04d.exr" % f), res, pos); print("IMAGE p5 %d recomposée : %.1f s" % (f, time.time()-t), flush=True)
if not os.environ.get("SANS_CALCUL"): main()
