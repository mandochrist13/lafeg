"""Plan n5 « Lambaréné » (24 i/s, 122 images) : on frôle les cimes d'une crête noyée de brume, la brume s'ouvre sur l'Ogooué, l'île de Lambaréné, la ville et ses ponts.
Ville, rives, routes et relief viennent de la carte (OpenStreetMap, SRTM), préparés par n5_prep.py. La crête boisée du premier plan est inventée : elle sert de tremplin et passe sous l'appareil
avant que la brume ne s'ouvre. Brume, air, scintillement de l'eau, pirogues et étalonnage : n5_fini.py.
Deux couches : PASSE=crete (les cimes seules, fond transparent, images 1 à F_CRETE, toutes) et PASSE=paysage (le reste, images F_PAYSAGE à 122, une sur quatre). Sans PASSE (épreuves), les deux à la suite."""
import sys, os, subprocess; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "tools"), ICI]
from b3d import *
import numpy as np, n5_commun as K
D = K.DON; f4 = np.float32
if not os.path.exists(D+"/semis.npz"): subprocess.run([os.path.join(K.RACINE, "venv/bin/python"), os.path.join(ICI, "n5_prep.py")], check=True)
S = reset(); rng = np.random.default_rng(23); LAST = K.LAST; C0 = K.FIN; PASSE = os.environ.get("PASSE", ""); PAYS, CRETE = PASSE != "crete", PASSE != "paysage"; Q = float(os.environ.get("FIN5", "1"))      # FIN5=0,4 : feuillage allégé pour un essai
# ---------------------------------------------------------------- outils
def noeuds(m): return m.node_tree.nodes, m.node_tree.links
def image(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return im
def maille(name, V, C=None, M=None, mats=(), lisse=False):
    """V (N, 4, 3), C teinte sRGB 0..255 par face, M numéro de matière par face."""
    n = len(V); me = bpy.data.meshes.new(name); me.vertices.add(4*n); me.vertices.foreach_set("co", V.astype(f4).ravel()); me.loops.add(4*n); me.loops.foreach_set("vertex_index", np.arange(4*n)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 4*n, 4))
    if C is not None: c = C.astype(f4)/255; c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); me.attributes.new("teinte", "FLOAT_COLOR", "FACE").data.foreach_set("color", np.c_[c, np.ones(n)].astype(f4).ravel())
    for m in mats: me.materials.append(m)
    if M is not None: me.polygons.foreach_set("material_index", M.astype(np.int32))
    if lisse: me.polygons.foreach_set("use_smooth", [True]*n)
    me.update(calc_edges=True); return bpy.data.objects.new(name, me)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def barre(a, b, r, r2=None, n=4):
    a, b = np.array(a, float), np.array(b, float); d = unit(b-a); u = unit(np.cross(d, [.31, .9, .22] if abs(d[2]) > .5 else [0, 0, 1])); v = np.cross(d, u); t = np.arange(n)*math.tau/n+math.pi/4; o = np.cos(t)[:, None]*u+np.sin(t)[:, None]*v; r2 = r if r2 is None else r2; j = np.roll(np.arange(n), -1); return np.stack([a+o*r, a+o[j]*r, b+o[j]*r2, b+o*r2], 1)
def boite(c, sx, sy, sz, ax=(1, 0)):
    """pavé ; c : centre du dessous ; ax : direction de sx"""
    t = np.array([*ax, 0.0]); n = np.array([-ax[1], ax[0], 0.0]); z = np.array([0, 0, 1.0]); p = np.array([np.array(c, float)+t*i*sx/2+n*j*sy/2+z*k*sz for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); return p[[(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
# ---------------------------------------------------------------- relief : une nappe en coordonnées polaires autour de la fin de course
Z = np.load(D+"/relief.npz"); GR = K.GRILLES
def lire(im, g, X, Y):
    x0, x1, y0, y1, m = GR[g]; h, w = im.shape; u, v = np.clip((X-x0)/m-.5, 0, w-1.001), np.clip((y1-Y)/m-.5, 0, h-1.001); i, j = u.astype(int), v.astype(int); a, b = u-i, v-j; return (im[j, i]*(1-a)+im[j, i+1]*a)*(1-b)+(im[j+1, i]*(1-a)+im[j+1, i+1]*a)*b
def sol_z(X, Y):
    x0, x1, y0, y1, _ = GR["fleuve"]; k = np.clip(np.minimum.reduce([X-x0-20, x1-20-X, Y-y0-20, y1-20-Y])/250, 0, 1); return lire(Z["zl"], "loin", X, Y)*(1-k)+lire(Z["zf"], "fleuve", X, Y)*k
def nappe(name, az, r, z, mat, uv=False):
    A, R = np.meshgrid(np.radians(az), r); X, Y = C0[0]+np.sin(A)*R, C0[1]+np.cos(A)*R; H, W = X.shape; V = np.stack([X, Y, z(X, Y)], -1).reshape(-1, 3); i = (np.arange(H-1)[:, None]*W+np.arange(W-1)).ravel(); F = np.stack([i, i+W, i+W+1, i+1], -1)
    if uv: F = F[V[F][:, :, 2].max(1) > K.EAU-1.5]
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(f4).ravel()); me.loops.add(4*len(F)); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, 4*len(F), 4)); me.polygons.foreach_set("use_smooth", [True]*len(F))
    if uv:
        P = V[F.ravel()]
        for n, (x0, x1, y0, y1, _m) in GR.items(): me.uv_layers.new(name=n).data.foreach_set("uv", np.c_[(P[:, 0]-x0)/(x1-x0), (P[:, 1]-y0)/(y1-y0)].astype(f4).ravel())
    me.materials.append(mat); me.update(calc_edges=True); return link(bpy.data.objects.new(name, me))
def mat_sol():
    m = material("sol", (.1, .1, .1), 1.0, Specular_IOR_Level=0.0); N, L = noeuds(m); p = principled(m); col = None
    for n in ("loin", "fleuve", "ville"):
        u = N.new("ShaderNodeUVMap"); u.uv_map = n; t = N.new("ShaderNodeTexImage"); t.image = image(D+"/sol_%s.png" % n); t.extension = "CLIP"; L.new(u.outputs[0], t.inputs[0])
        if col is None: t.extension = "EXTEND"; col = t.outputs[0]; continue
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(t.outputs["Alpha"], x.inputs[0]); L.new(col, x.inputs[6]); L.new(t.outputs[0], x.inputs[7]); col = x.outputs[2]
    L.new(col, p.inputs["Base Color"]); return m
if PAYS: nappe("terre", np.arange(K.CAP-45, K.CAP+45.01, .11), 330*1.0052**np.arange(0, 930), sol_z, mat_sol(), True)
# ---------------------------------------------------------------- fleuve : eau limoneuse ; rugosité et teinte suivent les lignes de courant ; rides non résolues = rugosité
def mat_eau():
    m = material("fleuve", (.07, .062, .036), .24, IOR=1.333, Specular_IOR_Level=.5); N, L = noeuds(m); p = principled(m); g = N.new("ShaderNodeNewGeometry"); mp = N.new("ShaderNodeMapping"); mp.vector_type = "TEXTURE"; x0, x1, y0, y1, _ = GR["fleuve"]; mp.inputs["Location"].default_value = (x0, y0, 0); mp.inputs["Scale"].default_value = (x1-x0, y1-y0, 1); L.new(g.outputs["Position"], mp.inputs[0])
    t = N.new("ShaderNodeTexImage"); t.image = image(D+"/courant.png", True); t.extension = "EXTEND"; L.new(mp.outputs[0], t.inputs[0]); s = N.new("ShaderNodeSeparateColor"); L.new(t.outputs[0], s.inputs[0])
    def mr(v, a, b, c, d): r = N.new("ShaderNodeMapRange"); L.new(v, r.inputs[0]); [setattr(r.inputs[i+1], "default_value", q) for i, q in enumerate((a, b, c, d))]; return r.outputs[0]
    L.new(mr(s.outputs[1], .22, .80, .17, .33), p.inputs["Roughness"]); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(mr(s.outputs[2], .2, .8, 0, 1), x.inputs[0]); x.inputs[6].default_value = (.052, .050, .030, 1); x.inputs[7].default_value = (.098, .082, .046, 1); tf = N.new("ShaderNodeTexImage"); tf.image = image(D+"/fond.png", True); tf.extension = "EXTEND"; L.new(mp.outputs[0], tf.inputs[0]); y = N.new("ShaderNodeMix"); y.data_type = "RGBA"; L.new(mr(tf.outputs[0], 0, 1, 0, .85), y.inputs[0]); L.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (.27, .215, .125, 1); L.new(y.outputs[2], p.inputs["Base Color"])
    h = None
    for e, q in ((.045, 1.0), (.013, 3.2)):                               # houles molles de 20 et 75 m, à peine sensibles : elles cassent les reflets
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = e; n.inputs["Detail"].default_value = 2.0; L.new(g.outputs["Position"], n.inputs["Vector"]); a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = q; L.new(n.outputs[0], a.inputs[0])
        if h is not None: L.new(h, a.inputs[2])
        else: a.inputs[2].default_value = 0
        h = a.outputs[0]
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.0; b.inputs["Distance"].default_value = .28; L.new(h, b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); return m
EAU_ = None if not PAYS else nappe("eau", np.arange(K.CAP-60, K.CAP+60.1, 2.0), np.r_[1, 200*1.12**np.arange(50)], lambda X, Y: np.full(X.shape, K.EAU), mat_eau())
# ---------------------------------------------------------------- maisons, ponts
def mat_teinte(name, rough, metal=0.0, var=0.0):
    m = material(name, (.5, .5, .5), rough, metal); N, L = noeuds(m); a = N.new("ShaderNodeAttribute"); a.attribute_name = "teinte"; L.new(a.outputs["Color"], principled(m).inputs["Base Color"])
    if var: g, r = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMapRange"); L.new(g.outputs["Random Per Island"], r.inputs[0]); r.inputs[3].default_value, r.inputs[4].default_value = rough-var, rough+var; L.new(r.outputs[0], principled(m).inputs["Roughness"])
    return m
W = np.load(D+"/maisons.npz") if PAYS else None
if PAYS: link(maille("maisons", W["V"], W["C"], W["M"], [mat_teinte("murs", .9), mat_teinte("toles", .44, .45, .14)]))
BETON = material("beton", (.42, .40, .36), .85); GOUDRON = material("goudron", (.10, .098, .095), .8)
def pont(a, b, larg=9.5, zt=36.5, travee=38.0):
    """tablier droit sur piles, garde-corps ; rampes vers les deux rives"""
    a, b = np.array(a, float), np.array(b, float); d = b-a; Lg = np.hypot(*d); t = d/Lg; q, m = [], []
    def add(x, k): q.append(x); m.append(np.full(len(x), k))
    c = (a+b)/2; add(boite((*c, zt-2.0), Lg+30, larg*.62, 1.5, t), 0); add(boite((*c, zt-.55), Lg+30, larg, .6, t), 0); add(boite((*c, zt+.06), Lg+30, larg-2.4, .04, t), 1)
    for s in (-1, 1): o = np.array([-t[1], t[0]])*s*(larg/2-.15); add(boite((*(c+o), zt), Lg+30, .22, 1.05, t), 0)
    for x in np.arange(travee*.6, Lg-5, travee): p = a+t*x; add(boite((*p, K.EAU-4), 1.6, larg*.5, zt-K.EAU+2.2, t), 0); add(boite((*p, zt-2.9), 2.4, larg*.85, 1.0, t), 0); add(boite((*p, K.EAU-4), 4.2, larg*.8, 5.0, t), 0)
    for e, s in ((a, -1), (b, 1)):                                        # remblai d'accès
        for k in range(9): p = e+t*s*(15+k*13); z = float(sol_z(np.array([p[0]]), np.array([p[1]]))[0]); h = lerp(zt-.2, z+.4, min(1, (k+.5)/9)); add(boite((*p, z-2), 13.4, larg+1.5, max(.3, h-z+2), t), 1 if h-z < .8 else 0)
    return link(maille("pont", np.concatenate(q), M=np.concatenate(m), mats=(BETON, GOUDRON)))
for p in K.PONTS if PAYS else (): pont(*p)
# ---------------------------------------------------------------- feuillages
def feuille(name, c1, c2, glow=.42, attr=False):
    """feuille mince, translucide ; teinte entre c1 et c2 selon l'arbre (hasard de l'instance) et la touffe"""
    m = material(name, c1, .60, Specular_IOR_Level=.20); N, L = noeuds(m); p = principled(m); p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = glow
    if attr: a = N.new("ShaderNodeAttribute"); a.attribute_name = "teinte"; L.new(a.outputs["Color"], p.inputs["Base Color"]); return m
    oi, g, x, a, b = (N.new(k) for k in ("ShaderNodeObjectInfo", "ShaderNodeNewGeometry", "ShaderNodeMix", "ShaderNodeMath", "ShaderNodeMath")); x.data_type = "RGBA"; a.operation = "MULTIPLY"; a.inputs[1].default_value = .70; b.operation = "MULTIPLY_ADD"; b.inputs[1].default_value = .30
    L.new(oi.outputs["Random"], a.inputs[0]); L.new(g.outputs["Random Per Island"], b.inputs[0]); L.new(a.outputs[0], b.inputs[2]); L.new(b.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*c1, 1); x.inputs[7].default_value = (*c2, 1); L.new(x.outputs[2], p.inputs["Base Color"]); return m
TEINTES = [((.018, .046, .012), (.058, .108, .024)), ((.030, .062, .014), (.105, .142, .028)), ((.013, .035, .015), (.040, .080, .026)), ((.052, .072, .017), (.160, .160, .038)), ((.050, .064, .034), (.120, .138, .070)), ((.080, .048, .020), (.190, .100, .036))]      # vert, vert clair, sombre, jaune-vert, gris-vert, jeunes feuilles rousses (okoumé)
VERT = [feuille("feuille%d" % i, a, b) for i, (a, b) in enumerate(TEINTES)]; BOIS = material("ecorce", (.095, .080, .064), .95); CLAIR = material("ecorce_claire", (.24, .21, .175), .9)
def fusion(name, F, mat, B, bois=BOIS): return maille(name, np.concatenate([F, B]), M=np.r_[np.zeros(len(F)), np.ones(len(B))], mats=(mat, bois))
def houppier(R, H, n, s, plat, lobes, vide, nt=20):
    """nuage de feuilles d'un arbre de canopée : lobes, touffes sur les lobes, feuilles sur les touffes ; → quadrilatères et centres des lobes"""
    k = int(rng.integers(*lobes)); g = np.arange(k)*2.39996+rng.random()*6; r0 = R*.78*np.sqrt((np.arange(k)+.3)/k); c = np.c_[r0*np.cos(g), r0*np.sin(g), H*(.95-.10*rng.random(k))-R*plat*.5-(r0/R)**2*R*plat*(.5+.6*rng.random(k))]; ra = R*(.28+.19*rng.random(k))*(1.15-.35*r0/R)
    i = np.repeat(np.arange(k), nt); d = unit(rng.normal(size=(k*nt, 3))); d[:, 2] = np.where(d[:, 2] < -.3, -d[:, 2], d[:, 2]); q = c[i]+d*ra[i][:, None]*np.array([1, 1, plat+.1])*(.84+.26*rng.random(k*nt))[:, None]; tr = ra[i]*(.22+.18*rng.random(k*nt)); ok = rng.random(k*nt) > vide; q, tr, d = q[ok], tr[ok], d[ok]
    j = rng.integers(0, len(q), n); e = unit(rng.normal(size=(n, 3))+.9*d[j]); P = q[j]+e*tr[j][:, None]*(.45+.65*rng.random(n)**.6)[:, None]; nn = unit(.6*e+np.array([0, 0, .7])+rng.normal(0, .5, (n, 3))); t = unit(np.cross(nn, rng.normal(size=(n, 3)))); b = np.cross(nn, t); u = s*(.55+.9*rng.random(n))[:, None]; return np.stack([P-t*u, P+b*u*.55-nn*u*.1, P+t*u-nn*u*.2, P-b*u*.55-nn*u*.1], 1), c
def arbre(name, R, H, n, s, mat, plat=.8, lobes=(7, 11), vide=.05, bois=BOIS, cotes=5):
    F, c = houppier(R, H, int(n*Q), s/Q**.5, plat, lobes, vide, 34 if n > 50000 else 20); B = [barre((0, 0, -8), (.1, .1, H*.55), R*.052, R*.034, cotes)]
    for v in c: h0 = np.array([.1, .1, min(H*rng.uniform(.36, .62), v[2]-.1*R)]); mi = h0*.5+v*.5+np.array([0, 0, -.07*R])+rng.normal(0, .06*R, 3); B += [barre(h0, mi, R*.024, R*.015, cotes), barre(mi, v, R*.015, R*.005, cotes)]
    return fusion(name, F, mat, np.concatenate(B), bois)
def palmier(name, H, n=22, fin=1, lg=(3.6, 5.0)):
    base = np.array([rng.normal(0, .05*H), rng.normal(0, .05*H), H]); T = [(np.array([0, 0, -8.0]), .26), (base*np.array([.25, .25, .4]), .20), (base*np.array([.6, .6, .75]), .17), (base, .16)]; B = [barre(a[0], b[0], a[1], b[1], 5) for a, b in zip(T[:-1], T[1:])]; F = []; ns = 9*fin
    for k in range(n):
        a = k*2.39996+rng.normal(0, .15); el = rng.uniform(-.45, 1.25); Lg = rng.uniform(*lg); h = np.array([math.cos(a), math.sin(a), 0]); t = np.linspace(0, 1, ns+1); P = base+h*(t*Lg*math.cos(el*.7))[:, None]*.95+np.array([0, 0, 1.0])*(math.sin(el)*t*Lg*.9-(1.8+.9*rng.random())*t**2.0*Lg*.42)[:, None]; T_ = unit(np.gradient(P, axis=0)); c = unit(np.cross(T_, [0, 0, 1.0]))
        for i in range(1, ns+1):
            w = 1.05*math.sin(math.pi*min(1, .16+.84*i/(ns+1.0)))**.7*lg[1]/5
            for sg in (-1, 1):
                for m_ in (0, .5): p0 = P[i-1]*(1-m_)+P[i]*m_; dw = w*rng.uniform(.30, .55); F.append([p0, p0+T_[i]*.20/fin, p0+c[i]*sg*w*.62+T_[i]*(.42/fin+.1)-np.array([0, 0, dw]), p0+c[i]*sg*w*.60+T_[i]*(.28/fin+.1)-np.array([0, 0, dw])])
    return fusion(name, np.array(F), VERT[1], np.concatenate(B))
def paysage():
    T_ = np.load(D+"/semis.npz"); FO = T_["foret"]
    # forêt : deux finesses (feuilles de 46 cm jusqu'à 1,8 km, de 90 cm ensuite), six teintes, trois formes par teinte
    FORMES = [(6.4, 23, .85, (9, 13), .03), (7.8, 26, .72, (11, 16), .05), (5.4, 21, 1.0, (8, 11), .05)]
    def famille(pref, n, s): return [arbre("%s%d%d" % (pref, g, i), R*(1.12 if g == 1 else .95 if g == 5 else 1), H+(2 if g == 3 else 0), n, s, VERT[g], p, l, v) for g in range(6) for i, (R, H, p, l, v) in enumerate(FORMES)]
    FA, FB = famille("a", 3000, .50), famille("b", 820, .98); GA = [arbre("ga%d" % i, R, H, n, s, VERT[g], p, l, v, CLAIR) for i, (R, H, n, s, g, p, l, v) in enumerate([(11.5, 38, 4200, .58, 1, .48, (13, 18), .10), (10.0, 41, 3600, .56, 0, .55, (11, 16), .14), (12.5, 36, 4200, .60, 2, .42, (14, 19), .08)])]
    esp = FO[:, 4].astype(int); esp = np.where(esp == 4, np.where(rng.random(len(esp)) < .5, 4, 1), esp); esp = np.where((esp == 5) & (rng.random(len(esp)) < .52), 0, esp); num = esp*3+rng.integers(0, 3, len(esp)); ge = FO[:, 5] > 0; pr = FO[:, 6] < 1900
    def sem(nom, objs, P, s, pick, enf=.8, dev=.10):
        n = len(P); s = np.asarray(s); scatter(nom, objs, P[:, :3]-np.array([0, 0, enf]), np.c_[rng.normal(0, .035, (n, 2)), rng.random(n)*6.283], np.c_[s*rng.uniform(1-dev, 1+dev, n), s*rng.uniform(1-dev, 1+dev, n), s*rng.uniform(1-dev, 1+dev, n)], pick)
    for nom, objs, k in (("foret_a", FA, pr & ~ge), ("foret_b", FB, ~pr & ~ge)): sem(nom, objs, FO[k], FO[k, 3], num[k])
    sem("grands", GA, FO[ge], .82+.20*rng.random(ge.sum()), rng.integers(0, 3, ge.sum()))
    # lisière, ville
    LI, VI = T_["lisiere"], T_["ville"]; BU = [arbre("bu%d" % i, R, H, 520, .42, VERT[g], .95, (6, 9), 0, cotes=3) for i, (R, H, g) in enumerate([(3.0, 6.2, 0), (3.6, 7.4, 1), (2.6, 5.2, 2), (3.2, 6.6, 3)])]; sem("lisiere", BU, LI, LI[:, 3], None, 1.0)
    MA = [arbre("ma%d" % i, R, H, 620, .62, VERT[g], .82, (6, 10), .02, cotes=3) for i, (R, H, g) in enumerate([(4.8, 9.5, 0), (5.4, 10.5, 2), (4.0, 8.6, 1), (4.4, 9.8, 3)])]; PA = [palmier("pa%d" % i, H) for i, H in enumerate((8.5, 11, 13))]
    for k, objs, q in ((0, MA, 1.0), (1, PA, 1.0), (2, BU, .55)): t = VI[VI[:, 4] == k]; sem("ville%d" % k, objs, t, t[:, 3]*q, None)
    # plaques de forêt au loin : soixante couronnes chacune, teinte par arbre
    def plaque(name, c=74.0):
        n = int(c/8.8); F, C = [], []
        for i in range(n):
            for j in range(n):
                x, y = (i+.5+rng.normal(0, .26))*c/n-c/2, (j+.5+rng.normal(0, .26))*c/n-c/2; e = rng.uniform(.78, 1.30)*(1.5 if rng.random() < .03 else 1); q, _ = houppier(6.2*e, 22*(.55+.45*e), 95, 1.75, .85, (5, 8), 0, 9); g = rng.choice(6, p=[.30, .22, .24, .13, .07, .04]); a, b = (np.array(v) for v in TEINTES[g]); t = rng.random()*.7+rng.random(len(q))[:, None]*.3; co = a*(1-t)+b*t; F.append(q+np.array([x, y, 0])); C.append(co)
        c = np.concatenate(C); return maille(name, np.concatenate(F), C=np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055)*255, mats=(FEU,))
    FEU = feuille("feuille_plaque", (0, 0, 0), (0, 0, 0), attr=True); PL = T_["plaques"]; n = len(PL); scatter("plaques", [plaque("pl%d" % i) for i in range(7)], PL[:, :3]-np.array([0, 0, 3.0]), rng.integers(0, 4, n)*math.pi/2+rng.normal(0, .06, n), PL[:, 3])
    return len(FO)+len(LI)+len(VI)+len(PL)
rng = np.random.default_rng(31); NB = paysage() if PAYS else 0
rng = np.random.default_rng(77)
# ---------------------------------------------------------------- la crête du début : cimes qui dépassent de la brume, à 15 ou 30 m sous l'appareil
def crete():
    """points le long de la trajectoire : s (m) depuis le départ, u (m) vers la droite ; hauteur des cimes comptée depuis l'appareil"""
    s, u = np.meshgrid(np.arange(18, 240, 10.2), np.arange(-270, 271, 10.2)); s, u = (q.ravel()+rng.normal(0, 3.0, q.size) for q in (s, u)); ok = (np.abs(u) < 26+(s+30)*.72) & (s < 233-.0005*u*u+9*np.sin(u*.05)); s, u = s[ok], u[ok]
    on = np.sin(s*.043+1.3)*np.cos(u*.031+.4)+.55*np.sin(s*.021-u*.047+2.1); h = 12.5-4.4*on-7.5*np.clip((np.abs(u-6)-20)/50, 0, 1.25)+13*np.clip((s-176)/56, 0, 1)**1.2+rng.normal(0, 1.9, len(s)); return s, u, h
def cimes():
    s_, u_, h_ = crete(); base = K.DEBUT+K.AV*s_[:, None]+K.DR*u_[:, None]; haut_ = lambda x: K.camera(1+(LAST-1)*np.interp(x, [K.avance(f) for f in range(1, LAST+1)], np.linspace(0, 1, LAST)))[0][2]; zc = np.array([haut_(x) for x in s_])
    NP = [arbre("n%d" % i, R, H, n, .155, VERT[g], p, l, v, b, 7) for i, (R, H, n, g, p, l, v, b) in enumerate([(7.6, 25, 105000, 0, .95, (12, 17), .05, BOIS), (9.4, 29, 125000, 1, .80, (16, 22), .07, CLAIR), (6.2, 23, 80000, 2, 1.10, (10, 14), .02, BOIS), (8.4, 27, 110000, 3, .90, (13, 19), .08, BOIS), (7.4, 25, 90000, 5, .85, (12, 16), .16, CLAIR)])]
    HN = np.array([25, 29, 23, 27, 25.0]); k = rng.choice(5, len(s_), p=[.31, .24, .25, .14, .06]); e = rng.uniform(.80, 1.14, len(s_)); P = np.c_[base[:, :2], zc-h_-HN[k]*e]; scatter("crete", NP, P, np.c_[rng.normal(0, .06, (len(s_), 2)), rng.random(len(s_))*6.283], np.c_[e, e, e*rng.uniform(.92, 1.08, len(s_))], k)
    GE = [arbre("g%d" % i, R, H, 150000, .165, VERT[g], .50, (17, 24), .20, CLAIR, 8) for i, (R, H, g) in enumerate([(12.5, 40, 1), (10.8, 44, 0)])]; PN = [palmier("pn%d" % i, H, 26, 3, (4.6, 6.4)) for i, H in enumerate((24, 28))]
    for nom, objs, L_ in (("emergents", GE, EM), ("palmes", PN, PQ)): L_ = np.array(L_, float); b_ = K.DEBUT+K.AV*L_[:, :1]+K.DR*L_[:, 1:2]; zz = np.array([haut_(x) for x in L_[:, 0]]); scatter(nom, objs, np.c_[b_[:, :2], zz-L_[:, 2]-L_[:, 4]], None, None, L_[:, 3].astype(int))
    return len(s_)
EM = [(62, -29, -1.5, 0, 40), (98, 27, -3.0, 1, 44), (146, -40, -2.0, 1, 44), (104, 74, -7.0, 0, 40), (176, 40, 3.0, 0, 40), (128, -92, -9.0, 0, 40), (204, -24, 8.0, 1, 44), (226, 58, 9.0, 0, 40)]      # émergents : s, u, cime sous l'appareil, modèle, hauteur
PQ = [(56, 12, 7.0, 0, 26), (82, -11, 7.5, 1, 30), (116, -27, 2.0, 0, 26), (124, 9, 7.0, 1, 30), (140, 46, 0.0, 0, 26), (168, -9, 9.0, 0, 26), (196, 18, 11.0, 1, 30)]
if CRETE: NB += cimes()
# ---------------------------------------------------------------- lumière et caméra
w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); e_, bg, o_ = (N.new(x) for x in ("ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld")); e_.image = bpy.data.images.load(D+"/ciel.hdr"); tc, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = math.radians(K.CIEL_ROT); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], e_.inputs[0]); L.new(e_.outputs[0], bg.inputs[0]); L.new(bg.outputs[0], o_.inputs[0]); bg.inputs[1].default_value = 1.0
so = sun(Vector(K.SUN), 9.5, (1, .77, .52), 1.2); S.render.film_transparent = True
if PAYS:                                                                  # l'eau reçoit le soleil sans le refléter : son reflet, animé, est calculé à la finition
    s2 = sun(Vector(K.SUN), 9.5, (1, .77, .52), 1.2, "soleil_eau"); s2.visible_glossy = False
    for o_, etat in ((so, "EXCLUDE"), (s2, "INCLUDE")): c_ = bpy.data.collections.new("lien_"+etat); c_.objects.link(EAU_); o_.light_linking.receiver_collection = c_; c_.collection_objects[0].light_linking.link_state = etat
C = camera(K.FOC, None, 36.0, (.5, 60000))
def animate(f): m = Matrix(K.matrice(f).tolist()); C.location = m.to_translation(); C.rotation_quaternion = m.to_quaternion()
print("INFO sommets", sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"), "instances", NB, flush=True)
COUCHE_C = [bpy.data.objects[n] for n in ("crete", "emergents", "palmes")] if CRETE else []; COUCHE_P = [o for o in S.collection.objects if o.type == "MESH" and o not in COUCHE_C]
def montrer(c, p):
    for o in COUCHE_C: o.hide_render = not c
    for o in COUCHE_P: o.hide_render = not p
def before(out):
    """carte d'ombre de la crête (rayons dans la brume), puis, en épreuve, la couche des cimes des images demandées"""
    if not CRETE: return
    montrer(True, False); p = out+"/soleil"; m = K.DEBUT+K.AV*120
    if not os.path.exists(p+".exr") or os.path.getmtime(p+".exr") < max(os.path.getmtime(ICI+"/"+x) for x in ("n5.py", "n5_commun.py")): sun_map(Vector(K.SUN), Vector((m[0], m[1], 335.0)), 215, p, 1500)
    if PASSE == "crete": return
    A = parse(); fr = [int(x) for x in A.still.split(",")] if A.still else list(range(*(int(x)+i for i, x in enumerate(A.frames.split("-"))), A.step)); os.makedirs(out+"/crete", exist_ok=True); r = S.render
    for f in fr:
        q = out+"/crete/%04d.exr" % f
        if os.path.exists(q): os.remove(q)
        if f > K.F_CRETE: continue
        S.frame_set(f); r.filepath = q[:-4]+"_part"; t = time.time()
        with turn(): bpy.ops.render.render(write_still=True)
        os.replace(q[:-4]+"_part.exr", q); print("INFO couche des cimes, image %d : %.1f s avec l'attente" % (f, time.time()-t), flush=True)
    montrer(False, True)
if __name__ == "__main__": run("n5", LAST, animate, [C], bounces=(4, 2, 2, 2, 4), before=before)
