"""Plan n10 : la forteresse de p1 dans le soleil du matin ; le drapeau du Gabon s'ouvre au sommet du donjon. (24 i/s)
PASSE=decor : tout sauf le mât et le drapeau ; PASSE=drapeau : le mât, la drisse, le drapeau (le donjon ne fait que les cacher), à chaque image. Sans PASSE (épreuves) : les deux à la suite.
VUE=1 : drapeau, mât et donjon seuls (réglage du tissu)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n10_commun as K, n10_pierre as PI
import numpy as np
S = reset(); rng = np.random.default_rng(11); LAST = K.LAST; TOP, Z1 = K.TOP, K.Z1; VUE = os.environ.get("VUE"); PASSE = os.environ.get("PASSE", ""); N10 = LIB+"/n10/"; TISSU = os.environ.get("TISSU", "s11")
CHEMIN = np.array([K.camera(f)[0] for f in range(1, LAST+1, 4)])
def pres(p): return float(np.linalg.norm(CHEMIN-np.asarray(p, float)[None], axis=1).min())

# ---------------------------------------------------------------- relief (celui de p1, avec de plus hautes crêtes au loin)
def vnoise(x, y, f, seed):
    x, y = np.asarray(x, float)*f, np.asarray(y, float)*f; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-xi, y-yi; u, v = u*u*(3-2*u), v*v*(3-2*v)
    h = lambda a, b: (np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453) % 1.0
    return (h(xi, yi)*(1-u)+h(xi+1, yi)*u)*(1-v)+(h(xi, yi+1)*(1-u)+h(xi+1, yi+1)*u)*v
def fbm(x, y, f, seed, o=4): return sum(vnoise(x, y, f*2**k, seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def ground(x, y):
    """éperon de p1 et ses collines ; au-delà de 700 m : vallée basse, îlots, trois crêtes placées pour le cadre (voir n10_commun)"""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y/1.35); peak = 62*np.exp(-(r/118)**2.6); hills = 46*(fbm(x, y, 1/340, 3, 4)-.45)*np.clip(r/160, 0, 1)
    dx, dy = x-K.OEIL[0], y-K.OEIL[1]; R = np.hypot(dx, dy); cap = np.degrees(np.arctan2(dy, dx)); k = np.clip((R-650)/450, 0, 1); k = k*k*(3-2*k); loin = 20+44*(fbm(x, y, 1/330, 17, 4)-.42)
    for c0, d0, h0, lc, ld in ((112.5, 1380, 66, 150, 210), (73, 1750, 74, 230, 260), (99, 2050, 40, 260, 240)): u = np.radians(cap-c0)*d0; loin = loin+h0*np.exp(-(u/lc)**2-((R-d0)/ld)**2)*(.8+.4*fbm(x, y, 1/140, 5, 3))
    for d0, h0, am, ld, g in ((2650, 72, 120, 360, 3), (4250, 168, 250, 560, 8), (6050, 318, 420, 760, 14)): loin = np.maximum(loin, (h0+am*(K.crete(cap+d0*.01, g)-.5))*np.exp(-((R-d0*(1+.10*(K._bruit1(cap/13, g+40)-.5)))/ld)**2)+26*(fbm(x, y, 1/260, g, 3)-.5))
    return peak+hills*(1-k)+loin*k
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ---------------------------------------------------------------- matières de la pierre
def noeuds(m): nt = m.node_tree; return nt, nt.nodes, nt.links, principled(m)
def image(nt, path, data, vec):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); nt.links.new(vec, t.inputs[0])
    if data: t.image.colorspace_settings.name = "Non-Color"
    return t.outputs[0]
def pierre(name, diff, nor, blocs=False, uv=1.0, tint=(1, 1, 1), relief=1.0):
    """pierre photographiée + temps : coulures sous les créneaux, suie, lichens clairs, mousse sur ce qui regarde le ciel."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, N, Lk, p = noeuds(m); tc, geo = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeNewGeometry"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (uv,)*3; Lk.new(tc.outputs["UV"], mp.inputs[0])
    def mix(kind, fac, a, b):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = kind; Lk.new(a, x.inputs[6])
        if isinstance(b, tuple): x.inputs[7].default_value = (*b, 1)
        else: Lk.new(b, x.inputs[7])
        if isinstance(fac, (int, float)): x.inputs[0].default_value = fac
        else: Lk.new(fac, x.inputs[0])
        return x.outputs[2]
    def rng_(v, a, b, c, d): r = N.new("ShaderNodeMapRange"); Lk.new(v, r.inputs[0]); [setattr(r.inputs[i+1], "default_value", q) for i, q in enumerate((a, b, c, d))]; return r.outputs[0]
    def noise(scale, lo, hi, top, vec=(1, 1, 1), det=6, bas=0.0):
        q, n = N.new("ShaderNodeMapping"), N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = vec; Lk.new(tc.outputs["Object"], q.inputs[0]); Lk.new(q.outputs[0], n.inputs["Vector"]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = det; return rng_(n.outputs[0], lo, hi, bas, top)
    def mul(a, b, op="MULTIPLY"):
        x = N.new("ShaderNodeMath"); x.operation = op; Lk.new(a, x.inputs[0])
        if isinstance(b, (int, float)): x.inputs[1].default_value = b
        else: Lk.new(b, x.inputs[1])
        return x.outputs[0]
    c = mix("MULTIPLY", 1.0, image(nt, diff, False, mp.outputs[0]), tint); att = lambda n: (lambda a: (setattr(a, "attribute_name", n), a)[1])(N.new("ShaderNodeAttribute"))
    if blocs: c = mix("MULTIPLY", 1.0, c, att("bloc").outputs["Color"])
    h = att("sous").outputs["Fac"]                                         # mètres sous le haut du mur
    c = mix("MULTIPLY", noise(.09, .40, .62, .55), c, (.66, .60, .54)); c = mix("MIX", noise(.16, .55, .70, .30, det=8), c, (.155, .135, .110))
    cou = mul(noise(1, .46, .64, .95, (.75, .75, .045), 7), rng_(h, .2, 9.0, 1.0, .30)); c = mix("MULTIPLY", cou, c, (.24, .215, .185))      # coulures
    c = mix("MULTIPLY", mul(rng_(h, 0, 2.2, .55, 0), noise(.7, .35, .6, 1.0)), c, (.35, .32, .28))                                       # couronnement noirci par la pluie
    li = N.new("ShaderNodeTexNoise"); Lk.new(tc.outputs["Object"], li.inputs["Vector"]); li.inputs["Scale"].default_value = 9.0; li.inputs["Detail"].default_value = 5; c = mix("MIX", mul(rng_(li.outputs[0], .63, .70, 0, .55), noise(.35, .48, .60, 1.0)), c, (.44, .43, .36))   # lichens
    sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Normal"], sep.inputs[0]); mo = mul(rng_(sep.outputs[2], .30, .80, .10, 1.0), noise(1.3, .42, .60, .85, det=8)); c = mix("MIX", mo, c, (.060, .072, .020)); c = mix("MIX", noise(.11, .57, .68, .55, det=9), c, (.085, .085, .035))
    Lk.new(c, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .88; p.inputs["Specular IOR Level"].default_value = .30
    nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = relief; Lk.new(image(nt, nor, True, mp.outputs[0]), nm.inputs["Color"]); Lk.new(nm.outputs[0], p.inputs["Normal"]); return m
MUR = pierre("mur", N10+"mur_diff.jpg", N10+"mur_nor.jpg", tint=(1.17, 1.12, 1.03)); BLOC = pierre("bloc", LIB+"/texture/p2_mur/p2_mur_diff_3k.jpg", LIB+"/texture/p2_mur/p2_mur_nor_gl_3k.jpg", blocs=True, tint=(1.17, 1.12, 1.03))
MORTIER = material("mortier", (.115, .10, .082), .95); DARK = material("ombre", (.004, .004, .004), 1)

# ---------------------------------------------------------------- pierres taillées une à une
_n3 = np.random.default_rng(2).random((64, 64, 64)).astype(np.float32)
def bruit3(p, f):
    q = p*f; i = np.floor(q).astype(int); t = q-i; t = t*t*(3-2*t); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r+_n3[(i[..., 0]+a) % 64, (i[..., 1]+b) % 64, (i[..., 2]+c) % 64]*np.abs(1-a-t[..., 0])*np.abs(1-b-t[..., 1])*np.abs(1-c-t[..., 2])
    return r
def gabarit(n):
    """surface d'un cube découpée en n = (nx, ny, nz) mailles serrées près des arêtes : sommets, faces, numéro de face, coordonnées dans la face."""
    G = [(lambda t: np.sign(t)*np.abs(t)**.5)(np.linspace(-1, 1, k+1)) for k in n]; idx, V, F, A, UV = {}, [], [], [], []
    def v(k):
        if k not in idx: idx[k] = len(V); V.append([G[a][k[a]] for a in range(3)])
        return idx[k]
    for a in range(3):
        b, c = (a+1) % 3, (a+2) % 3
        for side in (0, 1):
            for i in range(n[b]):
                for j in range(n[c]):
                    q = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): k = [0, 0, 0]; k[a] = side*n[a]; k[b] = i+di; k[c] = j+dj; q.append(tuple(k))
                    if not side: q = q[::-1]
                    F.append([v(k) for k in q]); A.append(a*2+side); UV.append([[(G[b][k[b]]+1)/2, (G[c][k[c]]+1)/2] for k in q])
    return np.array(V), np.array(F), np.array(A), np.array(UV)
RECT = np.array(PI.RECT, float)/1024.0                                    # mètres dans la photo (2 m)
def blocs(name, C, D, ang, sous, n=(6, 4, 4), usure=.035, mat=None, pente=None):
    """C : centres, D : (longueur, profondeur, hauteur), ang : direction de la longueur, sous : mètres sous le haut du mur."""
    C, D, ang = np.asarray(C, float), np.asarray(D, float), np.asarray(ang, float); N = len(C); T, F, A, UV = gabarit(n); nv = len(T); r_ = np.random.default_rng(N)
    P = T[None]*D[:, None]/2; r = (usure*r_.uniform(.6, 1.7, N))[:, None, None]; q = np.clip(P, -(D[:, None]/2-r), D[:, None]/2-r); e = P-q; l = np.linalg.norm(e, axis=-1, keepdims=True); d = e/np.maximum(l, 1e-6); P = q+d*r*(l > 1e-6)
    arete = ((np.abs(e) > r*.35).sum(-1) >= 2).astype(float); w = P+C[:, None]*3.7+r_.uniform(0, 60, (N, 1, 3))
    h = .016*(bruit3(w, 3.2)-.5)+.010*(bruit3(w, 8.5)-.5); eclat = np.clip(bruit3(w, 4.6)-.60, 0, 1)*.30*arete+np.clip(bruit3(w, 2.2)-.72, 0, 1)*.35; P = P+d*(h-eclat)[..., None]
    a = ang+r_.normal(0, .010, N); g = r_.normal(0, .007, N); c, s = np.cos(a)[:, None], np.sin(a)[:, None]; x, y, z = P[..., 0], P[..., 1], P[..., 2]+P[..., 0]*g[:, None]
    if pente is not None: cp, sp_ = np.cos(pente)[:, None], np.sin(pente)[:, None]; y, z = y*cp-z*sp_, y*sp_+z*cp
    P = np.stack([x*c-y*s, x*s+y*c, z], -1)+C[:, None]
    me = bpy.data.meshes.new(name); me.vertices.add(N*nv); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); nf = len(F); FF = (F[None]+np.arange(N)[:, None, None]*nv).reshape(-1, 4); me.loops.add(FF.size); me.loops.foreach_set("vertex_index", FF.ravel().astype(np.int32)); me.polygons.add(N*nf); me.polygons.foreach_set("loop_start", np.arange(0, FF.size, 4))
    uv = np.empty((N, nf, 4, 2)); W0, H0 = RECT[:, 1]-RECT[:, 0]-.04, RECT[:, 3]-RECT[:, 2]-.04
    for fa in range(6):                                                   # chaque face reçoit une pierre de la photo, à l'échelle
        k = A == fa; ax = fa//2; b, c_ = (ax+1) % 3, (ax+2) % 3; su, sv = D[:, b], D[:, c_]; t = UV[k][None]
        if ax == 1: su, sv, t = sv*0+D[:, 0], D[:, 2], t[..., ::-1]         # faces avant et arrière : longueur en u, hauteur en v
        cost = np.abs(np.log(np.maximum(su[:, None], .2)/W0[None]))+.9*r_.random((N, len(RECT))); j = cost.argmin(1); sc = np.maximum(1, np.maximum(su/W0[j], sv/H0[j])); wu, wv = su/sc, sv/sc
        x0 = RECT[j, 0]+.02+r_.random(N)*(W0[j]-wu); y0 = RECT[j, 2]+.02+r_.random(N)*(H0[j]-wv); uv[..., 0][:, k] = (x0[:, None, None]+t[..., 0]*wu[:, None, None])/2; uv[..., 1][:, k] = 1-(y0[:, None, None]+(1-t[..., 1])*wv[:, None, None])/2
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    g_ = np.exp(r_.normal(0, .13, N))*np.where(r_.random(N) < .05, .75, 1); hue = r_.normal(0, .022, N); col = np.stack([g_*(1+hue), g_, g_*(1-hue), np.ones(N)], -1); me.attributes.new("bloc", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.repeat(col, nv, 0).astype(np.float32).ravel())
    me.attributes.new("sous", "FLOAT", "POINT").data.foreach_set("value", (np.repeat(np.asarray(sous, float), nv)-(P[..., 2]-C[:, None, 2]).ravel()).astype(np.float32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(N*nf, bool)); me.materials.append(mat or BLOC); return link(bpy.data.objects.new(name, me))
def pile(larg, h, r_, lmin=.38, lmoy=.62):
    """découpe une longueur en pierres"""
    x, out = 0.0, []
    while x < larg-1e-6: w = float(np.clip(r_.normal(lmoy, .16), lmin, 1.05)); w = larg-x if larg-x-w < lmin else w; out.append((x, w)); x += w
    return out
TOUS = []; COEURS = []; MERLONS = []                                                              # (centre au pied, angle, largeur, épaisseur, hauteur)
def merlons_blocs(name, L):
    C, D, A, Q = [], [], [], []; r_ = np.random.default_rng(len(L)+7)
    for c, a, w, dp, h in L:
        t, m = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); z, k = 0.0, 0; ruine = r_.random() < .14; hm = h*r_.uniform(.35, .7) if ruine else h; vide = []; COEURS.append((c, a, w-.26, dp-.26, hm-.12)); TOUS.append((c, a, w, dp, hm, ruine))
        while z < h-.10:
            hh = float(r_.uniform(.29, .42)); hh = h-z if h-z-hh < .24 else hh; dernier = z+hh >= h-.01
            prof = [(-dp/2, dp)] if (k % 3 == 2 or w < 1.1) else [(-dp/2, dp*.5+r_.normal(0, .05))]; prof = prof if len(prof) == 1 and prof[0][1] == dp else [prof[0], (prof[0][0]+prof[0][1], dp-prof[0][1])]
            for y0, dd in prof:
                for x0, ww in pile(w, hh, r_, lmoy=.60 if k % 2 else .74):
                    if any(abs(x0+ww/2-q0) < (ww+q1)/2-.05 for q0, q1 in vide): vide.append((x0+ww/2, ww)); continue                    # rien ne tient au-dessus d'une pierre tombée
                    if (dernier and r_.random() < .08) or z+hh*.5 > hm: vide.append((x0+ww/2, ww)); continue
                    C.append(np.asarray(c)+t*(x0+ww/2-w/2)+m*(y0+dd/2)+np.array([0, 0, z+hh/2])+r_.normal(0, .009, 3)); D.append((ww-.014, dd-.012, hh-.012)); A.append(a); Q.append(h-z-hh/2)
            z += hh; k += 1
        if not ruine and r_.random() < .72:                                    # dalle de couverture, débordante
            for x0, ww in pile(w+.10, .13, r_, .5, .95): C.append(np.asarray(c)+t*(x0+ww/2-w/2-.05)+np.array([0, 0, h+.055])+r_.normal(0, .010, 3)); D.append((ww-.015, dp+.12, .13)); A.append(a); Q.append(0)
    if C: return blocs(name, C, D, A, Q)
def coeurs(name):
    V, F = [], []
    for c, a, w, dp, h in COEURS:
        t, m, i = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), len(V); V += [np.asarray(c)+t*sx*w/2+m*sy*dp/2+np.array([0, 0, sz*h]) for sz in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F += [tuple(i+q for q in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    COEURS.clear(); return mesh(name, V, F, MORTIER)
def parement(name, pos, s0, s1, z0, z1, haut, prof=.34, n=(6, 3, 4)):
    """assises de pierres le long d'une courbe pos(s) → (point extérieur xy, angle de la tangente, normale extérieure) entre z0 et z1."""
    C, D, A, Q = [], [], [], []; r_ = np.random.default_rng(int(z1*10)+int(s1)); z = z1; k = 0
    while z > z0:
        hh = float(r_.uniform(.30, .45)); x = s0-r_.random()*.6
        while x < s1: w = float(np.clip(r_.normal(.68, .19), .36, 1.15)); p, a, nr = pos(x+w/2, z-hh/2); j = r_.normal(0, .011); C.append((*(np.asarray(p)-np.asarray(nr)*(prof/2-j)), z-hh/2)); D.append((w-.014, prof, hh-.013)); A.append(a); Q.append(haut-z+hh/2); x += w
        z -= hh; k += 1
    return blocs(name, C, D, A, Q, n)

# ---------------------------------------------------------------- murailles (contours de p1)
class Wall:
    def __init__(s): s.V, s.F, s.U, s.M, s.Q = [], [], [], [], []
    def quad(s, p, uv, m=0, q=(5, 5, 5, 5)): i = len(s.V); s.V += p; s.F.append((i, i+1, i+2, i+3)); s.U += uv; s.M.append(m); s.Q += list(q)
    def build(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.V], [], s.F); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(s.U, np.float32).ravel()); me.materials.append(MUR); me.materials.append(DARK); me.attributes.new("sous", "FLOAT", "POINT").data.foreach_set("value", np.asarray(s.Q, np.float32))
        me.polygons.foreach_set("material_index", s.M); me.update(); return link(bpy.data.objects.new(name, me))
def curtain(poly, z0, z1, batter=.085, rows=(), step=3.0, u0=0.0, rough=.16, merlon=(2.6, 1.25, 2.1), gap=1.5, name="mur", dessus=True, pres_max=60):
    W = Wall(); poly = [np.array(p, float) for p in poly]; n = len(poly); ctr = sum(poly)/n; u = u0; loin, T = [], 16.0
    nr = [unit(np.array([(poly[(i+1) % n]-poly[i])[1], -(poly[(i+1) % n]-poly[i])[0]])) for i in range(n)]
    def off(i, z): a, b = nr[i-1], nr[i]; h = (a+b)/max(.35, 1+a@b); return poly[i]+h*(z1-z)*batter
    for i in range(n):
        A, B = poly[i], poly[(i+1) % n]; L = np.linalg.norm(B-A); xs = [0.0, L]; zs = list(np.arange(z0, z1, 4.0))+[z1]; holes = []
        for z, w, h, e in rows:
            if L < e*.9: continue
            k = max(1, int((L-2.5)/e)); c0 = (L-(k-1)*e)/2
            for q in range(k): c = c0+q*e; holes.append((c-w/2, c+w/2, z, z+h)); xs += [c-w/2, c+w/2]
            zs += [z, z+h]
        xs = sorted(set(np.round(xs, 3))); zs = sorted(set(np.round(zs, 3))); full = [xs[0]]
        for a, b in zip(xs, xs[1:]): m = max(1, int(math.ceil((b-a)/step))); full += [a+(b-a)*(j+1)/m for j in range(m)]
        xs = full; nn = np.array([*nr[i], 0.0])
        def P(x, z, d=0.0):
            a, b = off(i, z), off((i+1) % n, z); p = a+(b-a)*(x/L); s = math.sin(p[0]*1.7+z*.9)*math.cos(p[1]*1.3-z*.6)+.6*math.sin(p[0]*.37+p[1]*.41+z*.23); edge = 0 if x in (0.0, xs[-1]) else 1; return np.array([p[0], p[1], z])+nn*(rough*s*edge-d)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(zs, zs[1:]):
                hole = any(h[0]-.01 <= a and b <= h[1]+.01 and h[2]-.01 <= c and d <= h[3]+.01 for h in holes); uv = [((u+x)/T, z/T) for x, z in ((a, c), (b, c), (b, d), (a, d))]; q4 = (z1-c, z1-c, z1-d, z1-d)
                if not hole: W.quad([P(a, c), P(b, c), P(b, d), P(a, d)], uv, 0, q4)
                else:
                    Dp = 1.8; o, q = [P(a, c), P(b, c), P(b, d), P(a, d)], [P(a, c, Dp), P(b, c, Dp), P(b, d, Dp), P(a, d, Dp)]; W.quad(q, uv, 1)
                    for j in range(4): W.quad([o[j], o[(j+1) % 4], q[(j+1) % 4], q[j]], [(0, 0), (Dp/T, 0), (Dp/T, .1), (0, .1)], 0, (3, 3, 3, 3))
        if merlon:
            w, dp, h = merlon; k = max(1, int(L/(w+gap))); st = L/k
            for q in range(k):
                hh = h*(1+.05*rng.normal()); c = A+(B-A)*((q+.5)*st/L)-nr[i]*dp*.5; ang = math.atan2((B-A)[1], (B-A)[0]); it = ((c[0], c[1], z1-.02), ang, w*(1+.04*rng.normal()), dp, hh); (MERLONS if pres((c[0], c[1], z1+1)) < pres_max else loin).append(it)
        u += L
    if dessus: i0 = len(W.V); W.V += [np.array([*p, z1-.9]) for p in poly]; W.F.append(tuple(range(i0, i0+n))); W.U += [(p[0]/T, p[1]/T) for p in poly]; W.M.append(0); W.Q += [3]*n
    o = W.build(name); B_ = Wall()
    for c, a, w, dp, h in loin:
        t, m, z = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.0]); jit = rng.normal(0, .07, (8, 3)); p = [np.array(c)+t*sx*w/2+m*sy*dp/2+z*zz*h for zz in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; p = [q+j*(k > 3) for k, (q, j) in enumerate(zip(p, jit))]; r = rng.random()
        for f, (uu, vv) in (((0, 1, 5, 4), (w, h)), ((1, 2, 6, 5), (dp, h)), ((2, 3, 7, 6), (w, h)), ((3, 0, 4, 7), (dp, h)), ((4, 5, 6, 7), (w, dp))): B_.quad([p[k] for k in f], [((r*T+x)/T, (r*13+y)/T) for x, y in ((0, 0), (uu, 0), (uu, vv), (0, vv))], 0, (1.5, 1.5, .2, .2) if f[2] != 6 or f[0] != 4 else (0, 0, 0, 0))
    if loin: B_.build(name+"_merlons")
    return o
def ring(cx, cy, r, a0, a1, n): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def circle(cx, cy, r, n=22): return ring(cx, cy, r, 0, 360*(1-1/n), n-1)
def grow(poly, d): P = [np.array(p, float) for p in poly]; c = sum(P)/len(P); return [tuple(p+(p-c)/np.linalg.norm(p-c)*d) for p in P]
DONJON = []                                                               # ce qui peut cacher le mât et le drapeau
def donjon():
    cx, cy, R, zt = 9, 8, 7.5, K.Z_DONJON; n0 = len(MERLONS); fru = lambda z: R+(zt-z)*.03
    DONJON.append(curtain(circle(cx, cy, R-.10, 36), 113, zt-.05, batter=.03, rough=.02, merlon=None, name="donjon_coeur")); DONJON[-1].data.materials[0] = MORTIER
    def pos(s, z): r = fru(z); a = s/R; return (cx+r*math.cos(a), cy+r*math.sin(a)), a+math.pi/2, (math.cos(a), math.sin(a))
    DONJON.append(parement("donjon_parement", pos, math.radians(165)*R, math.radians(395)*R, 114.2, zt, zt+1.7))
    M, k = [], 15; rm = np.random.default_rng(4)
    for i in range(k): a = math.tau*(i+.22)/k; c = (cx+(R-.5)*math.cos(a), cy+(R-.5)*math.sin(a), zt-.01); M.append((c, a+math.pi/2, 1.9*(1+.05*rm.normal()), 1.0, 1.7*(1+.04*rm.normal())))
    DONJON.append(merlons_blocs("donjon_merlons", M)); DONJON.append(coeurs("donjon_coeurs"))
donjon()
if not VUE:
    body = [(-13, -60), (13, -60), (43, -20), (50, 24), (30, 62), (-22, 66), (-54, 38), (-46, -14)]
    curtain(body, TOP-22, Z1, rows=[(TOP+13, 1.5, 2.2, 7.6), (TOP+24, 1.5, 2.2, 7.6), (TOP+33, .7, 1.8, 7.6)], name="corps")
    curtain(circle(0, -58, 17.5, 40), TOP-30, Z1+4, batter=.10, rows=[], u0=7, name="eperon", merlon=(1.9, 1.1, 2.0), gap=.7)
    curtain(circle(-52, 34, 13, 30), TOP-22, Z1+3, batter=.09, u0=51, name="tour_g", merlon=(1.9, 1.1, 2.0), gap=.8); curtain(circle(49, 22, 13.5, 30), TOP-22, Z1+2, batter=.09, u0=88, name="tour_d", merlon=(1.9, 1.1, 2.0), gap=.8)
    curtain([(-20, -14), (18, -18), (24, 22), (-16, 28)], Z1-6, Z1+17, batter=.03, rows=[(Z1+2, 1.2, 2.4, 6.0), (Z1+9, 1.2, 2.4, 6.0)], u0=31, name="logis")
    for poly, z, d in ((body, Z1-3.2, .75), (circle(0, -58, 17.5, 40), Z1+.6, .75), (circle(-52, 34, 13, 30), Z1-.4, .7), (circle(49, 22, 13.5, 30), Z1-1.4, .7), (body, TOP+20.5, 1.95)): curtain(grow(poly, d), z, z+.55, batter=0, rough=.03, merlon=None, name="cordon")
    ep = lambda s_, z: ((17.5+(Z1+4-z)*.10)*math.cos(s_/17.5), -58+(17.5+(Z1+4-z)*.10)*math.sin(s_/17.5)); parement("eperon_parement", lambda s_, z: (ep(s_, z), s_/17.5+math.pi/2, (math.cos(s_/17.5), math.sin(s_/17.5))), math.radians(148)*17.5, math.radians(292)*17.5, 85, Z1+4, Z1+6, prof=.30)
    def anneau(L, cx, cy, r, z, h, dp, long, phi=0.0, sous=2.0):              # une assise circulaire, inclinée de phi
        n_ = max(5, round(math.tau*r/long)); a0 = rng.random()*6
        for i in range(n_): a = a0+math.tau*i/n_; q = r*1.0-dp/2*math.cos(phi); L[0].append((cx+q*math.cos(a), cy+q*math.sin(a), z-dp/2*math.sin(phi))); L[1].append((math.tau*r/n_*.985, dp, h-.012)); L[2].append(a+math.pi/2); L[3].append(sous); L[4].append(-phi)
    for q_e, (x_, y_, z_) in enumerate(((-17.6, -61, Z1-5), (17.6, -61, Z1-5), (-47.5, -14.5, Z1-6), (44.5, -20.5, Z1-6))):       # échauguettes
        if q_e:
            curtain(circle(x_, y_, 2.3, 20), z_, z_+8.6, batter=-.04, rough=.03, merlon=None, rows=[], name="echauguette")
            for k_ in range(3): curtain(circle(x_, y_, 2.2-.62*k_, 20), z_-1.1*(k_+1), z_-1.1*k_, batter=-.25, rough=.02, merlon=None, name="cul_de_lampe")
            for ra, rb, za, zb in ((2.75, 2.75, 0, .5), (2.45, 2.1, .5, 1.5), (2.1, 1.35, 1.5, 2.3), (1.35, .25, 2.3, 2.75)): curtain(circle(x_, y_, rb, 20), z_+8.5+za, z_+8.5+zb, batter=(ra-rb)/max(.1, zb-za), rough=.02, merlon=None, name="calotte")
            continue
        E = [[], [], [], [], []]; z = z_+8.5; curtain(circle(x_, y_, 2.0, 24), z_-1, z, batter=0, rough=.01, merlon=None, name="echauguette_coeur").data.materials[0] = MORTIER
        while z > z_: h = float(rng.uniform(.30, .42)); anneau(E, x_, y_, 2.32+rng.normal(0, .008), z-h/2, h, .34, .62, 0, z_+8.8-z); z -= h
        for r_e, dz, h, dp in ((2.72, 8.72, .40, .75), (2.55, 9.06, .26, .60), (2.50, -.22, .44, .7), (2.20, -.62, .38, .7), (1.80, -1.02, .40, .7), (1.32, -1.42, .40, .7), (.80, -1.84, .42, .62)): anneau(E, x_, y_, r_e, z_+dz, h, dp, .66, 0, 1.2)
        for i in range(9): phi = math.radians(5+i*8.6); anneau(E, x_, y_, 2.42*math.cos(phi), z_+9.20+2.55*math.sin(phi), .375, .34, .52, phi, .6)
        for r_e, dz, h, w_e in ((0, 11.82, .30, .62), (0, 12.10, .34, .34), (0, 12.42, .36, .40), (0, 12.68, .22, .20)): E[0].append((x_, y_, z_+dz)); E[1].append((w_e, w_e, h)); E[2].append(rng.random()); E[3].append(.3); E[4].append(0.0)
        blocs("echauguette_pierres", E[0], E[1], E[2], E[3], (4, 3, 4), pente=np.array(E[4]))
    print("merlons taillés :", len(MERLONS)); merlons_blocs("merlons", MERLONS); coeurs("coeurs")

# ---------------------------------------------------------------- mât, drisse, drapeau
MATS = []
def peint(name, c, r): m = material(name, c, r, Specular_IOR_Level=.5); nt, N, Lk, p = noeuds(m); tc, n, mr = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeMix"); n.inputs["Scale"].default_value = 3; n.inputs["Detail"].default_value = 8; Lk.new(tc.outputs["Object"], n.inputs[0]); mr.data_type = "RGBA"; Lk.new(n.outputs[0], mr.inputs[0]); mr.inputs[6].default_value = (*[x*.55 for x in c], 1); mr.inputs[7].default_value = (*c, 1); Lk.new(mr.outputs[2], p.inputs["Base Color"]); return m
BLANC, ACIER, LAITON, CORDE = peint("mat_peint", (.74, .72, .68), .38), material("acier", (.55, .55, .55), .35, 1), material("dore", (.90, .62, .22), .25, 1), material("corde", (.55, .50, .40), .9)
def tourne(name, prof, mat, n=28, loc=(0, 0, 0)):                          # solide de révolution : profil [(rayon, z)]
    V = [(r*math.cos(a), r*math.sin(a), z) for r, z in prof for a in np.arange(n)*math.tau/n]; F = [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(len(prof)-1) for j in range(n)]; o = mesh(name, V, F, mat, True); o.location = loc; MATS.append(o); return o
mx, my = K.MAT; w_ = Vector((math.cos(K.VENT), math.sin(K.VENT), 0)); zm = K.Z_MAT
tourne("mat", [(.125, 126.5), (.125, 129.4), (.12, 131), (.10, 136), (.075, zm-.12), (.075, zm)], BLANC, loc=(mx, my, 0)); tourne("collier", [(.0, 129.32), (.16, 129.32), (.16, 129.52), (.125, 129.54)], ACIER, loc=(mx, my, 0))
tourne("reas", [(0, zm), (.15, zm), (.15, zm+.05), (.10, zm+.09), (.05, zm+.12), (.05, zm+.17)], LAITON, loc=(mx, my, 0)); tourne("pomme", [(.17*math.sin(a)+.001, zm+.32-.17*math.cos(a)) for a in np.linspace(0, math.pi, 14)], LAITON, loc=(mx, my, 0))
dec = .20; gx, gy = mx+w_.x*dec, my+w_.y*dec                                # guindant : 20 cm devant l'axe du mât
def fil(name, P, r, mat, n=8):
    P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); a = unit(np.cross(T, [.3, .9, .2])); b = np.cross(T, a); V = [p+r*(math.cos(q)*u+math.sin(q)*v) for p, u, v in zip(P, a, b) for q in np.arange(n)*math.tau/n]; F = [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(len(P)-1) for j in range(n)]; o = mesh(name, V, F, mat, True); MATS.append(o); return o
zz = np.linspace(128.6, zm-.04, 24); fil("drisse", [(mx+w_.x*(dec-.05+.03*math.sin((z-128.6)*.7)), my+w_.y*(dec-.05), z) for z in zz], .011, CORDE); fil("drisse_retour", [(mx-w_.y*.16-w_.x*.05-.05*math.sin((z-128.6)/11.5*3.14), my+w_.x*.16, z) for z in zz], .010, CORDE)
for q in np.linspace(K.Z_BAS, K.Z_HAUT, 7): fil("anneau", [(mx+w_.x*(.155+.05*math.cos(t)), my+w_.y*(.155+.05*math.cos(t)), q+.045*math.sin(t)) for t in np.linspace(0, math.tau, 15)], .010, ACIER, 6)
def lin(h): return tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16)/255/12.92 for i in (0, 2, 4))
VERT, JAUNE, BLEU = lin("009E60"), lin("FCD116"), lin("3A75C4")
def tissu():
    """trois bandes cousues ; ourlets et coutures (tissu double ou triple) laissent passer moins de lumière."""
    m = bpy.data.materials.new("drapeau"); m.use_nodes = True; nt, N, Lk, p = noeuds(m); out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); uv = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(uv.outputs[0], sp.inputs[0])
    def M(op, a, b=None, c=None, clamp=False):
        x = N.new("ShaderNodeMath"); x.operation = op; x.use_clamp = clamp
        for i, q in enumerate((a, b, c)):
            if q is None: continue
            if isinstance(q, (int, float)): x.inputs[i].default_value = q
            else: Lk.new(q, x.inputs[i])
        return x.outputs[0]
    u, v = sp.outputs[0], sp.outputs[1]
    def bandes(T):
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements; e[0].position, e[0].color = 0, (*T[2], 1); e[1].position, e[1].color = 1/3, (*T[1], 1); q = e.new(2/3); q.color = (*T[0], 1); Lk.new(v, r.inputs[0]); return r.outputs[0]
    bord = M("MINIMUM", M("MULTIPLY", M("SUBTRACT", 1.0, u), K.L), M("MULTIPLY", M("MINIMUM", v, M("SUBTRACT", 1.0, v)), K.H))                       # mètres jusqu'à l'ourlet
    ourlet = M("LESS_THAN", bord, .055); cou = M("MINIMUM", M("ABSOLUTE", M("SUBTRACT", v, 1/3)), M("ABSOLUTE", M("SUBTRACT", v, 2/3))); couture = M("LESS_THAN", M("MULTIPLY", cou, K.H), .020); gaine = M("LESS_THAN", M("MULTIPLY", u, K.L), .11)
    epais = M("MAXIMUM", M("MULTIPLY", ourlet, .55), M("MAXIMUM", M("MULTIPLY", couture, .60), M("MULTIPLY", gaine, .9)))                         # part de lumière arrêtée en plus
    def melange(a, b, f): x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; Lk.new(f, x.inputs[0]); Lk.new(a, x.inputs[6]) if not isinstance(a, tuple) else setattr(x.inputs[6], "default_value", (*a, 1)); Lk.new(b, x.inputs[7]) if not isinstance(b, tuple) else setattr(x.inputs[7], "default_value", (*b, 1)); return x.outputs[2]
    sat = lambda c, g: tuple(max(0, x)**g*max(c)**(1-g) for x in c); refl, trans = melange(bandes([VERT, JAUNE, BLEU]), (.62, .60, .54), gaine), bandes([sat(VERT, 1.25), sat(JAUNE, 1.12), sat(BLEU, 1.25)])
    te = N.new("ShaderNodeTexNoise"); te.inputs["Scale"].default_value = 26; te.inputs["Detail"].default_value = 5; Lk.new(uv.outputs[0], te.inputs[0]); bu = N.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .004; bu.inputs["Strength"].default_value = .5; Lk.new(te.outputs[0], bu.inputs["Height"])
    Lk.new(refl, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .62; p.inputs["Specular IOR Level"].default_value = .22; p.inputs["Sheen Weight"].default_value = .10; Lk.new(bu.outputs[0], p.inputs["Normal"])
    tr = N.new("ShaderNodeBsdfTranslucent"); Lk.new(trans, tr.inputs[0]); Lk.new(bu.outputs[0], tr.inputs["Normal"]); mx_ = N.new("ShaderNodeMixShader"); Lk.new(M("MULTIPLY", M("SUBTRACT", 1.0, epais), .46), mx_.inputs[0]); Lk.new(p.outputs[0], mx_.inputs[1]); Lk.new(tr.outputs[0], mx_.inputs[2]); Lk.new(mx_.outputs[0], out.inputs[0]); return m
def drapeau():
    q = np.load(N10+TISSU+".npz"); nx, nz = int(q["nx"]), int(q["nz"]); w = nx+1; P0 = q["P"][0]; F = [(j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i) for j in range(nz) for i in range(nx)]; me = bpy.data.meshes.new("drapeau"); me.from_pydata(P0.tolist(), [], F)
    li = np.array(F).ravel(); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([(li % w)/nx, (li//w)/nz], -1).astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(tissu()); o = link(bpy.data.objects.new("drapeau", me)); o.location = (gx, gy, K.Z_BAS+K.H/2); o.rotation_euler[2] = K.VENT
    m = o.modifiers.new("cache", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = N10+TISSU+".pc2"; m.frame_start = 1; m.interpolation = "LINEAR"; s = o.modifiers.new("lisse", "SUBSURF"); s.levels = s.render_levels = 1; return o
DRAPEAU = drapeau(); MOBILES = MATS+[DRAPEAU]

# ---------------------------------------------------------------- rocher, terrain, forêt (matières et arbres de p1)
if not VUE:
    def leaf_mat(name, c1, c2, glow):
        m = material(name, c1, .62, Specular_IOR_Level=.22); nt, N, Lk, p = noeuds(m); p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = glow
        oi, geo, mx_, a, b = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMix"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath"); mx_.data_type = "RGBA"; a.operation = "MULTIPLY"; a.inputs[1].default_value = .65; b.operation = "MULTIPLY_ADD"; b.inputs[1].default_value = .35
        Lk.new(oi.outputs["Random"], a.inputs[0]); Lk.new(geo.outputs["Random Per Island"], b.inputs[0]); Lk.new(a.outputs[0], b.inputs[2]); Lk.new(b.outputs[0], mx_.inputs[0]); mx_.inputs[6].default_value = (*c1, 1); mx_.inputs[7].default_value = (*c2, 1); Lk.new(mx_.outputs[2], p.inputs["Base Color"]); return m
    GREEN = [leaf_mat("feuille%d" % i, a, b, .45) for i, (a, b) in enumerate([((.020, .050, .012), (.060, .115, .022)), ((.030, .065, .014), (.105, .150, .026)), ((.014, .038, .016), (.040, .085, .026)), ((.055, .075, .016), (.170, .165, .035))])]; BARK = material("ecorce", (.062, .052, .042), .95)
    def tubes(paths, sides=5):
        V, F = [], []
        for P, R in paths:
            P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); a = unit(np.cross(T, [0.3, .9, .2])); b = np.cross(T, a); i0 = len(V)
            for p, u, v, r in zip(P, a, b, R): V += [p+r*(math.cos(q)*u+math.sin(q)*v) for q in np.arange(sides)*math.tau/sides]
            for k in range(len(P)-1): F += [(i0+k*sides+j, i0+k*sides+(j+1) % sides, i0+(k+1)*sides+(j+1) % sides, i0+(k+1)*sides+j) for j in range(sides)]
        return V, F
    def tree(name, R, H, leaves, leaf, mat, flat=.6, lobes=(10, 16), open_=.0):
        k = rng.integers(*lobes); g = np.arange(k)*2.39996+rng.random()*6; r0 = R*.80*np.sqrt((np.arange(k)+.35)/k); cen = np.c_[r0*np.cos(g), r0*np.sin(g), H*(.97-.05*rng.random(k))-R*flat*.55-(r0/R)**2*R*flat*(.55+.5*rng.random(k))]; rad = R*(.27+.17*rng.random(k))*(1.15-.35*(r0/R))
        k2 = max(3, int(k*.7)); g2 = rng.random(k2)*6.283; r2 = R*.62*np.sqrt(rng.random(k2)); cen = np.r_[cen, np.c_[r2*np.cos(g2), r2*np.sin(g2), H*.93-R*flat*(.95+.55*rng.random(k2))]]; rad = np.r_[rad, R*(.30+.12*rng.random(k2))]; k += k2
        nt = 34; i = np.repeat(np.arange(k), nt); d = unit(rng.normal(size=(k*nt, 3))); d[:, 2] = np.where(d[:, 2] < -.25, -d[:, 2], d[:, 2]); q = cen[i]+d*rad[i][:, None]*np.array([1, 1, flat+.12])*(.86+.22*rng.random(k*nt))[:, None]; tr = rad[i]*(.20+.17*rng.random(k*nt)); keep = rng.random(k*nt) > open_; q, tr, d = q[keep], tr[keep], d[keep]
        j = rng.integers(0, len(q), leaves); e = unit(rng.normal(size=(leaves, 3))+.9*d[j]); P = q[j]+e*tr[j][:, None]*(.45+.62*rng.random(leaves)**.6)[:, None]*np.array([1, 1, .72]); n = unit(.55*e+np.array([0, 0, .75])+rng.normal(0, .55, (leaves, 3))); t = unit(np.cross(n, rng.normal(size=(leaves, 3)))); b = np.cross(n, t); s = leaf*(.55+.9*rng.random(leaves))[:, None]
        o = quads(name, np.stack([P-t*s, P+b*s*.46-n*s*.10, P+t*s-n*s*.22, P-b*s*.46-n*s*.10], 1), mat); paths = [([(0, 0, -6), (.25, .1, H*.22), (.1, .3, H*.5), (0, .1, H*.8)], (R*.046, R*.036, R*.026, R*.010))]
        for c in cen: h0 = H*rng.uniform(.40, .74); base = np.array([.1, .15, min(h0, c[2]-.12*R)]); m = base*.55+c*.45+np.array([0, 0, -.05*R])+rng.normal(0, .07*R, 3); paths.append(([base, m, c], (R*.017, R*.011, R*.004)))
        V, F = tubes(paths); me = bpy.data.meshes.new(name+"_bois"); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(BARK); w = bpy.data.objects.new(name+"_bois", me)
        tmp = bpy.data.collections.new("tmp"); S.collection.children.link(tmp); tmp.objects.link(o); tmp.objects.link(w)
        with bpy.context.temp_override(active_object=o, selected_objects=[o, w], selected_editable_objects=[o, w], object=o): bpy.ops.object.join()
        tmp.objects.unlink(o); bpy.data.collections.remove(tmp); return o
    DEF = [(7.5, 25, 0, .95), (9.5, 29, 1, .85), (6.2, 22, 2, 1.1), (8.6, 27, 2, .95), (11, 32, 0, .75), (7, 24, 3, 1.05)]
    near = [tree("n%d" % i, R, H, 70000, .21, GREEN[g], fl, (12, 18), .04) for i, (R, H, g, fl) in enumerate(DEF)]; mid = [tree("m%d" % i, R, H, 14000, .47, GREEN[g], fl, (12, 18), .03) for i, (R, H, g, fl) in enumerate(DEF)]; far = [tree("f%d" % i, R, H, 3500, .95, GREEN[g], fl, (9, 13), .0) for i, (R, H, g, fl) in enumerate(DEF)]
    giants = [tree("g%d" % i, R, H, 60000, .30, GREEN[g], .72, (20, 28), .16) for i, (R, H, g) in enumerate([(13, 42, 1), (11, 45, 0)])]; bush = [tree("b%d" % i, 1.5, 2.4, 5200, .10, GREEN[g], .8, (5, 8), .0) for i, g in enumerate((0, 1, 2))]
    CLIFF = pbr("falaise", "marble_cliff_05", 26, coords="Object", normal=1.4, blend=.3, tint=(.30, .29, .24)); SOIL = material("sous_bois", (.020, .026, .010), 1)
    def terrain(name, x0, x1, y0, y1, st, mat, fn):
        xs, ys = np.arange(x0, x1+.1, st), np.arange(y0, y1+.1, st); X, Y = np.meshgrid(xs, ys); Z = fn(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); w = len(xs); i = (np.arange(len(ys)-1)[:, None]*w+np.arange(w-1)[None]).ravel(); return mesh(name, V, np.stack([i, i+1, i+1+w, i+w], 1).tolist(), mat, True)
    def rock(X, Y): r = np.hypot(X, Y/1.25); base = ground(X, Y); q = np.clip((104-r)/30, 0, 1); up = TOP+2+13*(fbm(X, Y, 1/17, 21, 5)-.5)*np.clip((r-52)/16, 0, 1); return base*(1-q**.55)+up*q**.55+5*(fbm(X, Y, 1/9, 33, 4)-.5)*q
    terrain("eperon_rocheux", -150, 150, -170, 170, 1.9, CLIFF, rock); terrain("sol", -4200, 3600, -500, 7000, 40, SOIL, lambda X, Y: ground(X, Y)-1.5)
    P0, P1 = np.array(K.camera(1)[0][:2]), np.array(K.camera(LAST)[0][:2])
    def field(x0, x1, y0, y1, st): gx_, gy_ = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)); gx_ = gx_+(np.arange(gx_.shape[0]) % 2)[:, None]*st/2; return gx_.ravel()+rng.normal(0, st*.24, gx_.size), gy_.ravel()+rng.normal(0, st*.24, gx_.size)
    def vu(x, y, m=4): a = np.degrees(np.arctan2(y+260, x+10)); b = np.degrees(np.arctan2(y-P1[1], x-P1[0])); c = np.degrees(np.arctan2(y-P0[1], x-P0[0])); return ((c > 71-28-m) & (c < 71+29+m)) | ((b > 90-26-m) & (b < 90+27+m))      # ce que la caméra voit, au début ou à la fin
    x, y = field(-1900, 2300, -80, 2400, 9.4); R_ = np.hypot(x, y); r = np.hypot(x, y/1.25); keep = vu(x, y) & (R_ < 2400) & (r > 78+10*fbm(x, y, 1/30, 5, 2)); x, y, r = x[keep], y[keep], r[keep]; z = np.where(r < 110, rock(x, y), ground(x, y)); sc = rng.uniform(.72, 1.18, len(x))*np.clip(.55+(r-78)/90, .55, 1)
    D = np.hypot(x-P0[0], y-P0[1]); isg = (rng.random(len(x)) < .016) & (r > 130); isn = (D < 330) & ~isg; isf = (D > 1000) & ~isg; ism = ~isn & ~isg & ~isf; P = np.stack([x, y, z-1], -1); R3 = np.c_[rng.normal(0, .05, (len(x), 2)), rng.random(len(x))*6.283]
    for n_, o_, k_, e_ in (("proche", near, isn, 1), ("moyen", mid, ism, 1), ("loin", far, isf, 1.05), ("geants", giants, isg, .95)): scatter(n_, o_, P[k_], R3[k_], sc[k_]*e_)
    x2, y2 = field(-4200, 3600, 1300, 7000, 19); R_ = np.hypot(x2, y2); k_ = vu(x2, y2, 2) & (R_ >= 2400) & (R_ < 6900) & (ground(x2, y2) > 38); x2, y2 = x2[k_], y2[k_]; far2 = [bpy.data.objects.new("l%d" % i, o.data) for i, o in enumerate(far)]; scatter("horizon", far2, np.stack([x2, y2, ground(x2, y2)-2], -1), None, rng.uniform(1.25, 2.2, len(x2)))
    print("arbres : %d proches, %d moyens, %d loin, %d à l'horizon" % (isn.sum(), ism.sum(), isf.sum(), len(x2)))

# ---------------------------------------------------------------- herbes, fougères et lierre dans la pierre ; oiseaux
HERBE = [material("herbe%d" % i, c, .7, Subsurface_Weight=.0) for i, c in enumerate(((.085, .120, .026), (.200, .180, .070), (.050, .085, .022)))]
def touffe(name, n, h, mat, ouv=.8):
    r_ = np.random.default_rng(n+int(h*1000)); a, l, k = r_.random(n)*6.283, h*(.45+.75*r_.random(n)), ouv*(.15+.85*r_.random(n)); b = np.c_[.07*r_.normal(size=(n, 2)), np.full(n, -.03)]; d = np.c_[np.cos(a), np.sin(a), 0*a]; up = np.array([0, 0, 1.0]); s_ = np.c_[-np.sin(a), np.cos(a), 0*a]*.0045*(.7+.8*r_.random(n))[:, None]
    p1 = b+d*(l*k*.30)[:, None]+up*(l*.58)[:, None]; p2 = b+d*(l*k*.95)[:, None]+up*(l*(1-.55*k*k))[:, None]; o = quads(name, np.concatenate([np.stack([b-s_, b+s_, p1+s_*.8, p1-s_*.8], 1), np.stack([p1-s_*.8, p1+s_*.8, p2+s_*.12, p2-s_*.12], 1)]), mat); return o
def fougere(name, n, r, mat, chute=.7):
    """plante de muraille : tiges arquées qui retombent, petites feuilles de part et d'autre"""
    r_ = np.random.default_rng(n+17); Q = []
    for _ in range(n):
        a = r_.random()*6.283; l = r*(.5+.7*r_.random()); t = np.linspace(.12, 1, 11); P = np.c_[np.cos(a)*l*t, np.sin(a)*l*t, l*(.95*t-(.75+chute)*t*t)]; T = unit(np.gradient(P, axis=0)); S_ = unit(np.cross(T, [0, 0, 1.0]))
        for i in range(len(t)):
            for sg in (-1, 1): L_ = l*.20*(1.15-t[i]); d = unit(S_[i]*sg+T[i]*.55+r_.normal(0, .16, 3)); w = np.cross(d, r_.normal(0, .35, 3)+np.array([0, 0, 1.0])); w = w/np.linalg.norm(w)*L_*.24; c = P[i]; Q.append([c, c+d*L_*.5+w, c+d*L_, c+d*L_*.5-w])
    return quads(name, np.array(Q), mat)
TOUFFES = [touffe("touffe%d" % i, n, h, HERBE[m]) for i, (n, h, m) in enumerate(((46, .34, 0), (34, .26, 1), (60, .42, 1), (28, .20, 2), (40, .30, 0)))]
FOUG = [fougere("fougere%d" % i, n, r, (GREEN if not VUE else HERBE)[m]) for i, (n, r, m) in enumerate(((16, .42, 0), (22, .55, 1), (13, .32, 2)))]
P_, R_h, S_h, PF, RF, SF = [], [], [], [], [], []; rh = np.random.default_rng(5)
def pose(L, p, tilt=0.0, vers=0.0, e=1.0): L[0].append(p); L[1].append((tilt+rh.normal(0, .12), rh.normal(0, .12), vers+math.pi/2+(rh.random()*6.28 if tilt == 0 else rh.normal(0, .3)))); L[2].append(e*rh.uniform(.6, 1.25))
HH, FF_ = (P_, R_h, S_h), (PF, RF, SF)
for c, a, w, dp, h, ruine in TOUS:                                         # sur les merlons et à leur pied
    if pres(c) > 45: continue
    t, m = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    for _ in range(rh.integers(0, 4)): pose(HH, np.asarray(c)+t*rh.uniform(-.45, .45)*w+m*rh.uniform(-.42, .42)*dp+np.array([0, 0, h+(.10 if not ruine else .02)]), e=.8)
    for _ in range(rh.integers(1, 5)): pose(HH, np.asarray(c)+t*(w/2+rh.uniform(.02, .7))*rh.choice([-1, 1])+m*rh.uniform(-.5, .4)*dp+np.array([0, 0, .0]), e=1.0)
    if rh.random() < .16: pose(FF_, np.asarray(c)+t*(w/2+.12)*rh.choice([-1, 1])-m*dp*.50+np.array([0, 0, -.02]), .75, a-math.pi/2, .9)
def joints(n_h, n_f, cx, cy, rayon, a0, a1, z0, z1):                       # dans les joints des murs ronds
    for L, n_, e in ((HH, n_h, .7), (FF_, n_f, .85)):
        for _ in range(n_): a = math.radians(rh.uniform(a0, a1)); z = z1-(z1-z0)*rh.random()**1.5; r = rayon(z); pose(L, np.array([cx+r*math.cos(a), cy+r*math.sin(a), z]), 1.05, a, e)
joints(46, 15, 9, 8, lambda z: 7.5+(K.Z_DONJON-z)*.03-.01, 170, 390, 117, K.Z_DONJON-.5)
if not VUE:
    joints(80, 26, 0, -58, lambda z: 17.5+(Z1+4-z)*.10-.01, 155, 285, 87, Z1+3.5); joints(16, 5, -17.6, -61, lambda z: 2.32, 0, 360, Z1-4, Z1+3)
    def lierre(name, w, h, n, graine):                                   # nappe de lierre : feuilles plaquées, bord déchiqueté ; repère : x le long du mur, z en haut, -y vers l'extérieur
        r_ = np.random.default_rng(graine); x = r_.uniform(-w/2, w/2, n*3); z = -h*r_.random(n*3)**.8; k = fbm(x+graine*9, z, .55, graine, 5); bord = 1-np.abs(x)/(w/2)*.75-(-z/h)*.55; keep = k*bord > .19; x, z = x[keep][:n], z[keep][:n]; m = len(x); ep_ = .03+.17*r_.random(m)*np.clip(bord[keep][:n], .2, 1); c = np.c_[x, -ep_, z]
        nn = unit(np.c_[r_.normal(0, .5, m), -np.ones(m), .55+r_.normal(0, .35, m)]); t = unit(np.cross(nn, r_.normal(size=(m, 3)))); b_ = np.cross(nn, t); s_ = (.055+.05*r_.random(m))[:, None]; return quads(name, np.stack([c-t*s_, c+b_*s_*.62, c+t*s_, c-b_*s_*.62], 1), GREEN[(graine) % 3])
    for i, (x_, y_, z_, cap_, w, h, n_, g) in enumerate(((-25.6, -42.2, Z1-.2, -54.3, 9, 13, 26000, 1), (-38.5, -24.3, Z1-1.0, -54.3, 7, 9, 15000, 2), (15.9, -17.9, Z1+13.8, -6.0, 4.2, 12, 14000, 4), (-3.2, -76.3, Z1-1.2, 0, 8, 10, 18000, 7))): o = lierre("lierre%d" % i, w, h, n_, g); o.location = (x_, y_, z_); o.rotation_euler = (math.radians(4.8), 0, math.radians(cap_)); link(o) if o.name not in S.collection.objects else None
scatter("herbes", TOUFFES, np.array(P_), np.array(R_h), np.array(S_h)); scatter("fougeres", FOUG, np.array(PF), np.array(RF), np.array(SF))
HERBES = [o for o in S.collection.all_objects if o.name.startswith(("herbes", "fougeres"))]
def oiseaux():
    PLUME = material("plume", (.030, .028, .027), .7); L = []; r_ = np.random.default_rng(3)
    for i in range(6):
        V = [(-.26, 0, .01), (.0, .055, .02), (.0, -.055, .02), (.24, 0, .0), (-.36, .05, 0), (-.36, -.05, 0), (0, 0, .055)]; F = [(0, 1, 6), (6, 1, 3), (3, 2, 6), (6, 2, 0), (0, 2, 1), (1, 2, 3), (0, 4, 5)]
        for sg in (1, -1): b = len(V); V += [(.10, sg*.04, .02), (-.10, sg*.04, .02), (.13, sg*.32, .02), (-.08, sg*.30, .02), (-.02, sg*.66, .02), (-.10, sg*.52, .02)]; F += [(b, b+1, b+3, b+2), (b+2, b+3, b+5, b+4)]
        o = mesh("oiseau", V, F, PLUME); o.shape_key_add(name="base"); hb = [o.shape_key_add(name=n) for n in ("haut", "bas")]
        for j, (x, y, z) in enumerate(V):
            if j > 6: q = abs(y)/.66; hb[0].data[j].co = (x-.05*q, y*(1-.30*q), z+.42*q**1.3); hb[1].data[j].co = (x-.03*q, y*(1-.18*q), z-.30*q**1.4)
        a0, ph, fr = r_.uniform(-6, 6, 3)*np.array([1.4, 1, .5]), r_.random()*6.28, r_.uniform(.115, .15)
        for f in range(0, LAST+2, 1):
            t = (f-100)/24; p = np.array([-12-9.0*t+a0[0]*1.8, 120+3.5*t+a0[1]*2, 146.5+.9*t+a0[2]*1.3+.35*math.sin(t*1.7+ph)]); o.location = p; o.rotation_euler = (.10*math.sin(t+ph), 0, math.radians(159)); bat = math.sin(f*fr*6.283+ph); plane = 1 if (f+i*37) % 90 < 56 else .12; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
            for kb, v in zip(hb, (max(0, bat)*plane+.10, max(0, -bat)*plane)): kb.value = v; kb.keyframe_insert("value", frame=f)
        o.scale = (1.35,)*3; L.append(o)
    return L
OISEAUX = oiseaux(); MOBILES += OISEAUX
def avant():
    """créneau tout proche, flou, qui sort du cadre dans le premier tiers de seconde (passe du drapeau : vrai flou d'objectif et de mouvement)"""
    o = K.camera(1)[0]; c = math.radians(82.5); p = o[:2]+8.4*np.array([math.cos(c), math.sin(c)]); a = c-math.pi/2+.16; t = np.array([math.cos(a), math.sin(a)]); L = [((*(p+t*x), o[2]+.40-2.15), a, 1.85, 1.05, 2.05+.05*k) for k, x in enumerate((-3.35, 0.0))]; COEURS.clear(); n = len(TOUS); q = [merlons_blocs("avant_merlons", L), coeurs("avant_coeurs")]; del TOUS[n:]; return q
AVANT = avant(); MOBILES += AVANT

# ---------------------------------------------------------------- lumière, caméra, passes
SUN = Vector(K.SUN); CIEL_ECL, ROT = os.environ.get("CIEL", "rustig_koppie_puresky"), float(os.environ.get("ROT", "0"))
def ciel_lumiere():
    """éclairage du ciel : photo sans son disque solaire (le soleil est une lampe) ; tournée pour que son soleil soit du même côté"""
    w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; N, Lk = w.node_tree.nodes, w.node_tree.links; N.clear(); tc, mp, e, mi, bg, out = (N.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexEnvironment", "ShaderNodeVectorMath", "ShaderNodeBackground", "ShaderNodeOutputWorld"))
    e.image = bpy.data.images.load(N10+"ciel_lumiere.hdr"); mp.inputs["Rotation"].default_value[2] = math.radians(K.ROT_CIEL); mi.operation = "MULTIPLY"; mi.inputs[1].default_value = K.TEINTE_CIEL; bg.inputs["Strength"].default_value = K.F_CIEL
    Lk.new(tc.outputs["Generated"], mp.inputs["Vector"]); Lk.new(mp.outputs[0], e.inputs[0]); Lk.new(e.outputs[0], mi.inputs[0]); Lk.new(mi.outputs[0], bg.inputs["Color"]); Lk.new(bg.outputs[0], out.inputs[0])
ciel_lumiere(); sun(SUN, K.F_SOLEIL, K.C_SOLEIL, .55); C = camera(lens=40, fstop=.95); NET = (mx+w_.x*4.2, my+w_.y*4.2, K.Z_BAS+3.7)                    # mise au point sur le drapeau
def animate(f): p, t, l = K.camera(150 if VUE == "2" else f); aim(C, p, t, lens=l, focus=NET, shake=.55, f=f)
S.render.film_transparent = True
DECOR = [o for o in S.collection.all_objects if o.type == "MESH" and o not in MOBILES and not o.hide_render]
from bpy_extras.object_utils import world_to_camera_view as wcv
def cadre(scene, *_):                                                     # la passe du drapeau ne calcule que sa zone
    r = scene.render; dg = bpy.context.evaluated_depsgraph_get(); ev = DRAPEAU.evaluated_get(dg); n = len(ev.data.vertices); q = np.empty(n*3, np.float32); ev.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3)[::37]; M = np.array(ev.matrix_world); P = q@M[:3, :3].T+M[:3, 3]; P = np.r_[P, [[mx, my, 127], [mx, my, zm+.6]], [np.array(o.evaluated_get(dg).matrix_world)[:3, 3] for o in OISEAUX]]
    v = np.array([wcv(scene, C, Vector(p)) for p in P]); r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = max(0, v[:, 0].min()-.02), min(1, v[:, 0].max()+.02), max(0, v[:, 1].min()-.03), min(1, v[:, 1].max()+.03)
    if scene.frame_current <= 14: r.border_min_x, r.border_min_y, r.border_max_x = 0, 0, max(.62, r.border_max_x)                # le créneau du premier plan
    if r.border_max_x <= r.border_min_x or r.border_max_y <= r.border_min_y: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, .01, 0, .01
def passe(nom):
    dr = nom == "drapeau"
    for o in DECOR: tenu = o in DONJON; o.is_holdout = dr and tenu; o.hide_render = dr and not tenu
    for o in MOBILES: o.hide_render = not dr
    r = S.render; r.use_motion_blur = dr; r.motion_blur_shutter = .5; r.use_border = False; C.data.dof.use_dof = dr; C.data.dof.aperture_fstop = .95; h = bpy.app.handlers.frame_change_post
    if cadre in h: h.remove(cadre)
    if dr: h.append(cadre)
def before(out):
    if not PASSE:                                                         # épreuves : la passe du drapeau d'abord, dans out/drapeau
        A = parse(); fr = [int(x) for x in A.still.split(",")] if A.still else list(range(int(A.frames.split("-")[0]), int(A.frames.split("-")[1])+1, A.step)); os.makedirs(out+"/drapeau", exist_ok=True); passe("drapeau")
        for f in fr:
            S.frame_set(f); S.render.filepath = out+"/drapeau/%04d" % f; t = time.time()
            with turn(): t1 = time.time(); bpy.ops.render.render(write_still=True); print("IMAGE n10 drapeau %d : %.1f s de calcul, %.1f s d'attente" % (f, time.time()-t1, t1-t), flush=True)
    passe(PASSE or "decor")
run("n10", LAST, animate, [C], bounces=(4, 2, 1, 2, 4), before=before)
