"""Plan n8, préparation (une fois) : cartes OpenStreetMap et relief → pièces de bois des trois maquettes (lib/n8_donnees/*.json, *.npz).
Usage : PYTHONPATH=lib/n8_py venv/bin/python plans/n8_prep.py [A,B,C]      (shapely est rangé dans lib/n8_py)
Coordonnées : mètres réels autour de l'origine de chaque site, x vers l'est, y vers le nord ; plans/n8.py les réduit au 1/1000."""
import sys, os, json, math, time
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.dirname(ICI); sys.path[:0] = [ICI, os.path.join(RAC, "lib/n8_py"), os.path.join(RAC, "tools")]
import numpy as np, cv2
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as boite2
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import affinity
LIB = os.path.join(RAC, "lib"); DON = os.path.join(LIB, "n8_donnees"); os.makedirs(DON, exist_ok=True); T0 = time.time()
def dit(*a): print("%6.1f s" % (time.time()-T0), *a, flush=True)
LARG = {"trunk": 8.6, "primary": 8.6, "secondary": 8.0, "tertiary": 7.0, "residential": 5.2, "unclassified": 5.2, "service": 4.0, "trunk_link": 6.2, "primary_link": 6.2, "secondary_link": 6.0, "tertiary_link": 5.5, "construction": 7.5}
MARCHE = 2.0                                                               # courbes de niveau tous les 2 m : une plaque de 2 mm
PEAU = .6                                                                  # placage de 0,6 mm collé sur le socle ; les rues y sont découpées
# ---------------------------------------------------------------- relief
def srtm():
    R = np.vstack([np.hstack([cv2.imread(LIB+"/p4_relief/t_13_%d_%d.png" % (x, y))[..., ::-1].astype(np.float32) for x in range(4305, 4313)]) for y in range(4081, 4089)]); return R[..., 0]*256+R[..., 1]+R[..., 2]/256-32768
SR = srtm()
def altitude(lon, lat):
    n = 2**13; r = np.radians(lat); px, py = ((lon+180)/360*n-4305)*256-.5, ((1-np.arcsinh(np.tan(r))/math.pi)/2*n-4081)*256-.5; return cv2.remap(SR, px.astype(np.float32), py.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
class Site:
    def __init__(s, nom, lat0, lon0, R, carte): s.nom, s.la, s.lo, s.R = nom, lat0, lon0, R; s.kx, s.ky = 111319.5*math.cos(math.radians(lat0)), 110574.0; s.E = [e for e in json.load(open(carte))["elements"] if "geometry" in e] if carte else []; s.P = []; s.B = []; s.rub = []; s.arb = []; s.aut = []; s.mat = []; s.mrq = []
    def geo(s, e): g = e["geometry"]; return np.array([((q["lon"]-s.lo)*s.kx, (q["lat"]-s.la)*s.ky) for q in g])
    def plaque(s, G, z0, z1, m, b=.18, fil=0.0):
        """pièce plate découpée : polygone (trous compris), bas, haut, matière, chanfrein (mm), angle du fil."""
        for p in (G.geoms if hasattr(G, "geoms") else [G]):
            if p.geom_type != "Polygon" or p.area < 1.2: continue
            p = p.simplify(.06); s.P.append(dict(a=[np.round(np.array(r.coords)[:-1], 3).tolist() for r in [p.exterior, *p.interiors] if len(r.coords) > 3], z0=round(z0, 3), z1=round(z1, 3), m=m, b=b, fil=round(fil, 4)))
    def ecrit(s):
        json.dump(dict(plaques=s.P, rubans=s.rub), open(DON+"/%s.json" % s.nom, "w")); M = maille_blocs(s.B); np.savez(DON+"/%s.npz" % s.nom, arbres=np.array(s.arb, np.float32).reshape(-1, 5), autos=np.array(s.aut, np.float32).reshape(-1, 5), mats=np.array(s.mat, np.float32).reshape(-1, 6), marques=np.array(s.mrq, np.float32).reshape(-1, 4, 3), **M)
        dit(s.nom, "plaques", len(s.P), "blocs", len(s.B), "rubans", len(s.rub), "arbres", len(s.arb), "autos", len(s.aut), "sommets", len(M["V"]))
def polys(G): return [p for p in (G.geoms if hasattr(G, "geoms") else [G]) if p.geom_type == "Polygon"]
def conge(G, r): return G.buffer(r).buffer(-2*r).buffer(r) if r else G      # arrondit les angles
def ferme(G, r): return G.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)            # raccords de trottoir arrondis
def lisse(P, n=6):
    """courbe de Catmull-Rom passant par les points."""
    P = np.asarray(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); O = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; O.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack([*O, P[-1:]])
def regulier(P, st):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.linspace(0, s[-1], max(2, int(round(s[-1]/st))+1)); return np.stack([np.interp(u, s, P[:, k]) for k in range(P.shape[1])], -1), u
def cercle(c, r, n=128): t = np.arange(n)*math.tau/n; return Polygon(np.c_[c[0]+r*np.cos(t), c[1]+r*np.sin(t)])
# ---------------------------------------------------------------- niveaux du terrain
def niveaux(s, base, plat=None, nmax=9, sig=14, seuil=1.0):
    """polygones des courbes de niveau : [niveau 1, niveau 2, …] ; plat : zone maintenue au niveau 0."""
    R = s.R; n = int(2*R); X, Y = np.meshgrid(np.arange(n)+.5-R, R-np.arange(n)-.5); z = altitude(s.lo+X/s.kx, s.la+Y/s.ky).astype(np.float32); z = cv2.GaussianBlur(z, (0, 0), sig)-base
    if plat is not None:
        m = np.zeros((n, n), np.uint8); [cv2.fillPoly(m, [np.round((np.array(p.exterior.coords)*[1, -1]+[R, R])*16).astype(np.int32)], 255, cv2.LINE_8, 4) for p in polys(plat)]; d = cv2.distanceTransform(255-m, cv2.DIST_L2, 5); z = z*np.clip(d/45, 0, 1)**.7
    L = []
    for k in range(1, nmax+1):
        m = (z > MARCHE*(k-1)+seuil).astype(np.uint8); c, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if not c: break
        A = []; T = []
        for q, hh in zip(c, h[0]):
            if len(q) < 60: continue
            p = Polygon((q[:, 0]+.5-R)*[1, -1]).buffer(0); (T if hh[3] >= 0 else A).append(p)
        if not A: break
        G = unary_union(A).difference(unary_union(T)) if T else unary_union(A); G = conge(G.simplify(1.6), 5).simplify(.25)
        if L: G = G.intersection(L[-1].buffer(-2.2))
        G = unary_union([p for p in polys(G) if p.area > 700])
        if G.is_empty: break
        L.append(G)
    return L
class Sol:
    """hauteur du dessus du sol (m) en un point, d'après les plaques posées."""
    def __init__(s, L): s.L = [prep(g) for g in L]
    def n(s, x, y): p = Point(x, y); return sum(1 for g in s.L if g.contains(p))
    def z(s, x, y): return PEAU+MARCHE*s.n(x, y)
def terrain(s, L, rues, socle, trou=None):
    """socle, placage percé des rues, plaques de niveau ; trou : emprise des pièces incrustées du projet."""
    s.plaque(socle, -16, 0, "socle", .5); v = socle.difference(rues if trou is None else unary_union([rues, trou])); s.plaque(v, 0, PEAU, "sol0", .10)
    for k, G in enumerate(L):
        z = PEAU+MARCHE*k; s.plaque(G, z, z+MARCHE-PEAU, "marche", .05); s.plaque(G.difference(rues), z+MARCHE-PEAU, z+MARCHE, "sol%d" % (1+k % 2), .10)
# ---------------------------------------------------------------- blocs de bois
rng = np.random.default_rng(8)
def aire(P): x, y = P.T; return .5*float(np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y))
def empreintes(s, R, sauf=None, tol=.5, mini=16):
    O = []
    for e in s.E:
        t = e.get("tags", {})
        if "building" not in t or t["building"] in ("roof", "toilets"): continue
        P = s.geo(e)[:-1]
        if len(P) < 3 or np.abs(P.mean(0)).max() > R: continue
        if any(Q_.distance(Point(P.mean(0))) < 6 for Q_ in RESERVE.get(s.nom, ())): continue                      # services de l'État et de sécurité : terrain laissé vide
        Q = cv2.approxPolyDP(P[:, None].astype(np.float32), tol, True)[:, 0].astype(float)
        if len(Q) < 3 or abs(aire(Q)) < mini: continue
        Q = Q if aire(Q) > 0 else Q[::-1]; g = Polygon(Q)
        if not g.is_valid or (sauf is not None and sauf.intersects(g)): continue
        O.append(dict(P=Q, a=abs(aire(Q)), t=t["building"], nv=int(float(t["building:levels"])) if str(t.get("building:levels", "")).replace(".", "").isdigit() else 0))
    return O
def etages(b):
    a, r = b["a"], rng.random()
    if b["nv"]: return b["nv"]
    if b["t"] in ("industrial", "warehouse") or a > 1800: return 2.4
    if a < 90: return 1 if r < .8 else 2
    if a < 260: return 1 if r < .50 else 2 if r < .88 else 3
    if a < 700: return 1.5 if r < .3 else 2 if r < .6 else 3 if r < .85 else 4
    return 2 if r < .35 else 3 if r < .7 else 4 if r < .9 else 5
def bloc(s, P, z0, z1, bois=None, jeu=1.0, debout=None):
    s.B.append(dict(P=np.asarray(P, float), z0=z0, z1=z1, bois=bois, jeu=jeu, debout=debout))
def maille_blocs(B, c=.20):
    """blocs massifs chanfreinés : arêtes cassées de 0,2 mm, fil du bois propre à chacun, bois de bout sur les coupes de scie, légers défauts de pose."""
    V, L, S, N, U, M, T = [], [], [], [], [], [], []; nv = nl = 0
    for i, b in enumerate(B):
        P, z0, z1 = b["P"], b["z0"], b["z1"]; n = len(P); ce = P.mean(0); r = np.random.default_rng(1000+i); cc = min(c*r.uniform(.6, 1.5), (z1-z0)*.2)
        d = np.roll(P, -1, 0)-P; l = np.maximum(np.hypot(*d.T), 1e-6); d = d/l[:, None]; Q = []
        for k in range(n):                                                                                      # angles sortants cassés
            a, e = d[k-1], d[k]; sort = a[0]*e[1]-a[1]*e[0] > .15; q = min(cc, l[k]*.3, l[k-1]*.3)
            Q += [P[k]-a*q, P[k]+e*q] if sort else [P[k]]
        Q = np.array(Q); m = len(Q); dq = np.roll(Q, -1, 0)-Q; lq = np.maximum(np.hypot(*dq.T), 1e-9); nq = np.stack([dq[:, 1], -dq[:, 0]], -1)/lq[:, None]; a = np.roll(nq, 1, 0); I = Q-(a+nq)/np.maximum(.5, 1+(a*nq).sum(1))[:, None]*cc
        rec = cv2.minAreaRect(P.astype(np.float32)); an = math.radians(rec[2])+(0 if rec[1][0] >= rec[1][1] else math.pi/2); long_, court = max(rec[1]), min(rec[1]); H = z1-z0
        deb = b["debout"] if b["debout"] is not None else (H > 1.25*long_ or (H > .9*long_ and r.random() < .5)); an += 0 if r.random() < .82 else math.pi/2
        g = np.array([math.cos(an), math.sin(an)]); h = np.array([-g[1], g[0]]); o = r.random(2)*1000; bois = b["bois"] if b["bois"] is not None else int(r.choice(3, p=[.30, .42, .28])); ton = (1+r.normal(0, .085), 1+r.normal(0, .02), r.random())
        ang, dx = math.radians(r.normal(0, .55))*b["jeu"], r.normal(0, .12, 2)*b["jeu"]; ti = np.radians(r.normal(0, .30, 2))*b["jeu"]; ca, sa = math.cos(ang), math.sin(ang); R2 = np.array([[ca, -sa], [sa, ca]])
        def pose(q, z): q = (q-ce)@R2.T; return np.c_[q+ce+dx, np.full(len(q), z)+q[:, 0]*ti[0]+q[:, 1]*ti[1]]
        V += [pose(Q, z0), pose(Q, z1-cc), pose(I, z1)]; j = np.roll(np.arange(m), -1); ii = np.arange(m)
        st, tt = (Q-ce)@g, (Q-ce)@h; si, tn = (I-ce)@g, (I-ce)@h; per = np.r_[0, np.cumsum(lq)]
        for k in range(m):
            kk = j[k]; bout = abs(float(nq[k]@g)) > .6 and lq[k] > cc*1.6
            if deb: uv = [(z0, per[k]), (z0, per[k+1]), (z1, per[k+1]), (z1, per[k])]; mat = 0
            elif bout: uv = [(tt[k], z0), (tt[kk], z0), (tt[kk], z1), (tt[k], z1)]; mat = 1
            else: uv = [(st[k], tt[k]+H), (st[kk], tt[kk]+H), (st[kk], tt[kk]), (st[k], tt[k])]; mat = 0
            for f in range(2):
                L += [nv+f*m+k, nv+f*m+kk, nv+(f+1)*m+kk, nv+(f+1)*m+k]; S.append(nl); N.append(4); nl += 4; U += [(x+o[0], y+o[1]) for x, y in (uv if f == 0 else [uv[3], uv[2], uv[2], uv[3]])]; M.append(bois*2+mat); T.append(ton)
        L += [nv+2*m+k for k in range(m)]; S.append(nl); N.append(m); nl += m; U += [(x+o[0], y+o[1]) for x, y in zip(si, tn)]; M.append(bois*2+(1 if deb else 0)); T.append(ton); nv += 3*m
    return dict(V=np.vstack(V).astype(np.float32), L=np.array(L, np.int32), S=np.array(S, np.int32), N=np.array(N, np.int32), U=np.array(U, np.float32), M=np.array(M, np.int32), T=np.array(T, np.float32)) if B else dict(V=np.zeros((0, 3), np.float32))
def semis(zone, pas, n, vu=(), graine=0):
    """points au hasard dans une zone, à distance minimale pas."""
    r = np.random.default_rng(graine); x0, y0, x1, y1 = zone.bounds; Z = prep(zone); O = list(vu); k0 = len(O)
    for _ in range(n):
        p = (r.uniform(x0, x1), r.uniform(y0, y1))
        if Z.contains(Point(p)) and all((p[0]-q[0])**2+(p[1]-q[1])**2 > pas*pas for q in O[-900:]): O.append(p)
    return O[k0:]
def tirets(P, z, plein=3.0, vide=5.0, w=.085, sauf=None):
    """marquage au sol brûlé au laser : tirets le long d'une ligne ; z : hauteur ou fonction de l'abscisse."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; O = []; t = 1.0; at = lambda x: np.array([np.interp(x, s, P[:, k]) for k in range(P.shape[1])])
    while t+plein < s[-1]:
        a, b = at(t), at(t+plein); d = b[:2]-a[:2]; d /= max(1e-6, np.hypot(*d)); n = np.array([-d[1], d[0]])*w; za, zb = (a[2], b[2]) if P.shape[1] > 2 else (z, z)
        if sauf is None or not sauf(.5*(a+b)): O.append([(*(a[:2]-n), za+.012), (*(b[:2]-n), zb+.012), (*(b[:2]+n), zb+.012), (*(a[:2]+n), za+.012)])
        t += plein+vide
    return O
def voies(L, dec, pas, r, z, vides=.35, sens=1, var=.35):
    """voitures le long d'une ligne, décalées dans leur file."""
    P, u = regulier(np.asarray(L, float), 1.0); O = []; s = r.uniform(2, pas)
    while s < u[-1]-3:
        i = min(int(s), len(P)-2); d = P[i+1]-P[i]; d = d/max(1e-6, np.hypot(*d[:2])); n = np.array([-d[1], d[0]])
        if r.random() > vides: O.append((P[i][0]+n[0]*dec+r.normal(0, .15), P[i][1]+n[1]*dec+r.normal(0, .15), z if np.isscalar(z) else z(P[i]), math.atan2(d[1], d[0])+(0 if sens > 0 else math.pi)+r.normal(0, .02), r.integers(0, 3)))
        s += pas*r.uniform(1-var, 1+var*1.6)
    return O
def eclaircir(A, n0, dist=5.5, jeu=None):
    """retire toute voiture trop près d'une autre déjà posée au même niveau (les n0 premières, garées, restent) ; jeu : ne juge que les carrosseries qui se touchent, à ce jeu près."""
    caisse = lambda a, j: Polygon([(a[0]+math.cos(a[3])*u-math.sin(a[3])*w, a[1]+math.sin(a[3])*u+math.cos(a[3])*w) for u, w in ((-2.7-j, -1.0-j/2), (2.7+j, -1.0-j/2), (2.7+j, 1.0+j/2), (-2.7-j, 1.0+j/2))]); O = list(A[:n0])
    for a in A[n0:]:
        if all(abs(a[2]-b[2]) > 3 or (math.dist(a[:2], b[:2]) > dist if jeu is None else not caisse(a, jeu).intersects(caisse(b, 0))) for b in O): O.append(a)
    dit("voitures retirées", len(A)-len(O)); return O
RESERVE = {"a": [Point(249, -183).buffer(45), Point(293, -317).buffer(25)]}      # Cour des comptes, société de sécurité (hors champ de toute façon)
# ================================================================ A : carrefour Acaé
def site_a():
    s = Site("a", .3509, 9.4739, 330, LIB+"/n8_osm/acae.json"); r = np.random.default_rng(3); W = {e["id"]: s.geo(e) for e in s.E if "highway" in e["tags"]}; cl = {e["id"]: e["tags"]["highway"] for e in s.E if "highway" in e["tags"]}
    C, RA, LV = np.array([1.0, 10.0]), 21.5, 8.4                           # le giratoire : la carte donne un cercle de 20 m de rayon à peu près ; on le régularise
    bA, bB = W[492150149], W[492150150]; bA, bB = lisse(bA[np.hypot(*bA.T) < 420]), lisse(bB[np.hypot(*bB.T) < 420]); ng = lisse(W[92340911][np.hypot(*W[92340911].T) < 330])
    def aim_(P, a, r_=RA): return np.array([C[0]+r_*math.cos(a), C[1]+r_*math.sin(a)])
    bret = [lisse([(-51.1, 151.7), (-15.5, 98), (5.5, 50), (13.5, 28.5)], 10), lisse([(16.5, -4), (12.5, -13), (10.5, -28), (12.8, -46)], 8), lisse([(-9.5, -46), (-20.6, -33), (-30, -22), (-19, -1)], 8), lisse([(-39, -13.3), (-27, -3), (-20.5, 5)], 6)]
    ng = np.vstack([[(19.5, 21), (28, 30)], ng]); anneau = cercle(C, RA+LV/2).difference(cercle(C, RA-LV/2))
    PR = unary_union([LineString(bA).buffer(4.4, cap_style="flat"), LineString(bB).buffer(4.4, cap_style="flat"), LineString(ng).buffer(3.6, cap_style="flat"), anneau, *[LineString(b).buffer(3.1, cap_style="flat") for b in bret]])
    # rues du quartier, découpées dans le placage
    RU = unary_union([LineString(P).buffer(LARG[cl[i]]/2) for i, P in W.items() if cl[i] in LARG and i not in (492150149, 492150150, 92340911, 448389379, 448389380, 448535591, 448535593, 448850135, 449271638, 449271640, 449271643, 449271645, 449273629, 448535589)]); RU = ferme(RU, 2.0)
    # aménagements : terrain de sport et stationnement, entre le boulevard et l'impasse
    ang = math.radians(-1.5); ctr = np.array([31.0, -61.0]); e1, e2 = np.array([math.cos(ang), math.sin(ang)]), np.array([-math.sin(ang), math.cos(ang)]); q = lambda x, y: tuple(ctr+e1*x+e2*y)
    TER = Polygon([q(-8.6, -15.6), q(8.6, -15.6), q(8.6, 15.6), q(-8.6, 15.6)]); PK = Polygon([(48.9, -79), (55.4, -79), (55.6, -60), (61.0, -35), (53.6, -33.6), (48.9, -58)])
    SOC = boite2(-300, -300, 300, 300); PRF = ferme(PR, 2.6).intersection(SOC); TROU = unary_union([PRF, TER, PK]).buffer(.16)
    VERT = unary_union([Polygon([(20, -34), (40.5, -36), (41.5, -60), (41.8, -96), (31.5, -108), (21.6, -72)]).buffer(1).difference(TER.buffer(.5))]); ilots = [p for p in polys(cercle(C, RA-LV/2+.4).difference(PRF)) if p.area > 8]
    med = [p for p in polys(Polygon(np.vstack([bA, bB[::-1]]) if np.hypot(*(bA[-1]-bB[0])) < 40 else np.vstack([bA, bB])).buffer(0).difference(PRF.buffer(.2)).difference(cercle(C, RA+LV/2))) if p.area > 60 and p.minimum_clearance > .3]
    lat = [p for p in polys(cercle(C, 46).difference(unary_union([PRF, RU]).buffer(.6)).difference(unary_union([LineString(bA), LineString(bB)]).convex_hull if False else Point(0, 0).buffer(.01))) if p.area > 40]
    ZV = unary_union([VERT, *ilots, *med, *lat]).difference(unary_union([PRF, TER, PK, RU]).buffer(.9)); ZV = conge(ZV, .8)
    plat = unary_union([PRF.intersection(cercle(C, 150)), cercle(C, 50), TER.buffer(8), PK.buffer(6)]); NIV = niveaux(s, 4.6, plat, 8, 13); sol = Sol(NIV)
    import n8_commun as CO
    q_ = CO.PLAQUES["a"]; ca = math.radians(q_["cap"]); w_ = lambda x, y: (q_["c"][0]*1000+x*math.cos(ca)+y*math.sin(ca), q_["c"][1]*1000-x*math.sin(ca)+y*math.cos(ca)); DEVANT = Polygon([w_(-36, 12), (w_(36, 12)), w_(26, -200), w_(-26, -200)])      # rien entre l'œil et la plaque
    EM = empreintes(s, 300, unary_union([PRF.buffer(.4), TER, PK, DEVANT]), .5); BT = [Polygon(b["P"]) for b in EM]; ZV = ZV.difference(unary_union(BT).buffer(1.2))
    terrain(s, NIV, unary_union([RU, PRF.buffer(.16)]), SOC, TROU)
    s.plaque(PRF, 0, PEAU+.12, "erable", .10); s.plaque(TER, 0, PEAU+.12, "erable2", .12, 1.5708); s.plaque(PK, 0, PEAU+.12, "erable2", .12, .2); s.plaque(ZV, PEAU, PEAU+.55, "vert", .16)
    # filets de laiton : bordures du projet
    fil = unary_union([p.exterior.buffer(.17, cap_style="flat") for p in polys(PRF)]+[LineString(h).buffer(.17) for p in polys(PRF) for h in p.interiors]).intersection(SOC.buffer(-.5)); s.plaque(fil, PEAU-.1, PEAU+.34, "laiton", .05)
    # tracé du terrain : bord, milieu, cercle, surfaces
    l = .16; c_ = lambda r_, w: Point(q(0, 0)).buffer(r_+w, 48).difference(Point(q(0, 0)).buffer(r_-w, 48)); R_ = lambda x0, x1, y0, y1: Polygon([q(x0, y0), q(x1, y0), q(x1, y1), q(x0, y1)]); cad = lambda x0, x1, y0, y1: R_(x0-l, x1+l, y0-l, y1+l).difference(R_(x0+l, x1-l, y0+l, y1-l))
    s.plaque(unary_union([cad(-7.4, 7.4, -14.2, 14.2), R_(-7.4, 7.4, -l, l), c_(2.2, l), cad(-2.6, 2.6, -14.2, -8.6), cad(-2.6, 2.6, 8.6, 14.2)]), PEAU, PEAU+.17, "laiton", .02)
    # places de stationnement : filets, puis voitures en épi droit
    bo = LineString([(49.0, -78), (49.0, -58), (53.8, -34.2)]); P, u = regulier(np.array(bo.coords), 2.75)
    for i, p in enumerate(P):
        d = P[min(i+1, len(P)-1)]-P[max(i-1, 0)]; d /= np.hypot(*d); n = np.array([d[1], -d[0]]); s.plaque(LineString([p+n*.3, p+n*5.6]).buffer(.12, cap_style="flat"), PEAU, PEAU+.16, "laiton", .02)
        if i < len(P)-1 and r.random() < .70: m = p+d*1.37+n*r.uniform(2.9, 3.3); s.aut.append((*m, PEAU+.12, math.atan2(n[1], n[0])+(math.pi if r.random() < .5 else 0)+r.normal(0, .02), r.integers(0, 3)))
    z = PEAU+.12; garees = len(s.aut)
    for L, dc in ((bA, 1.9), (bA, -1.9), (bB, 1.9), (bB, -1.9)): s.aut += voies(L, dc, 21, r, z, .42)
    t = np.linspace(0, math.tau, 80); s.aut += voies(np.c_[C[0]+RA*np.cos(t), C[1]+RA*np.sin(t)], .2, 19, r, z, .30); s.aut += voies(ng, -1.7, 20, r, z, .4)+voies(ng[::-1], -1.7, 23, r, z, .45)
    for b in bret[:3]: s.aut += voies(b, 0, 22, r, z, .35)
    s.aut = eclaircir(s.aut, garees)
    dans = prep(cercle(C, RA+6)); hors = lambda p: dans.contains(Point(p[:2])); [s.mrq.extend(tirets(L, z, sauf=hors)) for L in (bA, bB)]; s.mrq += tirets(np.c_[C[0]+RA*np.cos(t), C[1]+RA*np.sin(t)], z, 2.0, 2.0)+tirets(ng[3:], z, 1.6, 2.2)
    # arbres du projet : alignements et bosquets
    for L, dc, pas in ((bA, 7.0, 9.5), (bB, -7.0, 9.5)):
        P, u = regulier(L, 1.0)
        for i in range(6, len(P)-6, 1):
            if abs(u[i] % pas-pas/2) < .5:
                d = P[i+1]-P[i-1]; d /= np.hypot(*d); p = P[i]+np.array([-d[1], d[0]])*dc*(-1 if True else 1)
                if not PRF.buffer(1.6).contains(Point(p)) and not RU.buffer(.5).contains(Point(p)) and all(g.distance(Point(p)) > 2 for g in BT if g.distance(Point(p)) < 30) and r.random() < .9: s.arb.append((*(p+r.normal(0, .3, 2)), sol.z(*p)-.05, r.uniform(1.9, 2.6), 0))
    for p in semis(ZV.buffer(-1.0), 4.6, 900, [a[:2] for a in s.arb], 5): s.arb.append((*p, PEAU+.5, r.uniform(1.5, 2.9), 0))
    libre = SOC.buffer(-6).difference(unary_union([*[g.buffer(2.2) for g in BT], PRF.buffer(3), RU.buffer(1.4), TER.buffer(3), PK.buffer(3), ZV.buffer(2)]))
    for p in semis(libre, 8.5, 5200, (), 11):
        if r.random() < .42: s.arb.append((*p, sol.z(*p)-.05, r.uniform(1.4, 3.2), 1))
    # mâts d'éclairage le long du terre-plein
    ax = (regulier(bA, 5)[0], regulier(bB[::-1], 5)[0]); 
    for p in regulier(bA, 26)[0][1:-1]:
        i = int(np.argmin(np.hypot(*(ax[1]-p).T))); m = (p+ax[1][i])/2; d = ax[1][i]-p
        if np.hypot(*(m-C)) > 12: s.mat.append((*m, PEAU+.4, 9.5, math.atan2(d[1], d[0]), 2))
    for p, a in ((q(-9.6, -10), 0), (q(-9.6, 10), 0), (q(9.6, -10), math.pi), (q(9.6, 10), math.pi)): s.mat.append((*p, PEAU+.4, 8.0, a+ang, 1))
    for b in EM: zz = min(sol.z(*p) for p in [*b["P"], b["P"].mean(0)]); zt = sol.z(*b["P"].mean(0)); bloc(s, b["P"], zz-.12, zt+etages(b)*3.3+rng.uniform(.6, 1.3))
    s.ecrit()
# ================================================================ B : échangeur du Camp de Gaulle (projet)
def site_b():
    """le vrai projet : pont droit de 330 m sur dix rangées de piles, rampes entre deux murs, au-dessus d'un seul rond-point de 108 m ; quatre contre-allées, quatre branches courbes, deux bretelles d'évitement, deux passerelles."""
    s = Site("b", .4391, 9.4236, 460, LIB+"/n8_osm/cdg.json"); r = np.random.default_rng(5); W = {e["id"]: s.geo(e) for e in s.E if "highway" in e["tags"]}; cl = {e["id"]: e["tags"]["highway"] for e in s.E if "highway" in e["tags"]}
    th = math.radians(-14.6); ex, ey = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)]); M_ = lambda Q: np.asarray(Q, float)[:, :1]*ex+np.asarray(Q, float)[:, 1:2]*ey      # repère du pont (le long, en travers) → carte
    HT, ZS = 8.6, PEAU+.12; z_ax = lambda a: ZS+(HT-ZS)*float(np.clip((300-abs(a))/205, 0, 1)**2*(3-2*np.clip((300-abs(a))/205, 0, 1)))
    u = np.arange(-460, 461, 2.0); axe = M_(np.c_[u, np.zeros(len(u))]); zz = np.array([z_ax(a) for a in u]); tab = lambda dec: np.c_[axe+ey*dec, zz]
    k = np.abs(u) <= 306; s.rub.append(dict(p=np.round(np.c_[axe, zz][k], 3).tolist(), w=19.4, e=1.25))
    # chaussées au sol
    CA = [M_(lisse([(a*46, b*30), (a*62, b*22.5), (a*88, b*18.6), (a*125, b*17.6), (a*255, b*17.6), (a*300, b*15.5), (a*345, b*7.5), (a*380, b*5)], 12)) for a in (1, -1) for b in (1, -1)]
    BC = [M_(lisse(q, 12)) for q in ([(22, 38), (34, 66), (54, 110), (66, 170), (60, 270), (36, 480)], [(-26, 36), (-50, 66), (-92, 100), (-160, 134), (-270, 165), (-480, 190)], [(20, -39), (26, -68), (18, -115), (0, -190), (-14, -300), (-20, -480)], [(-28, -35), (-56, -60), (-104, -86), (-180, -112), (-290, -138), (-480, -160)])]
    EV = [M_(lisse(q, 12)) for q in ([(56, 122), (62, 88), (84, 55), (120, 32), (165, 20)], [(-84, -76), (-58, -77), (-26, -80), (4, -94), (14, -125)])]
    RI, RO = 38.0, 54.0; bande = lambda P, w: LineString(P).buffer(w/2, cap_style="flat"); rond = cercle((0, 0), RO, 256)
    BD = unary_union([bande(M_([(a*296, 0), (a*470, 0)]), 19.4) for a in (1, -1)])
    PRF = ferme(unary_union([rond, BD, *[bande(P, 7.8) for P in CA], *[bande(P, 8.6) for P in BC], *[bande(P, 5.0) for P in EV]]), 5.0).difference(cercle((0, 0), RI, 256)); SOC = boite2(-440, -440, 440, 440); PRF = PRF.intersection(SOC)
    pont = bande(M_([(-306, 0), (306, 0)]), 20.4); MIL = next(Polygon(s.geo(e)) for e in s.E if e["tags"].get("landuse") == "military").buffer(0); EAU = [Polygon(s.geo(e)).buffer(0) for e in s.E if e["tags"].get("natural") == "water"]; projet = unary_union([PRF, pont, cercle((0, 0), 100)])
    RU = unary_union([LineString(P).buffer(LARG[cl[i]]/2) for i, P in W.items() if cl[i] in ("residential", "service", "unclassified", "tertiary") and not LineString(P).intersects(MIL.buffer(-8)) and LineString(P).distance(Point(0, 0)) > 150]); RU = ferme(RU, 2.0).difference(projet.buffer(9)); RU = unary_union([p for p in polys(RU) if p.area > 500])
    NIV = []; sol = Sol(NIV)                                               # la plaine de l'aéroport : une seule plaque, sans courbes de niveau
    lac = [p for p in polys(unary_union(EAU).difference(projet.buffer(8)).intersection(SOC.buffer(-3))) if p.area > 200]
    MILS = conge(MIL.difference(projet.buffer(6)), 3).intersection(SOC.buffer(-2))
    terrain(s, NIV, unary_union([RU, PRF.buffer(.16), *lac]), SOC, None); s.plaque(MILS, PEAU, PEAU+1.6, "nu", .25)                    # terrain militaire : une plaque de bois nue, sans bâtiment
    for p in lac: s.plaque(p.buffer(-.1), 0, PEAU-.25, "resine", .02)
    s.plaque(PRF, 0, ZS, "erable", .10); fil = unary_union([LineString(h).buffer(.17) for p in polys(PRF) for h in [p.exterior, *p.interiors]]).intersection(SOC.buffer(-.5)).difference(cercle((0, 0), RI+.5)); s.plaque(fil, PEAU-.1, PEAU+.34, "laiton", .05)
    # îlot : bordure blanche, allées claires en croix, massifs
    s.plaque(cercle((0, 0), RI, 256).difference(cercle((0, 0), RI-1.7, 256)), 0, PEAU+.85, "blanc", .18)
    al = unary_union([bande(M_([(40*math.cos(a), 40*math.sin(a)), (-40*math.cos(a), -40*math.sin(a))]), 3.0) for a in (math.radians(58), math.radians(122))]+[bande(M_([(-40, 0), (40, 0)]), 11.0)]).intersection(cercle((0, 0), RI-1.75, 256))
    s.plaque(al, 0, PEAU+.30, "blanc", .06); ILE = conge(cercle((0, 0), RI-1.8, 256).difference(al.buffer(.12)), .3); s.plaque(ILE, 0, PEAU+.62, "vert", .16)
    # triangles de gazon entre les voies, bandes entre rampes et contre-allées
    ZV = cercle((0, 0), 104).difference(unary_union([PRF.buffer(1.0), cercle((0, 0), RI+1), pont.buffer(1.0)])); ZV = unary_union([ZV, bande(M_([(-262, 0), (262, 0)]), 26.4).difference(unary_union([PRF.buffer(1.0), cercle((0, 0), RO), pont.buffer(.9)]))]); ZV = unary_union([p for p in polys(conge(ZV, 1.0)) if p.area > 50]).difference(MILS.buffer(1)); s.plaque(ZV, PEAU, PEAU+.55, "vert", .16)
    EM = empreintes(s, 430, unary_union([MIL.buffer(6), projet.buffer(4)]), .5); BT = [Polygon(b["P"]) for b in EM]
    for b in EM: z0_ = min(sol.z(*p) for p in [*b["P"], b["P"].mean(0)]); zt = sol.z(*b["P"].mean(0)); bloc(s, b["P"], z0_-.12, zt+etages(b)*3.3+rng.uniform(.6, 1.3))
    # plantations : peu d'arbres, tailles très variées ; palmiers de laiton
    PA = []
    for p in semis(ILE.buffer(-2.2).difference(pont.buffer(2.5)), 9.5, 900, (), 6): PA.append((*p, PEAU+.6, r.uniform(7.5, 11), r.uniform(2, 9), r.uniform(0, 360))) if r.random() < .42 else s.arb.append((*p, PEAU+.6, r.uniform(1.2, 2.3), 0))
    for p in semis(ZV.buffer(-2.4).difference(pont.buffer(3)), 14, 1500, (), 7):
        if r.random() < .30: PA.append((*p, PEAU+.5, r.uniform(8, 12), r.uniform(2, 9), r.uniform(0, 360)))
        elif r.random() < .85: s.arb.append((*p, PEAU+.5, r.uniform(1.3, 3.6), 0))
    bois = unary_union([Polygon(s.geo(e)).buffer(0) for e in s.E if e["tags"].get("natural") == "wood"]).difference(projet.buffer(8)).intersection(SOC.buffer(-5))
    for p in semis(bois, 9.5, 6500, (), 13): s.arb.append((*p, sol.z(*p)-.05, r.uniform(2.2, 5.4), 1))
    libre = SOC.buffer(-6).difference(unary_union([*[g.buffer(2.6) for g in BT], RU.buffer(2), projet.buffer(9), MIL.buffer(5), bois.buffer(3), *[p.buffer(4) for p in lac]]))
    for p in semis(libre, 20, 2400, (), 11):
        if r.random() < .36: s.arb.append((*p, sol.z(*p)-.05, r.uniform(1.5, 4.2), 1))
    # voitures
    for dec, sg in ((7.3, -1), (2.9, -1), (-2.9, 1), (-7.3, 1)): P = tab(dec); s.aut += voies(P if sg > 0 else P[::-1], 0, 27, r, lambda p: p[2], .42)
    t = np.linspace(0, math.tau, 160); [s.aut.extend(voies(np.c_[R_*np.cos(t), R_*np.sin(t)], 0, 30, r, ZS, .40)) for R_ in (42.2, 49.8)]
    for L in [P[14:] for P in CA]+[P[14:] for P in BC]+EV: s.aut += voies(L, 1.9 if len(L) > 60 else 0, 30, r, ZS, .45, -1)+(voies(L, -1.9, 32, r, ZS, .45) if len(L) > 60 else [])
    # mâts : terre-plein du pont, contre-allées
    for a in range(-280, 281, 40): s.mat.append((*M_([(a+10, 0)])[0], z_ax(a+10)-.1, 9.0, math.atan2(ey[1], ey[0]), 2))
    for P in CA:
        Q, v = regulier(P, 38.0)
        for i in range(2, len(Q)-3): d = Q[i+1]-Q[i-1]; d /= np.hypot(*d); w = np.array([-d[1], d[0]]); w = w if (w@ey)*(Q[i]@ey) > 0 else -w; p = Q[i]+w*5.2; s.mat.append((*p, PEAU, 8.0, math.atan2(-w[1], -w[0]), 1))
    # marquage : axes, giratoire, passages piétons
    for dec in (5.1, -5.1): s.mrq += tirets(tab(dec), None)
    s.mrq += tirets(np.c_[46*np.cos(t), 46*np.sin(t)], ZS, 2.4, 3.0)
    for P in CA+BC: s.mrq += tirets(P[26:], ZS, 1.8, 2.6)
    for P, w in [(P, 7.8) for P in CA]+[(P, 8.6) for P in BC]:
        Q, v = regulier(P, .5); i = int(np.argmin(np.abs(np.hypot(*Q.T)-64))); d = Q[i+1]-Q[i-1]; d /= np.hypot(*d); n_ = np.array([-d[1], d[0]])
        for y in np.arange(-w/2+.8, w/2-.4, 1.15): c = Q[i]+n_*y; s.mrq.append([(*(c+d*a*1.7+n_*b*.29), ZS+.012) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    s.aut = eclaircir(s.aut, 0, jeu=.8); s.ecrit(); np.save(DON+"/b_palmiers.npy", np.array(PA, np.float32)); np.savez(DON+"/b_axe.npz", axe=axe, z=zz, u=u, ex=ex, ey=ey); dit("palmiers", len(PA), "terrain militaire", [np.round(p.bounds).tolist() for p in polys(MILS)])
# ================================================================ C : front de mer, la même ville que le plan 4
def site_c():
    import p4_prep as p4, p4_commun as K
    os.makedirs(DON+"/p4", exist_ok=True); p4.DON = DON+"/p4"                # rien n'est écrit chez le plan 4
    M1, M2, M3 = p4.masques(p4.G1), p4.masques(p4.G2), p4.masques(p4.G3); p4.COTE2 = M2["cote"].astype(np.float32); Z1, Z2, Z3 = p4.relief(p4.G1, M1), p4.relief(p4.G2, M2), p4.relief(p4.G3, M3); p4.facades(); L = p4.decoupe(p4.empreintes(M1, M2, Z2)); Wm, FN, ENC, H = p4.ville(L, Z2); dit("ville du plan 4", len(H))
    s = Site("c", K.LAT0, K.LON0, 10, None); r = np.random.default_rng(7); C0 = K.C0[:2]; RM = 2500
    G = p4.G2; pas = 2; z = cv2.GaussianBlur(Z2, (0, 0), 5)[::1, ::1]; terre = M2["terre"]
    def contour(m, G, ap, mini):
        c, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); A, T = [], []
        for q, hh in zip(c, h[0]):
            if len(q) < 24: continue
            p = Polygon(np.c_[G.x0+(q[:, 0, 0]+.5)*G.m, G.y1-(q[:, 0, 1]+.5)*G.m]).buffer(0); (T if hh[3] >= 0 else A).append(p)
        g = unary_union(A); g = g.difference(unary_union(T)) if T else g; return unary_union([p for p in polys(conge(g.simplify(ap), ap*2)) if p.area > mini])
    champ = Polygon([C0]+[C0+RM*np.array([math.sin(math.radians(a)), math.cos(math.radians(a))]) for a in np.linspace(80, 146, 50)]).buffer(1)
    G1 = p4.G1; pres = boite2(G1.x0+6, G1.y0+6, G1.x1-6, G1.y1-6); T1 = contour(M1["terre"], G1, .5, 60).intersection(pres); T2 = contour(terre, G, 1.2, 400).difference(pres.buffer(-.5)); TE = unary_union([T1.buffer(.6), T2.buffer(.6)]).buffer(-.6).intersection(champ); dit("terre", TE.area)
    QUAI = 3.0; NIV = []; zs = z-(QUAI)
    for k in range(1, 9):
        g = contour((zs > MARCHE*1.5*(k-.45)).astype(np.uint8), G, 2.0, 1500).intersection(TE.buffer(-7)); g = g if not NIV else g.intersection(NIV[-1].buffer(-3))
        if g.is_empty: break
        NIV.append(unary_union([p for p in polys(g) if p.area > 900]))
    ME = MARCHE*1.5; sol = lambda x, y: QUAI+ME*sum(1 for g in PN if g.contains(Point(x, y))); PN = [prep(g) for g in NIV]
    cl = ("trunk", "primary", "secondary", "trunk_link", "primary_link", "secondary_link", "tertiary"); RU = ferme(unary_union([LineString(P).buffer(p4.LARG[c]/2) for c, tg, P in p4.ROUTES if c in LARG and len(P) > 1 and LineString(P).distance(Point(C0)) < RM]).intersection(champ), 1.5)
    s.plaque(TE, -3, QUAI-PEAU, "quai", .15); s.plaque(TE.buffer(-.02).difference(RU), QUAI-PEAU, QUAI, "sol0", .10)
    for k, g in enumerate(NIV): zz = QUAI+ME*k; s.plaque(g, zz, zz+ME-PEAU, "marche", .05); s.plaque(g.difference(RU), zz+ME-PEAU, zz+ME, "sol%d" % (1+k % 2), .10)
    # promenade du front de mer : bande d'érable clair le long du rivage, filet de laiton
    F = 760; proche = cercle((-250, 250), F).intersection(champ); TV = unary_union([T1.buffer(.6), T2.buffer(.6)]).buffer(-.6); PRO = TV.buffer(-1.2).difference(TV.buffer(-9.0)).intersection(proche).intersection(TE.buffer(-1)); PRO = unary_union([p for p in polys(conge(PRO, .8)) if p.area > 120]); s.plaque(PRO, QUAI-.02, QUAI+.45, "erable", .10); s.plaque(unary_union([LineString(h).buffer(.18) for p in polys(PRO) for h in [p.exterior, *p.interiors]]), QUAI+.3, QUAI+.72, "laiton", .05)
    CH = [((c[0][0], c[0][1]), c[1], c[2], c[3], c[4]) for c in p4.CHANTIERS]; json.dump(dict(chantiers=[dict(c=c[0], a=c[1], la=c[2], lb=c[3], nv=c[4], z=sol(*c[0])) for c in CH], palmiers=[(*p[:2], sol(*p[:2]), *p[2:]) for p in K.PALMIERS]), open(DON+"/c_plus.json", "w"))
    n = 0
    for b in H:
        c = b["P"].mean(0); D = np.hypot(*(c-C0))
        if D > RM-20 or not TE.contains(Point(c)): continue
        P = b["P"]; P = P if aire(P) > 0 else P[::-1]; zt = b["zt"]+0.0; z0 = min(sol(*q) for q in [*P, c]); bloc(s, P, z0-.12, max(z0+3.0, zt)); n += 1
    RO = np.load(LIB+"/p4_donnees/semis.npz"); AR = RO["arbres"]; ay = np.hypot(AR[:, 0]-C0[0], AR[:, 1]-C0[1]); k = (ay < 1500) & (AR[:, 3] < 2); HB = {0: (6.5, 13), 1: (4.4, 9)}; 
    Bp = prep(unary_union([Polygon(b["P"]).buffer(1.5) for b in H if np.hypot(*(b["P"].mean(0)-C0)) < 1600]))
    for x, y, zz, t, e in AR[k]:
        if Bp.contains(Point(x, y)) or not TE.contains(Point(x, y)): continue
        s.arb.append((x, y, sol(x, y)-.05, HB[int(t)][0]*e*.62, 1))
    # voitures et candélabres du boulevard, cocotiers de la promenade
    for c, tg, Pm in p4.ROUTES:
        if c not in ("trunk", "primary", "secondary") or len(Pm) < 2: continue
        L_ = LineString(Pm).intersection(champ.buffer(-4)).intersection(TE.buffer(-2)).intersection(cercle(C0, 1250))
        for g in (L_.geoms if hasattr(L_, "geoms") else [L_]):
            if g.geom_type != "LineString" or g.length < 40: continue
            for dc in (1.9, -1.9): s.aut += voies(np.array(g.coords), dc, 17, r, lambda p: sol(p[0], p[1])-PEAU+.05, .35)
            if c in ("trunk", "primary"):
                Q, u = regulier(np.array(g.coords), 27.0)
                for i in range(len(Q)-1): dd = Q[i+1]-Q[i]; dd /= max(1e-6, np.hypot(*dd)); nn = np.array([-dd[1], dd[0]]); q = Q[i]+nn*6.2; s.mat.append((*q, sol(*q)-.05, 9.0, math.atan2(-nn[1], -nn[0]), 1))
    ax = [p for p in polys(TV.buffer(-5.2).intersection(cercle((-250, 250), 620)).intersection(champ.buffer(-3)))]; PA = []; fixes = np.array([q[:2] for q in K.PALMIERS])
    for p in ax:
        Q, u = regulier(np.array(p.exterior.coords), 1.0); k = 6.0
        while k < u[-1]:
            q = Q[min(int(k), len(Q)-1)]+r.normal(0, .8, 2); k += r.uniform(9, 17)
            if TV.boundary.distance(Point(q)) < 7.5 and pres.contains(Point(q)) and np.hypot(*(fixes-q).T).min() > 7 and not Bp.contains(Point(q)): PA.append((*q, sol(*q)+.4, r.uniform(8.0, 12.5), r.uniform(3, 12), r.uniform(0, 360)))
    np.save(DON+"/c_palmiers.npy", np.array([(*p[:2], sol(*p[:2])+.4, *p[2:]) for p in K.PALMIERS]+PA, np.float32)); dit("palmiers", len(PA))
    # distance au rivage (fond de la résine) : 1 m par pixel
    x0, y1, n_ = -900, 700, 1400; mm = np.zeros((n_, n_), np.uint8)
    for p in polys(TE): cv2.fillPoly(mm, [np.round(np.c_[np.array(q.coords)[:, 0]-x0, y1-np.array(q.coords)[:, 1]]*16).astype(np.int32) for q in [p.exterior, *p.interiors]], 255, cv2.LINE_8, 4)
    dm = cv2.distanceTransform(255-mm, cv2.DIST_L2, 5); cv2.imwrite(DON+"/c_fond.png", np.clip(dm, 0, 255).astype(np.uint8)); s.ecrit()
    # enrochements : pierres le long du rivage proche
    ln = [q for p in polys(TE) for q in [p.exterior]]; O = []; rr = np.random.default_rng(4)
    for q in ln:
        P, u = regulier(np.array(q.coords), .8)
        for i in range(1, len(P)-1):
            if np.hypot(*(P[i]-C0)) > 900 or not champ.buffer(-3).contains(Point(P[i])) or not pres.buffer(-3).contains(Point(P[i])): continue
            dd = P[i+1]-P[i-1]; dd /= max(1e-6, np.hypot(*dd)); nn = np.array([dd[1], -dd[0]]); nn = nn if not TE.contains(Point(P[i]+nn*.5)) else -nn
            for _ in range(4): a = rr.random()**1.2; O.append((*(P[i]+nn*(a*4.6-.6)+dd*rr.uniform(-.5, .5)), (1-a)*(QUAI-1.3)-.2+rr.uniform(-.3, .3), rr.uniform(.8, 2.1)*(1.05-.35*a)))
    np.save(DON+"/c_rochers.npy", np.array(O, np.float32)); dit("enrochements", len(O))
def site_ciel():
    """le ciel du plan 4, exactement : table (hauteur, azimut) pour la vitre, et panorama pour l'éclairage de Cycles."""
    import p4_fini as F4
    T = F4.don()["ciel"][:, :2880].astype(np.float32)*2.0**F4.EXPO; np.save(DON+"/ciel.npy", T.astype(np.float16)); dit("ciel", T.shape, T.max())
    H, W = 1024, 2048; el = (.5-(np.arange(H)+.5)/H)*180; u = (np.arange(W)+.5)/W; az = (90-(.5-u)*-360) % 360                   # Blender : u = .5 regarde +X, sens trigonométrique vers la gauche
    lon = (.5-u)*2*math.pi; x, y = np.cos(lon), np.sin(lon); az = np.degrees(np.arctan2(x, y)) % 360
    A, L = np.meshgrid(az/.125, np.maximum(el, 0)/.0625); im = cv2.remap(np.concatenate([T, T[:, :8]], 1), A.astype(np.float32), np.minimum(L, 1439).astype(np.float32), cv2.INTER_LINEAR); sol = np.array([.010, .012, .016], np.float32)
    k = np.clip(-el/2.0, 0, 1)[:, None, None].astype(np.float32); im = im*(1-k)+sol*k; f = cv2.copyMakeBorder(im, 0, 0, 64, 64, cv2.BORDER_WRAP); f = cv2.GaussianBlur(f, (0, 0), 13, sigmaY=.1)[:, 64:-64]; k = np.clip((6.5-el)/3.5, 0, 1)[:, None, None].astype(np.float32); im = im*(1-k)+f*k; cv2.imwrite(DON+"/ciel.hdr", im[..., ::-1]); dit("panorama", im.max())
if __name__ == "__main__":
    for k in (sys.argv[1] if len(sys.argv) > 1 else "A,B,C,CIEL").split(","): {"A": site_a, "B": site_b, "C": site_c, "CIEL": site_ciel}[k]()
