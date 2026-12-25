"""Plan n10b « Le pays » (24 i/s, 153 images) : on franchit la porte de la forteresse, à côté de lui ; face à la côte, on avance, on s'élève, l'appareil bascule à la verticale et le paysage devient le drapeau.
Blender calcule la terre (forêt, sable, pirogue, trois personnes) et, à part, la porte de p2 vue de l'intérieur avec l'homme de dos (n10b_porte.py). Mer, écume, ciel, brume, oiseaux, ombre de nuage et étalonnage : n10b_fini.py.
PASSE=porte : la porte seule, fond transparent, flou de mouvement et de profondeur (images 1 à F_PORTE, toutes). PASSE=paysage : le reste. Sans PASSE (épreuves), les deux à la suite. LEGER=1 : arbres simplifiés."""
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
def monde(x, v): return np.asarray(v, float)-K.B+0*np.asarray(x, float)
def sol_z(x, v, y=None):
    y = monde(x, v) if y is None else y; return K.profil(v)+pas_(v, 110, 760)*(10+64*fbm(x, y, 1/560, 3)**1.5)+pas_(v, 700, 4200)*190*fbm(x, y, 1/1900, 9)**1.7
def nappe(name, xs, vs, z, mat, uv=False):
    X, V = np.meshgrid(xs, vs); Y = monde(X, V); P = np.stack([X, Y, z(X, V)], -1).reshape(-1, 3); n, w = len(vs), len(xs); i = (np.arange(n-1)[:, None]*w+np.arange(w-1)).ravel(); F = np.stack([i, i+1, i+w+1, i+w], -1); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(f4).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if uv: q = np.stack([(X-PD.X0)/(PD.X1-PD.X0), (V-PD.VB)/(PD.VH-PD.VB)], -1).reshape(-1, 2); me.uv_layers.new(name="UVMap").data.foreach_set("uv", q[F.ravel()].astype(f4).ravel())
    me.materials.append(mat); me.update(calc_edges=True); return link(bpy.data.objects.new(name, me))
def crois(a, b, d0, r):
    x = [a]; d = d0
    while x[-1] < b: x.append(x[-1]+d); d *= r
    return np.array(x)
def gauss_(r, n, l=5): q = np.convolve(r.normal(size=n+2*l), np.hanning(2*l+1), "valid")[:n]; return q/max(q.std(), 1e-6)
def mat_sable():
    m = material("sable", (.5, .35, .16), .92, Specular_IOR_Level=.25); N, L = m.node_tree.nodes, m.node_tree.links; p = principled(m); u = N.new("ShaderNodeUVMap"); u.uv_map = "UVMap"; o = []
    for f, data in (("plage_c.png", False), ("plage_h.png", True)):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(D+"/"+f); t.extension = "MIRROR"; t.interpolation = "Cubic" if data else "Linear"
        if data: t.image.colorspace_settings.name = "Non-Color"
        L.new(u.outputs[0], t.inputs[0]); o.append(t.outputs[0])
    L.new(o[0], p.inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.0; b.inputs["Distance"].default_value = PD.H_MAX; L.new(o[1], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); return m
def terrain():
    xs = np.arange(-186, 187, 1.5); nappe("plage", xs, np.arange(-8, 36.1, .5), lambda X, V: np.where(V < -7.5, -.92, np.maximum(K.profil(V), -.9)), mat_sable(), True)
    HUMUS = material("sous_bois", (.026, .034, .013), 1.0, Specular_IOR_Level=0.0); q = crois(190, 9800, 12, 1.05); xs = np.r_[-q[::-1], np.arange(-180, 181, 10.0), q]; vs = np.r_[36.0, np.arange(42, 130, 8.0), crois(130, 11800, 10, 1.04)]; nappe("terre", xs, vs, sol_z, HUMUS)
if PAYS: terrain()
# ---------------------------------------------------------------- forêt
ECH = .62                                                               # les modèles sont dessinés grands ; posés à cette échelle : couronnes de 5 à 8 m, comme sur la côte
Y_CHAMP = -118.0                                                        # recul qui a servi à semer la forêt validée : n'y touchez pas, elle changerait
def champ(x, y, m=12.0): return np.abs(x) < .80*(np.asarray(y, float)-Y_CHAMP)+m   # ce que la caméra peut voir au cours du vol
def famille():
    """modèles vus de près : (objets, rayon, hauteur, poids en forêt)"""
    k = .30 if LEGER else 1.0; T = []
    def a(nom, g, R, H, pal, poids, **p): q = {"nl": max(7, int(.70*R*R*(1-.38*p.get("ouvert", 0)))), **p}; T.append((A.arbre(nom, g, R, H, pal, fin=k, **q), R, H, poids))
    a("okoume1", 1, 5.4, 21, "okoume", 1.3, tr=.47, nf=82, s=.125); a("okoume2", 2, 6.3, 23.5, "okoume", .9, tr=.52, nf=88, s=.13, rousses=.30, ecorce=A.ECORCE_CLAIRE); a("okoume3", 3, 4.6, 19, "roux", .6, tr=.44, nf=80, s=.12, rousses=.10)
    a("sombre1", 4, 4.6, 18, "sombre", 1.1, tr=.36, nf=70, s=.105); a("sombre2", 5, 5.8, 21, "sombre", .8, tr=.58, nf=96, s=.14, plat=.62)
    a("limba1", 6, 5.0, 19, "clair", .75, tr=.55, nf=30, s=.19, asp=.32, mode="rosette", nt=26); a("limba2", 7, 5.7, 21, "bleu", .85, tr=.58, nf=32, s=.20, asp=.34, mode="rosette", nt=26); a("limba3", 8, 4.4, 17, "okoume", .7, tr=.46, nf=30, s=.16, asp=.30, mode="rosette", nt=24)
    a("fin1", 9, 5.6, 19.5, "clair", .75, tr=.62, nf=88, s=.128, asp=.40, mode="plume", plat=.45, ouvert=.35, nt=22, vide=.16); a("fin2", 10, 6.4, 22, "bleu", .7, tr=.66, nf=90, s=.134, asp=.40, mode="plume", plat=.42, ouvert=.45, nt=22, vide=.16)
    a("liane1", 11, 4.7, 15.5, "liane", .55, tr=.40, nf=74, s=.105, asp=.62, plat=.95, vide=.0); a("liane2", 12, 5.6, 17, "liane", .35, tr=.42, nf=74, s=.11, asp=.62, plat=.90, vide=.0)
    T += [(A.parasolier("parasol1", 13, 3.9, 14.5), 3.9, 14.5, .55), (A.parasolier("parasol2", 14, 3.2, 12.0), 3.2, 12.0, .45)]; G = []
    for q in (("geant1", 15, 8.4, 30, "okoume", 0, dict(tr=.58, nf=86, s=.135, ouvert=.85, plat=.42, ecorce=A.ECORCE_CLAIRE)), ("geant2", 16, 7.8, 28, "clair", 0, dict(tr=.72, nf=94, s=.140, asp=.40, mode="plume", ouvert=.9, plat=.36, vide=.16, ecorce=A.ECORCE_CLAIRE)), ("geant3", 17, 9.0, 31, "gris", 0, dict(tr=.62, nf=34, s=.20, asp=.34, mode="rosette", ouvert=.8, plat=.44, ecorce=A.ECORCE_CLAIRE))): a(*q[:6], **q[6])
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
def bord(ye, r, h): return ye*(120-h)/120+r                                # y du pied pour que le bord de la couronne, vu de 120 m, tombe à ye
def foret():
    T = famille(); objs = [t[0] for t in T]; R = np.array([t[1] for t in T])*ECH; H = np.array([t[2] for t in T])*ECH; w = np.array([t[3] for t in T]); nb = len(T)-3
    # ---- près : couronnes posées des plus grandes aux plus petites, chacune touche ses voisines
    L_, pris = [], []; Q = np.zeros((6000, 4)); np_ = 0
    for x, y, i, e in ((-61, 30.5, nb, 1.0), (19, 33.5, nb+1, 1.0), (75, 29.5, nb+2, .92), (-24, 50, nb+2, 1.0), (47, 55, nb, 1.0), (-101, 35, nb+1, .95), (106, 34, nb, 1.0), (-82, 60, nb+1, 1.05), (131, 58, nb+2, 1.0), (4, 66, nb, 1.0), (-140, 62, nb, 1.0)): Q[np_] = (x, y, R[i]*e, H[i]*e); np_ += 1; L_.append((x, y, e*ECH, e*ECH, i))
    def essai(n, p, serre, np_):
        ii = rng.choice(nb, n, p=p); ee = rng.uniform(.74, 1.24, n); hh = rng.uniform(.86, 1.16, n); xx, yy = rng.uniform(-165, 165, n), rng.uniform(14.5, 68, n)
        for i, e, h_, x, y in zip(ii, ee, hh, xx, yy):
            r, h = R[i]*e, H[i]*e*h_
            if y < bord(13.3, r, h) or not champ(x, y): continue
            d = np.hypot(Q[:np_, 0]-x, Q[:np_, 1]-y); m = np.where(np.abs(Q[:np_, 3]-h) > 4.2, serre*.62, serre)
            if (d < (Q[:np_, 2]+r)*m).any(): continue
            Q[np_] = (x, y, r, h); np_ += 1; L_.append((x, y, e*ECH, e*h_*ECH, i))
        return np_
    p = w[:nb]/w[:nb].sum(); np_ = essai(15000, p, .76, np_); p2 = p*(R[:nb] < 5.2*ECH); np_ = essai(15000, p2/p2.sum(), .66, np_)
    q = np.array(L_); poser("foret", objs, np.c_[q[:, 0], q[:, 1], sol_z(q[:, 0], q[:, 1]+K.B)-.3, q[:, 2], q[:, 3], rng.random(len(q))*math.tau, q[:, 4]])
    # ---- lisière : le bord vu à la verticale doit tomber à y = +12,6 ; recul calculé d'après la hauteur et le rayon
    PE, BU = sous_etage(); X1 = 124.0
    def rang(M, pas, ye, ec, prob, e0=.75, e1=1.2, abs_=False):
        out = []; x = -X1
        while x < X1:
            x += pas*rng.uniform(.7, 1.3)
            if rng.random() > prob: continue
            i = rng.integers(len(M)); e = rng.uniform(e0, e1); q = rng.normal(0, ec); q = abs(q) if abs_ else q; r, h = M[i][1]*e, M[i][2]*e; y = bord(ye+q, r, h); out.append((x, y, sol_z(x, y+K.B)-.15, e, e*rng.uniform(.85, 1.15), rng.random()*math.tau, i))
        return out
    poser("buissons", [b[0] for b in BU], rang(BU, 1.25, 12.62, .38, .93, .60, 1.0)+rang(BU, 1.5, 13.9, .6, .9, .7, 1.1)+rang(BU, 1.9, 15.6, .9, .85, .8, 1.25)); poser("petits", [b[0] for b in PE], rang(PE, 2.7, 13.5, .8, .82, .48, .80, True)+rang(PE, 3.0, 15.8, 1.0, .9, .55, .90)+rang(PE, 3.2, 18.5, 1.2, .9, .6, 1.0)); LI = [A.liseron("lis%d" % i, 50+i) for i in range(3)]; poser("liserons", LI, rang([(l, 1.0, .1) for l in LI], 2.1, 12.05, .45, .85, .7, 1.5))
    # ---- cocotiers penchés vers la mer, palmiers à huile, arbres morts
    CO = [A.palmier("coco%d" % i, 60+i, h, n, lg, pe) for i, (h, n, lg, pe) in enumerate([(10.5, 27, (4.3, 5.2), (.8, -2.0)), (8.6, 25, (4.0, 4.9), (-.9, -1.6)), (12.2, 28, (4.4, 5.3), (1.6, -1.2)), (9.6, 26, (4.2, 5.0), (.2, -2.6))])]; q = []
    for x, y, i, e in ((-112, 16.4, 1, 1.0), (-104, 15.8, 3, 1.0), (-86, 14.6, 0, 1.0), (-80.5, 17.2, 2, .95), (-77, 14.9, 1, .9), (-50, 14.4, 3, 1.0), (-33, 15.6, 1, 1.05), (-28, 17.8, 2, .9), (4, 14.6, 0, .95), (27.5, 16.2, 1, 1.0), (32, 14.2, 3, 1.0), (35.5, 16.6, 0, .92), (59, 16.4, 2, .95), (63.5, 14.8, 0, 1.0), (84, 15.4, 1, 1.05), (88.5, 17.4, 3, .9), (101, 15, 0, 1), (112, 16, 1, 1), (120, 15, 3, 1)): e *= .78; q.append((x, y, sol_z(x, y+K.B)-.1, e, e*rng.uniform(.9, 1.15), rng.normal(0, .5), i))
    poser("cocotiers", CO, q); HU = [A.palmier("elaeis%d" % i, 70+i, h, 38, (4.6, 5.8), (0, 0), "palme", 40, .72, .060, False, 5) for i, h in enumerate((10.0, 12.5))]; q = []
    for _ in range(150):
        x, y = rng.uniform(-160, 160), rng.uniform(19, 66); k = np.hypot(Q[:np_, 0]-x, Q[:np_, 1]-y); j = k.argmin()
        if champ(x, y) and k[j] > Q[j, 2]*.86: e = rng.uniform(.62, .80); q.append((x, y, sol_z(x, y+K.B), e, e*rng.uniform(1.0, 1.35), rng.random()*6.28, rng.integers(2)))
    poser("elaeis", HU, q); poser("morts", [A.mort("mort1", 80, 23, 5.5), A.mort("mort2", 81, 20, 4.6)], [(x, y, 2, ECH, ECH, a, i) for x, y, a, i in ((-39, 28.5, .4, 0), (92, 33, 2.0, 1), (-112, 44, 1.1, 1), (60, 63, .3, 0))])
    # ---- sous-bois au pied des grands arbres : bouche les trous
    st = 3.0; x, y = np.meshgrid(np.arange(-164, 164, st), np.arange(18.5, 70, st)); x, y = x.ravel()+rng.normal(0, .75, x.size), y.ravel()+rng.normal(0, .75, y.size); k = champ(x, y, 14); x, y = x[k], y[k]; e = rng.uniform(.62, 1.0, len(x)); poser("etage", [p_[0] for p_ in PE], np.c_[x, y, sol_z(x, y+K.B)-.3, e, e*rng.uniform(1.0, 1.45, len(x)), rng.random(len(x))*6.28, rng.integers(0, 4, len(x))])
    n = 2200; x, y = rng.uniform(-164, 164, n), rng.uniform(15.2, 68, n); k = champ(x, y, 14); x, y = x[k], y[k]; poser("fourre", [A.arbre("four%d" % i, 40+i, 2.3, 5.0, p_, fin=.22, nl=8, nt=16, tr=.4, nf=40, s=.12) for i, p_ in enumerate(("sombre", "okoume", "bleu"))], np.c_[x, y, sol_z(x, y+K.B)-.4, rng.uniform(.5, 1.1, len(x)), rng.uniform(.45, 1.0, len(x)), rng.random(len(x))*6.28, rng.integers(0, 3, len(x))])
    # ---- à mi-distance : mêmes espèces, moins de feuilles
    FM = [(6.0, 20, "okoume", {}), (6.8, 23, "roux", dict(rousses=.2)), (5.0, 18, "sombre", {}), (6.2, 21, "clair", dict(mode="plume", plat=.55, s=.12)), (5.6, 19, "bleu", {}), (5.2, 17, "liane", {}), (4.6, 16, "gris", {}), (8.4, 29, "okoume", dict(ouvert=.7, plat=.55)), (5.8, 20, "sombre", dict(plat=.8)), (6.4, 21, "clair", {})]; MO = [A.arbre("mi%d" % i, 90+i, r, h, p_, fin=.10, **{"nl": int(.55*r*r), "nt": 18, "tr": .62, "nf": 80, "s": .16, "plat": 1.0, **k_}) for i, (r, h, p_, k_) in enumerate(FM)]
    st = 4.75; gx, gy = np.meshgrid(np.arange(-540, 541, st), np.arange(64, 560, st)); gx, gy = gx.ravel()+rng.normal(0, st*.27, gx.size), gy.ravel()+rng.normal(0, st*.27, gx.size); k = champ(gx, gy, 6) & (gy < 545); gx, gy = gx[k], gy[k]; n = len(gx); e = rng.uniform(.72, 1.26, n)*ECH*np.where(rng.random(n) < .03, 1.35, 1); poser("mi", MO, np.c_[gx, gy, sol_z(gx, gy+K.B)-.4, e, e*rng.uniform(.82, 1.18, n), rng.random(n)*6.28, rng.choice(10, n, p=[.17, .11, .16, .08, .14, .08, .07, .03, .11, .05])]); nm = n
    # ---- au loin : carrés de soixante couronnes, trois couronnes de distance
    PL = [A.plaque("pl%d" % i, 100+i) for i in range(7)]; nl_ = 0
    for k_, (a_, b_, e_) in enumerate(((545, 1500, .66), (1500, 3300, 1.0), (3300, 9500, 1.75))):
        st = 68.0*e_; m = .80*(b_-Y_CHAMP)+st; gx, gy = np.meshgrid(np.arange(-m, m, st), np.arange(a_+st*.45, b_+st*.45, st)); gx, gy = gx.ravel()+rng.normal(0, st*.08, gx.size), gy.ravel()+rng.normal(0, st*.08, gx.size); k = champ(gx, gy, st*.7); gx, gy = gx[k], gy[k]; n = len(gx); nl_ += n; poser("loin", PL, np.c_[gx, gy, sol_z(gx, gy+K.B)-2.0*e_, np.full(n, e_), e_*rng.uniform(.8, 1.15, n), rng.integers(0, 4, n)*math.pi/2+rng.normal(0, .05, n), rng.integers(0, 7, n)])
    print("INFO arbres : %d de près, %d à mi-distance, %d carrés au loin" % (np_, nm, nl_), flush=True)
if PAYS: foret()
# ---------------------------------------------------------------- pirogue tirée au sec, trois personnes
def pirogue():
    n, m = 36, 13; V, C = [], []; t = np.linspace(0, 1, n+1); L_, larg, creux = 9.8, .58, .60; q = np.linspace(-1, 1, m)
    def coque(e, z0):
        P = []
        for u in t: s = 2*u-1; w = max(.012, larg*(1-abs(s)**2.2)**.95)-e; w = max(w, .006); lev = .26*abs(s)**3.0; rk = .88*(creux-z0)*abs(s)**7; P.append(np.stack([np.full(m, s*L_/2*(1-e*.03)), w*np.sign(q)*np.abs(q)**.72, z0+lev+rk+(creux-z0-rk)*np.abs(q)**2.4], -1))                      # rk : le fond remonte aux deux bouts, comme sur une vraie pirogue
        return np.array(P)
    ext, itr = coque(0, 0.0), coque(.075, .055); F = []; M = []
    for P, k, s in ((ext, 0, 1), (itr, 1, -1)):
        for i in range(n):
            for j in range(m-1): f = [P[i, j], P[i+1, j], P[i+1, j+1], P[i, j+1]]; F.append(f[::s]); M.append(2 if k == 0 and (j in (0, m-2)) else k)
    for i in range(n):
        for j in (0, m-1): F.append([ext[i, j], ext[i+1, j], itr[i+1, j], itr[i, j]]); M.append(6)
    def planche(x, w, z, e, k):
        for a in A.barre((x, -w, z), (x, w, z), e, None, 4): F.append(a); M.append(k)
    for x in (-3.4, -2.0, -.5, 1.1, 2.6): u = x/(L_/2); w = larg*(1-abs(u)**2.2)**.95-.05; planche(x, w, creux-.10+.26*abs(u)**3, .085, 3)
    for a in A.barre((-1.8, -.22, .47), (1.9, .16, .60), .022, .022, 6): F.append(a); M.append(3)                      # pagaie
    F.append([(1.85, .05, .60), (2.35, .10, .615), (2.36, .27, .625), (1.88, .25, .61)]); M.append(3); r = np.random.default_rng(3)
    for k in range(260): o = np.array([-1.25+r.normal(0, .28), r.normal(0, .13), .15+r.random()*.20]); d = r.normal(0, .12, 3)*np.array([1, 1, .3]); F.append(A.barre(o, o+d, .010, .010, 3)[0]); M.append(4)      # filet
    for a in A.barre((3.35, .05, .22), (3.35, .05, .52), .13, .12, 8): F.append(a); M.append(5)
    F.append([(3.24, -.06, .52), (3.46, -.06, .52), (3.46, .16, .52), (3.24, .16, .52)]); M.append(5)
    ms = [pbr("coque_ext", "weathered_planks", 2.2, coords="Object", blend=.3, tint=(.52, .60, .62)), pbr("coque_int", "weathered_planks", 2.0, coords="Object", blend=.3, tint=(.80, .62, .46)), material("liston", (.42, .085, .045), .7), pbr("bancs", "weathered_planks", 1.4, coords="Object", blend=.3, tint=(1.15, .98, .78)), material("filet", (.05, .12, .10), .9), material("bidon", (.62, .60, .55), .5), material("plat_bord", (.50, .39, .24), .8)]
    o = maille_("pirogue", F, M, ms); x, v, a = PD.PIROGUE; o.location = (x, monde(x, v), float(K.profil(v))-.03); o.rotation_euler = (math.radians(-5), math.radians(-math.degrees(math.atan(K.PENTE))*.55), math.radians(a)); return link(o)
def maille_(name, F, M, mats): o = A.maille(name, np.array([np.asarray(f, float) for f in F]), None, M, mats); return o
def personne(name, haut, bas, tete=None, marche=False, penche=0.0):
    """silhouette simple, vue de plus de cent mètres : tronc, tête sans visage, membres articulés aux hanches et aux épaules ; regarde vers +x. Renvoie le pivot et ses membres."""
    peau = material("p_peau", (.085, .045, .028), .55); mh, mb = material("p_h_"+name, haut, .85), material("p_b_"+name, bas, .85); ms = [peau, mh, mb, material("p_paille", (.46, .34, .15), .9), material("p_bassine", (.42, .46, .50), .5)]
    def tube(P, rx, ry, m):
        F = []; q = np.arange(10)*math.tau/10
        for (a, ra, ya), (b, rb, yb) in zip(zip(P, rx, ry), zip(P[1:], rx[1:], ry[1:])):
            A_, B_ = (np.array(p)+np.c_[r*np.cos(q), y*np.sin(q), 0*q] for p, r, y in ((a, ra, ya), (b, rb, yb))); j = np.roll(np.arange(10), -1); F += [np.stack([A_[i], A_[j[i]], B_[j[i]], B_[i]]) for i in range(10)]
        return F, [m]*len(F)
    def piece(n, parts, parent, loc):
        F, M = [], []
        for f, m in parts: F += f; M += m
        o = link(maille_(name+n, F, M, ms)); o.data.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); o.parent = parent; o.location = loc; return o
    e = link(bpy.data.objects.new(name, None)); t = math.radians(penche); z = lambda h: (h*math.sin(t), 0, h*math.cos(t))
    P = [tube([z(-.08), z(.06), z(.24), z(.42), z(.52), z(.56)], (.13, .13, .11, .125, .10, .05), (.17, .17, .15, .195, .19, .06), 1), tube([z(.54), z(.60)], (.05, .05), (.055, .055), 0), tube([z(.58), z(.62), z(.70), z(.78), z(.82)], (.05, .088, .102, .085, .01), (.05, .072, .082, .070, .01), 0)]
    if bas_long(name): P.append(tube([(0, 0, -.52), (0, 0, -.20), (0, 0, .05)], (.17, .16, .13), (.20, .19, .17), 2))
    if tete == "chapeau": P.append(tube([z(.755), z(.77), z(.80), z(.86), z(.87)], (.24, .235, .11, .085, .01), (.24, .235, .10, .08, .01), 3))
    if tete == "bassine": P.append(tube([z(.83), z(.84), z(.98), z(.96), z(.85)], (.02, .17, .27, .255, .02), (.02, .17, .27, .255, .02), 4))
    piece("_tronc", P, e, (0, 0, .92)); L_ = []
    for s in (-1, 1):
        j = piece("_jambe%d" % s, [tube([(0, 0, 0), (.02, 0, -.44), (-.02, 0, -.86)], (.075, .055, .038), (.075, .055, .038), 2 if not bas_long(name) else 0), tube([(-.06, 0, -.90), (.05, 0, -.885), (.17, 0, -.905)], (.02, .05, .02), (.03, .04, .025), 0)], e, (0, s*.095, .92)); ep = np.array(z(.47)); b = piece("_bras%d" % s, [tube([(0, 0, 0), (.0, s*.02, -.29)], (.050, .040), (.050, .040), 1), tube([(0, s*.02, -.27), (.05, s*.02, -.56), (.07, s*.01, -.64)], (.038, .030, .02), (.038, .030, .03), 0)], e, (ep[0], s*.215, ep[2]+.92)); L_.append((j, b, s))
    return e, L_
def bas_long(name): return name == "marcheuse"
GENS = {}
CHEMIN = np.array([(-112, 7.4), (-80, 8.6), (-46, 11.8), (-10, 9.2), (20, 8.4), (43, 9.6)], float)      # la trace de pas dessinée sur le sable (n10b_prep.py)
def gens():
    """une femme marche vers la pirogue, une bassine sur la tête ; deux pêcheurs près de la coque"""
    GENS["marcheuse"] = personne("marcheuse", (.55, .075, .035), (.42, .055, .030), "bassine"); GENS["pecheur1"] = personne("pecheur1", (.80, .80, .78), (.020, .035, .085), "chapeau"); GENS["pecheur2"] = personne("pecheur2", (.035, .13, .34), (.06, .055, .05), None, penche=52.0)
    for n_, (x, y, a) in {"pecheur1": (43.1, -3.4, 25.0), "pecheur2": (49.6, -1.9, 160.0)}.items():
        e, L_ = GENS[n_]; e.location = (x, y, float(K.profil(y+K.B))-.02); e.rotation_euler = (0, 0, math.radians(a))
        for j, b, s in L_: j.rotation_euler = (0, math.radians(7*s), 0); b.rotation_euler = (0, math.radians(-62 if n_ == "pecheur2" else -10-18*s), 0)
def marcher(f):
    if "marcheuse" not in GENS: return
    t = K.seconde(f); e, L_ = GENS["marcheuse"]; x = -30.5+1.22*t; v = float(np.interp(x, CHEMIN[:, 0], CHEMIN[:, 1])); v2 = float(np.interp(x+.4, CHEMIN[:, 0], CHEMIN[:, 1])); p = t*1.22/.74*math.pi; e.location = (x, v-K.B, float(K.profil(v))+.018*abs(math.cos(p))-.03); e.rotation_euler = (0, 0, math.atan2(v2-v, .4))
    for j, b, s in L_: j.rotation_euler = (0, math.radians(23*s*math.sin(p)), 0); b.rotation_euler = (0, math.radians(-19*s*math.sin(p) if s > 0 else -4), 0)
    e2, L2 = GENS["pecheur2"]; L2[0][1].rotation_euler = (0, math.radians(-62+9*math.sin(t*3.1)), 0); L2[1][1].rotation_euler = (0, math.radians(-60+8*math.sin(t*3.1+1.2)), 0)
if PAYS: pirogue(); gens()
# ---------------------------------------------------------------- lumière, caméra
w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; N.clear(); e_, bg, o_, tc, mp = (N.new(x) for x in ("ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld", "ShaderNodeTexCoord", "ShaderNodeMapping")); e_.image = bpy.data.images.load(D+"/lumiere.hdr"); mp.inputs["Rotation"].default_value[2] = math.radians(K.CIEL_ROT); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], e_.inputs[0]); L.new(e_.outputs[0], bg.inputs[0]); L.new(bg.outputs[0], o_.inputs[0])
SOL = sun(Vector(K.SUN.tolist()), K.F_SOLEIL, K.C_SOLEIL, .6); S.render.film_transparent = True; C = camera(K.FOC, None, K.CAPTEUR, (.08, 80000))
CP = camera(K.FOC, None, K.CAPTEUR, (.08, 400), "cam_porte"); CP.data.dof.use_dof = True; CP.data.dof.aperture_fstop, CP.data.dof.focus_distance = K.OUV, 60.0; S.camera = C
def animate(f):
    marcher(f)
    for c, m in ((C, K.matrice(f)), (CP, K.matrice_porte(f))): m = Matrix(m.tolist()); c.location = m.to_translation(); c.rotation_quaternion = m.to_quaternion()
COUCHE_P = [o for o in S.collection.objects if o.type == "MESH"]+[SOL]; COUCHE_G = []
if PORTE: import n10b_porte; COUCHE_G = n10b_porte.construire(K)+[sun(Vector(K.SUN.tolist()), K.F_SOLEIL, K.C_SOLEIL, .6, "soleil_porte")]
print("INFO sommets", sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"), flush=True)
def montrer(g, p):
    for o in COUCHE_G: o.hide_render = not g
    for o in COUCHE_P: o.hide_render = not p
    S.camera = CP if g else C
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
