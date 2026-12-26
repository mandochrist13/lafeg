"""Plan 3 « Mika Transports » : un vieux camion à plateau sur une piste de latérite, à l'aube. La caméra, fixée au camion, part de la roue, s'élève le long de la ridelle et finit face à la lumière. (24 i/s, 138 images)
Camion : n3_camion.py. Mesures, vitesse, relief : n3_commun.py. Textures propres au plan : n3_prep.py (une fois). Finition : n3_fini.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from n3_outils import *
import n3_commun as K, n3_camion as CAM
from n3_commun import LAST, avance, sol, axe, lis, fbm, vnoise
S = reset(); rng = np.random.default_rng(7); Q = float(os.environ.get("FIN", "1")); SOLEIL = Vector(K.SUN); T0 = time.time()
info = lambda *a: print("INFO", "%.1f s" % (time.time()-T0), *a, flush=True)

# ================================================================ piste et terrain
def lignes(fin0, fin1, pas, lo, hi, croit):
    v = list(np.arange(fin0, fin1+pas/2, pas)); p = pas; a, b = [], []; x = fin1
    while x < hi: p *= croit; x += p; b.append(x)
    p = pas; x = fin0
    while x > lo: p *= croit; x -= p; a.append(x)
    return np.array(a[::-1]+v+b)
xs, ys = lignes(-4.6, 6.0, .052, -190, 330, 1.075), lignes(-3.5, 44, .052, -45, 620, 1.028); X, Y = np.meshgrid(xs+0*xs, ys); X = X+axe(Y)*np.clip(1-np.abs(X)/90, 0, 1); Z = sol(X, Y); n, m = len(ys), len(xs)
me = bpy.data.meshes.new("piste"); me.vertices.add(n*m); me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype(np.float32).ravel()); i = (np.arange(n-1)[:, None]*m+np.arange(m-1)[None]).ravel(); fa = np.stack([i, i+1, i+m+1, i+m], 1); me.loops.add(fa.size); me.loops.foreach_set("vertex_index", fa.ravel().astype(np.int32)); me.polygons.add(len(fa)); me.polygons.foreach_set("loop_start", np.arange(0, fa.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", [True]*len(fa)); PISTE = link(bpy.data.objects.new("piste", me)); info("piste", n, "x", m)
qx = X-axe(Y); a = np.abs(qx); attribut(PISTE, "rive", np.maximum(lis(-qx, 3.0, 4.3), lis(qx, 3.6, 5.0))); attribut(PISTE, "orniere", np.exp(-(np.abs(a-.92)/.42)**4)*(.45+.55*vnoise(X, Y, .35, 41))+.9*lis(vnoise(X, Y, .27, 9), .66, .85)*np.exp(-(a/2.9)**4)); attribut(PISTE, "mouille", lis(-.045-Z, 0, .075)*lis(3.6-a, 0, .5)); attribut(PISTE, "bourre", np.exp(-((a-1.55)/.2)**2)+np.exp(-(qx/.35)**2))
def matiere_piste():
    m = material("laterite", rough=.9, Specular_IOR_Level=.06); nt, N, L, p = arbre(m); o = obj(nt); q = sep(nt, o); v = ech(nt, o, 1/1.9); v2 = ech(nt, o, 1/3.7, (.3, .1, 0)); n1, n2 = bruit(nt, o, .55, 7., .4, .6), bruit(nt, o, 6., 6.)
    c = mixc(nt, ramp(nt, n1, .42, .60, doux=True), image(nt, carte("red_mud_stones", "diff"), v, False), image(nt, carte("red_laterite_soil_stones", "diff"), v2, False)); c = mixc(nt, 1., c, (1.30, .92, .72), "MULTIPLY")
    pl = bruit(nt, ech(nt, o, (1, .55, 1)), 2.1, 7., .8, .62); c = mixc(nt, 1., c, node(nt, "ShaderNodeCombineColor", {0: ramp(nt, pl, .32, .68, .52, 1.30), 1: ramp(nt, pl, .32, .68, .46, 1.36), 2: ramp(nt, pl, .32, .68, .44, 1.42)}).outputs[0], "MULTIPLY"); orn, riv, bo = lire_attr(nt, "orniere"), lire_attr(nt, "rive"), lire_attr(nt, "bourre"); c = mixc(nt, math_(nt, "MULTIPLY", bo, ramp(nt, n2, .3, .7, .1, .55)), c, (.42, .165, .070)); mo = lire_attr(nt, "mouille"); c = mixc(nt, math_(nt, "MULTIPLY", orn, .45), c, (.115, .034, .012)); c = mixc(nt, math_(nt, "MULTIPLY", mo, .78), c, (.050, .0155, .0062))
    terre = mixc(nt, ramp(nt, n2, .35, .65), (.055, .026, .012), (.022, .030, .008)); c = mixc(nt, ramp(nt, math_(nt, "ADD", riv, math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", n1, .5), .9)), .35, .75), c, terre); L.new(c, p.inputs["Base Color"])
    r = ramp(nt, image(nt, carte("red_mud_stones", "rough"), v), 0, 1, .55, 1.0); L.new(math_(nt, "SUBTRACT", math_(nt, "SUBTRACT", r, math_(nt, "MULTIPLY", orn, ramp(nt, n1, .35, .6, .05, .25))), math_(nt, "MULTIPLY", mo, .12)), p.inputs["Roughness"]); L.new(math_(nt, "ADD", .05, math_(nt, "ADD", math_(nt, "MULTIPLY", orn, ramp(nt, n1, .35, .6, .03, .22)), math_(nt, "MULTIPLY", mo, .02))), p.inputs["Specular IOR Level"])
    h = node(nt, "ShaderNodeMix", {0: ramp(nt, n1, .42, .60), 2: image(nt, carte("red_mud_stones", "disp"), v), 3: image(nt, carte("red_laterite_soil_stones", "disp"), v2)}).outputs[0]; return relief(m, h, .045, 1.)
PISTE.data.materials.append(matiere_piste())
EAU = material("flaque", (.300, .118, .052), .05, IOR=1.33, Specular_IOR_Level=.5); nt, N, L, p = arbre(EAU); relief(EAU, bruit(nt, ech(nt, obj(nt), 1.), 9., 3.), .0012, .5)
yy = np.arange(-20, 160, 1.0); V = []; [V.extend([(axe(y)-3.35, y, K.EAU_Z), (axe(y)+3.3, y, K.EAU_Z)]) for y in yy]; mesh("eau", V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(yy)-1)], EAU)
# cailloux roulés
def caillou(k):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); r = np.random.default_rng(100+k)
    for v in bm.verts: c = v.co; d = .22*math.sin(2.1*c.x+k)+.18*math.sin(2.7*c.y+1.7*k)+.14*math.sin(3.9*c.z+2.9*k); v.co = Vector((c.x*(1+d)*r.uniform(.96, 1.04), c.y*(1+d)*.78, c.z*(1+d)*.60))
    me = bpy.data.meshes.new("caillou"); bm.to_mesh(me); bm.free(); me.materials.append(PIERRE); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); return bpy.data.objects.new("caillou", me)
PIERRE = material("pierre", (.21, .085, .042), .92); nt, N, L, p = arbre(PIERRE); L.new(mixc(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"], (.15, .050, .022), (.33, .17, .10)), p.inputs["Base Color"]); relief(PIERRE, bruit(nt, obj(nt), 3., 6.), .25)
nc = int(11000*Q); cy = np.where(rng.random(nc) < .55, rng.uniform(-4, 14, nc), rng.uniform(14, 80, nc)); cq = np.where(rng.random(nc) < .55, rng.choice([-1.55, 0, 1.55, 2.6, -2.6, 3.2], nc)+rng.normal(0, .22, nc), rng.uniform(-3.4, 4.0, nc)); cx = cq+axe(cy); tl = np.clip(rng.lognormal(-4.55, .60, nc), .004, .050); libre = (np.abs(np.abs(cq)-.92) > .34) | (tl < .011); cx, cy, tl = cx[libre], cy[libre], tl[libre]
scatter("cailloux", [caillou(k) for k in range(4)], np.stack([cx, cy, sol(cx, cy)+tl*.22], -1), np.c_[rng.normal(0, .3, (len(cx), 2)), rng.random(len(cx))*6.28], tl); info("cailloux", len(cx))

# ================================================================ végétation
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def feuille(nom, c1, c2, lueur, rug=.55):
    m = material(nom, c1, rug, Specular_IOR_Level=.30); nt, N, L, p = arbre(m); p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = lueur
    f = math_(nt, "MULTIPLY_ADD", node(nt, "ShaderNodeNewGeometry").outputs["Random Per Island"], .45, math_(nt, "MULTIPLY", node(nt, "ShaderNodeObjectInfo").outputs["Random"], .55)); L.new(mixc(nt, f, c1, c2), p.inputs["Base Color"]); return m
VERT = [feuille("feuille%d" % i, a, b, .5) for i, (a, b) in enumerate([((.022, .054, .012), (.066, .125, .022)), ((.034, .072, .014), (.120, .165, .026)), ((.014, .040, .016), (.044, .092, .026)), ((.060, .080, .016), (.185, .175, .035))])]
HERBE = feuille("herbe", (.055, .085, .018), (.210, .205, .060), .55, .5); SECHE = feuille("herbe_seche", (.16, .12, .045), (.34, .26, .11), .5, .6)
ECORCE = material("ecorce", (.085, .070, .055), .95); nt, N, L, p = arbre(ECORCE); o_ = ech(nt, obj(nt), (3, 3, .7)); n_ = bruit(nt, o_, 1.6, 8., .8); L.new(mixc(nt, ramp(nt, n_, .3, .7), (.045, .036, .028), (.19, .165, .135)), p.inputs["Base Color"]); relief(ECORCE, n_, .05)
def tubes(chemins, cotes=7):
    V, F = [], []
    for P, R in chemins:
        P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); a = unit(np.cross(T, [0.3, .9, .2])); b = np.cross(T, a); i0 = len(V)
        for p, u, v, r in zip(P, a, b, R): V += [p+r*(math.cos(q)*u+math.sin(q)*v) for q in np.arange(cotes)*math.tau/cotes]
        for k in range(len(P)-1): F += [(i0+k*cotes+j, i0+k*cotes+(j+1) % cotes, i0+(k+1)*cotes+(j+1) % cotes, i0+(k+1)*cotes+j) for j in range(cotes)]
    return V, F
def bois(nom, chemins, cotes=7):
    V, F = tubes(chemins, cotes); me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(ECORCE); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); return bpy.data.objects.new(nom, me)
def houppier(nom, R, H, nf, leaf, mat, flat=.7, lobes=(10, 16), vide=.05, tronc=1.):
    """arbre de lisière : fût droit, charpentières, lobes, touffes, feuilles (d'après plans/p1.py)."""
    k = rng.integers(*lobes); g = np.arange(k)*2.39996+rng.random()*6; r0 = R*.80*np.sqrt((np.arange(k)+.35)/k); cen = np.c_[r0*np.cos(g), r0*np.sin(g), H*(.97-.05*rng.random(k))-R*flat*.55-(r0/R)**2*R*flat*(.55+.5*rng.random(k))]; rad = R*(.25+.16*rng.random(k))*(1.15-.35*(r0/R))
    k2 = max(3, int(k*.7)); g2 = rng.random(k2)*6.283; r2 = R*.62*np.sqrt(rng.random(k2)); cen = np.r_[cen, np.c_[r2*np.cos(g2), r2*np.sin(g2), H*.93-R*flat*(.95+.55*rng.random(k2))]]; rad = np.r_[rad, R*(.27+.12*rng.random(k2))]; k += k2
    nt_ = 34; i = np.repeat(np.arange(k), nt_); d = unit(rng.normal(size=(k*nt_, 3))); d[:, 2] = np.where(d[:, 2] < -.25, -d[:, 2], d[:, 2]); q = cen[i]+d*rad[i][:, None]*np.array([1, 1, flat+.12])*(.86+.22*rng.random(k*nt_))[:, None]; tr = rad[i]*(.20+.17*rng.random(k*nt_)); keep = rng.random(k*nt_) > vide; q, tr, d = q[keep], tr[keep], d[keep]
    j = rng.integers(0, len(q), nf); e = unit(rng.normal(size=(nf, 3))+.9*d[j]); P = q[j]+e*tr[j][:, None]*(.45+.62*rng.random(nf)**.6)[:, None]*np.array([1, 1, .72]); n = unit(.55*e+np.array([0, 0, .75])+rng.normal(0, .55, (nf, 3))); t = unit(np.cross(n, rng.normal(size=(nf, 3)))); b = np.cross(n, t); s = leaf*(.55+.9*rng.random(nf))[:, None]
    o = quads(nom, np.stack([P-t*s, P+b*s*.40-n*s*.10, P+t*s-n*s*.22, P-b*s*.40-n*s*.10], 1), mat); w = rng.normal(0, .35, (4, 2)); rt = (.16+.014*H)*tronc; ch = [([(0, 0, -3), (w[0, 0]*.2, w[0, 1]*.2, 0), (w[0, 0], w[0, 1], H*.25), (w[1, 0], w[1, 1], H*.5), (w[2, 0], w[2, 1], H*.82)], (rt*1.35, rt*1.18, rt*.86, rt*.70, rt*.25))]
    for c in cen: h0 = H*rng.uniform(.45, .76); f = h0/H; base = np.array([np.interp(f, (.25, .5, .82), w[:3, 0]), np.interp(f, (.25, .5, .82), w[:3, 1]), min(h0, c[2]-.12*R)]); m_ = base*.55+c*.45+np.array([0, 0, -.05*R])+rng.normal(0, .07*R, 3); ch.append(([base, m_, c], (rt*.36, rt*.22, rt*.07)))
    return joints([o, bois(nom+"_bois", ch)], nom)
def palmier(nom, H, nf=26, L_=4.2, mat=None):
    """palmier à huile : stipe rugueux, palmes arquées à folioles étroites."""
    V = []; ch = [([(0, 0, -1), (.05, 0, 0), (.12, .06, H*.5), (.06, .1, H)], (.30, .27, .21, .23))]
    for k in range(nf):
        az = k*2.39996+rng.normal(0, .12); el = math.radians(np.interp(k/nf, (0, .5, 1), (78, 34, -28))+rng.normal(0, 6)); l = L_*rng.uniform(.82, 1.08)*(1 if k > 3 else .75); u = np.linspace(0, 1, 13); cour = math.radians(rng.uniform(58, 88)); ang = el-cour*u**1.5; dr = np.stack([np.cos(ang), np.sin(ang)], 1); P = np.r_[[[0, 0]], np.cumsum((dr[1:]+dr[:-1])/2*l/12, axis=0)]; h = np.array([math.cos(az), math.sin(az), 0]); axe_ = np.array([.06, .1, H-.1])+P[:, :1]*h+P[:, 1:]*np.array([0, 0, 1.]); ch.append((axe_, np.linspace(.030, .005, 13)))
        nl = 46; uu = np.linspace(.16, 1, nl); C = np.stack([np.interp(uu, u, axe_[:, q]) for q in range(3)], 1); T = unit(np.gradient(C, axis=0)); la = unit(np.cross(T, np.array([0, 0, 1.])+1e-3)); N_ = np.cross(la, T)
        for s in (-1, 1): lf = l*.24*np.sin(np.pi*np.clip(uu*.86+.12, 0, 1))[:, None]*rng.uniform(.8, 1.15, (nl, 1)); d = unit(la*s+T*.55+N_*rng.uniform(.0, .45, (nl, 1))); mi = C+d*lf*.55+np.array([0, 0, -.05])*lf; bo = C+d*lf+np.array([0, 0, -.34])*lf; w = T*.021; V += [np.stack([C-w*.6, C+w*.6, mi+w, mi-w], 1), np.stack([mi-w, mi+w, bo+w*.15, bo-w*.15], 1)]
    return joints([quads(nom, np.concatenate(V), mat), bois(nom+"_b", ch, 8)], nom)
def parasolier(nom, H, mat):
    """parasolier : fût clair, branches en chandelier, grandes feuilles palmées."""
    ch = [([(0, 0, -1), (0, 0, 0), (.1, .05, H*.4), (.05, .1, H*.72)], (.20, .17, .13, .11))]; V = []; nb = 9
    for k in range(nb):
        az = k*math.tau/nb+rng.normal(0, .2); R = H*rng.uniform(.20, .32); p0 = np.array([.05, .1, H*rng.uniform(.62, .72)]); p2 = p0+np.array([R*math.cos(az), R*math.sin(az), H*rng.uniform(.18, .29)]); p1 = (p0+p2)/2+np.array([R*.22*math.cos(az), R*.22*math.sin(az), -.05*H]); ch.append(([p0, p1, p2], (.075, .055, .035)))
        for f in range(9):
            a2 = f*math.tau/9+rng.random()*.5; c = p2+np.array([math.cos(a2), math.sin(a2), rng.uniform(-.1, .75)])*rng.uniform(.35, .75); n = unit(np.array([math.cos(a2)*.6, math.sin(a2)*.6, 1.])+rng.normal(0, .18, 3)); t = unit(np.cross(n, rng.normal(size=3))); b = np.cross(n, t); nl = 13; w = np.arange(nl)*math.tau/nl; r = rng.uniform(.34, .52); d = np.cos(w)[:, None]*t+np.sin(w)[:, None]*b; l = np.cross(n, d); ch.append(([p2, c], (.012, .008))); V.append(np.stack([c+0*d, c+d*r*.55+l*r*.105-n*r*.05, c+d*r-n*r*.26, c+d*r*.55-l*r*.105-n*r*.05], 1))
    return joints([quads(nom, np.concatenate(V), mat), bois(nom+"_b", ch, 8)], nom)
def bananier(nom, mat):
    V = []; ch = [([(0, 0, -.3), (0, 0, 0), (.04, 0, 1.4), (.05, 0, 2.3)], (.17, .15, .12, .07))]
    for k in range(9):
        az = k*2.39996; l = rng.uniform(1.8, 2.7); u = np.linspace(0, 1, 15); el = math.radians(rng.uniform(52, 82)); ang = el-math.radians(rng.uniform(70, 120))*u**1.35; P = np.r_[[[0, 0]], np.cumsum(np.stack([np.cos(ang), np.sin(ang)], 1)[1:]*l/14, axis=0)]; h = np.array([math.cos(az), math.sin(az), 0]); C = np.array([.05, 0, 2.15])+P[:, :1]*h+P[:, 1:]*np.array([0, 0, 1.]); T = unit(np.gradient(C, axis=0)); la = np.cross(h, [0, 0, 1.]); w = .30*np.sin(np.pi*np.clip(u*.93+.05, 0, 1))**.6; ch.append((C, np.linspace(.028, .004, 15)))
        for s in (-1, 1):
            for i in range(14):                                          # limbe déchiré en lanières
                g = rng.uniform(.02, .10); a_, b_ = C[i]+T[i]*0, C[i+1]-T[i]*g*l/14; tb = rng.uniform(-.30, -.05); V.append(np.stack([a_, b_, b_+la*s*w[i+1]+np.array([0, 0, tb*w[i+1]]), a_+la*s*w[i]+np.array([0, 0, tb*w[i]])], 0)[None])
    return joints([quads(nom, np.concatenate(V), mat), bois(nom+"_b", ch, 8)], nom)
def touffe(nom, nb, h, larg, r0, mat, seg=5, ouvre=.55):
    """touffe de grandes herbes : lames arquées."""
    az = rng.random(nb)*6.283; b0 = np.c_[r0*np.sqrt(rng.random(nb))*np.cos(rng.random(nb)*6.283), r0*np.sqrt(rng.random(nb))*np.sin(rng.random(nb)*6.283), np.zeros(nb)]; H = h*(.45+.55*rng.random(nb)**.6); inc = ouvre*rng.random(nb)**.8*.55+.03; cour = rng.uniform(.5, 1.9, nb)*ouvre*1.5; d = np.c_[np.cos(az), np.sin(az), 0*az]; la = np.c_[-np.sin(az), np.cos(az), 0*az]; P = b0.copy(); V = []; u = np.linspace(0, 1, seg+1); w = larg*rng.uniform(.6, 1.2, nb)
    for i in range(seg):
        ang = inc+cour*u[i]**1.6; Pn = P+(d*np.sin(ang)[:, None]+np.array([0, 0, 1.])*np.cos(ang)[:, None])*(H/seg)[:, None]; wa, wb = (w*(1-u[i]**2.2))[:, None]/2, (w*(1-min(.985, u[i+1])**2.2))[:, None]/2; V.append(np.stack([P-la*wa, P+la*wa, Pn+la*wb, Pn-la*wb], 1)); P = Pn
    return quads(nom, np.concatenate(V), mat)
def colonne(nom, H, r0, nf, leaf, mat):
    """lianes et grimpantes autour d'un tronc : manchon de feuilles irrégulier, quelques rideaux qui pendent."""
    z = H*rng.random(nf)**.85; a = rng.random(nf)*6.283; k = .55+.9*np.array([fbm(np.cos(t)*1.3+7+q*.15, np.sin(t)*1.3+q*.45, 1., 77, 3) for t, q in zip(a, z)]); r = r0*(.55+.75*k)*(1-.45*z/H)*(.75+.35*rng.random(nf)); P = np.c_[r*np.cos(a), r*np.sin(a), z]
    nr = nf//4; b = rng.integers(0, 9, nr); ab, rb, zb = rng.random(9)*6.283, r0*rng.uniform(1.0, 2.1, 9), H*rng.uniform(.5, .98, 9); lz = rng.random(nr)**1.2; P[:nr] = np.c_[rb[b]*np.cos(ab[b])+rng.normal(0, .10, nr), rb[b]*np.sin(ab[b])+rng.normal(0, .10, nr), zb[b]-lz*H*.42]
    n = unit(np.c_[P[:, 0], P[:, 1], .55*np.hypot(P[:, 0], P[:, 1])]+rng.normal(0, .45*r0, (nf, 3))); t = unit(np.cross(n, rng.normal(0, .5, (nf, 3))+np.array([0, 0, .2]))); w = np.cross(n, t); s = leaf*(.55+.9*rng.random(nf))[:, None]; V = np.stack([P-t*s, P+w*s*.46-n*s*.10, P+t*s-n*s*.25, P-w*s*.46-n*s*.10], 1)
    return joints([quads(nom, V, mat), bois(nom+"_b", [([(rb[i]*math.cos(ab[i]), rb[i]*math.sin(ab[i]), zb[i]), (rb[i]*math.cos(ab[i])*1.02, rb[i]*math.sin(ab[i])*1.02, zb[i]-.45*H)], (.016, .009)) for i in range(9)], 5)], nom)
gl = lambda n, p: rng.uniform(-p, p, n)
def graine(nom):
    global rng
    import zlib; rng = np.random.default_rng(zlib.crc32(nom.encode()))
def champ(q0, q1, y0, y1, pas, taux=1.0):
    gq, gy = np.meshgrid(np.arange(q0, q1, pas), np.arange(y0, y1, pas)); gq = gq+(np.arange(gq.shape[0]) % 2)[:, None]*pas/2; q, y = gq.ravel()+rng.normal(0, pas*.27, gq.size), gy.ravel()+rng.normal(0, pas*.27, gq.size); k = (rng.random(len(q)) < taux) & (q > q0-.2*pas) & (q < q1+.2*pas); return q[k], y[k]
def seme(nom, objs, q, y, ech0, ech1, enfonce=.05, incl=.05, pick=None):
    x = q+axe(y); P = np.stack([x, y, sol(x, y)-enfonce], -1); return scatter(nom, objs, P, np.c_[rng.normal(0, incl, (len(x), 2)), rng.random(len(x))*6.283], rng.uniform(ech0, ech1, len(x)), pick)
# --- trouée du soleil : ni tronc ni houppier devant lui sur les dernières images ; ombres de troncs choisies sur la roue et sur le nom
AZ = math.tan(math.radians(K.SUN_AZ)); fin = [(1.95, float(avance(f))+2.0) for f in range(104, 139, 2)]
def cache_soleil(x, y, marge): return np.min([np.where(y-cy > 1, np.abs(np.arctan2(x-cx, y-cy)-math.radians(K.SUN_AZ)), 9) for cx, cy in fin], 0) < math.radians(marge)
FEN = [(float(avance(1))-1.2, float(avance(36))+.6), (float(avance(50))-1.2, float(avance(86))+3.9), (float(avance(113))+2.0, float(avance(138))+5.4)]                    # abscisses du flanc droit qui doivent rester au soleil : la roue, puis le nom
def fait_ombre(q, x, y, r, R=0., zb=99., zt=99.):
    """vrai si l'arbre (tronc de rayon r, houppier de rayon R entre zb et zt au-dessus du sol) met à l'ombre une zone à garder claire ; l'ombre rasante s'étire de 1/sin(17 degrés)."""
    o = y-(x-1.23)/AZ; h0 = .25+(q-1.23)/math.sin(math.radians(K.SUN_AZ))*math.tan(math.radians(K.SUN_EL)); z = sol(x, y); large = np.where((z+zb < h0+2.05) & (z+zt > h0), np.maximum(R, r), r)/math.sin(math.radians(K.SUN_AZ))+.25
    return np.any([(o+large > a) & (o-large < b) for a, b in FEN], 0)
graine("modeles")
near = [houppier("n%d" % i, R, H, int(nf*Q), .105/Q**.5, VERT[g], fl, lb, vd) for i, (R, H, nf, g, fl, lb, vd) in enumerate([(4.6, 17, 80000, 0, .85, (9, 13), .06), (5.6, 21, 100000, 1, .75, (12, 17), .08), (3.8, 14, 60000, 2, 1.1, (8, 12), .04), (5.0, 24, 90000, 0, .9, (10, 14), .10)])]
mid = [houppier("m%d" % i, R, H, 21000, .30, VERT[g], fl, (11, 16), .05) for i, (R, H, g, fl) in enumerate([(7.5, 24, 0, .9), (9.0, 28, 1, .8), (6.2, 21, 2, 1.1), (8.0, 26, 3, .9)])]
fourre = [houppier("t%d" % i, 2.6, 4.4, int(24000*Q), .095/Q**.5, VERT[g], 1.0, (8, 12), .02, .5) for i, g in enumerate((0, 1, 2))]; buis = [houppier("b%d" % i, 1.0, 1.7, int(6500*Q), .070/Q**.5, VERT[g], .9, (6, 9), .0, .25) for i, g in enumerate((0, 1, 2, 3))]
palm = [palmier("pa%d" % i, H, 27, L_, VERT[g]) for i, (H, L_, g) in enumerate([(6.5, 4.3, 1), (9.5, 4.6, 0), (2.2, 3.8, 1)])]; para = [parasolier("pr%d" % i, H, VERT[g]) for i, (H, g) in enumerate([(12, 0), (15, 1)])]; bana = [bananier("ba%d" % i, VERT[1]) for i in range(3)]
haute = [touffe("h%d" % i, int(95*Q), h, .021, .16, HERBE if i != 3 else SECHE) for i, h in enumerate((1.9, 1.5, 2.3, 1.6))]; basse = [touffe("l%d" % i, int(60*Q), h, .009, .08, m, 4, .8) for i, (h, m) in enumerate(((.42, HERBE), (.30, HERBE), (.55, SECHE), (.36, HERBE)))]; info("modèles de plantes")
def ph(aid, noms, res="1k"): O = ph_model(aid, res); return [O[n] for n in noms]
fou = ph("fern_02", ("fern_02_b", "fern_02_c")); large = ph("anthurium_botany_01", ("anthurium_botany_01_a", "anthurium_botany_01_b"))+ph("calathea_orbifolia_01", ("calathea_orbifolia_01_a",))
for o in fou+large: o.location = (0, 0, 0)
FY = 230 if Q >= .5 else 120
graine("foret_g"); q, y = champ(-60, -7.6, -30, FY, 4.6, .85); seme("foret_g", near, q[q > -30], y[q > -30], .72, 1.25, .3, .04); seme("foret_g2", mid, q[q <= -30], y[q <= -30], .8, 1.15, .5, .03)
FOND = material("fond_foret", (.010, .020, .007), 1., Specular_IOR_Level=0.); nt, N, L, p = arbre(FOND); L.new(mixc(nt, ramp(nt, bruit(nt, obj(nt), .55, 7.), .35, .7), (.004, .008, .003), (.028, .050, .014)), p.inputs["Base Color"])
yy = np.arange(-40, 236, 2.0); V = []; [V.extend([(axe(y)-58-3*math.sin(y*.31), y, -4), (axe(y)-58-3*math.sin(y*.31), y, 17+2.5*math.sin(y*.53)+1.5*math.sin(y*1.27))]) for y in yy]; mesh("fond_foret", V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(yy)-1)], FOND)      # rien ne laisse voir le ciel au ras du sol entre les troncs
graine("lianes_g"); lian = [colonne("li%d" % i, H, r, int(9000*Q), .115/Q**.5, VERT[g]) for i, (H, r, g) in enumerate(((11., 1.0, 1), (8., 1.3, 0), (14., .8, 2)))]; q, y = champ(-13, -7.2, -20, 150, 3.1, .72); seme("lianes_g", lian, q, y, .75, 1.2, .1, .03)
graine("fourre_g"); q, y = champ(-12, -5.6, -20, 150, 2.5, .8); seme("fourre_g", fourre, q, y, .45, 1.05, .15); q, y = champ(-7.2, -4.7, -14, 110, 1.15, .75); seme("buis_g", buis, q, y, .5, 1.25, .08)
graine("palmes_g"); q, y = champ(-14, -6.0, -18, 160, 7.5, .7); seme("palmes_g", palm+bana, q, y, .75, 1.15, .1, .06); graine("parasoliers_g"); q, y = champ(-19, -11, -10, 200, 11, .8); seme("parasoliers_g", para, q, y, .8, 1.15, .1, .04)
# lisière droite, clairsemée : le soleil passe sous les houppiers ; rien ne coupe la lumière sur la roue ni sur le nom, sauf quelques perches fines qui font battre la lumière
graine("galerie_d"); q, y = champ(7.6, 30, -14, FY, 4.4, .66); x = q+axe(y); esp = rng.integers(0, 4, len(q)); g_ = rng.uniform(.82, 1.2, len(q)); HB, RB, TB = np.array([9.5, 12., 7., 9.])[esp]*g_, np.array([5.6, 5.0, 4.2, 5.])[esp]*g_, np.array([.46, .50, .20, .20])[esp]*g_
ok = ~cache_soleil(x, y, 5.5) & ~fait_ombre(q, x, y, TB, RB, HB, 30.); q, y, esp, g_, x = q[ok], y[ok], esp[ok], g_[ok], x[ok]; scatter("galerie_d", [near[1].copy(), near[3].copy(), para[0].copy(), para[1].copy()], np.stack([x, y, sol(x, y)-.3], -1), np.c_[rng.normal(0, .035, (len(x), 2)), rng.random(len(x))*6.283], g_, esp); info("arbres à droite", len(q))
graine("perches"); perche = [houppier("pe%d" % i, 1.7, H, int(9000*Q), .085/Q**.5, VERT[g], .8, (4, 6), .05, .22) for i, (H, g) in enumerate(((9., 1), (11., 0)))]; ob = np.array([1.75, 5.35, 6.3, 18.6, 20.4, 22.9, 26.]); q = np.array([7.4, 8.6, 7.7, 9.0, 7.6, 8.8, 8.0]); y = ob+(q-1.23)/AZ; x = q+axe(y); scatter("perches", perche, np.stack([x, y, sol(x, y)-.2], -1), np.c_[rng.normal(0, .02, (len(x), 2)), rng.random(len(x))*6.283], rng.uniform(.9, 1.1, len(x)))
graine("buis_d"); q, y = champ(6.4, 30, -10, 170, 2.3, .62); x = q+axe(y); ok = ~cache_soleil(x, y, 2); seme("buis_d", [o.copy() for o in buis], q[ok], y[ok], .45, .95, .08)
graine("palmes_d"); q, y = champ(10, 28, -12, 180, 7.5, .55); x = q+axe(y); esp = rng.integers(0, 5, len(q)); g_ = rng.uniform(.75, 1.1, len(q)); ZB, ZT, RB = np.array([3.5, 6.2, 0, 0, 0])[esp]*g_, np.array([9.8, 13, 4.2, 4.2, 4.2])[esp]*g_, np.array([4.3, 4.6, 2.2, 2.2, 2.2])[esp]*g_
ok = ~cache_soleil(x, y, 7) & ~fait_ombre(q, x, y, .28, RB, ZB, ZT); q, y, x, esp, g_ = q[ok], y[ok], x[ok], esp[ok], g_[ok]; scatter("palmes_d", [o.copy() for o in palm[:2]+bana], np.stack([x, y, sol(x, y)-.1], -1), np.c_[rng.normal(0, .05, (len(x), 2)), rng.random(len(x))*6.283], g_, esp)
graine("vallon"); q, y = champ(24, 300, -20, 560, 9.2, .92); x = q+axe(y); vue = (np.arctan2(x, y+14) > math.radians(-4)) & ~cache_soleil(x, y, 2.2) | (q > 60); q, y = q[vue], y[vue]; x = q+axe(y); ht = K.rayon(q)-sol(x, y)-1.0; ok = (ht > 7) | (q > 75); q, y, x, ht = q[ok], y[ok], x[ok], ht[ok]; pk = rng.integers(0, 4, len(q)); HM = np.array([24, 28, 21, 26.])[pk]; ec = np.where(q > 75, rng.uniform(.7, 1.05, len(q)), np.minimum(rng.uniform(.62, 1.0, len(q)), ht/HM))
scatter("vallon", [o.copy() for o in mid], np.stack([x, y, sol(x, y)-1.2], -1), np.c_[rng.normal(0, .03, (len(q), 2)), rng.random(len(q))*6.283], ec, pk); info("vallon", len(q))
graine("coteau"); q, y = champ(-190, -60, 40, 560, 9.5, .9); seme("coteau", [o.copy() for o in mid], q, y, .8, 1.2, 1., .03)
for nom, objs, a_, b_, p_, tx, e0, e1 in (("herbes_g", haute, -6.4, -3.9, .62, .80, .45, 1.0), ("herbes_d", haute, 5.6, 9.5, .80, .75, .40, .80), ("pente_d", haute, 8.6, 34, 1.15, .92, .55, 1.05), ("rase_g", basse, -4.9, -3.05, .20, .70, .5, 1.3), ("rase_d", basse, 3.75, 9.5, .22, .80, .5, 1.35), ("rase_milieu", basse, -.34, .34, .33, .16, .25, .6)):
    graine(nom); objs = [o.copy() for o in objs]; y1 = {"herbes_g": 95, "herbes_d": 95, "pente_d": 130}.get(nom, 62); q, y = champ(a_, b_, -9, y1, p_/max(.4, Q)**.5, tx); d = lis(fbm(q, y, .5, 61, 3), .36, .56); k = rng.random(len(q)) < .25+.75*d; x = q+axe(y); k &= ~(cache_soleil(x, y, 1.2) & (nom == "herbes_d") & (rng.random(len(q)) < .3)); seme(nom, objs, q[k], y[k], e0, e1, .02, .10); info(nom, int(k.sum()))
graine("fougeres"); q, y = champ(-5.8, -3.7, -6, 70, .85, .6); seme("fougeres_g", fou+large, q, y, .7, 1.7, .02, .12); q, y = champ(5.0, 8.0, -5, 70, 1.0, .5); seme("fougeres_d", [o.copy() for o in fou+large[:1]], q, y, .6, 1.3, .02, .12)

# ================================================================ camion
A = CAM.construit(); info("camion"); caisse = A["caisse"]
# suspension : masse sur ressorts, simulée depuis 3 s avant le plan (240 pas par seconde)
dt = 1/240; t = np.arange(-3, LAST/24+.6, dt); fr = 1+t*24; Yt = avance(fr)
cache = {}
def h_roue(x, y0):
    y = Yt+y0; g = np.arange(y.min()-.1, y.max()+.1, .03); v = np.mean([K.sol(x+dx+0*g, g+dy) for dx in (-.16, 0, .16) for dy in (-.13, -.065, 0, .065, .13)], 0)+.004; return np.interp(y, g, v)
HR = {n: h_roue(x, y0) for n, x, y0 in (("ar_d", .905, 0), ("ar_g", -.905, 0), ("av_d", .985, K.EMPAT), ("av_g", -.985, K.EMPAT))}
def ressort(u, f0, am):
    w = 2*math.pi*f0; z = u[0]; v = 0; out = np.empty_like(u)
    for i in range(len(u)): a_ = w*w*(u[i]-z)+2*am*w*((u[i]-u[i-1])/dt*.35 if i else 0)-2*am*w*v; v += a_*dt; z += v*dt; out[i] = z
    return out
ar, av = ressort((HR["ar_d"]+HR["ar_g"])/2, 1.75, .26), ressort((HR["av_d"]+HR["av_g"])/2, 1.55, .26); rou = ressort((HR["ar_d"]-HR["ar_g"])/1.81*.7+(HR["av_d"]-HR["av_g"])/1.97*.3, 1.25, .22); acc = np.gradient(K.vitesse(fr), dt); tang = ressort(acc*.0062, 1.4, .3); ar = ar+ressort(-acc*.012, 1.6, .3)   # l'arrière s'assoit quand le camion tire
ph_ = lambda s: np.sin(2*math.pi*np.cumsum(9.5+K.vitesse(fr)*.55)*dt+s); vib = .00075*(.35+.65*np.clip(K.vitesse(fr)/1.5, 0, 1))*(ph_(0)+.6*np.sin(2*math.pi*23.7*t+1)+.5*np.sin(2*math.pi*31.3*t+2))
CH = np.stack([ar+vib-.012, np.arctan2(av-ar, K.EMPAT)+tang+vib*.10, np.arctan(rou)+.0004*np.sin(2*math.pi*6.3*t)], 1)      # hauteur, tangage (+ = nez haut), roulis
CL = np.stack([ressort(CH[:, k], 3.2, .6)*.72+np.convolve(np.pad(CH[:, k], 60, "edge"), np.ones(121)/121, "valid")*.28 for k in range(3)], 1)   # la perche de la caméra amortit une partie des chocs
et = lambda T_, f: np.array([np.interp(f, fr, T_[:, k]) for k in range(T_.shape[1])]); secousse = np.abs(np.gradient(np.gradient(CH[:, 0], dt), dt)); secousse = np.convolve(secousse, np.ones(24)/24, "same")
def pose(h): return Matrix.Rotation(0, 4, "Z") @ Matrix.Translation((0, 0, h[0])) @ Matrix.Rotation(h[1], 4, "X") @ Matrix.Rotation(h[2], 4, "Y")
info("suspension : débattement caisse %.1f cm, roulis %.2f degrés" % (np.ptp(CH[:, 0])*100, math.degrees(np.ptp(CH[:, 2]))))

# ---- chiffon noué au montant de la haie : une onde court le long du tissu (formes clés en sinus et cosinus)
TISSU = material("chiffon", (.50, .045, .020), .85, Specular_IOR_Level=.2); nt, N, L, p = arbre(TISSU); p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = .80; n_ = bruit(nt, obj(nt), 14., 5.); L.new(mixc(nt, ramp(nt, n_, .35, .7), (.50, .045, .020), (.62, .15, .07)), p.inputs["Base Color"]); relief(TISSU, bruit(nt, ech(nt, obj(nt), (1, 1, 6)), 60., 3.), .001)
nu, nv = 30, 12; U, W_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij"); lg, la = .34, .085
base = np.stack([.016*W_*np.sin(U*2)+.010*np.sin(W_*5+U*3)*U, -lg*U*(1+.10*W_), .012-.10*U**1.6-la*W_*(.16+.95*U**.55)*(1-.10*U)+.02*np.sin(U*7)*W_], -1); mt = mesh("chiffon", base.reshape(-1, 3), [(i*nv+j, i*nv+j+1, i*nv+nv+j+1, i*nv+nv+j) for i in range(nu-1) for j in range(nv-1)], TISSU); mt.data.polygons.foreach_set("use_smooth", [True]*len(mt.data.polygons)); mt.parent = caisse; mt.location = (1.118, 3.765, 2.385); mt.shape_key_add(name="Basis"); FK = []
for k_, (ku, kw, am, om) in enumerate(((7.5, .9, .075, 15.), (13., -1.4, .032, 27.))):
    for fn in (np.sin, np.cos):
        d_ = am*U**.8*fn(ku*U+kw*W_); q_ = base+np.stack([d_, .20*d_*U, .55*d_*np.sin(U*2+k_)], -1); b_ = mt.shape_key_add(name="onde%d%s" % (k_, fn.__name__)); b_.data.foreach_set("co", q_.astype(np.float32).ravel()); b_.slider_min = -1; FK.append((b_, om, fn))
q_ = base.copy(); q_[..., 0] += .20*U**.7; DH = mt.shape_key_add(name="dehors"); DH.data.foreach_set("co", q_.astype(np.float32).ravel())      # le vent l'écarte du camion entre les images 120 et 129 : sans cela, sa pointe traversait la dernière bouteille, bien visible aux images 135 et 136
for f_ in range(0, LAST+2):
    fo = min(1.15, float(K.vitesse(f_))/5.2); t_ = min(1, max(0, (f_-120)/9)); DH.value = t_*t_*(3-2*t_); DH.keyframe_insert("value", frame=f_)
    for b_, om, fn in FK: ph_f = om*f_/24*(.55+.45*fo)+1.3*math.sin(f_/24*2.1); b_.value = float(np.clip(fo*(math.cos(ph_f) if fn is np.sin else -math.sin(ph_f)), -1, 1)); b_.keyframe_insert("value", frame=f_)
# ================================================================ lumière
CIEL = os.environ.get("CIEL", "qwantani_dawn_puresky"); AZ_CIEL = {"qwantani_dawn_puresky": 124.8, "syferfontein_0d_clear_puresky": 124.8}.get(CIEL, 124.8)
w = hdri(CIEL, rot=K.SUN_AZ-AZ_CIEL, strength=float(os.environ.get("CF", "1.1")), tint=(.86, .95, 1.12)); LUX = sun(SOLEIL, float(os.environ.get("SOLEIL", "13")), (1, .59, .315), .85)
S.render.film_transparent = True; S.world.mist_settings.start, S.world.mist_settings.depth, S.world.mist_settings.falloff = 0, 900, "LINEAR"   # la passe Mist, moyenne de tous les échantillons, donne à la finition une distance juste sur les contours

# ================================================================ caméra : (image, position, point visé) dans le repère du camion
CLES, FOY, OUV = K.CLES, K.FOY, K.OUV
C = camera(lens=K.FOCALE, fstop=3.2); bougers = np.random.default_rng(5).random(12)*6.28
def tremble(f, k):                                                       # vibration de la perche : 5 à 9 Hz, plus forte sur les chocs
    s = np.interp(f, fr, secousse); a_ = .55+min(1.6, s*.055); tt = f/24; return a_*(math.sin(2*math.pi*5.6*tt+bougers[k])+.55*math.sin(2*math.pi*8.3*tt+bougers[k+3])+.8*math.sin(2*math.pi*2.1*tt+bougers[k+6]))
def animate(f):
    Yf = float(avance(f)); rot = -Yf/K.R_ROUE
    for e, cote, y0 in A["roues"]:
        nom = e.name.split("_", 1)[1]; hd, hg = (float(np.interp(f, fr, HR[nom[:3]+c])) for c in ("d", "g")); vo = 1.81 if y0 == 0 else 1.97; r = math.atan((hd-hg)/vo); z = (hd+hg)/2+K.R_ROUE-.012; e.location = (0, Yf+y0, z); e.rotation_euler = (rot, -r, 0)
    e = A["pont"]; ref = A["roues"][0][0]; e.location = ref.location; e.rotation_euler = (0, ref.rotation_euler[1], 0)
    h = et(CH, f); M = Matrix.Translation((0, Yf, 0)) @ pose((h[0], h[1], -h[2])); caisse.matrix_world = M
    v = float(K.vitesse(f)); tt = f/24; A["bavette"].rotation_euler = (-.05-.035*v/5+.045*math.sin(tt*9.1)+.03*math.sin(tt*14.7+1)-h[1]*2, 0, .02*math.sin(tt*6))
    for i, c in enumerate(A["chaines"]): c.rotation_euler = (.16*math.sin(tt*(8.2+i)+i)+.09*math.sin(tt*13.1+2*i)+.05, .05*abs(math.sin(tt*10.3+i)), 0)
    s = min(1.8, float(np.interp(f, fr, secousse))*.05+.5)
    for i, (o, l, r, vis) in enumerate(A["charge"]):
        if vis: o.location = l+Vector((.0011*s*math.sin(tt*41+i*1.7), .0011*s*math.sin(tt*37+i*2.9), .0013*s*abs(math.sin(tt*47+i*.9)))); o.rotation_euler = (r.x+.0016*s*math.sin(tt*39+i*2.1), r.y+.0016*s*math.sin(tt*43+i*1.3), r.z+.0015*s*math.sin(tt*31+i))
    L_ = Matrix.Translation((0, Yf, 0)) @ pose((lambda q: (q[0], q[1], -q[2]))(et(CL, f))); p = spline([(k[0], k[1]) for k in CLES], f); c = spline([(k[0], k[2]) for k in CLES], f); p = Vector(p)+Vector((.0010*tremble(f, 0), .0008*tremble(f, 1), .0016*tremble(f, 2))); c = Vector(c)+Vector((0, .0016*tremble(f, 1), .0040*tremble(f, 0)))*(Vector(c)-Vector(p)).length/2.2
    p, c = L_ @ p, L_ @ c; aim(C, p, c, focus=float(spline(FOY, f)), roll=.0022*tremble(f, 2)-h[2]*.25); C.data.dof.aperture_fstop = float(spline(OUV, f))
anim = [C, caisse, A["pont"], A["bavette"]]+[e for e, _, _ in A["roues"]]+A["chaines"]+[o for o, _, _, vis in A["charge"] if vis]
def before(out):
    p = out+"/soleil"
    if not os.path.exists(p+".exr") or os.environ.get("SOLEIL_CARTE"):
        cam = [o for o in S.collection.all_objects if o.parent or o in anim]; et_ = [o.hide_render for o in cam]
        for o in cam: o.hide_render = True
        sun_map(SOLEIL, (4, 45, 3), 62, p, 1500)
        for o, h_ in zip(cam, et_): o.hide_render = h_
if os.environ.get("SANS_FORET"):
    for o in S.collection.all_objects:
        if o.name in ("foret_g", "lianes_g", "foret_g2", "fourre_g", "buis_g", "palmes_g", "parasoliers_g", "galerie_d", "perches", "buis_d", "palmes_d", "vallon", "coteau", "herbes_g", "herbes_d", "rase_g", "rase_d", "rase_milieu", "fougeres_g", "fougeres_d"): o.hide_render = True
info("prêt : vitesse %.1f → %.1f m/s, parcours %.1f m" % (K.vitesse(1), K.vitesse(LAST), avance(LAST)))
_ph = [time.time(), ""]
def _stats(*a):
    t = str(a[0]) if a else ""; e = next((k for k in ("Synchronizing", "Updating", "Sample", "Denoising", "Saving", "Finished") if k in t), None)
    if e and e != _ph[1]: print("INFO phase %-14s après %.1f s" % (e, time.time()-_ph[0]), flush=True); _ph[:] = [time.time(), e]
if os.environ.get("N3_TEMPS"): bpy.app.handlers.render_stats.append(_stats)
if os.environ.get("N3_SEC"): animate(58); info("essai à sec, rien n'est calculé"); sys.exit(0)
run(os.environ.get("N3_NOM", "n3"), LAST, animate, anim, blur=.5, before=before, bounces=(3, 2, 2, 3, 5), clamp_indirect=6., passes=("position", "mist"))
