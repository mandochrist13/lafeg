"""Plan 1 : une forteresse au-dessus de la canopée équatoriale, à l'aube. (24 i/s)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from b3d import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import p1_commun as K
import numpy as np
S = reset(); rng = np.random.default_rng(11)
LAST = 120

# ---------------------------------------------------------------- relief
def vnoise(x, y, f, seed):
    """bruit de valeur lissé, vectorisé."""
    x, y = np.asarray(x, float) * f, np.asarray(y, float) * f
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi; u, v = u*u*(3-2*u), v*v*(3-2*v)
    h = lambda a, b: (np.sin(a*127.1 + b*311.7 + seed*74.7)*43758.5453) % 1.0
    return (h(xi, yi)*(1-u) + h(xi+1, yi)*u)*(1-v) + (h(xi, yi+1)*(1-u) + h(xi+1, yi+1)*u)*v
def fbm(x, y, f, seed, o=4): return sum(vnoise(x, y, f*2**k, seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x/1.0, y/1.35)
    peak = 62*np.exp(-(r/118)**2.6)                                  # l'éperon qui porte la forteresse
    ridge = 30*np.exp(-((x+.35*y-40)/150)**2)*(y > 0)*np.clip(y/200, 0, 1)
    hills = 46*(fbm(x, y, 1/340, 3, 4)-.45)*np.clip(r/160, 0, 1)
    far = np.clip((np.hypot(x, y)-700)/1500, 0, 1.6)*(150*fbm(x, y, 1/900, 9, 3)+30)
    return peak + ridge + hills + far
TOP = 58.0                                                            # plateforme de la forteresse

# ---------------------------------------------------------------- arbres : tronc, branches, lobes, touffes, feuilles
def leaf_mat(name, c1, c2, glow):
    m = material(name, c1, .62, Specular_IOR_Level=.22); nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m)
    p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = glow
    oi, geo, mx, a, b = N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMix"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath")
    mx.data_type = "RGBA"; a.operation = "MULTIPLY"; a.inputs[1].default_value = .65; b.operation = "MULTIPLY_ADD"; b.inputs[1].default_value = .35
    L.new(oi.outputs["Random"], a.inputs[0]); L.new(geo.outputs["Random Per Island"], b.inputs[0]); L.new(a.outputs[0], b.inputs[2]); L.new(b.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1); L.new(mx.outputs[2], p.inputs["Base Color"]); return m
GREEN = [leaf_mat("feuille%d" % i, a, b, .45) for i, (a, b) in enumerate([((.020, .050, .012), (.060, .115, .022)), ((.030, .065, .014), (.105, .150, .026)), ((.014, .038, .016), (.040, .085, .026)), ((.055, .075, .016), (.170, .165, .035))])]
BARK = material("ecorce", (.062, .052, .042), .95)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def tubes(paths, sides=6):
    V, F = [], []
    for P, R in paths:
        P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); a = unit(np.cross(T, [0.3, .9, .2])); b = np.cross(T, a); i0 = len(V)
        for p, u, v, r in zip(P, a, b, R): V += [p + r*(math.cos(q)*u + math.sin(q)*v) for q in np.arange(sides)*math.tau/sides]
        for k in range(len(P)-1): F += [(i0+k*sides+j, i0+k*sides+(j+1) % sides, i0+(k+1)*sides+(j+1) % sides, i0+(k+1)*sides+j) for j in range(sides)]
    return V, F
def tree(name, R, H, leaves, leaf, mat, flat=.6, lobes=(10, 16), open_=.0):
    """arbre de canopée ; R rayon du houppier, H hauteur, leaves nombre de feuilles, leaf demi-longueur d'une feuille (m)."""
    k = rng.integers(*lobes); g = np.arange(k)*2.39996 + rng.random()*6; r0 = R*.80*np.sqrt((np.arange(k)+.35)/k)
    cen = np.c_[r0*np.cos(g), r0*np.sin(g), H*(.97-.05*rng.random(k)) - R*flat*.55 - (r0/R)**2*R*flat*(.55+.5*rng.random(k))]; rad = R*(.27+.17*rng.random(k))*(1.15-.35*(r0/R))
    k2 = max(3, int(k*.7)); g2 = rng.random(k2)*6.283; r2 = R*.62*np.sqrt(rng.random(k2)); cen = np.r_[cen, np.c_[r2*np.cos(g2), r2*np.sin(g2), H*.93 - R*flat*(.95+.55*rng.random(k2))]]; rad = np.r_[rad, R*(.30+.12*rng.random(k2))]; k += k2
    # touffes sur la surface des lobes
    nt = 34; i = np.repeat(np.arange(k), nt); d = rng.normal(size=(k*nt, 3)); d = unit(d); d[:, 2] = np.where(d[:, 2] < -.25, -d[:, 2], d[:, 2]); q = cen[i] + d*rad[i][:, None]*np.array([1, 1, flat+.12])*(.86+.22*rng.random(k*nt))[:, None]
    tr = rad[i]*(.20+.17*rng.random(k*nt)); keep = rng.random(k*nt) > open_; q, tr, d = q[keep], tr[keep], d[keep]
    j = rng.integers(0, len(q), leaves); e = unit(rng.normal(size=(leaves, 3)) + .9*d[j]); P = q[j] + e*tr[j][:, None]*(.45+.62*rng.random(leaves)**.6)[:, None]*np.array([1, 1, .72])
    n = unit(.55*e + np.array([0, 0, .75]) + rng.normal(0, .55, (leaves, 3))); t = unit(np.cross(n, rng.normal(size=(leaves, 3)))); b = np.cross(n, t); s = leaf*(.55+.9*rng.random(leaves))[:, None]
    o = quads(name, np.stack([P-t*s, P+b*s*.46-n*s*.10, P+t*s-n*s*.22, P-b*s*.46-n*s*.10], 1), mat)
    paths = [([(0, 0, -6), (.25, .1, H*.22), (.1, .3, H*.5), (0, .1, H*.8)], (R*.046, R*.036, R*.026, R*.010))]
    for c in cen:
        h0 = H*rng.uniform(.40, .74); base = np.array([.1, .15, min(h0, c[2]-.12*R)]); m = base*.55+c*.45 + np.array([0, 0, -.05*R]) + rng.normal(0, .07*R, 3); paths.append(([base, m, c], (R*.017, R*.011, R*.004)))
    V, F = tubes(paths); me = bpy.data.meshes.new(name+"_bois"); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(BARK)
    w = bpy.data.objects.new(name+"_bois", me); return o, w
def joined(pair):
    """feuilles et bois réunis en un seul maillage à deux matières."""
    a, b = pair; tmp = bpy.data.collections.new("tmp"); S.collection.children.link(tmp); tmp.objects.link(a); tmp.objects.link(b)
    with bpy.context.temp_override(active_object=a, selected_objects=[a, b], selected_editable_objects=[a, b], object=a): bpy.ops.object.join()
    tmp.objects.unlink(a); bpy.data.collections.remove(tmp); return a
Q = float(os.environ.get("FIN", "1"))                                 # 0,3 pour un essai rapide
near = [joined(tree("n%d" % i, R, H, int(150000*Q), .15/Q**.5, GREEN[g], fl, lb, op)) for i, (R, H, g, fl, lb, op) in enumerate([(7.5, 25, 0, .95, (12, 17), .04), (9.5, 29, 1, .85, (16, 22), .06), (6.0, 22, 2, 1.15, (10, 14), .0), (8.5, 27, 2, .95, (13, 19), .03), (11, 32, 0, .75, (18, 26), .08), (6.8, 24, 3, 1.05, (10, 15), .08), (8.8, 26, 1, 1.0, (14, 20), .02)])]
giants = [joined(tree("g%d" % i, R, H, int(230000*Q), .17/Q**.5, GREEN[g], .72, (20, 28), .16)) for i, (R, H, g) in enumerate([(13, 42, 1), (11, 45, 0)])]
mid = [joined(tree("m%d" % i, R, H, 26000, .36, GREEN[g], fl, (12, 18), .03)) for i, (R, H, g, fl) in enumerate([(7.5, 25, 0, .95), (9.5, 29, 1, .85), (6.2, 22, 2, 1.1), (8.6, 27, 2, .95), (11, 32, 0, .75), (7, 24, 3, 1.05)])]
bush = [joined(tree("b%d" % i, 1.5, 2.4, 5200, .10, GREEN[g], .8, (5, 8), .0)) for i, g in enumerate((0, 1, 2))]

thick = [joined(tree("t%d" % i, 3.4, 5.6, int(30000*Q), .115/Q**.5, GREEN[g], 1.0, (9, 13), .0)) for i, g in enumerate((0, 1, 2, 0))]

# ---------------------------------------------------------------- forteresse : contour, talus, assises, embrasures, parapet
STONE = pbr("pierre", "defense_wall", 1.0, coords="UV", normal=1.3, bump=.18, rough=(.06, .95), tint=(1.55, 1.42, 1.25))
def weather(m, dark=.8, moss=(.026, .040, .012), cap=None, mossy=.8):
    """coulures sombres verticales, grandes taches, mousse, en plus de la photo de pierre."""
    nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m); src = p.inputs["Base Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord")
    def mix(kind, fac, a, col):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = kind; L.new(a, x.inputs[6]); x.inputs[7].default_value = (*col, 1)
        if isinstance(fac, (int, float)): x.inputs[0].default_value = fac
        else: L.new(fac, x.inputs[0])
        return x.outputs[2]
    def noise(scale, lo, hi, top, vec=(1, 1, 1), det=6):
        mp, n, r = N.new("ShaderNodeMapping"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeMapRange"); mp.inputs["Scale"].default_value = vec; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = det
        for k, v in ((1, lo), (2, hi), (3, 0), (4, top)): r.inputs[k].default_value = v
        L.new(n.outputs[0], r.inputs[0]); return r.outputs[0]
    c = src
    if cap: c = mix("DARKEN", .85, c, cap)
    c = mix("MULTIPLY", noise(.055, .40, .62, .75), c, (.62, .54, .46))                 # grandes plages plus sombres et plus chaudes
    c = mix("MULTIPLY", noise(1, .44, .66, dark, (.55, .55, .028), 7), c, (.20, .18, .155))   # coulures
    c = mix("MIX", noise(.10, .53, .66, mossy, det=8), c, moss)
    L.new(c, p.inputs["Base Color"]); return m
weather(STONE, cap=(.27, .24, .20))
DARK = material("ombre", (.004, .004, .004), 1)
class Wall:
    def __init__(s): s.V, s.F, s.U, s.M = [], [], [], []
    def quad(s, p, uv, m=0): i = len(s.V); s.V += p; s.F.append((i, i+1, i+2, i+3)); s.U += uv; s.M.append(m)
    def build(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.V], [], s.F); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(s.U, np.float32).ravel()); me.materials.append(STONE); me.materials.append(DARK)
        me.polygons.foreach_set("material_index", s.M); me.update(); return link(bpy.data.objects.new(name, me))
def curtain(poly, z0, z1, batter=.085, rows=(), step=3.0, u0=0.0, rough=.16, merlon=(2.6, 1.25, 2.1), gap=1.5, name="mur"):
    """muraille fermée : contour (antihoraire), fruit du talus, rangées d'embrasures (z, largeur, hauteur, entraxe)."""
    W = Wall(); poly = [np.array(p, float) for p in poly]; n = len(poly); ctr = sum(poly)/n; u = u0; blocks = []
    nr = [unit(np.array([(poly[(i+1) % n]-poly[i])[1], -(poly[(i+1) % n]-poly[i])[0]])) for i in range(n)]
    def off(i, z):  # sommet du contour décalé vers l'extérieur au pied du mur
        a, b = nr[i-1], nr[i]; h = (a+b)/max(.35, 1+a@b); return poly[i] + h*(z1-z)*batter
    for i in range(n):
        A, B = poly[i], poly[(i+1) % n]; L = np.linalg.norm(B-A); xs = [0.0, L]; zs = list(np.arange(z0, z1, 4.0)) + [z1]; holes = []
        for z, w, h, e in rows:
            if L < e*.9: continue
            k = max(1, int((L-2.5)/e)); c0 = (L-(k-1)*e)/2
            for q in range(k): c = c0+q*e; holes.append((c-w/2, c+w/2, z, z+h)); xs += [c-w/2, c+w/2]
            zs += [z, z+h]
        xs = sorted(set(np.round(xs, 3))); zs = sorted(set(np.round(zs, 3)))
        full = [xs[0]]
        for a, b in zip(xs, xs[1:]): m = max(1, int(math.ceil((b-a)/step))); full += [a+(b-a)*(j+1)/m for j in range(m)]
        xs = full; nn = np.array([*nr[i], 0.0])
        def P(x, z, d=0.0):
            a, b = off(i, z), off((i+1) % n, z); p = a+(b-a)*(x/L); s = math.sin(p[0]*1.7+z*.9)*math.cos(p[1]*1.3-z*.6)+.6*math.sin(p[0]*.37+p[1]*.41+z*.23); edge = 0 if x in (0.0, xs[-1]) else 1
            return np.array([p[0], p[1], z]) + nn*(rough*s*edge - d)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(zs, zs[1:]):
                hole = any(h[0]-.01 <= a and b <= h[1]+.01 and h[2]-.01 <= c and d <= h[3]+.01 for h in holes)
                uv = [(( u+x)/20, z/20) for x, z in ((a, c), (b, c), (b, d), (a, d))]
                if not hole: W.quad([P(a, c), P(b, c), P(b, d), P(a, d)], uv)
                else:
                    D = 1.8; o, q = [P(a, c), P(b, c), P(b, d), P(a, d)], [P(a, c, D), P(b, c, D), P(b, d, D), P(a, d, D)]; W.quad(q, uv, 1)
                    for j in range(4): W.quad([o[j], o[(j+1) % 4], q[(j+1) % 4], q[j]], [(0, 0), (.1, 0), (.1, .1), (0, .1)])
        # parapet : merlons irréguliers, certains brisés
        if merlon:
            w, dp, h = merlon; k = max(1, int(L/(w+gap))); st = L/k
            for q in range(k):
                hh = h*(1+.10*rng.normal()); 
                if rng.random() < .13: hh *= rng.uniform(.15, .6)
                blocks.append((A+(B-A)*((q+.5)*st/L), math.atan2((B-A)[1], (B-A)[0]), w*(1+.05*rng.normal()), dp, hh, nr[i]))
        u += L
    # chemin de ronde
    i0 = len(W.V); top = [np.array([*p, z1-.9]) for p in poly]; W.V += top; W.F.append(tuple(range(i0, i0+n))); W.U += [(p[0]/20, p[1]/20) for p in poly]; W.M.append(0)
    o = W.build(name); B_ = Wall()
    for c, a, w, dp, h, nn in blocks:
        t = np.array([math.cos(a), math.sin(a), 0]); m = np.array([*nn, 0]); b0 = np.array([*c, z1-.02]) - m*dp*.5; z = np.array([0, 0, 1.0]); jit = rng.normal(0, .07, (8, 3))
        p = [b0+t*sx*w/2+m*sy*dp/2+z*zz*h for zz in (0, 1) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; p = [q+j*(k > 3) for k, (q, j) in enumerate(zip(p, jit))]; r = rng.random()
        for f, (uu, vv) in (((0, 1, 5, 4), (w, h)), ((1, 2, 6, 5), (dp, h)), ((2, 3, 7, 6), (w, h)), ((3, 0, 4, 7), (dp, h)), ((4, 5, 6, 7), (w, dp))): B_.quad([p[k] for k in f], [((r*20+x)/20, (r*13+y)/20) for x, y in ((0, 0), (uu, 0), (uu, vv), (0, vv))])
    if blocks: B_.build(name+"_merlons")
    return o
def ring(cx, cy, r, a0, a1, n): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def circle(cx, cy, r, n=22): return ring(cx, cy, r, 0, 360*(1-1/n), n-1)
Z1 = TOP+40
body = [(-13, -60), (13, -60), (43, -20), (50, 24), (30, 62), (-22, 66), (-54, 38), (-46, -14)]
curtain(body, TOP-22, Z1, rows=[(TOP+13, 1.5, 2.2, 7.6), (TOP+24, 1.5, 2.2, 7.6), (TOP+33, .7, 1.8, 7.6)], name="corps")
curtain(circle(0, -58, 17.5, 26), TOP-30, Z1+4, batter=.10, rows=[], u0=7, name="eperon")
curtain(circle(-52, 34, 13, 22), TOP-22, Z1+3, batter=.09, u0=51, name="tour_g"); curtain(circle(49, 22, 13.5, 22), TOP-22, Z1+2, batter=.09, u0=88, name="tour_d")
curtain([(-20, -14), (18, -18), (24, 22), (-16, 28)], Z1-6, Z1+17, batter=.03, rows=[(Z1+2, 1.2, 2.4, 6.0), (Z1+9, 1.2, 2.4, 6.0)], u0=31, name="logis")
curtain(circle(9, 8, 7.5, 18), Z1, Z1+30, batter=.03, u0=64, merlon=(1.9, 1.0, 1.7), gap=1.2, name="donjon")
def grow(poly, d):
    P = [np.array(p, float) for p in poly]; c = sum(P)/len(P); return [tuple(p + (p-c)/np.linalg.norm(p-c)*d) for p in P]
for poly, z, d in ((body, Z1-3.2, .75), (circle(0, -58, 17.5, 26), Z1+.6, .75), (circle(-52, 34, 13, 22), Z1-.4, .7), (circle(49, 22, 13.5, 22), Z1-1.4, .7), (body, TOP+20.5, 1.95)):
    curtain(grow(poly, d), z, z+.75, batter=0, rough=.05, merlon=None, name="cordon")
ROOF = pbr("tuiles", "defense_wall", 1.0, coords="UV", tint=(.42, .30, .24))
for x_, y_, z_ in ((-17.6, -61, Z1-5), (17.6, -61, Z1-5), (-47.5, -14.5, Z1-6), (44.5, -20.5, Z1-6)):     # échauguettes
    curtain(circle(x_, y_, 2.3, 14), z_, z_+8.6, batter=-.04, rough=.04, merlon=None, rows=[(z_+5.2, .5, 1.3, 1.0)], name="echauguette")
    for k_ in range(3): curtain(circle(x_, y_, 2.2-.62*k_, 14), z_-1.1*(k_+1), z_-1.1*k_, batter=-.25, rough=.02, merlon=None, name="cul_de_lampe")
    for q_, (ra, rb, za, zb) in enumerate(((2.75, 2.75, 0, .5), (2.45, 2.1, .5, 1.5), (2.1, 1.35, 1.5, 2.3), (1.35, .25, 2.3, 2.75))): curtain(circle(x_, y_, rb, 14), z_+8.5+za, z_+8.5+zb, batter=(ra-rb)/max(.1, zb-za), rough=.02, merlon=None, name="calotte")
A_, B_ = np.array(body[7]), np.array(body[0]); d_ = (B_-A_)/np.linalg.norm(B_-A_); n_ = np.array([d_[1], -d_[0]])
for q_ in (.20, .47, .74):                                                                                  # contreforts de la face gauche
    c_ = A_+(B_-A_)*q_+n_*2.0; w_ = 2.3; curtain([tuple(c_-d_*w_-n_*4), tuple(c_-d_*w_+n_*2.2), tuple(c_+d_*w_+n_*2.2), tuple(c_+d_*w_-n_*4)][::-1] if False else [tuple(c_-d_*w_-n_*4), tuple(c_-d_*w_+n_*2.2), tuple(c_+d_*w_+n_*2.2), tuple(c_+d_*w_-n_*4)], TOP-22, Z1-11, batter=.13, merlon=None, name="contrefort")
# rochers et broussailles
CLIFF = pbr("falaise", "marble_cliff_05", 26, coords="Object", normal=1.4, blend=.3, tint=(.50, .47, .42)); weather(CLIFF, .7, (.020, .034, .010), cap=(.16, .14, .115), mossy=.95)
def terrain(name, x0, x1, y0, y1, st, mat, fn):
    xs, ys = np.arange(x0, x1+.1, st), np.arange(y0, y1+.1, st); X, Y = np.meshgrid(xs, ys); Z = fn(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); w = len(xs)
    i = (np.arange(len(ys)-1)[:, None]*w + np.arange(w-1)[None]).ravel(); return mesh(name, V, np.stack([i, i+1, i+1+w, i+w], 1).tolist(), mat, True)
def rock(X, Y):
    r = np.hypot(X, Y/1.25); base = ground(X, Y); q = np.clip((104-r)/30, 0, 1); up = TOP+2+13*(fbm(X, Y, 1/17, 21, 5)-.5)*np.clip((r-52)/16, 0, 1)
    return base*(1-q**.55)+up*q**.55 + 5*(fbm(X, Y, 1/9, 33, 4)-.5)*q
terrain("eperon_rocheux", -150, 150, -170, 170, 1.7, CLIFF, rock)
SOIL = material("sous_bois", (.020, .024, .010), 1)
terrain("sol", -1500, 1500, -700, 2900, 24, SOIL, lambda X, Y: ground(X, Y)-1.5)

# ---------------------------------------------------------------- semis de la forêt
CAM = [(1, (-158, -425, 58)), (LAST, (-96, -272, 70))]; AIM = [(1, (-22, 0, 84)), (LAST, (-5, 0, 95))]
c0 = np.array(CAM[0][1][:2]); c1 = np.array(CAM[-1][1][:2])
def field(x0, x1, y0, y1, st):
    gx, gy = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*st/2; return gx.ravel()+rng.normal(0, st*.24, gx.size), gy.ravel()+rng.normal(0, st*.24, gx.size)
def dist_path(x, y): p = np.stack([x, y], -1); d = c1-c0; t = np.clip(((p-c0)@d)/(d@d), 0, 1); return np.linalg.norm(p-(c0+t[:, None]*d), axis=1)
x, y = field(-1200, 1300, -470, 2500, 9.2)
fov = np.abs(np.arctan2(x-c0[0], y-c0[1]+110)-math.atan2(140, 425)) < math.radians(38); x, y = x[fov], y[fov]
r = np.hypot(x, y/1.25); far = np.hypot(x, y) > 760; keep = (r > 80+10*fbm(x, y, 1/30, 5, 2)) & (~far | (rng.random(len(x)) < .80)); x, y = x[keep], y[keep]; r = r[keep]
z = np.where(r < 110, rock(x, y), ground(x, y)); D = dist_path(x, y); sc = rng.uniform(.72, 1.18, len(x))*np.where(np.hypot(x, y) > 760, 1.12, 1)*np.clip(.55+(r-80)/90, .55, 1)
# la caméra passe au-dessus des houppiers, jamais dedans
camz = 58+12*np.clip((y+425)/153, 0, 1); room = np.where(D < 24, (camz-6-z)/34, 9); sc = np.minimum(sc, np.maximum(room, .25))
isg = (rng.random(len(x)) < .018) & (D > 45) & (r > 130); isn = (D < 175) & ~isg; ism = ~isn & ~isg
P = np.stack([x, y, z-1], -1); tilt = rng.normal(0, .05, (len(x), 2)); R3 = np.c_[tilt, rng.random(len(x))*6.283]
scatter("proche", near, P[isn], R3[isn], sc[isn]); scatter("loin", mid, P[ism], R3[ism], sc[ism]); scatter("geants", giants, P[isg], R3[isg], sc[isg]*.95)
a = rng.random(700)*6.283; rb = 58+rng.random(700)*30; bx, by = rb*np.cos(a), rb*np.sin(a)*1.25; bz = rock(bx, by); scatter("brousse", bush, np.stack([bx, by, bz-.4], -1), None, rng.uniform(.6, 2.2, 700))
fx, fy = field(-260, 260, -330, 260, 4.6); fr = np.hypot(fx, fy/1.25); k = (fr > 66+9*fbm(fx, fy, 1/14, 8, 2)) & (fr < 235) & (fy < 150); fx, fy, fr = fx[k], fy[k], fr[k]; fz = np.where(fr < 110, rock(fx, fy), ground(fx, fy))
scatter("fourre", thick, np.stack([fx, fy, fz-.8], -1), None, rng.uniform(.55, 1.5, len(fx))*np.clip(.5+(fr-66)/40, .5, 1))
wb = []
for px, py in body + circle(0, -58, 17.5, 26)[14:]:
    for _ in range(3): wb.append((px*.985+rng.normal(0, 2), py*.985+rng.normal(0, 2), Z1-.8))
scatter("parapet", bush, np.array(wb), None, rng.uniform(.35, .95, len(wb)))
def ivy(objs, n, zmax):
    V = []
    for o in objs:
        me = o.data; c = np.empty(len(me.polygons)*3); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3); q = np.empty(len(me.polygons)*3); me.polygons.foreach_get("normal", q); q = q.reshape(-1, 3); ar = np.empty(len(me.polygons)); me.polygons.foreach_get("area", ar)
        ok = (np.abs(q[:, 2]) < .4) & (c[:, 2] > TOP-6) & (c[:, 2] < TOP+zmax+4); c, q, ar = c[ok], q[ok], ar[ok]; i = rng.choice(len(c), n, p=ar/ar.sum()); t = unit(np.cross(q[i], [0, 0, 1.0])); P = c[i] + t*rng.uniform(-1.6, 1.6, (n, 1)) + np.array([0, 0, 1.0])*rng.uniform(-2.1, 2.1, (n, 1)); u = np.arctan2(P[:, 1], P[:, 0])*60
        h = (P[:, 2]-TOP)/zmax; k = fbm(u, P[:, 2]*.55, 1/9, 41, 4) > .50+.24*np.clip(h, 0, 2)+.05*rng.normal(size=n); P, m, t = P[k], q[i][k], t[k]
        nr = unit(m+rng.normal(0, .45, P.shape)+np.array([0, 0, .35])); P = P+m*rng.uniform(.05, .55, (len(P), 1)); a = unit(np.cross(nr, rng.normal(size=P.shape))); b = np.cross(nr, a); z = .17*rng.uniform(.5, 1.4, (len(P), 1)); V.append(np.stack([P-a*z, P+b*z*.6, P+a*z, P-b*z*.6], 1))
    return link(quads("lierre", np.concatenate(V), GREEN[2]))
ivy([o for o in S.collection.objects if o.name.split(".")[0] in ("corps", "eperon", "tour_g", "contrefort")], int(70000*Q), 30)
print("arbres : proches %d, lointains %d, géants %d" % (isn.sum(), ism.sum(), isg.sum()))

# ---------------------------------------------------------------- oiseaux (battement d'ailes : deux clés de forme)
PLUME = material("plume", (.03, .03, .032), .7); BIRDS = []
for q in range(17):
    w_, b_ = .62, .30; V = [(0, -.42, 0), (0, .30, .02), (.07, .10, .05), (-.07, .10, .05), (w_, .02, .0), (-w_, .02, .0), (w_*.55, -.16, 0), (-w_*.55, -.16, 0), (.10, -.72, 0), (-.10, -.72, 0)]
    F_ = [(1, 2, 0), (1, 0, 3), (2, 4, 6), (2, 6, 0), (3, 7, 5), (3, 0, 7), (0, 8, 9)]
    o = mesh("oiseau", V, F_, PLUME); o.shape_key_add(name="base"); h_ = o.shape_key_add(name="haut"); l_ = o.shape_key_add(name="bas")
    for k, (z1, z2) in {4: (.46, -.30), 5: (.46, -.30), 6: (.20, -.12), 7: (.20, -.12)}.items(): h_.data[k].co.z += z1; l_.data[k].co.z += z2; h_.data[k].co.x *= .82; l_.data[k].co.x *= .88
    row = (q+1)//2; side = 1 if q % 2 else -1; off = Vector((side*row*2.3+rng.normal(0, .5), -row*1.9+rng.normal(0, .7), rng.normal(0, .7))); BIRDS.append((o, off, rng.random()*6.28, rng.uniform(.80, 1.0)))
def birds(f):
    p0, v = Vector((-84, -128, 99)), Vector((.96, .24, .035)).normalized(); t = f/24*15.0; rz = math.atan2(v.y, v.x)-math.pi/2
    for o, off, ph, w in BIRDS:
        c, s_ = math.cos(rz), math.sin(rz); o.location = p0+v*t+Vector((off.x*c-off.y*s_, off.x*s_+off.y*c, off.z+.35*math.sin(f*.11+ph))); o.rotation_euler = (.05, 0, rz); o.scale = (1.5,)*3
        a = math.sin(f/24*2*math.pi*3.1*w+ph); kb = o.data.shape_keys.key_blocks; kb["haut"].value = max(0, a); kb["bas"].value = max(0, -a)
        for k in ("haut", "bas"): kb[k].keyframe_insert("value", frame=f)

# ---------------------------------------------------------------- lumière et caméra
SUN = Vector(K.SUN)
hdri(os.environ.get("CIEL", "drackenstein_quarry_puresky"), rot=float(os.environ.get("ROT", "-133")), strength=float(os.environ.get("CF", ".42"))); sun(SUN, 21.0, (1, .57, .28), .55)
# cache lointain, invisible à l'image : son bord supérieur est la limite entre l'ombre et le premier rayon
H_ = Vector((-K.A[1], K.A[0], 0)); N_ = Vector(K.N); GOBO = mesh("cache", [H_*-4000, H_*4000, H_*4000-N_*4000, H_*-4000-N_*4000], [(0, 1, 2, 3)], material("cache", (0, 0, 0), 1))
GOBO.visible_camera = GOBO.visible_diffuse = GOBO.visible_glossy = GOBO.visible_transmission = False
C = camera(lens=38)
def animate(f):
    t = (f-1)/(LAST-1); e = .75*t+.25*smooth(t)
    aim(C, lerp(CAM[0][1], CAM[1][1], e), lerp(AIM[0][1], AIM[1][1], e), shake=.5, f=f); birds(f); GOBO.location = SUN*620+N_*K.level(f)
def before(out):
    p = out+"/soleil"
    if not os.path.exists(p+".exr"): GOBO.hide_render = True; sun_map(SUN, (0, 60, 60), 330, p, 1600); GOBO.hide_render = False
S.render.film_transparent = True                                       # le ciel est recalculé sans bruit en finition
kw = dict(bounces=(4, 2, 1, 2, 4), before=before)
if os.environ.get("PASSE") == "oiseaux":                                  # passe séparée, à chaque image : le décor reste fixe et se recale exactement
    for o in list(S.collection.all_objects):
        if o.type != "MESH" or o.name.startswith("oiseau") or o.name == "cache": continue
        if o.name.split(".")[0].replace("_merlons", "") in ("corps", "eperon", "tour_g", "tour_d", "logis", "donjon", "cordon", "echauguette", "calotte", "contrefort"): o.is_holdout = True
        else: o.hide_render = True
    kw = dict(bounces=(2, 1, 1, 0, 2), blur=.5, denoise=False)
    from bpy_extras.object_utils import world_to_camera_view as wcv
    def cadre_oiseaux(scene, *_):                                          # ne calcule que la zone où sont les oiseaux
        q = [wcv(scene, C, b[0].matrix_world.translation) for b in BIRDS]; r = scene.render; r.use_border, r.use_crop_to_border = True, False
        r.border_min_x, r.border_max_x = max(0, min(v.x for v in q)-.02), min(1, max(v.x for v in q)+.02); r.border_min_y, r.border_max_y = max(0, min(v.y for v in q)-.04), min(1, max(v.y for v in q)+.04)
        if r.border_max_x <= r.border_min_x or r.border_max_y <= r.border_min_y: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, .01, 0, .01
    bpy.app.handlers.frame_change_post.append(cadre_oiseaux)
elif os.environ.get("PASSE") == "decor":
    for b in BIRDS: b[0].hide_render = True
run("p1", LAST, animate, [C, GOBO]+[b[0] for b in BIRDS], **kw)
