"""Plan n10b « Le pays » (24 i/s, 153 images) : on franchit la porte de la forteresse, on s'élève au-dessus de la côte, l'appareil bascule à la verticale et le paysage devient le drapeau.
Blender calcule la terre (forêt, sable, route, pirogue, billes de bois) et, à part, la porte de p2 vue de l'intérieur (n10b_porte.py). Mer, écume, ciel, air, oiseaux, ombre de nuage et étalonnage : n10b_fini.py.
PASSE=porte : la porte seule, fond transparent, flou de mouvement (images 1 à F_PORTE, toutes). PASSE=paysage : le reste. Sans PASSE (épreuves), les deux à la suite. LEGER=1 : arbres simplifiés."""
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "tools"), ICI]
from b3d import *
import numpy as np, n10b_commun as K, n10b_prep_donnees as PD
S = reset(); D = K.DON; LAST = K.LAST; PASSE = os.environ.get("PASSE", ""); PAYS, PORTE = PASSE != "porte", PASSE != "paysage"; LEGER = bool(os.environ.get("LEGER")); f4 = np.float32
import n10b_arbres as A
rng = np.random.default_rng(17)
# ---------------------------------------------------------------- relief
def vnoise(x, y, f, g):
    x, y = np.asarray(x, float)*f, np.asarray(y, float)*f; xi, yi = np.floor(x), np.floor(y); u, v = x-xi, y-yi; u, v = u*u*(3-2*u), v*v*(3-2*v); h = lambda a, b: (np.sin(a*127.1+b*311.7+g*74.7)*43758.5453) % 1.0
    return (h(xi, yi)*(1-u)+h(xi+1, yi)*u)*(1-v)+(h(xi, yi+1)*(1-u)+h(xi+1, yi+1)*u)*v
def fbm(x, y, f, g, o=4): return sum(vnoise(x, y, f*2**k, g+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def pas_(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def monde(x, v): c, p = K.cote(x); return c-K.B+np.asarray(v, float)*np.sqrt(1+p*p)
def cap(x, v): return pas_(np.asarray(x, float)-.55*np.maximum(np.asarray(v, float), 0), K.XCAP-160, K.XCAP+30)            # la terre s'arrête au cap
def sol_z(x, v, y=None):
    y = monde(x, v) if y is None else y; h = pas_(v, 130, 900)*(12+58*fbm(x, y, 1/620, 3)**1.6)+pas_(v, 900, 4500)*150*fbm(x, y, 1/2300, 9)**1.8; z = K.profil(v)+h; k = cap(x, v); return z*(1-k)-4.0*k
def nappe(name, xs, vs, z, mat, uv=False):
    X, V = np.meshgrid(xs, vs); Y = monde(X, V); P = np.stack([X, Y, z(X, V)], -1).reshape(-1, 3); n, w = len(vs), len(xs); i = (np.arange(n-1)[:, None]*w+np.arange(w-1)).ravel(); F = np.stack([i, i+1, i+w+1, i+w], -1); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(f4).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if uv: q = np.stack([(X-PD.X0)/(PD.X1-PD.X0), (V-PD.VB)/(PD.VH-PD.VB)], -1).reshape(-1, 2); me.uv_layers.new(name="UVMap").data.foreach_set("uv", q[F.ravel()].astype(f4).ravel())
    me.materials.append(mat); me.update(calc_edges=True); return link(bpy.data.objects.new(name, me))
def crois(a, b, d0, r):
    x = [a]; d = d0
    while x[-1] < b: x.append(x[-1]+d); d *= r
    return np.array(x)
def mat_sable():
    m = material("sable", (.5, .35, .16), .92, Specular_IOR_Level=.25); N, L = m.node_tree.nodes, m.node_tree.links; p = principled(m); u = N.new("ShaderNodeUVMap"); u.uv_map = "UVMap"; o = []
    for f, data in (("plage_c.png", False), ("plage_h.png", True)):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(D+"/"+f); t.extension = "MIRROR"; t.interpolation = "Cubic" if data else "Linear"
        if data: t.image.colorspace_settings.name = "Non-Color"
        L.new(u.outputs[0], t.inputs[0]); o.append(t.outputs[0])
    L.new(o[0], p.inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.0; b.inputs["Distance"].default_value = PD.H_MAX; L.new(o[1], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); return m
if PAYS:
    xs = np.r_[np.arange(-135, 170, 1.5), crois(170, K.XCAP+200, 2.0, 1.03)]; nappe("plage", xs, np.r_[np.arange(-8, 36.1, .5)], lambda X, V: np.where(V < -7.5, -.92, np.maximum(K.profil(V), -.9))*(1-cap(X, V))-4.0*cap(X, V), mat_sable(), True)
    HUMUS = material("sous_bois", (.030, .036, .014), 1.0, Specular_IOR_Level=0.0); xs = np.r_[np.arange(-135, 300, 9.0), crois(300, 14000, 12, 1.035)]; vs = np.r_[36.0, np.arange(42, 130, 8.0), crois(130, 13000, 10, 1.04)]; nappe("terre", xs, vs, sol_z, HUMUS)
# ---------------------------------------------------------------- route neuve : enrobé noir, bas-côtés de latérite, fossés enherbés
V_ROUTE = 59.5
def axe(x): return V_ROUTE+2.6*np.sin(np.asarray(x, float)/95.0+.6)+5.0*np.sin(np.asarray(x, float)/310.0)*pas_(x, 150, 500)
def route():
    lat = pbr("laterite", "red_laterite_soil_stones", 3.0, coords="Object", normal=1.0, rough=(.35, .6), tint=(1.10, .74, .56), blend=.2); noir = pbr("enrobe", "clean_asphalt", 3.2, coords="Object", normal=.7, rough=(-.02, .92), tint=(.20, .20, .215), blend=.2); herbe = material("talus", (.050, .082, .022), .95)
    xs = np.r_[np.arange(-135, 420, 3.0), crois(420, K.XCAP-250, 4, 1.02)]; a = axe(xs); P = []; prof = [(-9.2, .02, 2), (-6.6, .10, 2), (-6.0, .62, 0), (-3.75, .72, 0), (-3.62, .80, 1), (0, .90, 1), (3.62, .80, 1), (3.75, .72, 0), (6.0, .62, 0), (6.6, .10, 2), (9.2, .02, 2)]; r = np.random.default_rng(6); C = []; F, M = [], []
    for d, dz, _ in prof: ec = 0 if abs(d) < 3.7 else gauss_(r, len(xs))*(.10 if abs(d) < 4 else .35); v = a+d+ec; C.append(np.stack([xs, monde(xs, v), sol_z(xs, v)+dz], -1))
    n = len(xs); C = np.concatenate(C)
    for k in range(len(prof)-1): m = 1 if 4 <= k <= 5 else 0 if 2 <= k <= 7 else 2; i = np.arange(n-1); F.append(np.stack([k*n+i, k*n+i+1, (k+1)*n+i+1, (k+1)*n+i], -1)); M += [m]*(n-1)
    o = mesh("route", C, np.concatenate(F).tolist(), lat, False); o.data.materials.append(noir); o.data.materials.append(herbe); o.data.polygons.foreach_set("material_index", np.array(M, np.int32))
def gauss_(r, n, l=5): q = np.convolve(r.normal(size=n+2*l), np.hanning(2*l+1), "valid")[:n]; return q/max(q.std(), 1e-6)
if PAYS: route()
# ---------------------------------------------------------------- forêt
def famille():
    """modèles vus de près : (objets, rayon, hauteur, poids en forêt)"""
    k = .30 if LEGER else 1.0; T = []
    def a(nom, g, R, H, pal, poids, **p): q = {"nl": max(7, int(.70*R*R*(1-.38*p.get("ouvert", 0)))), **p}; T.append((A.arbre(nom, g, R, H, pal, fin=k, **q), R, H, poids))
    a("okoume1", 1, 5.4, 21, "okoume", 1.3, tr=.47, nf=82, s=.125); a("okoume2", 2, 6.3, 23.5, "okoume", .9, tr=.52, nf=88, s=.13, rousses=.30, ecorce=A.ECORCE_CLAIRE); a("okoume3", 3, 4.6, 19, "roux", .6, tr=.44, nf=80, s=.12, rousses=.10)
    a("sombre1", 4, 4.6, 18, "sombre", 1.1, tr=.36, nf=70, s=.105); a("sombre2", 5, 5.8, 21, "sombre", .8, tr=.58, nf=96, s=.14, plat=.62)
    a("limba1", 6, 5.0, 19, "clair", .75, tr=.55, nf=30, s=.19, asp=.32, mode="rosette", nt=26); a("limba2", 7, 5.7, 21, "bleu", .85, tr=.58, nf=32, s=.20, asp=.34, mode="rosette", nt=26); a("limba3", 8, 4.4, 17, "okoume", .7, tr=.46, nf=30, s=.16, asp=.30, mode="rosette", nt=24)
    a("fin1", 9, 5.6, 19.5, "clair", .75, tr=.62, nf=190, s=.070, asp=.40, mode="plume", plat=.45, ouvert=.35, nt=22); a("fin2", 10, 6.4, 22, "bleu", .7, tr=.66, nf=200, s=.075, asp=.40, mode="plume", plat=.42, ouvert=.45, nt=22)
    a("liane1", 11, 4.7, 15.5, "liane", .55, tr=.40, nf=74, s=.105, asp=.62, plat=.95, vide=.0); a("liane2", 12, 5.6, 17, "liane", .35, tr=.42, nf=74, s=.11, asp=.62, plat=.90, vide=.0)
    T += [(A.parasolier("parasol1", 13, 3.9, 14.5), 3.9, 14.5, .55), (A.parasolier("parasol2", 14, 3.2, 12.0), 3.2, 12.0, .45)]; G = []
    for q in (("geant1", 15, 8.4, 30, "okoume", 0, dict(tr=.58, nf=86, s=.135, ouvert=.85, plat=.42, ecorce=A.ECORCE_CLAIRE)), ("geant2", 16, 7.8, 28, "clair", 0, dict(tr=.72, nf=210, s=.078, asp=.40, mode="plume", ouvert=.9, plat=.36, ecorce=A.ECORCE_CLAIRE)), ("geant3", 17, 9.0, 31, "gris", 0, dict(tr=.62, nf=34, s=.20, asp=.34, mode="rosette", ouvert=.8, plat=.44, ecorce=A.ECORCE_CLAIRE))): a(*q[:6], **q[6])
    return T
def sous_etage():
    k = .35 if LEGER else 1.0; f = lambda n, g, R, H, pal, **p: (A.arbre(n, g, R, H, pal, fin=k, **{"nl": max(6, int(1.35*R*R)), "nt": 20, **p}), R, H)
    P = [f("petit1", 21, 2.6, 8.5, "sombre", tr=.36, nf=70, s=.10), f("petit2", 22, 2.9, 9.0, "okoume", tr=.40, nf=30, s=.16, asp=.32, mode="rosette"), f("petit3", 23, 2.3, 7.5, "liane", tr=.34, nf=70, s=.095, asp=.6, plat=.9), f("petit4", 24, 3.1, 9.5, "bleu", tr=.42, nf=76, s=.11)]
    B = [f("buis1", 31, 1.55, 2.7, "liane", tr=.27, nf=60, s=.080, asp=.6, plat=1.0, nl=9), f("buis2", 32, 1.30, 2.2, "okoume", tr=.26, nf=56, s=.080, plat=1.0, nl=8), f("buis3", 33, 1.85, 3.2, "clair", tr=.30, nf=26, s=.13, asp=.36, mode="rosette", plat=.9, nl=10), f("buis4", 34, 1.45, 2.4, "bleu", tr=.27, nf=60, s=.075, asp=.6, plat=1.0, nl=9)]
    return P, B
def poser(name, objs, P):
    """P : lignes (x, y, z, échelle, échelle en hauteur, angle, n° de modèle, penchant)"""
    P = np.asarray(P, float)
    if len(P): scatter(name, objs, P[:, :3], np.c_[rng.normal(0, .03, (len(P), 2)), P[:, 5]], np.c_[P[:, 3], P[:, 3], P[:, 4]], P[:, 6].astype(int))
def foret():
    T = famille(); objs = [t[0] for t in T]; R = np.array([t[1] for t in T]); H = np.array([t[2] for t in T]); w = np.array([t[3] for t in T]); nb = len(T)-3
    # ---- près : couronnes posées des plus grandes aux plus petites, chacune touche ses voisines
    x0, x1, v0, v1 = -128.0, 205.0, 30.0, 122.0; L_, pris = [], []
    def essai(n, tire, serre, vmin):
        for _ in range(n):
            i = tire(); e = rng.uniform(.80, 1.16); r = R[i]*e; x, v = rng.uniform(x0, x1), rng.uniform(v0, v1); h = H[i]*e*rng.uniform(.90, 1.10)
            if v < vmin+r*.75 or abs(v-axe(x)) < 7.6+r*.72: continue
            if pris: q = np.array(pris); d = np.hypot(q[:, 0]-x, q[:, 1]-v); g = q[:, 2]+r; m = np.where(np.abs(q[:, 3]-h) > 6.5, serre*.62, serre)
            if pris and (d < g*m).any(): continue
            pris.append((x, v, r, h)); L_.append((x, v, e, h/H[i], i))
    for x, v, i, e in ((-66, 41.5, nb, 1.0), (13, 43.0, nb+1, 1.0), (72, 40.5, nb+2, .92), (-14, 77, nb+2, 1.0), (118, 44, nb, 1.0), (150, 84, nb+1, 1.05), (-98, 82, nb+1, 1.0), (52, 92, nb, 1.0)): pris.append((x, v, R[i]*e, H[i]*e)); L_.append((x, v, e, e, i))
    p = w[:nb]/w[:nb].sum(); essai(5200, lambda: rng.choice(nb, p=p), .74, 28.5); essai(5200, lambda: rng.choice(nb, p=p*np.where(R[:nb] < 5.2, 1, 0)/(p*(R[:nb] < 5.2)).sum()), .66, 28.0)
    L_ = np.array(L_); poser("foret", objs, np.c_[L_[:, 0], monde(L_[:, 0], L_[:, 1]), sol_z(L_[:, 0], L_[:, 1])-.3, L_[:, 2], L_[:, 3], rng.random(len(L_))*math.tau, L_[:, 4]])
    # ---- lisière : le bord vu à la verticale doit tomber à y = +12,6 ; recul calculé d'après la hauteur et le rayon
    PE, BU = sous_etage(); bord = lambda ye, r, h: ye*(120-h)/120+r
    def rang(M, pas, ye, ec, prob, e0=.75, e1=1.2, abs_=False):
        out = []; x = -128.0
        while x < 205:
            x += pas*rng.uniform(.7, 1.3)
            if rng.random() > prob: continue
            i = rng.integers(len(M)); e = rng.uniform(e0, e1); q = rng.normal(0, ec); q = abs(q) if abs_ else q; r, h = M[i][1]*e, M[i][2]*e; v = bord(ye+q, r, h)+K.B; out.append((x, monde(x, v), sol_z(x, v)-.15, e, e*rng.uniform(.85, 1.15), rng.random()*math.tau, i))
        return out
    poser("buissons", [b[0] for b in BU], rang(BU, 1.45, 12.62, .38, .93)+rang(BU, 1.9, 14.3, .7, .9, .9, 1.35)+rang(BU, 2.4, 16.8, 1.2, .8, 1.0, 1.5)); poser("petits", [b[0] for b in PE], rang(PE, 3.9, 13.7, .9, .80, .70, 1.1, True)+rang(PE, 4.4, 17.5, 1.3, .85, .8, 1.2)); LI = [A.liseron("lis%d" % i, 50+i) for i in range(3)]; q = np.array(rang([(l, 1.0, .1) for l in LI], 2.1, 12.05, .45, .85, .7, 1.5)); poser("liserons", LI, q)
    # ---- cocotiers penchés vers la mer, palmiers à huile, arbre mort
    CO = [A.palmier("coco%d" % i, 60+i, h, n, lg, pe) for i, (h, n, lg, pe) in enumerate([(10.5, 27, (4.3, 5.2), (.8, -2.0)), (8.6, 25, (4.0, 4.9), (-.9, -1.6)), (12.2, 28, (4.4, 5.3), (1.6, -1.2)), (9.6, 26, (4.2, 5.0), (.2, -2.6))])]; q = []
    for x, y, i, e in ((-86, 15.6, 0, 1.0), (-79.5, 18.8, 2, .95), (-50, 15.2, 3, 1.0), (-31, 16.8, 1, 1.05), (-25.5, 19.6, 2, .9), (5, 15.5, 0, .95), (27.5, 17.6, 1, 1.0), (33, 15.0, 3, 1.0), (59, 18.4, 2, .95), (64.5, 15.6, 0, 1.0), (86, 16.6, 1, 1.05), (91, 19.2, 3, .9), (109, 16, 0, 1), (123, 17, 1, 1), (131, 15.5, 3, 1), (149, 16.5, 2, 1), (166, 16, 0, 1), (183, 17, 1, 1), (-104, 16.5, 3, 1.0), (-116, 18, 1, 1.0)): q.append((x, y, sol_z(x, y+K.B)-.1, e, e, rng.normal(0, .35), i))
    poser("cocotiers", CO, q); HU = [A.palmier("elaeis%d" % i, 70+i, h, 38, (4.6, 5.8), (0, 0), "palme", 40, .72, .060, False, 5) for i, h in enumerate((10.0, 12.5))]; q = []
    for _ in range(60):
        x, v = rng.uniform(-125, 200), rng.uniform(33, 118); d = np.array([(abs(v-axe(x)))]); P_ = np.array(pris); k = np.hypot(P_[:, 0]-x, P_[:, 1]-v); j = k.argmin()
        if d[0] > 11 and k[j] > P_[j, 2]*.80: q.append((x, monde(x, v), sol_z(x, v), rng.uniform(.95, 1.2), rng.uniform(.95, 1.35), rng.random()*6.28, rng.integers(2)))
    poser("elaeis", HU, q); poser("morts", [A.mort("mort1", 80, 23, 5.5), A.mort("mort2", 81, 20, 4.6)], [(-39, monde(-39, 41), 2, 1, 1, .4, 0), (98, monde(98, 47), 2, 1, 1, 2.0, 1), (-92, monde(-92, 46), 2, 1, 1, 1.1, 1)])
    # ---- sous-bois au pied des grands arbres : bouche les trous
    st = 4.6; x, v = np.meshgrid(np.arange(-126, 204, st), np.arange(31, 122, st)); x, v = x.ravel()+rng.normal(0, 1.1, x.size), v.ravel()+rng.normal(0, 1.1, v.size); k = (np.abs(v-axe(x)) > 9.8) & (v-K.B > 17.5); x, v = x[k], v[k]; e = rng.uniform(1.0, 1.55, len(x)); poser("etage", [p_[0] for p_ in PE], np.c_[x, monde(x, v), sol_z(x, v)-.3, e, e*rng.uniform(1.0, 1.45, len(x)), rng.random(len(x))*6.28, rng.integers(0, 4, len(x))])
    n = 1500; x, v = rng.uniform(-128, 205, n), rng.uniform(27.5, 122, n); k = np.abs(v-axe(x)) > 9.5; x, v = x[k], v[k]; poser("fourre", [A.arbre("four%d" % i, 40+i, 2.3, 5.0, p_, fin=.22, nl=8, nt=16, tr=.4, nf=40, s=.12) for i, p_ in enumerate(("sombre", "okoume", "bleu"))], np.c_[x, monde(x, v), sol_z(x, v)-.4, rng.uniform(.7, 1.6, len(x)), rng.uniform(.6, 1.5, len(x)), rng.random(len(x))*6.28, rng.integers(0, 3, len(x))])
    # ---- à mi-distance : mêmes espèces, moins de feuilles
    FM = [(6.0, 20, "okoume", {}), (6.8, 23, "roux", dict(rousses=.2)), (5.0, 18, "sombre", {}), (6.2, 21, "clair", dict(mode="plume", plat=.45, s=.12)), (5.6, 19, "bleu", {}), (5.2, 17, "liane", {}), (4.6, 16, "gris", {}), (8.4, 29, "okoume", dict(ouvert=.7, plat=.45)), (5.8, 20, "sombre", dict(plat=.6)), (6.4, 21, "clair", {})]; MO = [A.arbre("mi%d" % i, 90+i, r, h, p_, fin=.10, **{"nl": int(.55*r*r), "nt": 18, "tr": .62, "nf": 80, "s": .16, **k_}) for i, (r, h, p_, k_) in enumerate(FM)]
    st = 7.4; gx, gv = np.meshgrid(np.arange(-70, 900, st), np.arange(28, 1000, st)); gx, gv = gx.ravel()+rng.normal(0, st*.27, gx.size), gv.ravel()+rng.normal(0, st*.27, gx.size); gy = monde(gx, gv); az = np.degrees(np.arctan2(gy-34, gx+92)); d = np.hypot(gx+92, gy-34); k = (az < 58) & (d < 850) & ((gx > 205) | (gv > 121)) & (np.abs(gv-axe(gx)) > 10.5) & (gv > 30.5); gx, gv, gy = gx[k], gv[k], gy[k]; n = len(gx); e = rng.uniform(.78, 1.22, n)*np.clip(.55+(gv-28)/40, .55, 1); poser("mi", MO, np.c_[gx, gy, sol_z(gx, gv, gy)-.4, e, e*rng.uniform(.85, 1.15, n), rng.random(n)*6.28, rng.choice(10, n, p=[.17, .11, .15, .10, .13, .08, .06, .03, .10, .07])]); nm = n
    # ---- au loin : carrés de soixante couronnes
    st = 68.0; gx, gy = np.meshgrid(np.arange(100, 12500, st), np.arange(-2600, 9000, st)); gx, gy = gx.ravel()+rng.normal(0, 7, gx.size), gy.ravel()+rng.normal(0, 7, gx.size); gv = K.vers_mer(gx, gy); d = np.hypot(gx+92, gy-34); az = np.degrees(np.arctan2(gy-34, gx+92)); k = (az < 50) & (az > -46) & (d > 860) & (gv > 62) & (cap(gx, gv) < .1); gx, gy, gv = gx[k], gy[k], gv[k]; n = len(gx); poser("loin", [A.plaque("pl%d" % i, 100+i) for i in range(7)], np.c_[gx, gy, sol_z(gx, gv, gy)-2.0, np.ones(n), rng.uniform(.9, 1.15, n), rng.integers(0, 4, n)*math.pi/2+rng.normal(0, .05, n), rng.integers(0, 7, n)])
    gx = crois(870, K.XCAP-60, 10, 1.0); gv = 38+rng.normal(0, 4, len(gx)); gx = np.repeat(gx, 3); gv = 34+np.tile([0, 11, 22], len(gx)//3)+rng.normal(0, 3, len(gx)); n = len(gx); e = rng.uniform(.8, 1.2, n); poser("frange", MO, np.c_[gx, monde(gx, gv), sol_z(gx, gv)-.4, e, e, rng.random(n)*6.28, rng.integers(0, 10, n)]); print("INFO arbres : %d de près, %d à mi-distance, %d carrés au loin" % (len(L_), nm, len(gy)), flush=True)
if PAYS: foret()
# ---------------------------------------------------------------- pirogue tirée au sec, billes de bois
def pirogue():
    n, m = 36, 13; V, C = [], []; t = np.linspace(0, 1, n+1); L_, larg, creux = 9.8, .58, .60; q = np.linspace(-1, 1, m)
    def coque(e, z0):
        P = []
        for u in t: s = 2*u-1; w = max(.012, larg*(1-abs(s)**2.6)**.75)-e; w = max(w, .006); lev = .34*abs(s)**3.0; P.append(np.stack([np.full(m, s*L_/2*(1-e*.03)), w*np.sign(q)*np.abs(q)**.72, z0+lev+(creux-z0)*np.abs(q)**2.4], -1))
        return np.array(P)
    ext, itr = coque(0, 0.0), coque(.045, .055); F = []; M = []
    for P, k, s in ((ext, 0, 1), (itr, 1, -1)):
        for i in range(n):
            for j in range(m-1): f = [P[i, j], P[i+1, j], P[i+1, j+1], P[i, j+1]]; F.append(f[::s]); M.append(2 if k == 0 and (j in (0, m-2)) else k)
    for i in range(n):
        for j in (0, m-1): F.append([ext[i, j], ext[i+1, j], itr[i+1, j], itr[i, j]]); M.append(3)
    def planche(x, w, z, e, k):
        for a in A.barre((x, -w, z), (x, w, z), e, None, 4): F.append(a); M.append(k)
    for x in (-3.4, -2.0, -.5, 1.1, 2.6): u = x/(L_/2); w = larg*(1-abs(u)**2.6)**.75-.03; planche(x, w, creux-.10+.34*abs(u)**3, .085, 3)
    for a in A.barre((-1.8, -.22, .47), (1.9, .16, .60), .022, .022, 6): F.append(a); M.append(3)                      # pagaie
    F.append([(1.85, .05, .60), (2.35, .10, .615), (2.36, .27, .625), (1.88, .25, .61)]); M.append(3); r = np.random.default_rng(3)
    for k in range(260): o = np.array([-1.25+r.normal(0, .28), r.normal(0, .13), .15+r.random()*.20]); d = r.normal(0, .12, 3)*np.array([1, 1, .3]); F.append(A.barre(o, o+d, .010, .010, 3)[0]); M.append(4)      # filet
    for a in A.barre((3.35, .05, .22), (3.35, .05, .52), .13, .12, 8): F.append(a); M.append(5)
    F.append([(3.24, -.06, .52), (3.46, -.06, .52), (3.46, .16, .52), (3.24, .16, .52)]); M.append(5)
    ms = [pbr("coque_ext", "weathered_planks", 2.2, coords="Object", blend=.3, tint=(.52, .60, .62)), pbr("coque_int", "weathered_planks", 2.0, coords="Object", blend=.3, tint=(.80, .62, .46)), material("liston", (.42, .085, .045), .7), pbr("bancs", "weathered_planks", 1.4, coords="Object", blend=.3, tint=(1.15, .98, .78)), material("filet", (.05, .12, .10), .9), material("bidon", (.62, .60, .55), .5)]
    o = maille_("pirogue", F, M, ms); x, v, a = PD.PIROGUE; o.location = (x, monde(x, v), float(K.profil(v))-.03); o.rotation_euler = (math.radians(6), math.radians(-math.degrees(math.atan(K.PENTE))*.55), math.radians(a)); return link(o)
def maille_(name, F, M, mats): o = A.maille(name, np.array([np.asarray(f, float) for f in F]), None, M, mats); return o
def billes():
    ec = material("bille", (.17, .125, .085), .9); N, L = ec.node_tree.nodes, ec.node_tree.links; p = principled(ec); tc, mp, no, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB"); mp.inputs["Scale"].default_value = (.35, 6, 6); no.inputs["Scale"].default_value = 2.2; no.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], no.inputs["Vector"]); L.new(no.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .32, (.060, .044, .030, 1), .70, (.31, .245, .175, 1); L.new(r.outputs[0], p.inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Distance"].default_value = .06; L.new(no.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); bout = material("bout", (.36, .20, .115), .85)
    for k, (x, v, a, l, d) in enumerate(((-54.0, 9.6, 9, 9.4, 1.05), (-48.2, 11.6, -14, 7.6, .92), (-41.5, 8.3, 24, 8.4, 1.15))):
        r_ = np.random.default_rng(k); n, m = 26, 28; t = np.linspace(-.5, .5, n+1); q = np.arange(m)*math.tau/m; ra = d/2*(1+.05*t[:, None]*(1 if k % 2 else -1)+.030*np.sin(3*q+k)+.022*np.sin(5*q+7*t[:, None]+k)+r_.normal(0, .008, (n+1, m))); P = np.stack([np.repeat((t*l)[:, None], m, 1), ra*np.cos(q), ra*np.sin(q)+.10*np.sin(t[:, None]*2.2+k)*d], -1); F, M = [], []
        for i in range(n):
            for j in range(m): F.append([P[i, j], P[i, (j+1) % m], P[i+1, (j+1) % m], P[i+1, j]]); M.append(0)
        for i in (0, n):
            c = P[i].mean(0)
            for j in range(0, m, 2): F.append([c, P[i, j], P[i, (j+1) % m], P[i, (j+2) % m]]); M.append(1)
        o = link(maille_("bille%d" % k, F, M, [ec, bout])); o.location = (x, monde(x, v), float(K.profil(v))+d*.36); o.rotation_euler = (r_.random()*6, 0, math.radians(a)); o.data.polygons.foreach_set("use_smooth", np.array(M) == 0)
if PAYS: pirogue(); billes()
# ---------------------------------------------------------------- lumière, caméra
w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); e_, bg, o_, tc, mp = (N.new(x) for x in ("ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld", "ShaderNodeTexCoord", "ShaderNodeMapping")); e_.image = bpy.data.images.load(D+"/lumiere.hdr"); mp.inputs["Rotation"].default_value[2] = math.radians(K.CIEL_ROT); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], e_.inputs[0]); L.new(e_.outputs[0], bg.inputs[0]); L.new(bg.outputs[0], o_.inputs[0])
SOL = sun(Vector(K.SUN.tolist()), K.F_SOLEIL, K.C_SOLEIL, .6); S.render.film_transparent = True; C = camera(K.FOC, None, K.CAPTEUR, (.08, 80000))
CP = camera(K.FOC, None, K.CAPTEUR, (.08, 400), "cam_porte"); S.camera = C
def animate(f):
    for c, m in ((C, K.matrice(f)), (CP, K.matrice_porte(f))): m = Matrix(m.tolist()); c.location = m.to_translation(); c.rotation_quaternion = m.to_quaternion()
COUCHE_P = [o for o in S.collection.objects if o.type == "MESH"]+[SOL]; COUCHE_G = []
if PORTE: import n10b_porte; COUCHE_G = n10b_porte.construire(K)+[sun(Vector((np.linalg.inv(K.T_PORTE)[:3, :3]@K.SUN).tolist()), K.F_SOLEIL, K.C_SOLEIL, .6, "soleil_porte")]
print("INFO sommets", sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"), flush=True)
def montrer(g, p):
    for o in COUCHE_G: o.hide_render = not g
    for o in COUCHE_P: o.hide_render = not p
    S.camera = CP if g else C; mp.inputs["Rotation"].default_value[2] = math.radians(K.CIEL_ROT-(90 if g else 0))      # la porte est calculée dans le repère de p2, tourné d'un quart de tour
def before(out):
    """épreuves : calcule d'abord la couche de la porte pour les images demandées, avec flou de mouvement"""
    if not COUCHE_G or PASSE == "porte": return
    P_ = parse(); fr = [int(x) for x in P_.still.split(",")] if P_.still else list(range(*(int(x)+i for i, x in enumerate(P_.frames.split("-"))), P_.step)); os.makedirs(out+"/porte", exist_ok=True); r = S.render; montrer(True, False); r.use_motion_blur = True; r.motion_blur_shutter = .5
    for f in fr:
        q = out+"/porte/%04d.exr" % f
        if os.path.exists(q): os.remove(q)
        if f > K.F_PORTE: continue
        S.frame_set(f); r.filepath = q[:-4]+"_part"; t = time.time()
        with turn(): bpy.ops.render.render(write_still=True)
        os.replace(q[:-4]+"_part.exr", q); print("INFO porte, image %d : %.1f s avec l'attente" % (f, time.time()-t), flush=True)
    montrer(False, True); r.use_motion_blur = False
if __name__ == "__main__": montrer(PASSE == "porte", PASSE != "porte"); run("n10b", LAST, animate, [C, CP], blur=.5 if PASSE == "porte" else 0.0, bounces=(4, 2, 2, 3, 4), before=before)
