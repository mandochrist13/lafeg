"""Plan n5, préparation (une fois, avec venv/bin/python ; n5.py la lance s'il manque des fichiers) :
carte OpenStreetMap et relief SRTM (lib/n5_osm, lib/n5_relief) → lib/n5_donnees : relief, courants du fleuve, sols peints, maisons, ponts, arbres, ciel."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from n5_commun import *
cv2.setNumThreads(2); T0 = time.time(); rng = np.random.default_rng(59); f4 = np.float32
os.makedirs(DON, exist_ok=True)
def dit(*a): print("%6.1f s" % (time.time()-T0), *a, flush=True)
E = json.load(open(LIB+"/n5_osm/lamb.json"))["elements"]
def geom(e): g = [q for q in e["geometry"] if q]; return np.stack(xy([q["lon"] for q in g], [q["lat"] for q in g]), -1)
# ---------------------------------------------------------------- grilles
class Grille:
    def __init__(s, nom, x0, x1, y0, y1, m): s.nom, s.x0, s.x1, s.y0, s.y1, s.m = nom, x0, x1, y0, y1, m; s.W, s.H = int(round((x1-x0)/m)), int(round((y1-y0)/m))
    def px(s, P): P = np.asarray(P, float); return np.stack([(P[..., 0]-s.x0)/s.m-.5, (s.y1-P[..., 1])/s.m-.5], -1)
    def zeros(s, t=np.uint8): return np.zeros((s.H, s.W), t)
    def aire(s, im, P, v): cv2.fillPoly(im, [np.round(s.px(P)*16).astype(np.int32)], v, cv2.LINE_8, 4)
    def trait(s, im, P, v, w): cv2.polylines(im, [np.round(s.px(P)*16).astype(np.int32)], False, v, max(1, int(round(w/s.m))), cv2.LINE_AA, 4)
    def XY(s): return np.meshgrid((s.x0+(np.arange(s.W)+.5)*s.m).astype(f4), (s.y1-(np.arange(s.H)+.5)*s.m).astype(f4))
    def lire(s, im, X, Y, inter=cv2.INTER_LINEAR):
        X, Y = np.asarray(X), np.asarray(Y); u, v = ((X-s.x0)/s.m-.5).astype(f4), ((s.y1-Y)/s.m-.5).astype(f4)
        if u.ndim > 1: return cv2.remap(im, u, v, inter, borderMode=cv2.BORDER_REPLICATE)
        n = 30000; return np.concatenate([cv2.remap(im, u[i:i+n, None], v[i:i+n, None], inter, borderMode=cv2.BORDER_REPLICATE).reshape(len(u[i:i+n]), *im.shape[2:]) for i in range(0, max(1, len(u)), n)])
GV, GF, GL = (Grille(n, *GRILLES[n]) for n in ("ville", "fleuve", "loin"))
def bruit(sh, s, seed):
    r = np.random.default_rng(seed); k = max(1, int(s/3)); h, w = sh[0]//k+4, sh[1]//k+4; n = cv2.GaussianBlur(r.normal(size=(h, w)).astype(f4), (0, 0), max(.5, s/k/2)); n = cv2.resize(n, (sh[1], sh[0]), interpolation=cv2.INTER_CUBIC); return (n-n.mean())/n.std()
def fbm(G, s, seed, o=4, p=.55): return sum(bruit((G.H, G.W), max(1.0, s/G.m/2**k), seed+k)*p**k for k in range(o))/math.sqrt(sum(p**(2*k) for k in range(o)))
def lisse(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
# ---------------------------------------------------------------- relief SRTM (il voit la cime des arbres)
SR = np.vstack([np.hstack([cv2.imread(LIB+"/n5_relief/t_13_%d_%d.png" % (x, y))[..., ::-1].astype(f4) for x in range(4322, 4336)]) for y in range(4106, 4119)]); SR = SR[..., 0]*256+SR[..., 1]+SR[..., 2]/256-32768
def altitude(X, Y):
    lon, lat = X/KX+LON0, Y/KY+LAT0; n = 2**13; r = np.radians(lat); return cv2.remap(SR, (((lon+180)/360*n-4322)*256-.5).astype(f4), (((1-np.arcsinh(np.tan(r))/math.pi)/2*n-4106)*256-.5).astype(f4), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
# ---------------------------------------------------------------- eau : anneaux de la carte
def anneaux(ways):
    W = [list(map(tuple, w)) for w in ways]; out = []
    while W:
        r = W.pop(0)
        while r[0] != r[-1]:
            for i, w in enumerate(W):
                if w[0] == r[-1]: r += w[1:]; W.pop(i); break
                if w[-1] == r[-1]: r += w[::-1][1:]; W.pop(i); break
                if w[-1] == r[0]: r = w[:-1]+r; W.pop(i); break
                if w[0] == r[0]: r = w[::-1][:-1]+r; W.pop(i); break
            else: break
        out.append(np.array(r))
    return out
EXT, ILES = [], []
for e in E:
    if e.get("tags", {}).get("natural") != "water": continue
    if e["type"] == "way": EXT.append(geom(e)); continue
    g = {"outer": [], "inner": []}
    for m in e["members"]:
        if m.get("geometry"): g[m.get("role") or "outer"].append([(q["lon"], q["lat"]) for q in m["geometry"] if q])
    for k, l in (("outer", EXT), ("inner", ILES)):
        for a in anneaux(g[k]): l.append(np.stack(xy(a[:, 0], a[:, 1]), -1))
def arrondi(P, n=3):
    """la carte trace la rive par longs segments : coins coupés (Chaikin)"""
    P = P[:-1] if np.allclose(P[0], P[-1]) else P
    for _ in range(n): Q = np.roll(P, -1, 0); P = np.stack([P*.75+Q*.25, P*.25+Q*.75], 1).reshape(-1, 2)
    return P
def masque_eau(G):
    m = G.zeros()
    for p in EXT: G.aire(m, arrondi(p, 2), 255)
    for p in ILES: G.aire(m, arrondi(p, 2), 0)
    return m
def rive(G, m, ondul=0.0):
    """distance signée à la rive, positive à terre ; bord irrégulier"""
    d = (cv2.distanceTransform(255-m, cv2.DIST_L2, 5)-cv2.distanceTransform(m, cv2.DIST_L2, 5))*G.m; return (d+ondul*fbm(G, 90, 71, 4)).astype(f4)
EF, EL = masque_eau(GF), masque_eau(GL); DF, DL = rive(GF, EF, 5.0), rive(GL, EL, 5.0); dit("eau", (EF > 0).mean().round(3))
# ---------------------------------------------------------------- courant : écoulement potentiel autour des îles, puis stries le long des lignes de courant
def courants():
    from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
    k = 4; w, h = GF.W//k, GF.H//k; m = cv2.resize(EF, (w, h), interpolation=cv2.INTER_AREA) > 127; n_, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=4); m = lab == lab[int((GF.y1-60)/GF.m/k*0+(GF.y1-300)/GF.m/k), int((500-GF.x0)/GF.m/k)]
    I = np.full((h, w), -1); I[m] = np.arange(m.sum()); yy, xx = np.nonzero(m); N = len(yy); b = np.zeros(N); fx = np.zeros(N, bool); fx |= (yy < 3) | ((xx > w-4) & (yy < h*.4)); b[fx] = 1; bas = (yy > h-4) | (xx < 3); fx |= bas; R, C, V = [np.arange(N)], [np.arange(N)], []; di = np.zeros(N)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        y2, x2 = np.clip(yy+dy, 0, h-1), np.clip(xx+dx, 0, w-1); j = I[y2, x2]; ok = (j >= 0) & ~fx & ((y2 != yy) | (x2 != xx)); R.append(np.nonzero(ok)[0]); C.append(j[ok]); V.append(-np.ones(ok.sum())); di[ok] += 1
    di[fx | (di == 0)] = 1; phi = np.zeros((h, w)); phi[m] = spsolve(coo_matrix((np.concatenate([di]+V), (np.concatenate(R), np.concatenate(C))), shape=(N, N)).tocsr(), b); M = m.astype(float); g = lambda q, s: cv2.GaussianBlur(q, (0, 0), s); P = np.where(m, phi, g(phi*M, 1.5)/np.maximum(g(M, 1.5), 1e-3))
    vx, vy = np.gradient(P, axis=1)*M, np.gradient(P, axis=0)*M; s = np.hypot(vx, vy); vx, vy = vx/np.maximum(s, 1e-9), vy/np.maximum(s, 1e-9); vx, vy = (g(v, 3.0)/np.maximum(g(M, 3.0), 1e-3) for v in (vx, vy)); s = np.maximum(np.hypot(vx, vy), 1e-6); return cv2.resize(np.dstack([-vx/s, -vy/s]).astype(f4), (GF.W, GF.H), interpolation=cv2.INTER_LINEAR)      # vers l'aval, en pixels (x droite, y bas)
VC = courants(); dit("écoulement")
def lic(N, L, st):
    gx, gy = np.meshgrid(np.arange(GF.W, dtype=f4), np.arange(GF.H, dtype=f4)); acc = N.copy(); wt = 1.0
    for sg in (1, -1):
        x, y = gx.copy(), gy.copy()
        for i in range(L): v = cv2.remap(VC, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); x += sg*st*v[..., 0]; y += sg*st*v[..., 1]; k = 1-i/L; acc += k*cv2.remap(N, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); wt += k*.5
    e = EF > 0; return ((acc-acc[e].mean())/acc[e].std()).astype(f4)
if not os.path.exists(DON+"/courant.png") or "--tout" in sys.argv:
    fin_, moyen, large = lic(bruit((GF.H, GF.W), 1.6, 5), 60, 1.5), lic(bruit((GF.H, GF.W), 7, 6), 70, 2.5), lic(bruit((GF.H, GF.W), 26, 7), 60, 5.0)
    c = [np.clip(128+46*v, 0, 255).astype(np.uint8) for v in (.55*fin_+.6*moyen+.25*bruit((GF.H, GF.W), 30, 9), .75*moyen+.65*large, large)]; cv2.imwrite(DON+"/courant.png", np.dstack(c[::-1])); np.save(DON+"/flux.npy", VC.astype(np.float16)); dit("courants")
CO = cv2.imread(DON+"/courant.png")[..., ::-1].astype(f4)/255
# ---------------------------------------------------------------- bancs de sable : fuseaux couchés dans le courant (x, y, longueur, largeur, hauteur, graine)
BANCS = [(405, 185, 600, 92, .55, 1), (330, 775, 520, 62, .42, 2), (-900, 330, 420, 40, .42, 4)]
def sable(G):
    """bancs : fuseaux aux bords irréguliers, prolongés sous l'eau par des hauts-fonds"""
    X, Y = G.XY(); S = np.full(X.shape, -4.0, f4); n, n2 = fbm(G, 150, 80, 4), fbm(G, 42, 81, 3)
    for x, y, lo, la, ha, gr in BANCS:
        v = GF.lire(VC, np.array([x]), np.array([y]))[0]; t = np.array([v[0], -v[1]]); t /= max(np.hypot(*t), 1e-6); a, b = (X-x)*t[0]+(Y-y)*t[1], -(X-x)*t[1]+(Y-y)*t[0]; u = a/(lo/2); b = b-(gr % 2*2-1)*la*.35*(1-u**2); w = la/2*np.clip(1.12+.42*u, .3, 1.6); e = 1-np.abs(u)**2.4-(b/w)**2; S = np.maximum(S, np.where(e > -5, ha*(1.05*np.maximum(e, -4)-.10+.40*n+.17*n2), -4))
    return cv2.GaussianBlur(np.maximum(S, -1.3), (0, 0), .9)
SF = sable(GF); cv2.imwrite(DON+"/fond.png", (255*lisse(SF, -1.25, .0)).astype(np.uint8))
# ---------------------------------------------------------------- bâti, routes
BAT = []
for e in E:
    if e["type"] == "way" and "building" in e.get("tags", {}):
        P = geom(e).astype(f4)
        if len(P) > 3 and e["tags"]["building"] != "roof": (cx, cy), (w, l), a = cv2.minAreaRect(P); ar = abs(cv2.contourArea(P)); BAT.append((cx, cy, w, l, a, ar))
BAT = np.array(BAT); BAT = BAT[BAT[:, 5] > 12]; dit("bâtiments", len(BAT))
LARG = {"trunk": 10, "secondary": 8.5, "tertiary": 8, "residential": 6, "unclassified": 6, "service": 4.6, "track": 4, "trunk_link": 6.5, "footway": 2.4, "path": 2.2, "steps": 2}
ROUTES = [(e["tags"]["highway"], e["tags"], geom(e)) for e in E if e["type"] == "way" and e.get("tags", {}).get("highway") in LARG]
def bati(G):
    m = G.zeros()
    for cx, cy, w, l, a, _ in BAT: G.aire(m, cv2.boxPoints(((cx, cy), (w, l), a)), 255)
    return m
def voies(G):
    g, l = G.zeros(), G.zeros()
    for c, t, P in ROUTES: G.trait(g if c in ("trunk", "secondary", "trunk_link") or t.get("surface") == "asphalt" else l, P, 255, LARG[c])
    return g, l
def zones(G, clef, vals):
    m = G.zeros()
    for e in E:
        if e["type"] == "way" and e.get("tags", {}).get(clef) in vals and len(e["geometry"]) > 3: G.aire(m, geom(e), 255)
    return m
BF = bati(GF); DENS = cv2.GaussianBlur((BF > 0).astype(f4), (0, 0), 45/GF.m)
# ---------------------------------------------------------------- sol : relief lissé, sans les arbres, raccordé à la rive
def hauteur(G, d, dens, s=None):
    X, Y = G.XY(); z = cv2.GaussianBlur(np.clip(altitude(X, Y), 18, 400), (0, 0), 55/G.m); z = np.maximum(z-15*(1-lisse(dens, .01, .06))-3, EAU+2.2); b = EAU+np.where(d < 0, np.maximum(d*.16, -3), 2.6*(1-np.exp(-np.maximum(d, 0)/9))+np.minimum(np.maximum(d, 0)*.006, 1.2)); k = lisse(d, 18, 190); z = b*(1-k)+np.maximum(z, b)*k
    if s is not None: z = np.where(d < 0, np.maximum(z, EAU+s), z)
    return z.astype(f4)
ZF, ZL = hauteur(GF, DF, DENS, SF), hauteur(GL, DL, np.zeros_like(DL))
def sol_z(X, Y):
    a = GL.lire(ZL, X, Y); b = GF.lire(ZF, X, Y); k = np.clip(np.minimum.reduce([X-GF.x0-20, GF.x1-20-X, Y-GF.y0-20, GF.y1-20-Y])/250, 0, 1); return a*(1-k)+b*k
np.savez(DON+"/relief.npz", zf=ZF, zl=ZL, df=DF, dl=DL); dit("relief")
# ---------------------------------------------------------------- couvert : 1 forêt pleine, 0 nu ; clairières et cultures près de la ville, marais
def couvert(G, d, dens, eau):
    c = np.ones((G.H, G.W), f4); pr = cv2.GaussianBlur(dens, (0, 0), 230/G.m); pr = lisse(pr, .002, .035); n = fbm(G, 260, 90, 4); c *= 1-.92*lisse(n+1.5*pr, 1.15, 1.75)*lisse(pr, .05, .5); c *= 1-.97*lisse(fbm(G, 520, 95, 4), 1.75, 2.1)*lisse(d, 60, 160); c *= 1-lisse(dens, .035, .10); c[zones(G, "natural", ("wetland", "grassland")) > 0] *= .06; return c
g, l = voies(GF); CV = couvert(GF, DF, DENS, EF); CV[(cv2.dilate(BF, np.ones((3, 3), np.uint8)) > 0) | (g > 60) | (l > 60) | (DF < 3)] = 0
CL = couvert(GL, DL, np.zeros_like(DL), EL); CL[DL < 8] = 0
# dessus du paysage (sol + cimes), eau comprise : la finition y mesure les distances lointaines, où la passe Position ne vaut plus rien pixel par pixel
hf_ = np.where((DF < 0) & (SF < 0), EAU-1.0, ZF+23*cv2.GaussianBlur(CV, (0, 0), 1.0)); hl_ = np.where(DL < 0, EAU-1.0, ZL+23*cv2.GaussianBlur(CL, (0, 0), .7)); Xl, Yl = GL.XY(); kf = np.clip(np.minimum.reduce([Xl-GF.x0-20, GF.x1-20-Xl, Yl-GF.y0-20, GF.y1-20-Yl])/60, 0, 1) >= 1; hl_ = np.where(kf, GF.lire(cv2.GaussianBlur(hf_.astype(f4), (0, 0), 1.2), Xl, Yl), hl_); np.savez(DON+"/toit.npz", f=hf_.astype(f4), l=hl_.astype(f4)); dit("dessus")
# ---------------------------------------------------------------- sols peints (sRGB)
def peindre(G, d, dens, cv, s, bt=None, g=None, l=None):
    n1, n2, n3 = fbm(G, 40, 101, 4), fbm(G, 220, 102, 4), fbm(G, max(2.2*G.m, 9), 103, 2); C = np.empty((G.H, G.W, 3), f4); mel = lambda k, c: C.__iadd__((np.array(c, f4)-C)*np.clip(k, 0, 1)[..., None])
    C[:] = (92, 98, 50); mel(lisse(n1, -.6, 1.3)*.8, (118, 112, 62)); mel(lisse(n2, .3, 1.5)*.7, (138, 108, 66)); mel(lisse(cv, .3, .8), (34, 40, 21))
    mel(lisse(dens, .03, .16)*lisse(n1+.5*n3, -.6, .8)*.85, (158, 112, 76))
    if bt is not None: b = cv2.GaussianBlur((bt > 0).astype(f4), (0, 0), 6/G.m); mel(lisse(b, .04, .30)*(.75+.2*n3), (176, 142, 104))
    if l is not None: mel(cv2.GaussianBlur(l, (0, 0), .7).astype(f4)/255*(.92+.1*n3), (164, 98, 58)); mel(cv2.GaussianBlur(cv2.dilate(g, np.ones((3, 3), np.uint8)), (0, 0), 1.2).astype(f4)/255*.8, (158, 108, 70)); mel(cv2.GaussianBlur(g, (0, 0), .6).astype(f4)/255, (86, 84, 82))
    mel((1-lisse(d, 3, 10))*lisse(d, -8, 0)*(.75+.25*n1), (128, 104, 72)); mel(lisse(-d, 0, 3)*1.0, (120, 102, 70))
    if s is not None: mel(lisse(s, -.5, -.02)*(d < 2), (164, 150, 122)); mel(lisse(s+.05*n1, .0, .36)*(d < 2), (212, 200, 174))
    C *= (1+(.07*n3+.05*n1)*np.where((d < 2), .35, 1))[..., None]; cv2.imwrite(DON+"/sol_%s.png" % G.nom, C.clip(0, 255).astype(np.uint8)[..., ::-1])
X, Y = GV.XY(); BV = bati(GV); gv, lv = voies(GV); r_ = lambda im: GF.lire(im, X, Y); peindre(GV, r_(DF), r_(DENS), r_(CV), r_(SF), BV, gv, lv); del X, Y; peindre(GF, DF, DENS, CV, SF, BF, g, l); peindre(GL, DL, np.zeros_like(DL), CL, None); dit("sols")
# ---------------------------------------------------------------- vue : ne garder que ce que la caméra peut voir
def vu(x, y, marge=37.5, rmin=250):
    ok = np.zeros(len(x), bool)
    for f in (1, 45, LAST): p, cap, _, _ = camera(f); dx, dy = x-p[0], y-p[1]; a = (np.degrees(np.arctan2(dx, dy))-cap+180) % 360-180; ok |= (np.abs(a) < marge) & (np.hypot(dx, dy) > rmin)
    return ok
def semis(x0, x1, y0, y1, st, j=.34):
    gx, gy = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st*.9)); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*st/2; return gx.ravel()+rng.normal(0, st*j, gx.size), gy.ravel()+rng.normal(0, st*j, gx.size)
D_ = lambda x, y: np.hypot(x-FIN[0], y-FIN[1])
def vraies_iles(x, y): return D_(x, y)
# ---------------------------------------------------------------- maisons : murs et toits de tôle à deux ou quatre pans
b = BAT[vu(BAT[:, 0], BAT[:, 1]) & (D_(BAT[:, 0], BAT[:, 1]) < 9000)]; n = len(b); w, lo, a = b[:, 2].copy(), b[:, 3].copy(), np.radians(b[:, 4]); fl = w > lo; w[fl], lo[fl] = lo[fl], w[fl].copy(); a = a+fl*np.pi/2; pl = b[:, 5]/(w*lo); lo *= np.clip(pl, .72, 1); w = np.maximum(w, 3.2)      # w : petit côté ; a : angle du petit côté
grand = b[:, 5] > 320; H = np.where(grand, rng.uniform(4.2, 6.5, n), rng.uniform(2.7, 3.5, n)); et = (rng.random(n) < .055) & (b[:, 5] > 70) & (b[:, 5] < 900); H = np.where(et, H*rng.uniform(1.9, 2.8, n), H); pt = np.tan(np.radians(np.where(grand, rng.uniform(6, 11, n), rng.uniform(13, 26, n)))); f_ = np.minimum(w/2*pt, 3.6); deb = .45; croupe = np.where(rng.random(n) < .38, w/2, 0.0); croupe = np.minimum(croupe, lo*.42)
zs = sol_z(b[:, 0], b[:, 1]); c, s = np.cos(a), np.sin(a); L = lambda u, v, z: np.stack([b[:, 0]+u*c-v*s, b[:, 1]+u*s+v*c, zs+z], -1); u, v = w/2, lo/2
murs = [np.stack([L(-u, -v, -1.5+0*H), L(u, -v, -1.5+0*H), L(u, -v, H), L(-u, -v, H)], 1), np.stack([L(u, -v, -1.5+0*H), L(u, v, -1.5+0*H), L(u, v, H), L(u, -v, H)], 1), np.stack([L(u, v, -1.5+0*H), L(-u, v, -1.5+0*H), L(-u, v, H), L(u, v, H)], 1), np.stack([L(-u, v, -1.5+0*H), L(-u, -v, -1.5+0*H), L(-u, -v, H), L(-u, v, H)], 1)]
U, Vv = u+deb, v+deb; hb = H-deb*pt; F1, F2 = L(0*u, -Vv+croupe, H+f_), L(0*u, Vv-croupe, H+f_); A, B_, C_, D__ = L(-U, -Vv, hb), L(U, -Vv, hb), L(U, Vv, hb), L(-U, Vv, hb); toits = [np.stack([B_, C_, F2, F1], 1), np.stack([D__, A, F1, F2], 1), np.stack([A, B_, F1, F1], 1), np.stack([C_, D__, F2, F2], 1)]
TOLES = np.array([(172, 174, 172), (140, 138, 134), (128, 82, 60), (104, 68, 52), (146, 62, 52), (84, 112, 140), (88, 116, 98), (196, 192, 182), (112, 92, 78), (158, 148, 136)]); PT = np.array([20, 16, 19, 11, 8, 5, 3, 9, 8, 10.]); MURS = np.array([(216, 210, 198), (208, 202, 190), (214, 196, 158), (196, 164, 120), (204, 170, 154), (176, 190, 198), (160, 154, 146), (226, 222, 212), (172, 120, 92)]); PM = np.array([22, 18, 14, 8, 6, 5, 12, 10, 6.])
ct = TOLES[rng.choice(len(TOLES), n, p=PT/PT.sum())]*rng.uniform(.82, 1.1, (n, 1)); cm = MURS[rng.choice(len(MURS), n, p=PM/PM.sum())]*rng.uniform(.8, 1.05, (n, 1)); np.savez(DON+"/maisons.npz", V=np.concatenate(murs+toits).astype(f4), C=np.concatenate([cm]*4+[ct]*4).clip(0, 255).astype(np.uint8), M=np.repeat([0, 1], 4*n).astype(np.uint8)); dit("maisons visibles", n)
# ---------------------------------------------------------------- arbres
SEM = {}
def garde(x, y, cv, k=1.0): return rng.random(len(x)) < cv*k
# forêt : pas serré, individus ; plus loin, plaques d'arbres
x, y = semis(-3400, 2600, -3400, 3600, 8.8); d = D_(x, y); ok = (d < 4500) & vu(x, y); x, y, d = x[ok], y[ok], d[ok]; cv_, dr = GF.lire(CV, x, y), GF.lire(DF, x, y); ok = garde(x, y, cv_) & (dr > 5); x, y, d, dr, cv_ = (q[ok] for q in (x, y, d, dr, cv_))
ha = GF.lire(fbm(GF, 330, 120, 4), x, y); hf = GF.lire(fbm(GF, 38, 121, 3), x, y); ech = np.clip(np.exp(.12*ha+.10*hf+rng.normal(0, .24, len(x))), .46, 1.62)*np.clip(.42+dr/62, .42, 1); em = (rng.random(len(x)) < .034) & (dr > 28) & (cv_ > .8); teinte = GF.lire(fbm(GF, 150, 125, 4), x, y)+rng.normal(0, .8, len(x)); esp = np.digitize(teinte, [-1.35, -.55, .15, .85, 1.55]); P = np.stack([x, y, sol_z(x, y)], -1); SEM["foret"] = np.c_[P, ech, esp, em, d].astype(f4); dit("arbres de forêt", len(P), "dont grands", em.sum())
# plaques lointaines
x, y = semis(-13500, 3000, -12500, 6500, 62, .10); d = D_(x, y); ok = (d >= 4500) & (d < 11500) & vu(x, y, 35); x, y, d = x[ok], y[ok], d[ok]; dans = (x > GF.x0+60) & (x < GF.x1-60) & (y > GF.y0+60) & (y < GF.y1-60); cv_ = np.where(dans, GF.lire(cv2.blur(CV, (9, 9)), x, y), GL.lire(cv2.blur(CL, (3, 3)), x, y)); dr = np.where(dans, GF.lire(DF, x, y), GL.lire(DL, x, y)); ok = (dr > 26) & (rng.random(len(x)) < lisse(cv_, .25, .7)); x, y = x[ok], y[ok]; SEM["plaques"] = np.c_[x, y, sol_z(x, y), rng.uniform(.88, 1.12, len(x))].astype(f4); dit("plaques lointaines", len(x))
# lisière : buissons et petits arbres serrés le long de l'eau
x, y = semis(-3400, 2600, -3400, 3600, 5.2); dr = GF.lire(DF, x, y); d = D_(x, y); ok = (dr > 1.5) & (dr < 17) & (d < 4200) & vu(x, y); x, y, dr = x[ok], y[ok], dr[ok]; ok = (GF.lire(BF.astype(f4), x, y) < 20) & (GF.lire(g.astype(f4), x, y) < 60) & (rng.random(len(x)) < .86*(1-.55*lisse(GF.lire(DENS, x, y), .02, .1))); x, y, dr = x[ok], y[ok], dr[ok]; SEM["lisiere"] = np.c_[x, y, sol_z(x, y), rng.uniform(.6, 1.35, len(x))*np.clip(.55+dr/16, .5, 1.3)].astype(f4); dit("lisière", len(x))
# ville : manguiers, palmiers, bosquets entre les maisons et dans les clairières
x, y = semis(-3600, 2600, -3800, 2600, 8.5); d = D_(x, y); ok = (d < 5600) & vu(x, y); x, y = x[ok], y[ok]; dr, cv_, de = GF.lire(DF, x, y), GF.lire(CV, x, y), GF.lire(DENS, x, y); lib = (GV.lire(cv2.dilate(BV, np.ones((3, 3), np.uint8)).astype(f4), x, y) < 40) & (GV.lire(np.maximum(gv, lv).astype(f4), x, y) < 60) & (GF.lire(cv2.dilate(BF, np.ones((2, 2), np.uint8)).astype(f4), x, y) < 200); bo = GF.lire(fbm(GF, 60, 130, 3), x, y); ok = (dr > 6) & lib & (cv_ < .45) & (rng.random(len(x)) < np.clip(.46+.24*bo, .08, .95)*np.where(de > .03, 1, .55)); x, y = x[ok], y[ok]; k = rng.random(len(x)); SEM["ville"] = np.c_[x, y, sol_z(x, y), rng.uniform(.55, 1.2, len(x)), np.digitize(k, [.60, .80])].astype(f4); dit("arbres de ville", len(x))      # 0 manguier, 1 palmier, 2 arbuste
np.savez(DON+"/semis.npz", **SEM)
# ---------------------------------------------------------------- ciel : photo CC0 (soleil à 12,9°), voilée vers l'horizon, halo chaud plus large ; le disque est retiré (lampe « soleil »)
im = np.maximum(cv2.imread(LIB+"/hdri/%s/%s_4k.hdr" % (CIEL, CIEL), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(f4), 0); im = cv2.resize(im, (2048, 1024), interpolation=cv2.INTER_AREA); H_, W_ = im.shape[:2]
r = math.radians(CIEL_ROT); a = -((np.arange(W_)+.5)/W_-.5)*2*math.pi; e = (.5-(np.arange(H_)+.5)/H_)*math.pi; A_, E_ = np.meshgrid(a, e); q = np.stack([np.cos(E_)*np.cos(A_), np.cos(E_)*np.sin(A_), np.sin(E_)], -1); dirm = np.stack([q[..., 0]*math.cos(r)+q[..., 1]*math.sin(r), -q[..., 0]*math.sin(r)+q[..., 1]*math.cos(r), q[..., 2]], -1); mu = (dirm @ SUN).clip(-1, 1); an = np.degrees(np.arccos(mu)); y_ = im @ np.array([.2126, .7152, .0722], f4)
print("disque : lux relatifs", float((y_*np.cos(E_)*(2*math.pi/W_)*(math.pi/H_)*(an < 3)).sum()), "ciel moyen", float(y_[H_//4:H_//2].mean())); im = np.minimum(im, 9.0)
h = np.degrees(E_); voile = np.exp(-np.maximum(h, 0)/7.5); halo = 2.6*np.exp(-an/6.0)+1.05*np.exp(-an/19.0); base = np.array([.60, .70, .82], f4)*.62; S = im*np.array([1.05, 1.0, .95], f4)*1.5; S = S*(1-.80*voile[..., None])+(base*(.80*voile)[..., None]); S += halo[..., None]*np.array([1.0, .80, .55], f4)*(.35+.65*lisse(h, -4, 10))[..., None]; S *= (1+1.05*lisse(-mu, -.35, .75)*lisse(h, -2, 12))[..., None]; bas = lisse(-h, 0, 6)[..., None]; S = S*(1-bas)+bas*np.array([.16, .19, .16], f4)
cv2.imwrite(DON+"/ciel.hdr", S[..., ::-1].astype(f4)); t = S[H_//4:H_//2+40]; cv2.imwrite(RACINE+"/epreuves/n5/ciel.jpg", ((t/(1+t)).clip(0, 1)[..., ::-1]**(1/2.2)*255).astype(np.uint8)); dit("ciel")
# ---------------------------------------------------------------- vérification dessinée
im = cv2.imread(DON+"/sol_fleuve.png"); im[(DF < 0) & (SF < 0)] = (150, 140, 90); cc = cv2.imread(DON+"/courant.png"); k = (DF < 0) & (SF < 0); im[k] = (im[k]*.4+cc[k][:, 1:2]*.6).astype(np.uint8); im[BF > 0] = 235; cv2.imwrite(RACINE+"/epreuves/n5/sols.jpg", cv2.resize(im, None, fx=.75, fy=.75, interpolation=cv2.INTER_AREA)); dit("FINI")
# ---------------------------------------------------------------- brume basse : creux du relief, eaux dormantes, rives ; nappes étirées par la brise
B = Grille("brume", *GRILLES["loin"][:4], 42.0); X, Y = B.XY(); z = GL.lire(cv2.GaussianBlur(ZL, (0, 0), 3), X, Y); creux = np.clip((cv2.GaussianBlur(z, (0, 0), 14)-z)/9, -1.2, 1.2); d = GL.lire(DL, X, Y); b0 = fbm(B, 620, 205, 4); jx, jy = np.meshgrid(np.arange(B.W, dtype=f4), np.arange(B.H, dtype=f4)); wx = fbm(B, 1800, 207, 2)*4; nn = .30*fbm(B, 1700, 201, 3)+.85*cv2.remap(b0, (jx*.80-jy*.60)/3.2+wx, jx*.60+jy*.80+wx*.8, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); de = cv2.GaussianBlur(GL.lire(cv2.GaussianBlur(np.zeros_like(DL), (0, 0), 1), X, Y), (0, 0), 1)
vi = np.exp(-(np.hypot((X+700)/2300, (Y+900)/1700))**4); a = .30+.34*creux+.40*nn+.22*np.exp(-((d-20)/160)**2)-.75*vi; np.save(DON+"/brume.npy", np.clip(a, 0, 1.4).astype(f4)); cv2.imwrite(RACINE+"/epreuves/n5/brume.jpg", (np.clip(a, 0, 1.4)/1.4*255).astype(np.uint8)); dit("brume")
# ---------------------------------------------------------------- sillage d'un bateau à 5 m/s : ondes de Kelvin (somme sur les directions), pentes sur une grille de 50 cm ; ligne : vers l'arrière, colonne : en travers
if not os.path.exists(DON+"/kelvin.npy") or "--tout" in sys.argv:
    na, nb, pas_k = 900, 480, .5; a_, b_ = np.arange(na, dtype=f4)*pas_k, (np.arange(nb, dtype=f4)-nb/2)*pas_k; k0 = 9.81/25; ga, gb = np.zeros((na, nb), f4), np.zeros((na, nb), f4); th = np.linspace(-1.27, 1.27, 420)
    for t in th: k = k0/math.cos(t)**2; am = math.exp(-k*.30)*(1/math.cos(t))**1.0*(th[1]-th[0]); ph = k*(a_[:, None]*math.cos(t)+b_[None]*math.sin(t)); s_ = np.sin(ph); ga -= am*k*math.cos(t)*s_; gb -= am*k*math.sin(t)*s_
    A2, B2 = a_[:, None], np.abs(b_[None]); fen = np.clip(A2/6, 0, 1)*np.exp(-A2/190)*np.clip((A2*.40+3-B2)/(2+.06*A2), 0, 1); K_ = np.stack([ga*fen, gb*fen], -1); K_ /= np.percentile(np.abs(K_[60:300]), 99); np.save(DON+"/kelvin.npy", K_.astype(f4)); v = np.clip(.5+.35*K_[..., 1], 0, 1); cv2.imwrite(RACINE+"/epreuves/n5/kelvin.jpg", (v*255).astype(np.uint8)); dit("sillage")
