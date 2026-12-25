"""Plan 4, préparation (à lancer une fois, avec venv/bin/python ; p4.py la lance s'il manque des fichiers) :
données OpenStreetMap et relief SRTM (lib/p4_osm, lib/p4_relief) → lib/p4_donnees : relief, sols peints, bâtiments, arbres, lampes, fenêtres."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from p4_commun import *
cv2.setNumThreads(2); T0 = time.time(); rng = np.random.default_rng(41)
os.makedirs(DON, exist_ok=True)
def dit(*a): print("%6.1f s" % (time.time()-T0), *a, flush=True)
BAT = [e for e in json.load(open(LIB+"/p4_osm/bati.json"))["elements"] if "geometry" in e]
RES = json.load(open(LIB+"/p4_osm/reste.json"))["elements"]; TERRE = json.load(open(LIB+"/p4_osm/terre.json"))["poly"]
def geom(e): g = e["geometry"]; return np.stack(xy([q["lon"] for q in g], [q["lat"] for q in g]), -1)
# ---------------------------------------------------------------- grilles
class Grille:
    def __init__(s, nom, x0, x1, y0, y1, m): s.nom, s.x0, s.x1, s.y0, s.y1, s.m = nom, x0, x1, y0, y1, m; s.W, s.H = int(round((x1-x0)/m)), int(round((y1-y0)/m))
    def px(s, P): P = np.asarray(P, float); return np.stack([(P[..., 0]-s.x0)/s.m-.5, (s.y1-P[..., 1])/s.m-.5], -1)
    def zeros(s, t=np.uint8, c=None): return np.zeros((s.H, s.W) if c is None else (s.H, s.W, c), t)
    def aire(s, im, P, v): cv2.fillPoly(im, [np.round(s.px(p)*16).astype(np.int32) for p in (P if isinstance(P, list) else [P])], v, cv2.LINE_8, 4)
    def trait(s, im, P, v, w, aa=True): cv2.polylines(im, [np.round(s.px(P)*16).astype(np.int32)], False, v, max(1, int(round(w/s.m))), cv2.LINE_AA if aa else cv2.LINE_8, 4)
    def XY(s, plein=True): X, Y = (s.x0+(np.arange(s.W)+.5)*s.m).astype(np.float32)[None], (s.y1-(np.arange(s.H)+.5)*s.m).astype(np.float32)[:, None]; return (np.repeat(X, s.H, 0), np.repeat(Y, s.W, 1)) if plein else (X, Y)
    def lire(s, im, P, inter=cv2.INTER_LINEAR): q = s.px(P).astype(np.float32); sh = q.shape[:-1]; q = q.reshape(-1, 1, 2); n = 30000; return np.concatenate([cv2.remap(im, q[i:i+n], None, inter, borderMode=cv2.BORDER_REPLICATE) for i in range(0, len(q), n)]).reshape(*sh, *im.shape[2:])
G1, G2, G3 = (Grille(n, *GRILLES[n]) for n in ("pres", "moyen", "loin"))
def rng_im(sh, s, seed):
    """bruit gaussien lissé, moyenne 0, écart type 1 ; s : taille des taches en pixels."""
    r = np.random.default_rng(seed); k = max(1, int(s/3)); h, w = sh[0]//k+4, sh[1]//k+4; n = cv2.GaussianBlur(r.normal(size=(h, w)).astype(np.float32), (0, 0), max(.5, s/k/2)); n = cv2.resize(n, (sh[1], sh[0]), interpolation=cv2.INTER_CUBIC); return (n-n.mean())/n.std()
def fbm(G, s, seed, o=4): return sum(rng_im((G.H, G.W), max(1.0, s/G.m/2**k), seed+k)*.55**k for k in range(o))/math.sqrt(sum(.55**(2*k) for k in range(o)))
# ---------------------------------------------------------------- relief SRTM
def srtm():
    R = np.vstack([np.hstack([cv2.imread(LIB+"/p4_relief/t_13_%d_%d.png" % (x, y))[..., ::-1].astype(np.float32) for x in range(4305, 4313)]) for y in range(4081, 4089)]); return R[..., 0]*256+R[..., 1]+R[..., 2]/256-32768
SR = srtm()
def altitude(P):
    lon, lat = P[..., 0]/KX+LON0, P[..., 1]/KY+LAT0; n = 2**13; r = np.radians(lat)
    px, py = ((lon+180)/360*n-4305)*256-.5, ((1-np.arcsinh(np.tan(r))/math.pi)/2*n-4081)*256-.5; return cv2.remap(SR, px.astype(np.float32), py.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
LARG = {"trunk": 9.5, "primary": 8.6, "secondary": 8.2, "tertiary": 7.2, "residential": 5.4, "unclassified": 5.6, "service": 4.2, "living_street": 5, "trunk_link": 6.5, "primary_link": 6.2, "secondary_link": 6.0, "tertiary_link": 5.5, "track": 3.4, "construction": 7, "footway": 2.2, "path": 1.8, "pedestrian": 4, "steps": 2}
ROUTES = [(e["tags"]["highway"], e["tags"], geom(e)) for e in RES if "geometry" in e and "highway" in e.get("tags", {}) and e["tags"]["highway"] in LARG]
def masques(G):
    M = {}; t = G.zeros()
    for p in TERRE:
        G.aire(t, np.stack(xy(*np.array(p["ext"]).T), -1), 255)
        for h in p["trous"]: G.aire(t, np.stack(xy(*np.array(h).T), -1), 0)
    X, Y = G.XY()
    M["terre"] = t
    M["cote"] = (cv2.distanceTransform(t, cv2.DIST_L2, 5)-cv2.distanceTransform(255-t, cv2.DIST_L2, 5))*G.m      # distance signée au rivage, + à terre
    if G is G3: return M
    M["dig"] = G.zeros()
    for e in RES:
        if "geometry" in e and e.get("tags", {}).get("man_made") in ("breakwater", "groyne", "pier"): G.trait(M["dig"], geom(e), 255, 7 if e["tags"]["man_made"] != "pier" else 4, False)
    for nom, cl in (("grande", ("trunk", "primary", "secondary", "trunk_link", "primary_link", "secondary_link", "tertiary", "tertiary_link")), ("petite", ("residential", "unclassified", "living_street", "construction")), ("service", ("service", "track", "pedestrian", "footway", "path", "steps"))):
        M[nom] = G.zeros()
        for c, tg, P in ROUTES:
            if c in cl: G.trait(M[nom], P, 255, LARG[c], G.m < 1)
    M["remblai"] = G.zeros(); G.aire(M["remblai"], np.array(REMBLAI, float), 255); M["remblai"][t == 0] = 0
    M["bati"] = G.zeros()
    for e in BAT: G.aire(M["bati"], geom(e), 255)
    for nom, test in (("herbe", lambda t: t.get("landuse") in ("grass", "recreation_ground", "village_green", "cemetery") or t.get("leisure") in ("park", "garden", "pitch", "track") or t.get("natural") == "grassland"), ("bois", lambda t: t.get("natural") == "wood" or t.get("landuse") == "forest"), ("terrain", lambda t: t.get("leisure") == "pitch"),
                      ("parking", lambda t: t.get("amenity") == "parking"), ("plage", lambda t: t.get("natural") == "beach"), ("chantier", lambda t: t.get("landuse") == "construction"), ("eau", lambda t: t.get("natural") == "water"), ("piscine", lambda t: t.get("leisure") == "swimming_pool")):
        M[nom] = G.zeros()
        for e in RES:
            if "geometry" in e and len(e["geometry"]) > 3 and e["type"] == "way" and test(e.get("tags", {})): G.aire(M[nom], geom(e), 255)
    return M
GB = Grille("base", -3000, 9800, -3900, 6000, 10.0)
def base():
    """SRTM lissé et abaissé (il voit les toits et les arbres)."""
    X, Y = GB.XY(); r = np.hypot(X-C0[0], Y-C0[1]); z = np.clip(altitude(np.stack([X, Y], -1)), 0, 160).astype(np.float32); return np.maximum(cv2.GaussianBlur(z, (0, 0), 5.5)-4.0, 0)
ZB = base()
def relief(G, M):
    """altitude du sol, raccordée au rivage par un profil de quai."""
    X, Y = G.XY(); r2 = ((X-np.float32(C0[0]))**2+(Y-np.float32(C0[1]))**2).astype(np.float32); d = M["cote"]
    z = cv2.remap(ZB, (X-GB.x0)/GB.m-.5, (GB.y1-Y)/GB.m-.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    quai = np.clip(d*.75, -3, 2.9)+np.clip((d-6)/90, 0, 1)*1.2; return (quai+z*np.clip((d-15)/140, 0, 1)**1.2-r2/RT).astype(np.float32)
# ---------------------------------------------------------------- bâtiments : vraies empreintes, volumes génériques
CEL, ETG = 3.2, 3.1                                                    # une cellule de façade : 3,2 m de large, un étage de 3,1 m
STYLES = ("maison", "bandeaux", "balcons", "vitre", "brise", "commerce", "hangar", "ossature")
FEN = {0: (1.05, 2.15, .95, 2.15), 1: (.35, 2.85, 1.0, 2.25), 2: (.7, 2.5, .1, 2.3), 3: (.12, 3.08, .25, 2.85), 4: (.5, 2.7, .8, 2.4), 5: (.3, 2.9, .1, 2.5)}     # fenêtre dans la cellule : x0, x1, z0, z1
MURS = np.array([(214, 208, 196), (206, 200, 190), (212, 196, 160), (196, 162, 114), (200, 164, 148), (172, 186, 196), (178, 190, 166), (152, 148, 140), (172, 170, 166), (168, 112, 88), (222, 218, 208)]); PM = np.array([20, 16, 16, 7, 6, 5, 4, 12, 8, 2, 8.])
TOLES = np.array([(150, 152, 152), (120, 118, 114), (124, 76, 56), (94, 60, 48), (136, 58, 50), (76, 104, 134), (80, 108, 90), (178, 172, 158), (98, 82, 72), (136, 128, 118)]); PT = np.array([18, 16, 20, 11, 9, 4, 5, 6, 7, 10.])
from p4_cadre import EVITES, RETIRES                                              # bâtiments à ne pas montrer : hors cadre, et absents du modèle
def aire_signee(P): x, y = P.T; return .5*float(np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y))
def normes(P): d = np.roll(P, -1, 0)-P; l = np.maximum(np.linalg.norm(d, axis=1), 1e-6); return np.stack([d[:, 1], -d[:, 0]], -1)/l[:, None], l     # vers l'extérieur (contour antihoraire)
def rentre(P, w):
    n, _ = normes(P); a, b = np.roll(n, 1, 0), n; h = (a+b)/np.maximum(.4, 1+(a*b).sum(1))[:, None]; return P-h*w
def triangule(P):
    """oreilles ; P antihoraire, renvoie des indices."""
    I = list(range(len(P))); T = []; g = 0
    cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I) > 3 and g < 400:
        g += 1; ok = False
        for k in range(len(I)):
            i, j, l = I[k-1], I[k], I[(k+1) % len(I)]; a, b, c = P[i], P[j], P[l]
            if cr(a, b, c) <= 1e-9: continue
            if any(cr(a, b, P[q]) > -1e-9 and cr(b, c, P[q]) > -1e-9 and cr(c, a, P[q]) > -1e-9 for q in I if q not in (i, j, l)): continue
            T.append((i, j, l)); I.pop(k); ok = True; break
        if not ok: break
    if len(I) >= 3: T += [(I[0], I[k], I[k+1]) for k in range(1, len(I)-1)]
    return T
class Maille:
    """quadrilatères indépendants : sommets, UV (m ou cellules), matière, teinte."""
    def __init__(s): s.V, s.U, s.M, s.C = [], [], [], []
    def q(s, V, U, m, c): s.V.append(V); s.U.append(U); s.M.append(m); s.C.append(c)
    def fin(s): return dict(V=np.asarray(s.V, np.float32), U=np.asarray(s.U, np.float32), M=np.asarray(s.M, np.uint8), C=np.asarray(s.C, np.uint8))
TERR, TOLE, PLAT = 8, 9, 10                                            # matières de toit : terrasse, tôle, plate-bande de béton
def zone_centre(c): return -520 < c[1] < 2600 and float(G2.lire(COTE2, np.asarray(c, float)[None])[0]) < 430      # centre : les rues proches du front de mer
def empreintes(M1, M2, Z2):
    """bâtiments OSM, puis maisons génériques le long des rues que la carte montre sans bâti."""
    L = []; vu = M2["bati"].copy()
    for e in BAT:
        P = geom(e)[:-1].astype(np.float32); t = e["tags"]
        if len(P) < 3 or t.get("building") in ("roof", "toilets") or e["id"] in EVITES or e["id"] in RETIRES: continue
        Q = cv2.approxPolyDP(P[:, None], .45, True)[:, 0].astype(float); a = aire_signee(Q)
        if abs(a) < 14 or len(Q) < 3: continue
        if a < 0: Q = Q[::-1]
        if any(np.hypot(*(Q.mean(0)-np.array(k[0]))) < 34 for k in CHANTIERS): continue
        try: nv = int(float(t.get("building:levels", 0)))
        except ValueError: nv = 0
        L.append(dict(P=Q, a=abs(a), nv=nv, t=t.get("building"), gen=False))
    n0 = len(L); dens = cv2.GaussianBlur((M2["bati"] > 0).astype(np.float32), (0, 0), 42/G2.m)
    libre = (M2["terre"] > 0) & (M2["cote"] > 25) & (M2["eau"] == 0) & (M2["bois"] == 0) & (M2["herbe"] == 0) & (M2["chantier"] == 0) & (M2["grande"] == 0) & (M2["petite"] == 0) & (M2["parking"] == 0)
    for c, tg, P in ROUTES:
        if c not in ("residential", "unclassified", "secondary", "tertiary") or np.hypot(*(P.mean(0)-C0[:2])) > 6500: continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; w = LARG[c]
        for sd in (-1, 1):
            u = rng.uniform(4, 16)
            while u < s[-1]-4:
                la, pr = rng.uniform(9, 17), rng.uniform(8, 13); i = min(np.searchsorted(s, u, "right")-1, len(P)-2); d = (P[i+1]-P[i])/max(1e-6, s[i+1]-s[i]); o = P[i]+d*(u-s[i]); n = np.array([-d[1], d[0]])*sd
                c_ = o+n*(w/2+rng.uniform(3, 9)+pr/2); a = math.atan2(d[1], d[0])+rng.normal(0, .06); e1, e2 = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
                Q = np.array([c_-e1*la/2-e2*pr/2, c_+e1*la/2-e2*pr/2, c_+e1*la/2+e2*pr/2, c_-e1*la/2+e2*pr/2]); T = np.vstack([Q, (Q+np.roll(Q, 1, 0))/2, c_[None]]); q = np.round(G2.px(T)).astype(int); u += la+rng.uniform(3, 14)
                if (q < 0).any() or (q[:, 0] >= G2.W).any() or (q[:, 1] >= G2.H).any(): continue
                y, x = q[:, 1], q[:, 0]
                if dens[y, x].max() < .035 and libre[y, x].all() and not vu[y, x].any() and rng.random() < .74: L.append(dict(P=Q, a=la*pr, nv=0, t="house", gen=True)); G2.aire(vu, Q, 255)
    dit("bâtiments OSM", n0, "génériques", len(L)-n0); M2["bati"] = vu
    for b in L[n0:]: G1.aire(M1["bati"], b["P"], 255)
    return L
def niveaux(b, ctr):
    """nombre d'étages plausible d'après l'usage et la surface, quand la carte ne le dit pas."""
    a, r = b["a"], rng.random()
    if b["t"] in ("house", "detached", "terrace") or (not ctr and a < 260): return 1 if r < .68 else 2 if r < .95 else 3
    if a < 130: return 1 if r < .50 else 2 if r < .86 else 3
    if a < 320: return 1 if r < .22 else 2 if r < .56 else 3 if r < .84 else 4 if r < .95 else 5
    if a < 1000: return (2 if r < .24 else 3 if r < .50 else 4 if r < .72 else 5 if r < .88 else 7) if ctr else (1 if r < .5 else 2 if r < .85 else 3)
    n = (2 if r < .30 else 3 if r < .55 else 4 if r < .76 else 5 if r < .90 else 7) if ctr else (1 if r < .55 else 2 if r < .9 else 3); return min(n, 3) if a > 3000 else n
def decoupe(L):
    """les grands immeubles deviennent deux ou trois corps de hauteurs et de profondeurs inégales ; rien ne dépasse derrière le premier chantier ni derrière les cocotiers."""
    O = []; bas = [(math.atan2(c[0][0]-C0[0], c[0][1]-C0[1]), np.hypot(*(np.array(c[0])-C0[:2])), 3.0) for c in CHANTIERS]+[(math.atan2(p[0]-C0[0], p[1]-C0[1]), np.hypot(p[0]-C0[0], p[1]-C0[1]), 1.0) for p in PALMIERS]
    for b in L:
        c = b["P"].mean(0); ctr = zone_centre(c); D = np.hypot(*(c-C0[:2])); az = math.atan2(c[0]-C0[0], c[1]-C0[1]); b["nv"] = b["nv"] or niveaux(b, ctr)
        v_ = b["P"]-C0[:2]; az_ = np.degrees(np.arctan2(v_[:, 0], v_[:, 1]))
        for k_, (a_, d_, e_) in enumerate(bas):
            pal = k_ >= len(CHANTIERS); touche = (az_.min() < math.degrees(a_)+.8 and az_.max() > math.degrees(a_)-.8) if pal else abs(math.degrees(az-a_)) < e_
            if touche and D > d_-10 and D < d_+900: b["nv"] = min(b["nv"], 2 if pal else 3)
        (cx, cy), (w, h), an = cv2.minAreaRect(b["P"].astype(np.float32)); plein = b["a"]/max(1, w*h)
        if b["nv"] < 4 or b["a"] < 420 or plein < .62 or D > 2200: O.append(b); continue
        an = math.radians(an); e1, e2 = np.array([math.cos(an), math.sin(an)]), np.array([-math.sin(an), math.cos(an)]); la, lb = w, h
        if la < lb: e1, e2, la, lb = e2, -e1, lb, la
        k = 3 if la > 38 else 2; f = np.r_[0, np.sort(rng.uniform(.28, .72, k-1)) if k == 2 else [rng.uniform(.26, .38), rng.uniform(.60, .74)], 1]; dn = rng.permutation([0, -1, -2] if k == 3 else [0, -1]); o = np.array([cx, cy])
        for i in range(k):
            x0, x1 = -la/2+la*f[i], -la/2+la*f[i+1]; r0, r1 = rng.uniform(0, .10, 2)*lb if dn[i] else (0, 0); Q = np.array([o+e1*x+e2*y for x, y in ((x0, -lb/2+r0), (x1, -lb/2+r0), (x1, lb/2-r1), (x0, lb/2-r1))]); Q = Q if aire_signee(Q) > 0 else Q[::-1]; O.append(dict(P=Q, a=abs(aire_signee(Q)), nv=max(2, b["nv"]+int(dn[i])), t=b["t"], gen=b["gen"]))
    return O
def ville(L, Z2):
    """volumes : murs en cellules de façade, toits de tôle ou terrasses ; renvoie maillage, fenêtres, encombrants, hauteurs."""
    W = Maille(); F = []; E = []; H = []
    for b in L:
        P, a = b["P"], b["a"]; c = P.mean(0); z = G2.lire(Z2, P); z0, z1 = float(z.min())-.4, float(z.max()); D = float(np.hypot(*(c-C0[:2]))); ctr = zone_centre(c)
        az = math.degrees(math.atan2(c[0]-C0[0], c[1]-C0[1])); b["vu"] = VU_AZ[0] < az < VU_AZ[1]
        if not b["vu"]: continue
        rec = cv2.minAreaRect(P.astype(np.float32)); (rx, ry), (rw, rh), ra = rec; plein = a/max(1, rw*rh); nv = b["nv"]; r = rng.random()
        halle = b["t"] in ("warehouse", "industrial", "supermarket") or (a > 2200 and nv <= 2 and rng.random() < .6)
        pente = nv <= 2 and plein > .74 and a < 420 and rng.random() < (.62 if ctr else .90)
        st = 6 if halle else 7 if b["t"] == "construction" else 0 if nv <= 2 and a < 420 else int(rng.choice([1, 2, 3, 4], p=[.38, .34, .10, .18]))
        cm = MURS[rng.choice(len(MURS), p=PM/PM.sum())]*rng.uniform(.52, 1.06)+rng.normal(0, 4, 3)
        if st == 3: cm = np.array([120, 136, 148])*rng.uniform(.8, 1.1)
        if st == 7: cm = np.array([146, 142, 134.])
        if halle: cm = TOLES[rng.choice([0, 1, 7, 9])]*1.05
        ct = TOLES[rng.choice(len(TOLES), p=PT/PT.sum())]*rng.uniform(.82, 1.08)+rng.normal(0, 3, 3)
        cm, ct = cm.clip(20, 235), ct.clip(20, 225); ht = nv*ETG+(1.6 if halle else .35 if pente else .15); zt = z1+ht; b.update(z0=z0, zt=zt, nv=nv)
        n, l = normes(P); m = len(P); u0, v0 = rng.integers(0, 16, 2); k = 0; ps, ks = None, 0
        if not pente and nv <= 2 and a < 900 and rng.random() < .45:                                      # toit d'un seul pan, à peine incliné
            q_ = math.radians(ra)+(0 if rw < rh else math.pi/2)+(math.pi if rng.random() < .5 else 0); ps = np.array([math.cos(q_), math.sin(q_)]); ks = math.tan(math.radians(rng.uniform(3, 8)))
        dz = (lambda p: float((p-c)@ps)*ks) if ps is not None else (lambda p: 0.0)
        para = .95 if not pente and ps is None and not halle else 0.0
        for i in range(m):
            A, B = P[i], P[(i+1) % m]; nc = max(1, int(round(l[i]/CEL))) if l[i] > 2.0 else 0; za, zb = zt+dz(A), zt+dz(B)
            if nc and st < 6:
                uu, vv = u0+k, v0; com = 1 if ctr and nv >= 2 and a > 160 and st != 3 else 0
                if com: W.q([(*A, z0), (*B, z0), (*B, z1+ETG), (*A, z1+ETG)], [(uu, (z0-z1)/ETG+vv), (uu+nc, (z0-z1)/ETG+vv), (uu+nc, vv+1), (uu, vv+1)], 5, cm)
                zb_ = z1+ETG if com else z0; W.q([(*A, zb_), (*B, zb_), (*B, zb), (*A, za)], [(uu, (zb_-z1)/ETG+vv), (uu+nc, (zb_-z1)/ETG+vv), (uu+nc, (zb-z1)/ETG+vv), (uu, (za-z1)/ETG+vv)], st, cm)
                vers = (C0[:2]-c); f = float(n[i]@vers)/max(1, np.linalg.norm(vers))
                if f > .08 and D < 5200:
                    for et in range(nv):
                        for q in range(nc): F.append((*(A+(B-A)*((q+.5)/nc)), z1+et*ETG, n[i][0], n[i][1], l[i]/nc, st if et or not com else 5, (uu+q) % 16, (vv+et) % 16, D, float(ctr), nv, a))
            else: W.q([(*A, z0), (*B, z0), (*B, zb), (*A, za)], [(k*1.0, 0), (k+l[i]/CEL, 0), (k+l[i]/CEL, (zb-z0)/ETG), (k*1.0, (za-z0)/ETG)], st if st >= 6 else PLAT, cm)
            if nc >= 2 and nv >= 3 and st < 6 and D < 1500 and float(n[i]@(C0[:2]-c)) > 0:                       # balcons et casquettes : de vrais débords
                tout = st == 2 or rng.random() < .35; dep = rng.uniform(.8, 1.35); u = 0; ns = np.array([*n[i], 0.0]); V3 = lambda q, zz: np.array([*q, zz])
                while u < nc:
                    lg_ = nc if tout else int(rng.integers(1, 4)); u1 = min(nc, u+lg_)
                    if tout or rng.random() < .5:
                        A3, B3 = A+(B-A)*(u/nc), A+(B-A)*(u1/nc); plein_ = rng.random() < .55
                        for et in range(1, nv+(1 if rng.random() < .6 else 0)):
                            zf = z1+et*ETG; a0, b0, a1_, b1_ = V3(A3, zf), V3(B3, zf), V3(A3, zf)+ns*dep, V3(B3, zf)+ns*dep; e_ = np.array([0, 0, .16]); gc = np.array([0, 0, 1.0 if et < nv else .16]); U_ = [(0, 0), (.4, 0), (.4, .1), (0, .1)]
                            W.q([tuple(a0-e_), tuple(b0-e_), tuple(b1_-e_), tuple(a1_-e_)][::-1], U_, PLAT, cm*.9); W.q([tuple(a1_-e_), tuple(b1_-e_), tuple(b1_+(gc if plein_ else 0)), tuple(a1_+(gc if plein_ else 0))], U_, PLAT, cm*1.04); W.q([tuple(a0), tuple(a1_), tuple(b1_), tuple(b0)][::-1], U_, PLAT, cm)
                            for p0_, p1_ in ((a0, a1_), (b1_, b0)): W.q([tuple(p0_-e_), tuple(p1_-e_), tuple(p1_+(gc if plein_ else 0)), tuple(p0_+(gc if plein_ else 0))], U_, PLAT, cm*.95)
                    u = u1
            k += max(nc, 1)
        if pente:
            e1 = np.array([math.cos(math.radians(ra)), math.sin(math.radians(ra))]); e2 = np.array([-e1[1], e1[0]]); la, lb = rw, rh
            if la < lb: e1, e2, la, lb = e2, -e1, lb, la
            o = np.array([rx, ry]); av = rng.uniform(.35, .7); X, Y = la/2+av, lb/2+av; hf = Y*math.tan(math.radians(rng.uniform(11, 23))); ze = zt-av*.25; cr = rng.random() < .38; xf = max(.2, X-Y*rng.uniform(.8, 1.05)) if cr else X
            p = lambda x, y, zz: (*(o+e1*x+e2*y), zz); s_ = math.hypot(Y, hf); du, dv = rng.random(2)*20
            W.q([p(-X, -Y, ze), p(X, -Y, ze), p(xf, 0, ze+hf), p(-xf, 0, ze+hf)], [(du, dv), (du+2*X, dv), (du+X+xf, dv+s_), (du+X-xf, dv+s_)], TOLE, ct); W.q([p(X, Y, ze), p(-X, Y, ze), p(-xf, 0, ze+hf), p(xf, 0, ze+hf)], [(du, dv+30), (du+2*X, dv+30), (du+X+xf, dv+30+s_), (du+X-xf, dv+30+s_)], TOLE, ct*rng.uniform(.94, 1.03))
            for sg in (-1, 1):
                if cr: W.q([p(sg*X, -sg*Y, ze), p(sg*X, sg*Y, ze), p(sg*xf, 0, ze+hf), p(sg*xf, 0, ze+hf)], [(du, dv), (du+2*Y, dv), (du+Y, dv+s_), (du+Y, dv+s_)], TOLE, ct)
                else: x_ = sg*(X-av); hg = hf*(Y-av)/Y; W.q([p(x_, -sg*(Y-av), zt-.1), p(x_, sg*(Y-av), zt-.1), p(x_, 0, ze+hf-.05), p(x_, 0, ze+hf-.05)], [(0, 0), (lb/CEL, 0), (lb/CEL/2, .5), (lb/CEL/2, .5)], PLAT, cm)
            b["zt"] = zt+hf
            if rng.random() < .42 and D < 2600:                                                         # appentis, véranda
                sg = 1 if rng.random() < .5 else -1; w_, x0 = la*rng.uniform(.45, .95), rng.uniform(-.2, .2)*la; d_ = rng.uniform(1.8, 3.4); c2 = TOLES[rng.choice(len(TOLES), p=PT/PT.sum())]*rng.uniform(.8, 1.05)
                q4 = [p(x0-w_/2, sg*lb/2, zt-.5), p(x0+w_/2, sg*lb/2, zt-.5), p(x0+w_/2, sg*(lb/2+d_), zt-1.05), p(x0-w_/2, sg*(lb/2+d_), zt-1.05)]; W.q(q4 if sg < 0 else q4[::-1], [(du, dv), (du+w_, dv), (du+w_, dv+d_), (du, dv+d_)], TOLE, c2)
        else:
            T = triangule(P); zz = zt-(.0 if ps is not None or halle else .12); mt = TOLE if ps is not None or halle else TERR; du = rng.random(2)*40; Rm = np.array([[math.cos(math.radians(ra)), math.sin(math.radians(ra))], [-math.sin(math.radians(ra)), math.cos(math.radians(ra))]]); uv = (P-c)@Rm.T+du
            col = ct if mt == TOLE else np.array([158, 154, 146])*rng.uniform(.62, 1.12) if rng.random() < .8 else np.array([120, 84, 70])*rng.uniform(.8, 1.1)
            for i, j, q in T: W.q([(*P[i], zz+dz(P[i])), (*P[j], zz+dz(P[j])), (*P[q], zz+dz(P[q])), (*P[q], zz+dz(P[q]))], [tuple(uv[i]), tuple(uv[j]), tuple(uv[q]), tuple(uv[q])], mt, col)
            if para and a > 45 and D < 3200:
                I = rentre(P, .24)
                for i in range(m):
                    j = (i+1) % m; A, B, Ia, Ib = P[i], P[j], I[i], I[j]; zp = zt+para
                    W.q([(*A, zt), (*B, zt), (*B, zp), (*A, zp)], [(0, .1), (l[i]/CEL, .1), (l[i]/CEL, .1+para/ETG), (0, .1+para/ETG)], PLAT, cm); W.q([(*Ib, zz), (*Ia, zz), (*Ia, zp), (*Ib, zp)], [(0, .1), (l[i]/CEL, .1), (l[i]/CEL, .4), (0, .4)], PLAT, cm*.92); W.q([(*A, zp), (*B, zp), (*Ib, zp), (*Ia, zp)], [(0, 0), (l[i]/CEL, 0), (l[i]/CEL, .08), (0, .08)], PLAT, cm*1.02)
            if D < 2600 and not halle and ps is None and a > 70:                                          # sur les terrasses : citernes, climatiseurs, édicules, antennes
                for typ, nb, h_ in (("citerne", rng.poisson(min(3, .5+a/500)), 0), ("clim", rng.poisson(min(9, a/110)), 0), ("edicule", int(nv >= 3 and rng.random() < .9)+int(nv >= 5 and rng.random() < .4), 0), ("antenne", rng.poisson(.55 if nv < 4 else 1.3), 0), ("mat", int(nv >= 5 and rng.random() < .30), 0), ("parabole", rng.poisson(.5 if nv < 4 else 1.0), 0)):
                    for _ in range(nb):
                        for _e in range(6):
                            w1 = rng.dirichlet(np.ones(3)); tr = T[rng.integers(len(T))]; q = P[tr[0]]*w1[0]+P[tr[1]]*w1[1]+P[tr[2]]*w1[2]
                            if cv2.pointPolygonTest(P.astype(np.float32), (float(q[0]), float(q[1])), True) > (2.6 if typ == "edicule" else 1.6 if typ == "mat" else 1.0): E.append((("citerne", "clim", "edicule", "antenne", "pied", "mat", "parabole").index(typ), *q, zz, math.radians(ra)+rng.integers(0, 4)*math.pi/2, rng.uniform(.8, 1.2))); break
        if pente and D < 2200 and rng.random() < .16:                                                    # citerne sur pied dans la cour
            q = P[0]+(P[0]-c)/max(1, np.linalg.norm(P[0]-c))*rng.uniform(1.5, 3); E.append((4, *q, z1-.2, rng.random()*6.28, rng.uniform(.85, 1.15)))
        H.append(b)
    return W, np.array(F, np.float32), np.array(E, np.float32), H
# ---------------------------------------------------------------- sols peints (albédo, codé sRGB)
def mel(c, d, a): a = np.clip(a, 0, 1)[..., None].astype(np.float32); return c*(1-a)+np.asarray(d, np.float32)*a
def flou(m, s, G): return cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(.4, s/G.m))
def sol(G, M):
    fin = G.m < 1; T = M["terre"] > 0; d = M["cote"]; n1, n2 = fbm(G, 70, 11), fbm(G, 11, 21); n3 = fbm(G, 1.8, 31, 3) if fin else fbm(G, 5, 31, 2)
    q = Grille("t", G.x0, G.x1, G.y0, G.y1, 4.0); db = cv2.resize(cv2.GaussianBlur(cv2.resize(M["bati"], (q.W, q.H), interpolation=cv2.INTER_AREA).astype(np.float32)/255, (0, 0), 9), (G.W, G.H), interpolation=cv2.INTER_LINEAR)
    c = np.empty((G.H, G.W, 3), np.float32); c[:] = (74, 84, 46)
    c = mel(c, (104, 98, 62), .5+.4*n1); c = mel(c, (52, 66, 34), .5*(n2 > .4)+.3*n3); c = mel(c, (128, 92, 66), (db*2.2-.10)+.33*n2+.12*n3); c = mel(c, (142, 134, 120), (db*3.2-.45)+.28*n1+.10*n3)
    rb = flou(M["remblai"] > 0, 3, G); c = mel(c, (142, 121, 92), rb*(.90+.06*n2)); c = mel(c, (112, 90, 66), rb*np.clip(.55*n1+.35*n2-.15, 0, .8)); c = mel(c, (78, 88, 48), rb*np.clip(.95*fbm(G, 38, 61)+.35*n2-.12, 0, .88)); c = mel(c, (164, 148, 120), rb*np.clip(.8*fbm(G, 24, 66, 3)-.75, 0, .8))
    c = mel(c, (44, 56, 28), flou(M["bois"] > 0, 4, G)*.9); c = mel(c, (70, 92, 42), flou(M["herbe"] > 0, 1.2, G)*(.80+.1*n3))
    ch = flou(M["chantier"] > 0, 5, G); c = mel(c, (150, 122, 92), ch*(.85+.15*n2)); c = mel(c, (112, 86, 64), ch*np.clip(n1*.5, 0, .6))
    pres_b = cv2.distanceTransform((M["bati"] == 0).astype(np.uint8), cv2.DIST_L2, 3)*G.m; c = mel(c, (136, 130, 120), np.clip(1.3-pres_b/2.2, 0, 1)*(.55+.2*n2))
    c = mel(c, (92, 92, 92), (M["parking"] > 0)*(.92+.05*n3)); c = mel(c, (112, 104, 88), (M["terrain"] > 0)*.35)
    # promenade et trottoirs
    gr = cv2.distanceTransform((M["grande"] == 0).astype(np.uint8), cv2.DIST_L2, 3)*G.m; pt = cv2.distanceTransform((M["petite"] == 0).astype(np.uint8), cv2.DIST_L2, 3)*G.m
    c = mel(c, (150, 144, 134), ((gr > 0) & (gr < 3.2) & T)*(.80+.08*n3)); c = mel(c, (134, 122, 106), ((pt > 0) & (pt < 1.6) & T)*(.50+.2*n2))
    dirt = np.clip(.5+.9*n1-1.1*db*2, 0, 1)*(M["petite"] > 0); c = mel(c, (78, 77, 76), (M["petite"] > 0)*.95); c = mel(c, (134, 98, 72), dirt*.8); c = mel(c, (96, 92, 86), (M["service"] > 0)*.85*(M["grande"] == 0))
    c = mel(c, np.array([70, 70, 72]), (M["grande"] > 0)*1.0); c += ((M["grande"] > 0)*(3.5*n2+3*n3))[..., None]
    if fin:                                                             # bordures, marquage, passages
        k = cv2.morphologyEx(M["grande"], cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; c = mel(c, (172, 168, 160), k*.75)
        for cl, tg, P in ROUTES:
            if cl not in ("primary", "secondary", "trunk", "tertiary"): continue
            s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = s_[-1]
            if L < 8 or not (G.x0-50 < P[:, 0].mean() < G.x1+50 and G.y0-50 < P[:, 1].mean() < G.y1+50): continue
            at = lambda u: np.stack([np.interp(u, s_, P[:, 0]), np.interp(u, s_, P[:, 1])], -1); w = LARG[cl]
            m_ = np.zeros((G.H, G.W), np.uint8) if False else None
            for u in np.arange(1, L-3, 7.5): a_, b_ = at(u), at(u+3); G.trait(MARQ, np.stack([a_, b_]), 210 if cl == "primary" else 150, .3)
            d_ = np.gradient(at(np.linspace(0, L, max(2, int(L/4)))), axis=0); d_ /= np.maximum(np.linalg.norm(d_, axis=1, keepdims=True), 1e-6); Q = at(np.linspace(0, L, max(2, int(L/4)))); nn = np.stack([-d_[:, 1], d_[:, 0]], -1)
            for sg in (-1, 1): G.trait(MARQ, Q+nn*sg*(w/2-.45), 150 if cl == "primary" else 90, .3)
        c = mel(c, (206, 204, 196), MARQ.astype(np.float32)/255*(.75+.15*n3)*(M["grande"] > 0))
        lp = cv2.morphologyEx(M["parking"], cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; c = mel(c, (150, 148, 142), lp*.5)
        lt = cv2.morphologyEx(M["terrain"], cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; c = mel(c, (205, 205, 198), lt*.6)
    # rivage : sable, vase sombre et mouillée au bord
    ri = (d < 14) & T; c = mel(c, (126, 112, 90), ri*np.clip(1.1-d/13, 0, 1)*(.6+.3*n2)*(M["grande"] == 0)); c = mel(c, (188, 168, 134), flou(M["plage"] > 0, 1.5, G)*(.9+.06*n3)); c = mel(c, (58, 50, 42), (d < 2.6)*(1.0-np.clip(d, 0, 2.6)/4))
    c = mel(c, (96, 90, 82), M["dig"].astype(np.float32)/255*.9); c = mel(c, (60, 132, 140), (M["piscine"] > 0)*.95); c = mel(c, (38, 50, 48), (M["eau"] > 0)*.95)
    return (c*(1+.055*n3+.05*n2)[..., None]).clip(4, 245).astype(np.uint8)
MARQ = G1.zeros()
def sol_loin():
    c = np.empty((G3.H, G3.W, 3), np.float32); c[:] = (50, 62, 34); n = fbm(G3, 500, 51); c = mel(c, (72, 78, 46), .3+.3*n); c = mel(c, (96, 88, 66), (fbm(G3, 1500, 52) > .6)*.4); c = mel(c, (120, 108, 86), (M3["cote"] < 45)*.8); return c.clip(0, 255).astype(np.uint8)
# ---------------------------------------------------------------- boulevard, routes éclairées
def chaine(seg, dep, fin=None):
    """enchaîne des tronçons orientés à partir du point dep (jusqu'au point fin)."""
    seg = [q for q in seg]; P = [np.asarray(dep, float)]
    while seg and (fin is None or np.hypot(*(P[-1]-np.array(fin))) > 2):
        k = min(range(len(seg)), key=lambda i: np.hypot(*(seg[i][0]-P[-1])))
        if np.hypot(*(seg[k][0]-P[-1])) > 3: break
        P += list(seg.pop(k)[1:])
    return np.array(P)
def pas(P, st):
    s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, s_[-1], max(2, int(round(s_[-1]/st))+1)); Q = np.stack([np.interp(u, s_, P[:, 0]), np.interp(u, s_, P[:, 1])], -1); d = np.gradient(Q, axis=0); return Q, d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
def axes_front():
    nom = lambda n: [P for c, t, P in ROUTES if (t.get("name") or "").replace("\u2019", "'") == n and c in ("primary", "trunk") and t.get("oneway") == "yes"]
    I = nom("Boulevard de l'Indépendance"); N = nom("Boulevard de la Nation")
    nord = chaine(I, (-1, -1)); nord = np.vstack([nord, chaine(N, nord[-1])[1:]])                         # chaussée est, vers le nord (feux rouges)
    dep = min((q[0] for q in I+N), key=lambda a: np.hypot(*(a-np.array([-1235, 2157])))); sud = chaine(I, dep, (-1, -1))      # chaussée ouest, vers nous (phares)
    amont = [sud[0]]; reste = [q for q in N]
    while True:                                                                                          # remonte la chaussée ouest vers le nord
        k = [q for q in reste if np.hypot(*(q[-1]-amont[0])) < 3]
        if not k: break
        reste = [q for q in reste if q is not k[0]]; amont = list(k[0][:-1])+amont
    autre = lambda a, b: next(P for c, t, P in ROUTES if c == "primary" and np.hypot(*(P[0]-np.array(a))) < 3 and np.hypot(*(P[-1]-np.array(b))) < 3)
    s1 = autre((-1, -1), (251, -144)); s2 = autre((251, -144), (265, -152)); s3 = next(P for c, t, P in ROUTES if (t.get("name") or "").startswith("Avenue Georges Damas") and np.hypot(*(P[-1]-np.array([265, -152]))) < 3)[::-1]
    return nord, np.vstack([np.array(amont)[:-1], sud]), np.vstack([s1, s2[1:], s3[1:]])                # et, au sud, l'avenue qui longe la côte
def lampes(M1, M2, Z2, nord, sud, prol):
    """x, y, z tête, z sol, type, intensité, teinte (3), dx, dy (sens de la route), ordre d'allumage (s'affine dans la finition)."""
    L = []; Q, D = pas(sud[::-1], 4.0); fin = Q[:, 1] < 1500; Q, D = Q[fin], D[fin]                       # du sud vers le nord, le long du front de mer
    from_n = lambda q: nord[np.argmin(np.hypot(*(nord-q).T))]
    nn, _ = pas(nord, 2.0); axe = []
    for q in Q: k = np.argmin(np.hypot(*(nn-q).T)); g = np.hypot(*(nn[k]-q)); axe.append((*((nn[k]+q)/2), g))
    axe = np.array(axe); axe[:, :2] = np.stack([np.convolve(np.pad(axe[:, i], 4, "edge"), np.ones(9)/9, "valid") for i in (0, 1)], -1); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(axe[:, :2], axis=0).T))]
    teinte = lambda k: np.array([1.0, .50+.115*((k-2700)/500), .175+.135*((k-2700)/500)])
    u = 6.0; n = 0
    while u < s_[-1]:
        x, y, g = (np.interp(u, s_, axe[:, i]) for i in range(3)); i = min(np.searchsorted(s_, u), len(D)-1); d = D[i]; K = rng.normal(2960, 95); I = rng.normal(1, .085)
        w = np.array([-d[1], d[0]]); v = np.array([x, y])+w*(min(g, 24)/2+6.2)
        if float(G2.lire(COTE2, v[None])[0]) < 1.5: v = np.array([x, y])                                                    # trottoir côté mer ; au milieu si la place manque
        L.append((*(v+rng.normal(0, .15, 2)), 10.2, 0, 0 if g < 24 else 1, I, *teinte(np.clip(K, 2700, 3200)), *d, u, 0)); n += 1; u += 30*rng.uniform(.97, 1.03)
    Q, D = pas(prol, 31.0)                                                                               # au sud : une seule file, côté mer
    for q, d, u in zip(Q[1:], D[1:], np.arange(1, len(Q))*31.0): v = q+np.array([d[1], -d[0]])*6.2; L.append((*(v+rng.normal(0, .2, 2)), 9.6, 0, 1, rng.normal(.9, .08), *teinte(np.clip(rng.normal(2960, 95), 2700, 3200)), *d, -u, 0)); n += 1
    dit("lampadaires du front de mer", n, "longueur %.0f m" % s_[-1])
    # promenades de la terre gagnée sur la mer : petites lampes, un seul côté, au plus près de l'eau
    for a_ in np.arange(112, 300, 21.0):                                                                  # bord de l'esplanade : petites lampes au-dessus de l'eau
        e_ = np.array([math.cos(math.radians(a_)), math.sin(math.radians(a_))]); r_ = np.arange(20, 130, 1.0); q_ = np.array([-335.0, 455.0])+e_*r_[:, None]; c_ = G2.lire(COTE2, q_); j_ = np.argmax(c_ < 3.5) if (c_ < 3.5).any() else -1
        L.append((*q_[j_], 6.6, 0, 3, rng.normal(.62, .05), *teinte(rng.normal(3050, 80)), -e_[1], e_[0], -2, 0))
    poly = np.array(REMBLAI, np.float32); prises = []
    for nr, (c, t, P) in enumerate(ROUTES):
        if cv2.pointPolygonTest(poly, tuple(float(v) for v in P[len(P)//2]), False) < 0 or c in ("steps", "path", "primary", "primary_link"): continue
        pied = c in ("footway", "pedestrian"); Q, D = pas(P, 21.0 if pied else 27.0); w = 1.6 if pied else LARG[c]/2+1.2
        for q, d in zip(Q, D):
            v = min((q+np.array([-d[1], d[0]])*sg*w for sg in (-1, 1)), key=lambda v_: float(G2.lire(M2["cote"].astype(np.float32), v_[None])[0]))
            if float(G2.lire(M2["cote"].astype(np.float32), v[None])[0]) < 1.5 or any(np.hypot(*(v-o)) < 15 for o in prises): continue
            prises.append(v); L.append((*v, 4.4 if pied else 6.4, 0, 3, rng.normal(.30 if pied else .52, .04), *teinte(rng.normal(3080, 80)), *d, -1, nr))
    for x, y, h in MATS:
        if h == 30: L.append((x, y, 30.0, 0, 5, 1.05, *teinte(3250), 1, 0, -1, 0))                        # mâts d'éclairage des deux grands carrefours
    # rues : un lampadaire tous les 38 à 46 m sur les avenues, plus rares ailleurs
    for nr, (c, t, P) in enumerate(ROUTES):
        if c not in ("trunk", "primary", "secondary", "tertiary", "residential", "unclassified") or (t.get("name") or "").startswith("Boulevard de l") and np.min([np.min(np.hypot(*(axe[:, :2]-q).T)) for q in P[::3]]) < 30 or any(np.array_equal(P[0], q) or np.array_equal(P[-1], q) for q in (prol[0], prol[-1])) and c == "primary": continue
        D_ = np.hypot(*(P.mean(0)-C0[:2])); 
        if D_ > (5600 if c in ("trunk", "primary", "secondary") else 2600): continue
        gros = c in ("trunk", "primary", "secondary"); Q, D = pas(P, 42 if gros else 47); w = LARG[c]/2+.9
        rue = rng.random(); 
        for k, (q, d) in enumerate(zip(Q, D)):
            if not gros and (rue > .55 or rng.random() < .25): continue
            sg = 1 if k % 2 else -1; v = q+np.array([-d[1], d[0]])*sg*w+d*rng.normal(0, 2.5); K = rng.choice([rng.normal(2500, 120), rng.normal(3000, 120), rng.normal(4300, 250)], p=[.45, .42, .13]); te = teinte(np.clip(K, 2300, 3300)) if K < 3600 else np.array([1, .86, .68])
            L.append((*v, 8.6 if gros else 7.2, 0, 2, rng.normal(.62 if gros else .36, .09), *te, *d, -1, nr))
    L = np.array(L, np.float64); g = np.stack([L[:, 0], L[:, 1]], -1); az = np.degrees(np.arctan2(g[:, 0]-C0[0], g[:, 1]-C0[1])); ok = (az > VU_AZ[0]) & (az < VU_AZ[1]) & (G2.lire(M2["cote"].astype(np.float32), g) > .5); L = L[ok]; g = g[ok]
    # une lampe trop proche d'une autre (carrefours) est retirée
    garde = np.ones(len(L), bool)
    for i in range(len(L)):
        if garde[i] and L[i, 4] == 2: e = np.hypot(*(g-g[i]).T); garde[i] = not np.any((e < 17) & garde & (np.arange(len(L)) != i))
    L = L[garde]; z = G2.lire(Z2, L[:, :2]); L[:, 3] = z; L[:, 2] += z; dit("lampes gardées", len(L), np.bincount(L[:, 4].astype(int))); return L, axe
# ---------------------------------------------------------------- lumière des lampes sur le sol (éclairement relatif) et sa direction
def portee(l): return 46.0*max(1.0, (l[2]-l[3])/10.2) if l[4] != 4 else min(46.0, max(16.0, 5*(l[2]-l[3])))
def eclairement(G, L, toits, Z):
    """E : éclairement horizontal teinté ; V : somme des vecteurs horizontaux vers les lampes (pour les façades)."""
    E, V = np.zeros((G.H, G.W, 3), np.float32), np.zeros((G.H, G.W, 2), np.float32)
    for l in L:
        R = portee(l); n = int(R/G.m)
        cx, cy = G.px(l[:2]); i, j = int(round(cx)), int(round(cy)); x0, x1, y0, y1 = max(0, i-n), min(G.W, i+n+1), max(0, j-n), min(G.H, j+n+1)
        if x0 >= x1 or y0 >= y1: continue
        X, Y = np.meshgrid((np.arange(x0, x1)-cx)*G.m, -(np.arange(y0, y1)-cy)*G.m); X, Y = X.astype(np.float32), Y.astype(np.float32); h = l[2]-l[3]; d = l[9:11]; a, b = X*d[0]+Y*d[1], -X*d[1]+Y*d[0]; r = np.hypot(X, Y); k = h/10.2
        rho = np.hypot(a/(1.28 if l[4] < 3 else 1), b/(.92 if l[4] < 3 else 1))/k; e = l[5]*(1/(1+(rho/12.5)**2)**2.1+.05*np.exp(-rho/14))*np.clip((R-r)/12, 0, 1)
        if G.m < 3:                                                                                       # ombre portée des bâtiments
            v = np.ones_like(r); gx, gy = np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32); gx, gy = np.meshgrid(gx, gy)
            for t in np.linspace(.08, .94, 11 if G.m > 1 else 16):
                hh = cv2.remap(toits, (cx+(gx-cx)*t).astype(np.float32), (cy+(gy-cy)*t).astype(np.float32), cv2.INTER_NEAREST); v = np.where(hh > l[2]+(Z[y0:y1, x0:x1]-l[2])*t+.3, 0, v)
            e = e*cv2.GaussianBlur(v.astype(np.float32), (0, 0), .7)
        E[y0:y1, x0:x1] += e[..., None]*l[6:9].astype(np.float32); f = e*np.minimum(r/max(3, h-3), 2.6)/np.maximum(r, 1e-3); V[y0:y1, x0:x1, 0] -= f*X; V[y0:y1, x0:x1, 1] -= f*Y
    return E, V
# ---------------------------------------------------------------- façades : planches de 16 x 16 cellules (5 cm par pixel), à multiplier par la teinte du mur
def bruit_p(n, s, seed, e=1.6):
    """bruit périodique n x n, taches de s pixels et moins."""
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.normal(size=(n, n))); k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None])*n; k0 = n/s; v = np.fft.irfft2(f*np.where(k > 0, np.minimum(1, (np.maximum(k, 1)/k0)**-e), 0), s=(n, n)); return ((v-v.mean())/v.std()).astype(np.float32)
PF = np.zeros((8, 16, 16), bool)                                        # y a-t-il une fenêtre dans la cellule [v, u] ?
def facades():
    c = 64; N = 16*c; r = np.random.default_rng(5)
    for st in range(8):
        im = np.ones((N, N, 3), np.float32)*.98; vr = np.zeros((N, N), np.float32); n1, n2 = bruit_p(N, 160, 60+st), bruit_p(N, 14, 70+st)
        Y, X = np.mgrid[0:N, 0:N]
        def rect(u, v, x0, x1, z0, z1, col, g=None, k=1.0):
            xa, xb, ya, yb = int(u*c+x0/CEL*c+.5), int(u*c+x1/CEL*c+.5), int((16-v)*c-z1/ETG*c+.5), int((16-v)*c-z0/ETG*c+.5); im[ya:yb, xa:xb] = im[ya:yb, xa:xb]*(1-k)+np.asarray(col)*k
            if g is not None: vr[ya:yb, xa:xb] = g
        if st in (1, 2, 4, 7):
            for v in range(16): rect(0, v, 0, 16*CEL, 0, .22, (.80, .80, .78))                              # nez de dalle
        for v in range(16):
            for u in range(16):
                q = r.random(); x0, x1, z0, z1 = FEN.get(st, (0, 0, 0, 0)); verre = np.array([.052, .058, .062])*r.uniform(.6, 1.5)
                if st == 0:
                    PF[0, v, u] = q < .60
                    if q < .60:
                        cad = [(.92, .92, .90), (.34, .24, .17), (.75, .77, .78)][r.integers(3)]; rect(u, v, x0-.09, x1+.09, z0-.09, z1+.09, cad); rect(u, v, x0, x1, z0, z1, verre, 1); rect(u, v, (x0+x1)/2-.03, (x0+x1)/2+.03, z0, z1, cad, 0); rect(u, v, x0-.15, x1+.15, z0-.17, z0-.09, (.70, .69, .66))
                        if r.random() < .33:
                            cv = [(.36, .22, .15), (.30, .40, .36), (.55, .56, .55), (.25, .33, .46)][r.integers(4)]; rect(u, v, x0-.05, (x0+x1)/2 if r.random() < .5 else x1+.05, z0-.05, z1+.05, cv, 0)      # volet
                        elif r.random() < .5: rect(u, v, x0, x0+(x1-x0)*r.uniform(.3, 1), z0, z1, np.array([.42, .40, .36])*r.uniform(.6, 1.1), .3, .7)      # rideau
                        if r.random() < .55:
                            for x in np.arange(x0+.08, x1, .16): rect(u, v, x, x+.035, z0, z1, (.55, .55, .55), None, .5)      # grille
                    elif q < .70: rect(u, v, 1.1, 2.0, 0, 2.15, [(.30, .20, .13), (.42, .44, .46), (.60, .58, .54)][r.integers(3)])
                if st == 1:
                    PF[1, v, u] = q < .92
                    if q < .92:
                        rect(u, v, x0-.06, x1+.06, z0-.06, z1+.06, (.60, .61, .62)); rect(u, v, x0, x1, z0, z1, verre, 1)
                        for x in np.linspace(x0, x1, 4)[1:-1]: rect(u, v, x-.03, x+.03, z0, z1, (.62, .63, .64), 0)
                        if r.random() < .4: rect(u, v, x0, x1, z1-r.uniform(.2, 1.1), z1, (.50, .49, .46), .2, .8)
                        if r.random() < .28: rect(u, v, 1.2, 2.05, .28, .88, (.80, .80, .78)); rect(u, v, 1.28, 1.8, .34, .82, (.40, .41, .42), None, .6)      # climatiseur
                if st == 2:
                    PF[2, v, u] = True; rect(u, v, .12, 3.08, .12, 2.75, (.36, .35, .34)); rect(u, v, .12, 3.08, 2.45, 2.75, (.22, .22, .22)); rect(u, v, x0, x1, z0, z1, verre, .6); rect(u, v, 1.57, 1.63, z0, z1, (.5, .5, .5), 0)
                    if r.random() < .35: rect(u, v, x0, x0+(x1-x0)*r.uniform(.4, 1), z0, z1, np.array([.34, .32, .29])*r.uniform(.6, 1.2), .2, .75)
                    if r.random() < .5: rect(u, v, .12, 3.08, .10, 1.08, (.86, .85, .82))                          # garde-corps plein
                    else:
                        for x in np.arange(.14, 3.06, .14): rect(u, v, x, x+.04, .10, 1.05, (.30, .30, .30), None, .75)
                        rect(u, v, .12, 3.08, 1.02, 1.08, (.45, .45, .45))
                    if r.random() < .22: rect(u, v, r.uniform(.3, 1.2), r.uniform(1.4, 2.6), 1.1, 1.75, np.array([.7, .7, .7])*r.uniform(.4, 1, 3), None, .8)      # linge
                if st == 3:
                    PF[3, v, u] = True; rect(u, v, 0, CEL, 0, ETG, (.55, .57, .60)); rect(u, v, x0, x1, z0, z1, np.array([.050, .072, .088])*r.uniform(.7, 1.35), 1); rect(u, v, 1.57, 1.63, z0, z1, (.45, .47, .50), 0)
                if st == 4:
                    PF[4, v, u] = q < .9
                    if q < .9:
                        rect(u, v, x0, x1, z0, z1, verre, 1)
                        for z in np.arange(z0+.12, z1+.35, .30): rect(u, v, .3, 2.9, z, z+.09, (.88, .87, .84), 0)
                if st == 5:
                    PF[5, v, u] = q < .5; cv = np.array([(.62, .62, .60), (.20, .34, .52), (.55, .17, .13), (.18, .40, .28), (.72, .56, .20), (.40, .40, .40)][r.integers(6)])
                    if q < .5: rect(u, v, x0, x1, z0, z1, verre, 1); rect(u, v, 1.57, 1.63, z0, z1, (.5, .5, .5), 0)
                    elif q < .85:
                        rect(u, v, x0, x1, 0, z1, cv*.8)
                        for z in np.arange(.05, z1, .14): rect(u, v, x0, x1, z, z+.04, cv*.55)
                    if r.random() < .6: rect(u, v, .1, 3.1, 2.55, 2.98, np.array([.7, .7, .7])*r.uniform(.35, 1.1, 3))      # bandeau peint, sans texte
                if st == 7: rect(u, v, .32, CEL, .22, ETG, np.array([.10, .10, .10])*r.uniform(.5, 1.7)); rect(u, v, .32, CEL, .22, 1.0+.5*r.random() if r.random() < .3 else .22, (.62, .58, .52))
        if st == 6: im *= (.86+.14*np.sin(X/c*CEL/.9*2*math.pi))[..., None]
        sal = np.clip(1-.055*n1-.03*n2, .6, 1.15); im *= sal[..., None]; zc = ((N-1-Y) % c)/c; coul = np.clip(bruit_p(N, 60, 80+st)[N//2:N//2+1]+.2, 0, 2)*.09; im *= (1-coul*np.clip(zc*1.2, 0, 1))[..., None] if st not in (3,) else 1
        cv2.imwrite(DON+"/facade_%d.png" % st, (np.concatenate([im[..., ::-1], vr[..., None]], -1).clip(0, 1)*255+.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3])
    # toits : terrasse (24 m) et tôle ondulée (24 m, nervures dans l'axe v)
    N = 1024; a = bruit_p(N, 260, 90); b_ = bruit_p(N, 40, 91); d = bruit_p(N, 5, 92); t = np.ones((N, N, 3), np.float32)*.86; t *= (1+.10*a+.05*b_+.04*d)[..., None]; t = t*(1-(.34*np.clip(a-.35, 0, 1.3))[..., None])
    for k in range(5): x = int(N*(k+.5)/5); t[:, x:x+2] *= .80; t[x:x+2] *= .84
    cv2.imwrite(DON+"/toit_8.png", (t[..., ::-1].clip(0, 1)*255).astype(np.uint8))
    Y, X = np.mgrid[0:N, 0:N]; t = np.ones((N, N, 3), np.float32)*.84; bac = np.random.default_rng(3).uniform(.80, 1.10, (4, 27)); i, j = (Y//(N//4)) % 4, np.minimum(X*27//N, 26); t *= bac[i, j][..., None]; t *= (1+.05*d)[..., None]
    ro = np.clip(bruit_p(N, 150, 95)+.55*b_-.75, 0, 1)[..., None]; t = t*(1-ro)+t*np.array([.80, .50, .34])*ro; t *= np.where((Y % (N//4)) < 3, .62, 1)[..., None]; t *= (1-.05*(X % 6 < 2))[..., None]
    cv2.imwrite(DON+"/toit_9.png", (t[..., ::-1].clip(0, 1)*255).astype(np.uint8))
# ---------------------------------------------------------------- végétation, rochers, voitures garées, clôtures
def visible(P, m=0): a = np.degrees(np.arctan2(P[:, 0]-C0[0], P[:, 1]-C0[1])); d = np.hypot(P[:, 0]-C0[0], P[:, 1]-C0[1]); return (a > VU_AZ[0]-m) & (a < VU_AZ[1]+m) , d
def grille(x0, x1, y0, y1, st): X, Y = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)); P = np.stack([X.ravel(), Y.ravel()], -1); return P+rng.uniform(-.5, .5, P.shape)*st*.95
def arbres(M2, Z2, sud, prol):
    """x, y, z, type (0 gros, 1 moyen, 2 petit, 3 palmier, 4 massif lointain, 5 parasol), échelle."""
    T = []; f = np.float32; lire = lambda im, P: G2.lire(im.astype(f), P)
    occ = cv2.distanceTransform(((M2["bati"] == 0) & (M2["grande"] == 0) & (M2["petite"] == 0)).astype(np.uint8), cv2.DIST_L2, 3)*2.0
    n = fbm(G2, 120, 131, 3); centre = cv2.GaussianBlur((M2["bati"] > 0).astype(f), (0, 0), 30)
    dur = (M2["parking"] > 0) | (M2["terrain"] > 0) | (M2["plage"] > 0) | (M2["eau"] > 0) | (M2["piscine"] > 0) | (M2["terre"] == 0)
    for st, d0, d1 in ((6.5, 0, 1500), (9.5, 1500, 3300)):
        P = grille(G2.x0+10, G2.x1-10, G2.y0+10, G2.y1-10, st); ok, d = visible(P); P = P[ok & (d >= d0) & (d < d1)]; P = P[~(cv2.dilate(dur.astype(np.uint8), np.ones((3, 3))) > 0)[tuple(np.clip(np.round(G2.px(P)).astype(int), 0, [G2.W-1, G2.H-1]).T[::-1])]]
        o, c_, nn, bo, he, ch, co = (lire(m, P) for m in (occ, M2["cote"], n, M2["bois"], M2["herbe"], M2["chantier"], centre)); r = rng.random(len(P))
        pr = np.where(bo > 128, .95, np.where(he > 128, .16, np.clip(.44+.30*nn-1.0*co, .06, .92)))*(ch < 128)*np.clip((c_-7)/6, 0, 1)
        pr = np.where(lire(M2["remblai"], P) > 128, 0, np.where(c_ < 62, pr*.10, np.where(c_ < 200, pr*.6, pr)))      # le premier rang reste ouvert : on doit voir les lampadaires et les cocotiers
        ok = (r < pr) & (o > 1.6); P, o, bo = P[ok], o[ok], bo[ok]; q = rng.random(len(P)); ty = np.where(o < 3.2, 2, np.where(q < .30, 0, np.where(q < .74, 1, np.where(q < .82, 3, np.where(q < .90, 5, 2))))); ty = np.where((bo > 128) & (ty > 1), rng.integers(0, 2, len(P)), ty)
        T.append(np.c_[P, np.zeros(len(P)), ty, rng.uniform(.72, 1.22, len(P))*(1 if st < 8 else 1.15)*np.where(c_[ok] < 200, .78, 1)])
    P = grille(G2.x0+10, G2.x1-10, G2.y0+10, G2.y1-10, 17); ok, d = visible(P); ok &= (d >= 3300); P = P[ok]; o, c_, nn, co = lire(occ, P), lire(M2["cote"], P), lire(n, P), lire(centre, P); ok = (o > 5) & (c_ > 14) & (rng.random(len(P)) < np.clip(.80+.25*nn-1.4*co, .15, 1)); P = P[ok]; T.append(np.c_[P, np.zeros(len(P)), np.full(len(P), 4), rng.uniform(.6, 1.15, len(P))])
    # front de mer : rangée réelle d'arbres côté ville, cocotiers côté mer, avec des manques
    for e in RES:
        if e.get("tags", {}).get("natural") == "tree_row" and "geometry" in e:
            Q, D = pas(geom(e), 11.5); ok = (rng.random(len(Q)) < .82) & (lire(M2["cote"], Q) > 45); Q = Q[ok]+rng.normal(0, .7, (ok.sum(), 2)); T.append(np.c_[Q, np.zeros(len(Q)), rng.choice([1, 5, 0], len(Q), p=[.6, .25, .15]), rng.uniform(.75, 1.1, len(Q))])
    for axe_, cote_ in ((sud[::-1], 1), (prol, -1)):                                                    # côté mer : seulement quelques arbustes et badamiers bas, les cocotiers sont placés à la main (PALMIERS)
        Q, D = pas(axe_, 9.0); g = np.random.default_rng(12)
        for q, d in zip(Q, D):
            if not -760 < q[1] < 1200 or g.random() > .30: continue
            w = np.array([-d[1], d[0]])*cote_; v = q+w*g.uniform(12, 22)+d*g.normal(0, 3); c_ = float(lire(M2["cote"], v[None])[0])
            if c_ > 3.0 and float(lire(occ, v[None])[0]) > 1.0: T.append(np.array([[*v, 0, 2 if g.random() < .7 else 6, g.uniform(.5, .95)]]))
    poly = np.array(REMBLAI, f)
    for c, t, P in ROUTES:
        if cv2.pointPolygonTest(poly, tuple(float(v) for v in P[len(P)//2]), False) < 0 or c in ("steps", "path", "primary", "primary_link"): continue
        Q, D = pas(P, 11.0); r_ = rng.random()
        for q, d in zip(Q, D):
            if rng.random() < .45+.3*(r_ < .3): continue
            v = max((q+np.array([-d[1], d[0]])*sg*(LARG[c]/2+rng.uniform(2.6, 3.8)) for sg in (-1, 1)), key=lambda v_: float(lire(M2["cote"], v_[None])[0]))
            if float(lire(M2["cote"], v[None])[0]) > 4 and float(lire(occ, v[None])[0]) > .5: T.append(np.array([[*v, 0, 3 if rng.random() < .62 else 2 if rng.random() < .5 else 1, rng.uniform(.55, .95)]]))
    T = np.vstack(T); T[:, 2] = G2.lire(Z2, T[:, :2]); return T.astype(f)
def rochers(M1, Z1):
    P = grille(G1.x0+6, G1.x1-6, G1.y0+6, G1.y1-6, 1.75); c_ = G1.lire(M1["cote"].astype(np.float32), P); pl = G1.lire(M1["plage"].astype(np.float32), P); ok, d = visible(P); n = fbm(G1, 40, 141, 2); k = ok & (c_ > -1.5) & (c_ < 4.5) & (pl < 100) & (rng.random(len(P)) < np.clip(.62+.4*G1.lire(n, P), .1, .95)); P = P[k]
    dg = G1.lire(M1["dig"].astype(np.float32), P); return np.c_[P, G1.lire(Z1, P)-.15, rng.uniform(.35, 1.05, len(P))**1.4*1.35].astype(np.float32)
def garees(M1, M2, Z1):
    """voitures à l'arrêt : bord des rues et parkings ; x, y, z, cap."""
    V = []
    for c, t, P in ROUTES:
        if c not in ("residential", "unclassified", "service", "secondary", "tertiary") or len(P) < 2: continue
        Q, D = pas(P, 6.4); n = rng.random()
        for q, d in zip(Q, D):
            if not (G1.x0 < q[0] < G1.x1 and G1.y0 < q[1] < G1.y1) or rng.random() > .30*n+.05: continue
            sg = rng.choice([-1, 1]); w = LARG[c]/2+(-.4 if c == "residential" else 1.2); V.append((*(q+np.array([-d[1], d[0]])*sg*w), 0, math.atan2(d[1], d[0])+rng.normal(0, .05)+(math.pi if rng.random() < .5 else 0)))
    for e in RES:
        if e.get("tags", {}).get("amenity") == "parking" and "geometry" in e and len(e["geometry"]) > 3:
            P = geom(e).astype(np.float32); (cx, cy), (w, h), a = cv2.minAreaRect(P); a = math.radians(a); e1, e2 = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            for i in np.arange(-w/2+1.5, w/2-1, 2.7):
                for j in np.arange(-h/2+3, h/2-2, 8.5):
                    q = np.array([cx, cy])+e1*i+e2*j
                    if G1.x0 < q[0] < G1.x1 and G1.y0 < q[1] < G1.y1 and rng.random() < .42 and cv2.pointPolygonTest(P, (float(q[0]), float(q[1])), True) > 1.2: V.append((*q, 0, a+math.pi/2+rng.normal(0, .03)))
    V = np.array(V); k = G1.lire(M1["bati"].astype(np.float32), V[:, :2]) < 10; k &= G1.lire(M1["cote"].astype(np.float32), V[:, :2]) > 4; k &= G1.lire(M1["grande"].astype(np.float32), V[:, :2]) < 30; V = V[k]; V[:, 2] = G1.lire(Z1, V[:, :2]); return V.astype(np.float32)
def clotures(H, M1, Z1, W):
    """murs de clôture autour des parcelles."""
    n = 0; pris = ((M1["bati"] > 0) | (M1["grande"] > 0) | (M1["petite"] > 0) | (M1["service"] > 0)).astype(np.uint8)
    for b in H:
        c = b["P"].mean(0)
        if not (G1.x0+20 < c[0] < G1.x1-20 and G1.y0+20 < c[1] < G1.y1-20) or b["a"] > 1400 or rng.random() > .62 or np.hypot(*(c-C0[:2])) > 1500: continue
        (cx, cy), (w, h), a = cv2.minAreaRect(b["P"].astype(np.float32)); a = math.radians(a); m1, m2 = rng.uniform(2.5, 6.5, 2); X, Y = w/2+m1, h/2+m2; e1, e2 = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); o = np.array([cx, cy])
        K = [o+e1*x+e2*y for x, y in ((-X, -Y), (X, -Y), (X, Y), (-X, Y))]; ht = rng.uniform(1.7, 2.6); cm = (MURS[rng.integers(len(MURS))]*rng.uniform(.6, 1.0)).clip(20, 230)
        for i in range(4):
            A, B = K[i], K[(i+1) % 4]; L = np.hypot(*(B-A)); k = max(1, int(L/3)); T = np.linspace(0, 1, k+1); nn = np.array([(B-A)[1], -(B-A)[0]])/L*.10
            for t0, t1 in zip(T[:-1], T[1:]):
                p, q = A+(B-A)*t0, A+(B-A)*t1; u = np.clip(np.round(G1.px(np.stack([p, (p+q)/2, q]))).astype(int), 0, [G1.W-1, G1.H-1])
                if pris[u[:, 1], u[:, 0]].any() or rng.random() < .05: continue
                z = float(G1.lire(Z1, ((p+q)/2)[None])[0]); z0, z1 = z-.6, z+ht
                W.q([(*(p+nn), z0), (*(q+nn), z0), (*(q+nn), z1), (*(p+nn), z1)], [(0, 0), (1, 0), (1, .8), (0, .8)], PLAT, cm); W.q([(*(q-nn), z0), (*(p-nn), z0), (*(p-nn), z1), (*(q-nn), z1)], [(0, 0), (1, 0), (1, .8), (0, .8)], PLAT, cm*.95); W.q([(*(p+nn), z1), (*(q+nn), z1), (*(q-nn), z1), (*(p-nn), z1)], [(0, 0), (1, 0), (1, .1), (0, .1)], PLAT, cm*1.05); n += 1
    return n
def garde_corps(W, sud, prol, Z2):
    """muret et lisse le long du front de mer."""
    c = np.array([176, 170, 158.]); U_ = [(0, 0), (.3, 0), (.3, .1), (0, .1)]
    for axe_, cote_, w_ in ((sud[::-1], 1, 17.5), (prol, -1, 13.0)):
        Q, D = pas(axe_, 3.0); V = Q+np.stack([-D[:, 1], D[:, 0]], -1)*cote_*w_; ok = (G2.lire(COTE2, V) > 1.0) & (V[:, 1] < 900) & (V[:, 1] > -760); z = G2.lire(Z2, V)
        for i in range(len(V)-1):
            if not (ok[i] and ok[i+1]) or np.hypot(*(V[i+1]-V[i])) > 6: continue
            a, b, za, zb = V[i], V[i+1], z[i], z[i+1]
            for h0, h1 in ((-.5, .32), (.88, .98)): q = [(*a, za+h0), (*b, zb+h0), (*b, zb+h1), (*a, za+h1)]; W.q(q if cote_ < 0 else q[::-1], U_, PLAT, c)
            t = (b-a)/max(1e-6, np.hypot(*(b-a)))*.11; q = [(*(a-t), za+.3), (*(a+t), za+.3), (*(a+t), za+.95), (*(a-t), za+.95)]; W.q(q if cote_ < 0 else q[::-1], U_, PLAT, c)
def digues():
    O = []
    for i, e in enumerate(q for q in RES if "geometry" in q and q.get("tags", {}).get("man_made") in ("breakwater", "groyne", "pier")):
        P = geom(e); ferme = len(P) > 3 and np.hypot(*(P[0]-P[-1])) < 1
        if ferme: (cx, cy), (w, h), a = cv2.minAreaRect(P.astype(np.float32)); a = math.radians(a); e1 = np.array([math.cos(a), math.sin(a)]); e1 = e1 if w > h else np.array([-e1[1], e1[0]]); P = np.array([[cx, cy]]-e1*max(w, h)/2)+np.linspace(0, 1, 5)[:, None]*e1*max(w, h) if min(w, h) < 14 else P[:len(P)//2+1]
        k = e["tags"]["man_made"] == "pier"; O += [(i, *q, 3.0 if k else 5.5, 1.7 if k else 2.3) for q in P]
    return np.array(O, np.float32)
# ---------------------------------------------------------------- chantiers : trois ossatures de béton génériques avec leur grue ; leur place est choisie pour l'image, la carte n'indique pas de chantier à ces endroits
CHANTIERS = [((-228, 352), 58, 25, 19, 9, F_CHANTIERS[0]), ((52, 176), 60, 27, 22, 12, F_CHANTIERS[1]), ((392, -212), 54, 30, 21, 10, F_CHANTIERS[2])]     # centre, angle, longueur, largeur, niveaux, image où il s'allume
def chantiers(W, Z2):
    """ossatures ouvertes (dalles, poteaux, noyau), étages bas déjà fermés ; renvoie les grues (x, y, z, hauteur, cap et longueur de flèche), les projecteurs (lignes de lampes, type 4) et les travées éclairées (lignes de fenêtres)."""
    G, PJ, TR = [], [], []; r = np.random.default_rng(77)
    for n_, ((cx, cy), an, la, lb, nv, f_on) in enumerate(CHANTIERS):
        z = float(G2.lire(Z2, np.array([[cx, cy]], float))[0]); a = math.radians(an); e1, e2 = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); o = np.array([cx, cy]); h = 3.3; cm = np.array([152, 147, 138.]); clos = int(nv*(.36 if n_ else .27))
        pt = lambda x, y, zz: (*(o+e1*x+e2*y), zz)
        def pave(x0, x1, y0, y1, z0, z1, c, m=PLAT, faces="NSEOHB"):
            for f, v in (("S", (pt(x0, y0, z0), pt(x1, y0, z0), pt(x1, y0, z1), pt(x0, y0, z1))), ("E", (pt(x1, y0, z0), pt(x1, y1, z0), pt(x1, y1, z1), pt(x1, y0, z1))), ("N", (pt(x1, y1, z0), pt(x0, y1, z0), pt(x0, y1, z1), pt(x1, y1, z1))), ("O", (pt(x0, y1, z0), pt(x0, y0, z0), pt(x0, y0, z1), pt(x0, y1, z1))), ("H", (pt(x0, y0, z1), pt(x1, y0, z1), pt(x1, y1, z1), pt(x0, y1, z1))), ("B", (pt(x0, y1, z0), pt(x1, y1, z0), pt(x1, y0, z0), pt(x0, y0, z0)))):
                if f in faces: W.q(list(v), [(0, 0), (.3, 0), (.3, .3), (0, .3)], m, c)
        X, Y = la/2, lb/2; nx, ny = max(3, int(round(la/5.6))+1), max(3, int(round(lb/5.6))+1); kx, ky = 3.4, 3.0; ox, oy = r.uniform(-2, 2, 2)
        pave(ox-kx, ox+kx, oy-ky, oy+ky, z, z+nv*h+r.uniform(2.5, 6), cm*.96)                                  # noyau d'ascenseur
        for et in range(nv):
            z0, z1 = z+et*h, z+(et+1)*h; c = cm*r.uniform(.93, 1.05); pave(-X, X, -Y, Y, z1-.28, z1, c)
            if et < clos:
                q = .25; K = [pt(-X+q, -Y+q, 0)[:2], pt(X-q, -Y+q, 0)[:2], pt(X-q, Y-q, 0)[:2], pt(-X+q, Y-q, 0)[:2]]
                for i in range(4): A, B = np.array(K[i]), np.array(K[(i+1) % 4]); nc = max(1, int(round(np.hypot(*(B-A))/CEL))); u0 = r.integers(0, 16); W.q([(*A, z0), (*B, z0), (*B, z1-.2), (*A, z1-.2)], [(u0, et), (u0+nc, et), (u0+nc, et+1), (u0, et+1)], 1, cm*1.1)
                continue
            for i in range(nx):
                for j in range(ny):
                    if i in (0, nx-1) or j in (0, ny-1) or r.random() < .7: x, y = (-X+.5)+(la-1)*i/(nx-1), (-Y+.5)+(lb-1)*j/(ny-1); pave(x-.24, x+.24, y-.24, y+.24, z0, z1-.28, c*r.uniform(.9, 1.03), faces="NSEO")
            for _ in range(int(r.integers(1, 5)) if et < nv-2 else 0):                                         # murs de remplissage déjà montés, à mi-hauteur ou pleins
                i = r.integers(0, nx-1); x0, x1 = -X+.7+(la-1)*i/(nx-1), -X+.3+(la-1)*(i+1)/(nx-1); y = (-Y+.45) if r.random() < .5 else (Y-.45); pave(x0, x1, y-.1, y+.1, z0, z0+r.choice([1.0, 1.4, 3.0]), np.array([168, 150, 128])*r.uniform(.85, 1.05), faces="NSOE")
            if et >= nv-3:                                                                                    # étais sous les dalles fraîches
                for _ in range(34): x, y = r.uniform(-X+.6, X-.6), r.uniform(-Y+.6, Y-.6); pave(x-.05, x+.05, y-.05, y+.05, z0, z1-.28, np.array([150, 62, 40.]), faces="NSEO")
            if et < nv-1 and r.random() < (.62 if n_ == 0 else .45):                                           # travée éclairée : le mur du noyau reçoit une ampoule de chantier
                froid = r.random() < .55; col = (1.0, .94, .82) if froid else (1.0, .76, .47); I = float(r.uniform(.5, 1.25))
                for (nxn, nyn), (xa, ya), (xb, yb) in (((0, -1), (ox-kx, oy-ky), (ox+kx, oy-ky)), ((1, 0), (ox+kx, oy-ky), (ox+kx, oy+ky)), ((-1, 0), (ox-kx, oy+ky), (ox-kx, oy-ky))):
                    nw = e1*nxn+e2*nyn; TR.append((*pt(xa, ya, z0)[:2], z0+.1, *nw, 2*(kx if nyn else ky), h-.5, I*.8, *col, f_on+r.uniform(0, 5), .0, float(np.hypot(*(o-C0[:2])))))
                q = pt(r.choice([-1, 1])*r.uniform(kx+1.5, X-1.5), -Y+r.uniform(1, 4), 0)[:2]; PJ.append((*q, z1-.6, z, 7, .30*I, *col, *e1, f_on+r.uniform(0, 5), n_))
        for _ in range(60): x, y = r.uniform(-X+.4, X-.4), r.uniform(-Y+.4, Y-.4); hh = r.uniform(.9, 2.2); pave(x-.06, x+.06, y-.06, y+.06, z+nv*h, z+nv*h+hh, np.array([120, 84, 64.]), faces="NSEO")      # fers en attente
        g = o+e2*(-lb/2-5.0)+e1*r.uniform(-.3, .3)*la; G.append((*g, z, nv*h+(19.0, 16.0, 21.0)[n_], (204.0, 28.0, 212.0, 140.0, 20.0)[n_], r.uniform(42, 54)))
        for i, (x, y) in enumerate(((-X-9, -Y-10), (X+8, -Y-12), (X+10, Y+6), (-X-8, Y+9))):                    # projecteurs du chantier, tournés vers l'ouvrage
            if n_ > 2 and i > 1: continue
            q = pt(x, y, 0)[:2]; PJ.append((*q, z+11.5, z, 4, r.uniform(.75, 1.15), *((1.0, .93, .80) if r.random() < .6 else (1.0, .80, .55)), *e1, f_on+i*1.3, n_))
        for _ in range(26):                                                                                    # baraques, piles de matériaux, engins à l'arrêt
            x, y = r.uniform(-X-24, X+24), r.uniform(-Y-24, Y+24)
            if abs(x) < X+2 and abs(y) < Y+2: continue
            t = r.random(); c = [np.array([196, 196, 190.]), np.array([70, 98, 130.]), np.array([190, 140, 40.]), np.array([150, 120, 88.]), np.array([128, 126, 122.])][int(r.integers(5))]; w_, l_, hh = ((1.2, 3.0, 2.5) if t < .35 else (r.uniform(.5, 1.6), r.uniform(1, 3), r.uniform(.4, 1.3))); zz = float(G2.lire(Z2, np.array([pt(x, y, 0)[:2]]))[0])-.1
            if float(G2.lire(M2["cote"].astype(np.float32), np.array([pt(x, y, 0)[:2]]))[0]) > 5: pave(x-w_, x+w_, y-l_, y+l_, zz, zz+hh, c*r.uniform(.8, 1.05), faces="NSEOH")
    return np.array(G, np.float32), np.array(PJ, np.float64), np.array(TR, np.float32)
# ---------------------------------------------------------------- instants d'allumage
def proj(P, f, w=1600, h=670):
    p, cap, ass, rou = camera(f); F, R, U = axes(cap, ass, rou); q = np.asarray(P, float)-p; z = q@F; k = FOC/36*w; return np.stack([w/2+q@R/np.maximum(z, 1e-3)*k, h/2-q@U/np.maximum(z, 1e-3)*k, z], -1)
def allumage(L):
    """image où chaque lampe s'allume : la course suit la côte de gauche à droite, à vitesse presque constante à l'écran, et sort par la droite ; les rues suivent."""
    T = np.full(len(L), 999.0); fr = np.where(L[:, 4] < 2)[0]; fr = fr[np.argsort(-L[fr, 11])]; q = proj(L[fr][:, :3], .5*(F_ALLUME+F_FIN)); dedans = (q[:, 0] > 0) & (q[:, 0] < 1600) & (q[:, 2] > 0); i0, i1 = np.argmax(dedans), len(fr)-1-np.argmax(dedans[::-1])
    c = np.r_[0, np.cumsum(np.maximum(np.abs(np.diff(q[:, 0])), 2.0)+3.0)]; g = (c-c[i0])/(c[i1]-c[i0]); T[fr] = np.where(g < 0, F_ALLUME+np.maximum(g*30, -1.5), np.where(g > 1, F_FIN, F_ALLUME+(F_FIN-F_ALLUME)*np.clip(g, 0, 1)**.92)); dit("course :", i1-i0+1, "lampes, écarts à l'écran", np.diff(q[i0:i1+1, 0]).round()[:14])
    ok_ = np.arange(i0, i1+1); esp = np.where(L[:, 11] == -2)[0]; xe = proj(L[esp][:, :3], .5*(F_ALLUME+F_FIN))[:, 0]; T[esp] = np.interp(xe, q[ok_, 0][np.argsort(q[ok_, 0])], np.sort(T[fr][ok_]), left=F_ALLUME)+.3
    au = np.where((L[:, 4] >= 2) & (L[:, 11] != -2))[0]; quart = np.random.default_rng(9).uniform(0, 3.4, 4096)
    for i in au: d = np.hypot(*(L[fr][:, :2]-L[i, :2]).T); k = np.argmin(d); T[i] = T[fr[k]]+1.6+min(d[k]/150, 7)+quart[int(L[i, 12]) % 4096]
    return np.minimum(T, 101.0)
# ---------------------------------------------------------------- fenêtres et ampoules
BLANCS = {"chaud": (1.0, .56, .235), "ambre": (1.0, .47, .15), "neutre": (1.0, .80, .58), "froid": (.80, .93, 1.0), "tele": (.45, .62, 1.0)}
def fenetres(FN):
    """x, y, z (bas gauche du vitrage), nx, ny, largeur, hauteur, intensité, r, g, b, image d'allumage, tiré (part de rideau)."""
    PF_ = np.load(DON+"/pf.npy"); st, u, v = FN[:, 6].astype(int), FN[:, 7].astype(int), FN[:, 8].astype(int); F = FN[PF_[st, v, u]]; st, D, ctr, nv, a = F[:, 6].astype(int), F[:, 9], F[:, 10], F[:, 11], F[:, 12]
    base = np.where(st == 0, .16, np.where(st == 5, .16, np.where(st == 2, .19, .15)))*np.where(ctr > 0, 1.0, .85)
    voisin = np.sin(F[:, 0]*.09+F[:, 1]*.07)+np.sin(F[:, 0]*.041-F[:, 1]*.053+1.3); pr = base*np.clip(1+.55*voisin, .1, 2.2); ok = rng.random(len(F)) < pr; G = F[ok]; O = []
    for w in G:
        s_ = int(w[6]); x0, x1, z0, z1 = FEN[s_]; k = w[5]/CEL; n = w[3:5]; t = np.array([-n[1], n[0]]); half = rng.random(); a0, a1 = x0, x1
        if half < .28: a1 = (x0+x1)/2
        elif half < .5: a0 = (x0+x1)/2
        o = w[:2]+t*((a0/CEL-.5)*w[5]); q = rng.random(); c = np.array(BLANCS["froid" if q < .20 else "neutre" if q < .42 else "chaud" if q < .80 else "ambre" if q < .97 else "tele"])*rng.uniform(.86, 1.12, 3); I = float(np.exp(rng.normal(0, .55)))*(1.7 if s_ == 5 else 1.0)*(.5 if q >= .97 else 1)
        m = rng.random(); gr = .5+.5*math.sin(w[0]*.071+1.7*math.sin(w[1]*.053))*math.cos(w[1]*.083-w[2]*.31); on = -99.0 if m < .30 else F_FENETRES[0]+(F_FENETRES[1]-F_FENETRES[0])*float(np.clip(gr+rng.normal(0, .07), 0, 1)); O.append((*o, w[2]+z0, *n, (a1-a0)*k, (z1-z0)*rng.uniform(.8, 1), I, *c, on, rng.uniform(0, 1), w[9]))
    return np.array(O, np.float32)
def ampoules(H, FE, Z2):
    """petites lumières fixes : ampoules de cour et de véranda, devantures ; même tableau que les lampadaires (type 4)."""
    L = []
    for b in H:
        c = b["P"].mean(0); D = np.hypot(*(c-C0[:2]))
        if D > 2600 or rng.random() > (.075 if b["nv"] <= 2 else .05): continue
        n, l = normes(b["P"]); i = rng.integers(len(l)); A, B = b["P"][i], b["P"][(i+1) % len(l)]; q = (A+B)/2+n[i]*.35; z = float(G2.lire(Z2, q[None])[0]); f = rng.random(); col = BLANCS["chaud" if f < .5 else "neutre" if f < .75 else "froid"]; L.append((*q, z+2.6, z, 4, float(np.exp(rng.normal(-2.55, .5))), *col, *n[i], 0, -1))
    for w in FE:
        if w[9] > 0 and w[6] > 2.2 and w[13] < 1500 and w[2]-float(G2.lire(Z2, w[None, :2])[0]) < 1.5 and rng.random() < .55: q = w[:2]+w[3:5]*1.2; z = float(G2.lire(Z2, q[None])[0]); L.append((*q, z+2.7, z, 4, .16*w[7]**.5, *w[8:11], *w[3:5], 0, -1))
    return np.array(L)
# ---------------------------------------------------------------- circulation
def circulation(nord, sud, Z2):
    """chemins (points tous les 2 m, x y z) et voitures : chemin, abscisse à l'image 1, vitesse m/s, décalage latéral, modèle, teinte (3), phares (température), graine."""
    CH = [nord, sud]; VO = []
    for k, sens in ((0, 1), (1, 1)):
        P, _ = pas(CH[k], 2.0); Lg = len(P)*2.0; s_ = 0.0
        while s_ < Lg:
            y = np.interp(s_/2, np.arange(len(P)), P[:, 1]); s_ += rng.exponential(27 if y < 2600 else 38)+7
            VO.append((k, s_, rng.normal(13.2, 1.3), rng.choice([-1.95, 1.75])+rng.normal(0, .18), rng.choice([0, 1, 2, 3], p=[.52, .33, .10, .05]), 0))
    for c, t, P in ROUTES:
        if c not in ("primary", "secondary", "tertiary", "residential") or np.min(np.hypot(*(P-C0[:2]).T)) > 3000: continue
        Lg = np.hypot(*np.diff(P, axis=0).T).sum()
        if Lg < 60 or any(np.min(np.hypot(*(q-P[len(P)//2]).T)) < 14 for q in (nord, sud)): continue
        i = len(CH); CH.append(P); sens = (0, 1) if t.get("oneway") != "yes" else (0,); n = rng.poisson(Lg/(95 if c in ("primary", "secondary") else 170 if c == "tertiary" else 420))
        for _ in range(n): r_ = rng.choice(sens); VO.append((i, rng.uniform(0, Lg), rng.normal(8.5, 1.8)*(-1 if r_ else 1), (1.6 if not r_ else -1.6), rng.choice([0, 1, 2], p=[.55, .35, .10]), 0))
    CP = []; de = [0]
    for P in CH: Q, _ = pas(P, 2.0); CP.append(np.c_[Q, G2.lire(Z2, Q)]); de.append(de[-1]+len(Q))
    VO = np.array(VO); n = len(VO); pal = np.array([(.62, .62, .62), (.70, .70, .69), (.30, .31, .33), (.05, .05, .055), (.32, .05, .045), (.06, .10, .22), (.46, .42, .34), (.12, .13, .14)]); VO = np.c_[VO[:, :5], pal[rng.choice(8, n, p=[.2, .24, .16, .16, .07, .06, .05, .06])], rng.choice([0, 1], n, p=[.55, .45]), rng.random(n)]
    return np.vstack(CP).astype(np.float32), np.array(de), VO.astype(np.float32)
# ---------------------------------------------------------------- d'où l'eau voit-elle chaque lampe ?
def reflets(L, haut):
    """distance à partir de laquelle l'eau, en direction de la caméra, voit la lampe par-dessus le terrain, les murs et les arbres (m ; 1e6 : jamais)."""
    s_ = np.arange(4, 1200, 2.5); v = C0[:2]-L[:, :2]; dc = np.hypot(*v.T); v /= dc[:, None]; P = L[:, None, :2]+v[:, None]*s_[None, :, None]; H = G2.lire(haut, P); eau = G2.lire(M2["cote"].astype(np.float32), P) < 0; H = np.where(eau, 0, H); hl = L[:, 2:3]
    with np.errstate(divide="ignore", invalid="ignore"): D = np.where(H < hl-.2, s_/(1-H/hl), 1e6)
    D = np.maximum.accumulate(np.where(s_ < dc[:, None], D, 0), 1); vu = eau & (s_ >= D) & (s_ < dc[:, None]); return np.where(vu.any(1), np.where(vu.any(1), s_[np.argmax(vu, 1)], 0), 1e6)
GL1, GL2 = Grille("lum_pres", *GRILLES["pres"][:4], .6), Grille("lum_moyen", *GRILLES["moyen"][:4], 2.5)
def hauteurs(G, Z, H, T=None):
    """dessus des bâtiments (et des arbres) sur la grille, niveau de la mer = 0."""
    X, Y = G.XY(); t = cv2.remap(Z, ((X-G2.x0)/G2.m-.5).astype(np.float32), ((G2.y1-Y)/G2.m-.5).astype(np.float32), cv2.INTER_LINEAR); sol_ = t.copy()
    for b in H: G.aire(t, b["P"], float(b["zt"]))
    if T is not None:
        for x, y, z, k, e in T: c = np.round(G.px(np.array([x, y]))*16).astype(int); cv2.circle(t, (int(c[0]), int(c[1])), int(max(1, {0: 6.5, 1: 4.2, 2: 2.2, 3: 2.5, 4: 12, 5: 5, 6: 5}[int(k)]*e/G.m)*16), float(z+{0: 12, 1: 8, 2: 4, 3: 10, 4: 13, 5: 8, 6: 9}[int(k)]*e), -1, cv2.LINE_8, 4)
    return t, sol_
def cartes_lumiere(G, L, H, Z2, nom):
    t, z = hauteurs(G, Z2, H); r = {}
    E, V = np.zeros((G.H, G.W, 3), np.float32), np.zeros((G.H, G.W, 2), np.float32); b1, b2 = np.zeros((G.H, G.W), np.float32), np.zeros((G.H, G.W), np.float32); i1, i2 = np.zeros((G.H, G.W), np.uint16), np.zeros((G.H, G.W), np.uint16)
    fixe = (L[:, 4] == 4) & (L[:, 13] < 0); EF, VF = eclairement(G, L[fixe], t, z)
    for k in np.where(~fixe & (L[:, 4] != 7))[0]:
        c = np.round(G.px(L[k, :2])).astype(int); n = int((portee(L[k])+2)/G.m); x0, x1, y0, y1 = max(0, c[0]-n), min(G.W, c[0]+n+1), max(0, c[1]-n), min(G.H, c[1]+n+1)
        if x0 >= x1 or y0 >= y1: continue
        q = Grille("q", G.x0+x0*G.m, G.x0+x1*G.m, G.y1-y1*G.m, G.y1-y0*G.m, G.m); e, v = eclairement(q, L[k:k+1], t[y0:y1, x0:x1], z[y0:y1, x0:x1]); E[y0:y1, x0:x1] += e; V[y0:y1, x0:x1] += v; s_ = e[..., 0]; B1, B2, I1, I2 = b1[y0:y1, x0:x1], b2[y0:y1, x0:x1], i1[y0:y1, x0:x1], i2[y0:y1, x0:x1]
        a = s_ > B1; B2[a], I2[a] = B1[a], I1[a]; B1[a], I1[a] = s_[a], k; c2 = ~a & (s_ > B2); B2[c2], I2[c2] = s_[c2], k
    for n_, x in (("E", E), ("V", V), ("EF", EF), ("VF", VF)): np.save(DON+"/%s_%s.npy" % (nom, n_), x.astype(np.float16))
    np.save(DON+"/%s_I.npy" % nom, np.stack([i1, i2], -1)); np.save(DON+"/%s_P.npy" % nom, (b1/np.maximum(b1+b2, 1e-6)*255).astype(np.uint8)); np.save(DON+"/%s_Z.npy" % nom, z.astype(np.float16)); return E
if __name__ == "__main__":
    FAIRE = sys.argv[1].split(",") if len(sys.argv) > 1 else ["sols", "ville"]
    M1, M2, M3 = masques(G1), masques(G2), masques(G3); COTE2 = M2["cote"].astype(np.float32); dit("masques")
    Z1, Z2, Z3 = relief(G1, M1), relief(G2, M2), relief(G3, M3); dit("relief", Z2.min(), Z2.max(), Z3.max())
    facades(); np.save(DON+"/pf.npy", PF); dit("façades")
    L = decoupe(empreintes(M1, M2, Z2)); W, FN, ENC, H = ville(L, Z2); dit("ville", len(H), "fenêtres possibles", len(FN), "encombrants", len(ENC))
    GR, PJ, TR = chantiers(W, Z2); dit("clôtures", clotures(H, M1, Z1, W)); nord, sud, PROL = axes_front(); garde_corps(W, sud, PROL, Z2); W = W.fin(); dit("quads", len(W["V"]))
    if "sols" in FAIRE:
        S1 = sol(G1, M1); dit("sol près"); S2 = sol(G2, M2); S3 = sol_loin(); dit("sols")
        for n, i in (("pres", S1), ("moyen", S2), ("loin", S3)): cv2.imwrite(DON+"/sol_%s.png" % n, i[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 2])
    LA, AXE = lampes(M1, M2, Z2, nord, sud, PROL); LA = np.c_[LA, allumage(LA)]
    T = arbres(M2, Z2, sud, PROL); dit("arbres", len(T), np.bincount(T[:, 3].astype(int))); RO = rochers(M1, Z1); GA = garees(M1, M2, Z1); dit("rochers", len(RO), "voitures garées", len(GA))
    FE = fenetres(FN); AM = ampoules(H, FE, Z2); dit("fenêtres allumées", len(FE), "à l'ouverture", (FE[:, 11] < 0).sum(), "ampoules", len(AM)); LA = np.vstack([LA, np.c_[AM, np.full(len(AM), -99.0)], np.c_[PJ[:, :11], np.full(len(PJ), -1.0), PJ[:, 12], PJ[:, 11]]]); FE = np.vstack([FE, TR])
    CP, CD, VO = circulation(nord, sud, Z2); dit("voitures", len(VO), "chemins", len(CD)-1)
    ha, _ = hauteurs(G2, Z2, H); RF = reflets(LA, ha.astype(np.float32)); dit("lampes reflétées", (RF < 1e5).sum())
    E1 = cartes_lumiere(GL1, LA, H, Z2, "pres"); dit("lumière près"); E2 = cartes_lumiere(GL2, LA, H, Z2, "moyen"); dit("lumière moyen", E1.max(), E2.max())
    np.savez(DON+"/ville.npz", **W); np.savez(DON+"/semis.npz", arbres=T, rochers=RO, garees=GA, encombrants=ENC, grues=GR, digues=digues())
    np.savez(DON+"/lumieres.npz", lampes=LA, fenetres=FE, chemins=CP, debuts=CD, voitures=VO, axe=AXE, reflets=RF.astype(np.float32), grues=GR)
    np.savez(DON+"/relief.npz", z1=Z1[::3, ::3].astype(np.float32), z2=Z2[::2, ::2].astype(np.float32), z3=Z3.astype(np.float32)); np.save(DON+"/cote.npy", M2["cote"].astype(np.float16)); dit("terminé, mémoire %.1f Go" % (__import__("resource").getrusage(__import__("resource").RUSAGE_SELF).ru_maxrss/1048576))
