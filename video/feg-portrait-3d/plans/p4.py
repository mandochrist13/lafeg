"""Plan 4 : Libreville vue de la mer, juste avant le lever du soleil (24 i/s).
Cycles ne calcule que la ville sous le ciel d'aube, posée sur une mer « trou » (alpha 0). La mer, le ciel, les lampes, les fenêtres, les voitures,
la pirogue et leur lumière sont ajoutés en finition (p4_fini.py), à partir des passes Position, Normale et Couleur : cinq images suffisent."""
import sys, os, subprocess; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "tools"), ICI]
from b3d import *
import numpy as np, p4_commun as K
D = K.DON
if not os.path.exists(D+"/relief.npz"): subprocess.run([os.path.join(K.RACINE, "venv/bin/python"), os.path.join(ICI, "p4_prep.py")], check=True)
S = reset(); rng = np.random.default_rng(23); LAST = K.LAST; C0 = K.C0; f4 = np.float32
# ---------------------------------------------------------------- outils
def noeuds(m): return m.node_tree.nodes, m.node_tree.links
def image(path, data=False, ext="REPEAT", sep=False):
    im = bpy.data.images.load(path, check_existing=True); im.alpha_mode = "CHANNEL_PACKED"
    if data: im.colorspace_settings.name = "Non-Color"
    return im
def maille(name, V, U=None, C=None, M=None, mats=(), lisse=False):
    """V (N, 4, 3), U (N, 4, 2), C teinte sRGB 0..255 par face, M numéro de matière par face."""
    n = len(V); me = bpy.data.meshes.new(name); me.vertices.add(4*n); me.vertices.foreach_set("co", V.astype(f4).ravel()); me.loops.add(4*n); me.loops.foreach_set("vertex_index", np.arange(4*n)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 4*n, 4))
    if U is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.astype(f4).ravel())
    if C is not None:
        c = C.astype(f4)/255; c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); me.attributes.new("teinte", "FLOAT_COLOR", "FACE").data.foreach_set("color", np.c_[c, np.ones(n)].astype(f4).ravel())
    for m in mats: me.materials.append(m)
    if M is not None: me.polygons.foreach_set("material_index", M.astype(np.int32))
    me.update(calc_edges=True); return bpy.data.objects.new(name, me)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def boite(cx, cy, cz, sx, sy, sz, a=0.0):
    """pavé en 6 quadrilatères ; cz = bas."""
    x, y = sx/2, sy/2; p = np.array([(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, sz), (x, -y, sz), (x, y, sz), (-x, y, sz)]); c, s = math.cos(a), math.sin(a); p = np.c_[p[:, 0]*c-p[:, 1]*s+cx, p[:, 0]*s+p[:, 1]*c+cy, p[:, 2]+cz]; return p[[(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
def barre(a, b, r, r2=None, n=4):
    """poutre ou tube entre deux points."""
    a, b = np.array(a, float), np.array(b, float); d = unit(b-a); u = unit(np.cross(d, [.31, .9, .22] if abs(d[2]) > .5 else [0, 0, 1])); v = np.cross(d, u); t = np.arange(n)*math.tau/n+math.pi/4; o = np.cos(t)[:, None]*u+np.sin(t)[:, None]*v; r2 = r if r2 is None else r2; j = np.roll(np.arange(n), -1); return np.stack([a+o*r, a+o[j]*r, b+o[j]*r2, b+o*r2], 1)
# ---------------------------------------------------------------- relief : une seule nappe, en coordonnées polaires autour de la caméra
Z = np.load(D+"/relief.npz"); COTE = np.load(D+"/cote.npy")
def lire(im, x0, y1, m, X, Y):
    h, w = im.shape; u, v = np.clip((X-x0)/m-.5, 0, w-1.001), np.clip((y1-Y)/m-.5, 0, h-1.001); i, j = u.astype(int), v.astype(int); a, b = u-i, v-j; return (im[j, i]*(1-a)+im[j, i+1]*a)*(1-b)+(im[j+1, i]*(1-a)+im[j+1, i+1]*a)*b
GR = K.GRILLES
def sol_z(X, Y):
    z = None
    for n, k, pas_, bord in (("loin", "z3", 1, 0), ("moyen", "z2", 2, 60), ("pres", "z1", 3, 6)):
        x0, x1, y0, y1, m = GR[n]; v = lire(Z[k], x0, y1, m*pas_, X, Y); a = 1.0 if z is None else np.clip(np.minimum.reduce([X-x0-4, x1-4-X, Y-y0-4, y1-4-Y])/bord, 0, 1); z = v if z is None else z*(1-a)+v*a
    return z
def nappe(name, az, r, z, mat, uv=False):
    A, R = np.meshgrid(np.radians(az), r); X, Y = C0[0]+np.sin(A)*R, C0[1]+np.cos(A)*R; H, W = X.shape; V = np.stack([X, Y, z(X, Y)], -1).reshape(-1, 3); i = (np.arange(H-1)[:, None]*W+np.arange(W-1)).ravel(); F = np.stack([i, i+W, i+W+1, i+1], -1); garde = V[F][:, :, 2].max(1) > (-1.2 if uv else -1e9); F = F[garde]
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(f4).ravel()); me.loops.add(4*len(F)); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, 4*len(F), 4)); me.polygons.foreach_set("use_smooth", [True]*len(F))
    if uv:
        P = V[F.ravel()]
        for n, (x0, x1, y0, y1, _m) in GR.items(): me.uv_layers.new(name=n).data.foreach_set("uv", np.c_[(P[:, 0]-x0)/(x1-x0), (P[:, 1]-y0)/(y1-y0)].astype(f4).ravel())
    me.materials.append(mat); me.update(calc_edges=True); return link(bpy.data.objects.new(name, me))
def mat_sol():
    m = material("sol", (.1, .1, .1), .88, Specular_IOR_Level=.25); N, L = noeuds(m); p = principled(m); col = None
    for n in ("loin", "moyen", "pres"):
        u = N.new("ShaderNodeUVMap"); u.uv_map = n; t = N.new("ShaderNodeTexImage"); t.image = image(D+"/sol_%s.png" % n); t.extension = "CLIP"; L.new(u.outputs[0], t.inputs[0])
        if col is None: t.extension = "EXTEND"; col = t.outputs[0]; continue
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(t.outputs["Alpha"], x.inputs[0]); L.new(col, x.inputs[6]); L.new(t.outputs[0], x.inputs[7]); col = x.outputs[2]
    L.new(col, p.inputs["Base Color"]); return m
nappe("terre", np.arange(K.VU_AZ[0], K.VU_AZ[1]+.01, .10), 330*1.0050**np.arange(0, 640), sol_z, mat_sol(), True)
trou = bpy.data.materials.new("mer"); trou.use_nodes = True; N, L = noeuds(trou); N.clear(); h_, o_ = N.new("ShaderNodeHoldout"), N.new("ShaderNodeOutputMaterial"); L.new(h_.outputs[0], o_.inputs[0])
nappe("mer", np.arange(K.VU_AZ[0]-12, K.VU_AZ[1]+12.1, 1.0), np.r_[1, 40*1.05**np.arange(140)], lambda X, Y: -((X-C0[0])**2+(Y-C0[1])**2)/K.RT, trou)
# ---------------------------------------------------------------- bâtiments
def mat_facade(i):
    m = material("facade%d" % i, (.5, .5, .5), .85, Specular_IOR_Level=.4); N, L = noeuds(m); p = principled(m); u = N.new("ShaderNodeUVMap"); u.uv_map = "UVMap"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/16, 1/16, 1); t = N.new("ShaderNodeTexImage"); t.image = image(D+"/facade_%d.png" % i); a = N.new("ShaderNodeAttribute"); a.attribute_name = "teinte"; x = N.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1
    L.new(u.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); L.new(t.outputs[0], x.inputs[6]); L.new(a.outputs["Color"], x.inputs[7]); L.new(x.outputs[2], p.inputs["Base Color"]); r = N.new("ShaderNodeMapRange"); r.inputs[3].default_value, r.inputs[4].default_value = .86, .10; L.new(t.outputs["Alpha"], r.inputs[0]); L.new(r.outputs[0], p.inputs["Roughness"]); return m
def mat_toit(i, rough, metal):
    m = material("toit%d" % i, (.5, .5, .5), rough, metal); N, L = noeuds(m); p = principled(m); u = N.new("ShaderNodeUVMap"); u.uv_map = "UVMap"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/24, 1/24, 1); t = N.new("ShaderNodeTexImage"); t.image = image(D+"/toit_%d.png" % i); a = N.new("ShaderNodeAttribute"); a.attribute_name = "teinte"; x = N.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1
    L.new(u.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); L.new(t.outputs[0], x.inputs[6]); L.new(a.outputs["Color"], x.inputs[7]); L.new(x.outputs[2], p.inputs["Base Color"]); return m
def mat_teinte(name, rough=.9, metal=0.0):
    m = material(name, (.5, .5, .5), rough, metal); N, L = noeuds(m); a = N.new("ShaderNodeAttribute"); a.attribute_name = "teinte"; L.new(a.outputs["Color"], principled(m).inputs["Base Color"]); return m
W = np.load(D+"/ville.npz"); link(maille("ville", W["V"], W["U"], W["C"], W["M"], [mat_facade(i) for i in range(8)]+[mat_toit(8, .93, 0), mat_toit(9, .44, .30), mat_teinte("beton")]))
# ---------------------------------------------------------------- arbres légers (recette du plan 1, moins de feuilles et plus larges)
def feuille(name, c1, c2, glow=.4):
    m = material(name, c1, .55, Specular_IOR_Level=.30); N, L = noeuds(m); p = principled(m); p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = glow; oi, g, x, a, b = (N.new(k) for k in ("ShaderNodeObjectInfo", "ShaderNodeNewGeometry", "ShaderNodeMix", "ShaderNodeMath", "ShaderNodeMath")); x.data_type = "RGBA"; a.operation = "MULTIPLY"; a.inputs[1].default_value = .72; b.operation = "MULTIPLY_ADD"; b.inputs[1].default_value = .28
    L.new(oi.outputs["Random"], a.inputs[0]); L.new(g.outputs["Random Per Island"], b.inputs[0]); L.new(a.outputs[0], b.inputs[2]); L.new(b.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*c1, 1); x.inputs[7].default_value = (*c2, 1); L.new(x.outputs[2], p.inputs["Base Color"]); return m
VERT = [feuille("feuille%d" % i, a, b) for i, (a, b) in enumerate([((.020, .046, .012), (.070, .115, .028)), ((.030, .058, .014), (.120, .135, .036)), ((.014, .034, .015), (.042, .080, .028)), ((.050, .070, .018), (.150, .150, .045))])]
BOIS = material("ecorce", (.085, .070, .055), .95)
def melange(name, feuilles, mat, bois): return maille(name, np.concatenate([feuilles, bois]), M=np.r_[np.zeros(len(feuilles)), np.ones(len(bois))], mats=(mat, BOIS))
def arbre(name, R, H, n, s, mat, plat=.8, lobes=(7, 11), vide=.05):
    k = rng.integers(*lobes); g = np.arange(k)*2.39996+rng.random()*6; r0 = R*.78*np.sqrt((np.arange(k)+.3)/k); c = np.c_[r0*np.cos(g), r0*np.sin(g), H*(.95-.10*rng.random(k))-R*plat*.5-(r0/R)**2*R*plat*(.5+.6*rng.random(k))]; ra = R*(.30+.20*rng.random(k))*(1.15-.35*r0/R); nt = 20; i = np.repeat(np.arange(k), nt); d = unit(rng.normal(size=(k*nt, 3))); d[:, 2] = np.where(d[:, 2] < -.3, -d[:, 2], d[:, 2]); q = c[i]+d*ra[i][:, None]*np.array([1, 1, plat+.1])*(.84+.26*rng.random(k*nt))[:, None]; tr = ra[i]*(.24+.18*rng.random(k*nt)); ok = rng.random(k*nt) > vide; q, tr, d = q[ok], tr[ok], d[ok]
    j = rng.integers(0, len(q), n); e = unit(rng.normal(size=(n, 3))+.9*d[j]); P = q[j]+e*tr[j][:, None]*(.45+.65*rng.random(n)**.6)[:, None]; nn = unit(.6*e+np.array([0, 0, .7])+rng.normal(0, .5, (n, 3))); t = unit(np.cross(nn, rng.normal(size=(n, 3)))); b = np.cross(nn, t); u = s*(.55+.9*rng.random(n))[:, None]; F = np.stack([P-t*u, P+b*u*.6-nn*u*.1, P+t*u-nn*u*.2, P-b*u*.6-nn*u*.1], 1)
    B = [barre((0, 0, -1.5), (.1, .1, H*.55), R*.055, R*.035, 5)]+[barre((.1, .1, H*rng.uniform(.3, .5)), v, R*.028, R*.008, 3) for v in c]; return melange(name, F, mat, np.concatenate(B))
def palmier(name, H, n=20):
    base = np.array([rng.normal(0, .08*H), rng.normal(0, .08*H), H]); T = [(np.array([0, 0, -1.0]), .24), (base*np.array([.25, .25, .4]), .19), (base*np.array([.6, .6, .75]), .16), (base, .14)]; B = [barre(a[0], b[0], a[1], b[1], 5) for a, b in zip(T[:-1], T[1:])]; F = []
    for k in range(n):
        a = k*2.39996+rng.normal(0, .15); el = rng.uniform(-.35, 1.15); Lg = rng.uniform(3.4, 4.8); h = np.array([math.cos(a), math.sin(a), 0]); t = np.linspace(0, 1, 9); P = base+h*(t*Lg*math.cos(el*.7))[:, None]*.95+np.array([0, 0, 1.0])*(math.sin(el)*t*Lg*.9-(1.9+.9*rng.random())*t**2.0*Lg*.42)[:, None]; T_ = unit(np.gradient(P, axis=0)); c = unit(np.cross(T_, [0, 0, 1.0]))
        for i in range(1, 9):
            w = 1.05*math.sin(math.pi*min(1, .16+.84*i/9.0))**.7
            for sg in (-1, 1): 
                for m_ in (0, .5): p0 = P[i-1]*(1-m_)+P[i]*m_; F.append([p0, p0+T_[i]*.20, p0+c[i]*sg*w*.62+T_[i]*.42-np.array([0, 0, w*.40]), p0+c[i]*sg*w*.60+T_[i]*.28-np.array([0, 0, w*.40])])
    return melange(name, np.array(F), VERT[1], np.concatenate(B))
Q = float(os.environ.get("FIN4", "1"))
fam = {0: [arbre("a%d" % i, R, H, int(3400*Q), .46/Q**.5, VERT[g], p, l, v) for i, (R, H, g, p, l, v) in enumerate([(6.6, 13, 0, .85, (9, 13), .02), (7.6, 14.5, 2, .75, (10, 15), .05), (5.8, 12, 1, .95, (8, 11), .08), (7.0, 12.5, 2, .7, (10, 14), .03)])],
       1: [arbre("b%d" % i, R, H, int(1900*Q), .38/Q**.5, VERT[g], p, l, v) for i, (R, H, g, p, l, v) in enumerate([(4.2, 8.8, 0, .95, (6, 9), .03), (4.8, 9.6, 2, .85, (7, 10), .06), (3.7, 8.2, 3, 1.05, (5, 8), .10), (4.5, 10.5, 1, 1.1, (6, 9), .05)])],
       2: [arbre("c%d" % i, R, H, int(800*Q), .30/Q**.5, VERT[g], p, l, v) for i, (R, H, g, p, l, v) in enumerate([(2.2, 3.8, 0, .9, (4, 7), .0), (2.6, 4.6, 1, .9, (4, 7), .0), (1.9, 3.2, 3, .8, (4, 6), .0)])],
       3: [palmier("d%d" % i, H) for i, H in enumerate((9.5, 11.5, 12.5, 8.0))],
       4: [arbre("e%d" % i, R, H, int(1500*Q), 1.05/Q**.5, VERT[g], p, l, v) for i, (R, H, g, p, l, v) in enumerate([(12, 14, 0, .55, (12, 17), .0), (13, 16, 2, .5, (12, 18), .0), (11, 13, 1, .6, (11, 15), .0)])],
       5: [arbre("f%d" % i, R, H, int(2000*Q), .40/Q**.5, VERT[g], p, l, v) for i, (R, H, g, p, l, v) in enumerate([(5.8, 8.6, 0, .32, (9, 13), .06), (6.4, 9.4, 3, .28, (10, 14), .10)])]}
fam[6] = [arbre("g%d" % i, R, H, int(1800*Q), .40/Q**.5, VERT[g], p, l, v) for i, (R, H, g, p, l, v) in enumerate([(4.8, 8.4, 0, .42, (8, 12), .05), (4.2, 7.6, 1, .5, (7, 11), .08)])]
def cocotier(name, H, inc, vers, seed):
    """cocotier unique : stipe courbe, palmes retombantes à folioles, vieilles palmes pendantes, noix."""
    r = np.random.default_rng(seed); v = np.array([math.cos(math.radians(vers)), math.sin(math.radians(vers)), 0.0]); dx = H*math.tan(math.radians(inc)); t = np.linspace(0, 1, 9); S_ = v*(dx*t**1.7)[:, None]+np.cross(v, [0, 0, 1])*(.25*np.sin(t*2.6+r.random()*3))[:, None]+np.array([0, 0, 1.0])*(H*t-.8*(1-t))[:, None]; ra = np.interp(t, [0, .06, .2, 1], [.30, .21, .17, .12]); B = [barre(S_[i], S_[i+1], ra[i], ra[i+1], 6) for i in range(8)]; T0 = S_[-1]; F = []
    n = int(r.integers(23, 31)); a0 = r.random()*6.28
    for k in range(n):
        q = k/(n-1); a = a0+k*2.39996+r.normal(0, .16); el = math.radians(82-118*q**.85+r.normal(0, 7)); bend = math.radians(r.uniform(48, 88))*(1 if q < .85 else .6); Lg = r.uniform(4.1, 5.6)*(.72+.28*min(1, q*3+.25))*(.55+.45*H/15.0); m = 15; tt = np.linspace(0, 1, m); e_ = el-bend*tt**1.35; h = np.array([math.cos(a), math.sin(a), 0.0]); P_ = T0+np.array([0, 0, .1])+np.r_[np.zeros((1, 3)), np.cumsum((h*np.cos(e_)[:, None]+np.array([0, 0, 1.0])*np.sin(e_)[:, None])[:-1]*Lg/(m-1), 0)]; side = np.cross(h, [0, 0, 1.0]); tor = r.normal(0, .25)
        for i in range(m-1): B.append(barre(P_[i], P_[i+1], .035*(1-tt[i]*.75), .035*(1-tt[i+1]*.75), 3))
        for u in np.linspace(.10, .99, 46):
            j = min(int(u*(m-1)), m-2); f_ = u*(m-1)-j; p0 = P_[j]*(1-f_)+P_[j+1]*f_; ax = unit(P_[j+1]-P_[j]); ll = .92*math.sin(math.pi*min(1, .14+.80*u))**.7*Lg/4.8
            for sg in (-1, 1):
                if r.random() < (.06 if q < .8 else .30): continue
                d_ = unit(side*sg*math.cos(tor)+ax*(.42+.5*u)+np.array([0, 0, -(.45+.55*r.random())+sg*tor*.6])+r.normal(0, .07, 3)); p1 = p0+d_*ll*r.uniform(.82, 1.08)-np.array([0, 0, .10*ll]); w = ax*.030; F.append([p0-w, p0+w, p1+w*.35, p1-w*.35])
    N_ = [boite(*(T0+np.array([math.cos(b), math.sin(b), 0])*.30-np.array([0, 0, .45+.2*r.random()])), .24, .24, .28, b) for b in r.uniform(0, 6.28, int(r.integers(5, 11)))]
    return melange(name, np.array(F), VERT[int(r.integers(0, 3))], np.concatenate(B+N_))
SE = np.load(D+"/semis.npz"); T = SE["arbres"]
for i, (x, y, h, inc, vers) in enumerate(K.PALMIERS): o = link(cocotier("cocotier%d" % i, h, inc, vers, 400+7*i)); o.location = (x, y, float(sol_z(np.array([x]), np.array([y]))[0]))
for k, objs in fam.items():
    t = T[T[:, 3] == k]; n = len(t); s = t[:, 4]*rng.uniform(.9, 1.1, n); scatter("arbres%d" % k, objs, t[:, :3], None, np.c_[s*rng.uniform(.88, 1.12, n), s*rng.uniform(.88, 1.12, n), s*rng.uniform(.88, 1.14, n)])
# ---------------------------------------------------------------- rochers du rivage, digues
ROC = material("roche", (.105, .092, .078), .9); N, L = noeuds(ROC); oi, x = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (.055, .050, .046, 1); x.inputs[7].default_value = (.20, .175, .145, 1); L.new(oi.outputs["Random"], x.inputs[0]); L.new(x.outputs[2], principled(ROC).inputs["Base Color"])
def rocher(name):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.5); o = bpy.context.object; v = np.empty(len(o.data.vertices)*3, f4); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
    for _ in range(7): d = unit(rng.normal(size=3)); h = rng.uniform(.26, .42); e = v@d; v -= np.maximum(e-h, 0)[:, None]*d
    o.data.vertices.foreach_set("co", (v*np.array([1.25, .95, .75])).astype(f4).ravel()); S.collection.objects.unlink(o); o.data.materials.append(ROC); return o
R_ = SE["rochers"]; n = len(R_); scatter("rochers", [rocher("r%d" % i) for i in range(5)], R_[:, :3], rng.uniform(0, 6.28, (n, 3))*np.array([.12, .12, 1]), R_[:, 3])
# ---------------------------------------------------------------- voitures garées, encombrants de toit, poteaux, grues, mâts, bateaux
CAR = material("carrosserie", (.5, .5, .5), .32, Coat_Weight=.5); N, L = noeuds(CAR); oi, cr = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeValToRGB"); e = cr.color_ramp; e.interpolation = "CONSTANT"; e.elements[0].color = (.60, .60, .60, 1); e.elements[1].position = .26; e.elements[1].color = (.70, .70, .68, 1)
for p_, c_ in ((.44, (.27, .28, .30)), (.58, (.045, .045, .05)), (.72, (.30, .045, .04)), (.79, (.05, .09, .20)), (.86, (.42, .38, .30)), (.93, (.10, .13, .11))): e.elements.new(p_).color = (*c_, 1)
L.new(oi.outputs["Random"], cr.inputs[0]); L.new(cr.outputs[0], principled(CAR).inputs["Base Color"]); VIT = material("vitres", (.012, .014, .016), .08); PNEU = material("pneus", (.012, .012, .012), .9)
def auto(name, lg, la, hb, hc, x0, x1, inc=.42):
    """voiture simple : caisse, habitacle vitré en tronc de pyramide, toit ; avant vers +x."""
    q = [boite(0, 0, .28, lg, la, hb-.28)]; m = [np.zeros(6)]; b = [(x0, -la/2+.06), (x1, -la/2+.06), (x1, la/2-.06), (x0, la/2-.06)]; t = [(x0+inc, -la/2+.22), (x1-inc*1.3, -la/2+.22), (x1-inc*1.3, la/2-.22), (x0+inc, la/2-.22)]; B = [(*v, hb) for v in b]; H = [(*v, hc) for v in t]
    q.append(np.array([[B[i], B[(i+1) % 4], H[(i+1) % 4], H[i]] for i in range(4)])); m.append(np.ones(4)); q.append(np.array([H])); m.append(np.zeros(1)); q.append(boite(0, 0, 0, lg*.86, la*.94, .30)); m.append(np.full(6, 2)); return maille(name, np.concatenate(q), M=np.concatenate(m), mats=(CAR, VIT, PNEU))
AU = [auto("v0", 4.3, 1.75, .92, 1.45, -1.75, .95), auto("v1", 4.6, 1.85, 1.08, 1.78, -2.15, 1.05, .30), auto("v2", 5.1, 1.85, 1.02, 1.75, -.55, 1.35, .30), auto("v3", 4.8, 1.9, 1.15, 2.05, -2.3, 1.55, .18)]
G_ = SE["garees"]; scatter("garees", AU, G_[:, :3], G_[:, 3], None, rng.choice(4, len(G_), p=[.5, .3, .12, .08]))
GRIS = {n: material(n, c, r, m) for n, c, r, m in (("cuve", (.028, .028, .030), .6, 0), ("clim", (.55, .55, .53), .7, 0), ("acier", (.30, .31, .32), .55, .4), ("beton2", (.36, .34, .31), .92, 0), ("jaune", (.46, .30, .055), .6, 0), ("mat", (.42, .43, .44), .6, .3), ("coque", (.06, .07, .09), .5, 0), ("pont", (.55, .55, .53), .7, 0), ("rouille", (.16, .055, .035), .7, 0))}
def tube(c, r, h, n=9): t = np.arange(n)*math.tau/n; o = np.c_[np.cos(t)*r, np.sin(t)*r, np.zeros(n)]+np.array(c); j = np.roll(np.arange(n), -1); z = np.array([0, 0, h]); return np.concatenate([np.stack([o, o[j], o[j]+z, o+z], 1), np.stack([o+z, o[j]+z, np.array(c)+z+0*o, np.array(c)+z+0*o], 1)])
EN = SE["encombrants"]; types = [maille("e0", tube((0, 0, .15), .62, 1.35), mats=(GRIS["cuve"],)), maille("e1", boite(0, 0, .1, .92, .36, .68), mats=(GRIS["clim"],)), maille("e2", np.concatenate([boite(0, 0, 0, 3.2, 2.6, 2.5), boite(0, 0, 2.5, 3.6, 3.0, .14)]), mats=(GRIS["beton2"],)), maille("e3", np.concatenate([barre((0, 0, 0), (0, 0, 4.2), .06), barre((-.9, 0, 3.6), (.9, 0, 3.9), .05), barre((-.6, 0, 3.0), (.6, 0, 3.2), .05)]), mats=(GRIS["acier"],)), maille("e4", np.concatenate([tube((0, 0, 3.2), .75, 1.6)]+[barre((a, b, -.5), (a, b, 3.2), .07) for a in (-.55, .55) for b in (-.55, .55)]), mats=(GRIS["cuve"],)), maille("e5", np.concatenate([barre((.45*math.cos(a), .45*math.sin(a), 0), (.30*math.cos(a), .30*math.sin(a), 10), .05) for a in (0, 2.09, 4.19)]+[barre((.42*math.cos(a), .42*math.sin(a), z), (.40*math.cos(a+2.09), .40*math.sin(a+2.09), z+.9), .028) for z in np.arange(0, 9.2, .9) for a in (0, 2.09, 4.19)]+[boite(.5*math.cos(a), .5*math.sin(a), 7.6, .16, .30, 1.9, a) for a in (.4, 2.5, 4.6)]+[barre((0, 0, 10), (0, 0, 11.8), .03)]), mats=(GRIS["acier"],)), maille("e6", np.concatenate([barre((0, 0, 0), (0, 0, 1.3), .06), np.array([[(.15, 0, 1.4), (.55+.10, 1.05*math.cos(a), 1.5+1.05*math.sin(a)), (.55+.10, 1.05*math.cos(b), 1.5+1.05*math.sin(b)), (.15, 0, 1.4)] for a, b in zip(np.arange(12)*math.tau/12, (np.arange(12)+1)*math.tau/12)])]), mats=(GRIS["clim"],))]
scatter("encombrants", types, EN[:, 1:4], EN[:, 4], EN[:, 5], EN[:, 0].astype(int))
LU = np.load(D+"/lumieres.npz"); LA = LU["lampes"]; d_ = np.hypot(LA[:, 0]-C0[0], LA[:, 1]-C0[1])
def poteau(name, h, bras, prom=False):
    q = [barre((0, 0, -.5), (0, 0, h-.7), .13, .085, 6)]
    for sg in bras: q += [barre((0, 0, h-.75), (0, sg*1.1, h-.08), .07, .06), barre((0, sg*1.1, h-.08), (0, sg*2.1, h+.05), .06, .05), boite(0, sg*2.45, h, .34, .86, .13)]
    if prom: q += [tube((0, 0, h-.7), .24, .5, 6)]
    return maille(name, np.concatenate(q), mats=(GRIS["mat"],))
for k, o in ((0, poteau("p0", 10.2, (-1, 1))), (2, poteau("p2", 8.6, (1,))), (3, poteau("p3", 6.2, (), True))):
    t = LA[((LA[:, 4] == k) | ((LA[:, 4] == 1) & (k == 0))) & (d_ < 2300)]
    if k == 2: t = t[np.hypot(t[:, 0]-C0[0], t[:, 1]-C0[1]) < 1500]
    scatter("poteaux%d" % k, [o], np.c_[t[:, :2], t[:, 3]], np.arctan2(t[:, 10], t[:, 9]), None, np.zeros(len(t), int))
def treillis(a, b, w, n, r):
    """poutre en treillis à quatre membrures."""
    a, b = np.array(a, float), np.array(b, float); d = unit(b-a); u = unit(np.cross(d, [.0, 1, .0] if abs(d[2]) > .5 else [0, 0, 1])); v = np.cross(d, u); K_ = [u*x*w/2+v*y*w/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q = [barre(a+k, b+k, r) for k in K_]; t = np.linspace(0, 1, n+1); L_ = b-a
    for i in range(n):
        for j in range(4): q.append(barre(a+L_*t[i]+K_[j], a+L_*t[i+1]+K_[(j+1) % 4], r*.6))
    return q
for i, (x, y, z, h, cap, lf) in enumerate(SE["grues"]):
    c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap)); o = np.array([x, y, z]); t = o+np.array([0, 0, h]); f = np.array([c, s, 0]); q = treillis(o, t, 1.9, int(h/3), .13)+treillis(t+f*1, t+f*lf, 1.5, int(lf/3), .11)+treillis(t-f*1, t-f*14, 1.5, 5, .11)+treillis(t, t+np.array([0, 0, 7.0]), 1.2, 3, .11)+[boite(*(t-f*12.5-np.array([0, 0, 2.6])), 2.6, 2.6, 2.8, math.radians(cap)), boite(*(t+f*1.8-np.array([0, 0, 2.4])), 1.6, 1.8, 2.2, math.radians(cap)), barre(t+np.array([0, 0, 7.0]), t+f*lf*.7+np.array([0, 0, .8]), .06), barre(t+np.array([0, 0, 7.0]), t-f*13+np.array([0, 0, .8]), .06), barre(t+f*lf*.55, t+f*lf*.55-np.array([0, 0, h*.35]), .05)]
    link(maille("grue%d" % i, np.concatenate(q), mats=(GRIS["jaune"],)))
for i, (x, y, h) in enumerate(K.MATS): z = float(sol_z(np.array([x]), np.array([y]))[0]); link(maille("mat%d" % i, np.concatenate(treillis((x, y, z), (x, y, z+h), 2.4 if h > 40 else .9, int(h/5), .14)), mats=(GRIS["acier"],)))
def digue(P, w, h):
    P = np.array(P, float); t = unit(np.gradient(P, axis=0)); n = np.stack([-t[:, 1], t[:, 0]], -1); L_ = [np.c_[P+n*a, np.full(len(P), b)] for a, b in ((-w*1.1, -1.5), (-w*.45, h), (w*.45, h), (w*1.1, -1.5))]; return np.concatenate([np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1) for A, B in zip(L_[:-1], L_[1:])])
if "digues" in SE:
    P = SE["digues"]; link(maille("digues", np.concatenate([digue(P[P[:, 0] == i][:, 1:3], *P[P[:, 0] == i][0, 3:5]) for i in np.unique(P[:, 0])]), mats=(ROC,)))
# ---------------------------------------------------------------- lumière du crépuscule, caméra
hdri(K.CIEL, rot=K.CIEL_ROT, strength=K.CIEL_FORCE, tint=K.CIEL_TEINTE, visible=False); S.render.film_transparent = True
cam = camera(K.FOC, None, 36.0, (5, 60000))
def animate(f): m = Matrix(K.matrice(f).tolist()); cam.location = m.to_translation(); cam.rotation_quaternion = m.to_quaternion()
print("INFO sommets", sum(len(o.data.vertices) for o in S.objects if o.type == "MESH"), "arbres", len(T), flush=True)
S.view_layers[0].use_pass_diffuse_color = True                          # la finition éclaire la ville avec la couleur propre des surfaces
if __name__ == "__main__": run("p4", LAST, animate, [cam], bounces=(4, 2, 2, 2, 4), passes=("position", "normal"))
