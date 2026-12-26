"""Finition du plan 4. Cycles n'a calculé que la ville sous le ciel d'aube (cinq images) ; tout ce qui brille et tout ce qui bouge est ajouté ici :
ciel → lumière des lampes sur les rues, les arbres et les murs (cartes préparées x couleur propre des surfaces) → fenêtres, voitures, lampadaires, chantiers →
mer (vagues par transformée de Fourier ; reflet de la ville lue sur un rideau posé le long du rivage ; reflet exact de chaque lampe) → brume → halos → optique → AgX.
Les images que Cycles n'a pas calculées sont recalées par la position de chaque point (tools/reproj.py). Aucun tirage au hasard : rien ne scintille."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from finish import *
import reproj as RP, p4_commun as K, OpenEXR
GRAIN = 0; GRAIN_FIN = float(os.environ.get("P4_GRAIN", .0055)); f4 = np.float32                                # pas de grain de l'outil commun (taches de 4 à 8 pixels dans le ciel) : voir finale()
EXPO, GL, VILLE = -3.75, 18.0, 1.5                                         # exposition (diaphragmes), force des lampes sur les surfaces, force du ciel sur la ville
CIEL_ETIRE, CIEL_GRADE, CIEL_SAT = 2.3, (.92, .98, 1.10), 1.30                            # la lueur est resserrée vers l'horizon, le ciel tiré vers le bleu
def pas_(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def lum(c): return c[..., 0]*.2126+c[..., 1]*.7152+c[..., 2]*.0722
def dirs(az): return np.sin(az), np.cos(az)
# ---------------------------------------------------------------- données préparées
_c = {}
BANCS = ((123.0, 3.15, 11.0, .50, 1.00), (108.0, 4.75, 15.0, .42, .62), (126.0, 1.75, 8.5, .30, .90))      # nuages : azimut, hauteur, demi-longueur, demi-épaisseur (degrés), densité
def nuages(T):
    """trois bancs très minces, étirés, éclairés par dessous du côté du levant."""
    r = np.random.default_rng(31); h, w = 160, 480; az = 87+np.arange(w)*.1; el = (np.arange(h)*.0625)[:, None]; g = lambda sx, sy: (lambda n: (n-n.mean())/n.std())(cv2.GaussianBlur(r.normal(size=(h+120, w+240)).astype(f4), (0, 0), sx, sigmaY=sy)[60:-60, 120:-120]); n1, n2 = .72*g(30, 3.2)+.42*g(11, 1.7)+.25*g(4.5, .9), g(46, 4.0); O, B = np.zeros((h, w), f4), np.zeros((h, w), f4)
    for a0, e0, la, le, k in BANCS:
        de = (el-e0-.012*(az-a0)-.16*n2)/le; m = np.exp(-np.abs((az-a0)/la)**2.6); b = m*np.exp(-de**2)*k; d = pas_(b*1.55+.40*n1*np.sqrt(b), .30, 1.35); O = O+(1-O)*d; B += d*pas_(-de+.25*n1, -.7, .9)
    B = np.clip(B/np.maximum(O, 1e-3), 0, 1)[..., None]; j = ((az/.125) % 2880); G = np.stack([cv2.remap(T, j[None].repeat(h, 0).astype(f4), np.full((h, w), e, f4), cv2.INTER_LINEAR) for e in (14.0, 120.0)]); feu = np.exp(-((az-K.LEVANT)/15.0)**2)[None, :, None]; dessus = .50*G[1]*np.array([.92, .86, 1.0], f4)+.16*G[0]*np.array([.9, .8, 1.0], f4); dessous = G[0]*np.array([1.18, .86, .74], f4)*(.35+.80*feu); c = B*dessous+(1-B)*dessus; R_ = cv2.resize(np.concatenate([c, O[..., None]], -1).astype(f4), (384, h), interpolation=cv2.INTER_AREA); u = int(87/.125); o = R_[..., 3:]*OPACITE; T[:h, u:u+384] = T[:h, u:u+384]*(1-o)+R_[..., :3]*o; return T
OPACITE = .62
def don():
    if _c: return _c
    z = np.load(K.DON+"/lumieres.npz"); _c.update({k: z[k] for k in z.files})
    for n, m in (("pres", .6), ("moyen", 2.5)):
        x0, x1, y0, y1, _ = K.GRILLES[n]; g = dict(x0=x0, x1=x1, y0=y0, y1=y1, m=m, I=np.load(K.DON+"/%s_I.npy" % n), **{k: np.load(K.DON+"/%s_%s.npy" % (n, k)).astype(f4) for k in ("E", "V", "EF", "VF", "Z")}, P=np.load(K.DON+"/%s_P.npy" % n))
        q = max(1, int(round(3/m))); e = g["E"]+g["EF"]; e = cv2.resize(e, (e.shape[1]//q, e.shape[0]//q), interpolation=cv2.INTER_AREA); g["B"] = .6*cv2.GaussianBlur(e, (0, 0), 7/(m*q))+.4*cv2.GaussianBlur(e, (0, 0), 22/(m*q)); g["q"] = q; _c[n] = g
    im = np.maximum(cv2.imread(K.LIB+"/hdri/"+K.CIEL+"/"+K.CIEL+"_4k.hdr", cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(f4), 0); H, W = im.shape[:2]      # ciel rangé par azimut (0,125°) et hauteur (0,0625°)
    A, L = np.meshgrid(np.radians(np.arange(2880)*.125), np.arange(1440)*.0625); L = np.radians(np.maximum(L+CIEL_ETIRE*L*L/(L+3.0)*np.exp(-L/25), .5)); r = math.radians(K.CIEL_ROT); x, y = np.sin(A)*np.cos(L), np.cos(A)*np.cos(L); X, Y = x*math.cos(r)-y*math.sin(r), x*math.sin(r)+y*math.cos(r)
    T = cv2.remap(np.concatenate([im, im[:, :8]], 1), (((-np.arctan2(Y, X)/(2*math.pi)+.5)*W-.5) % W).astype(f4), ((.5-L/math.pi)*H-.5).astype(f4), cv2.INTER_LINEAR)*np.asarray(K.CIEL_TEINTE, f4)*np.asarray(CIEL_GRADE, f4)*K.CIEL_FORCE
    da = (np.arange(2880)*.125-K.LEVANT+180) % 360-180; eh = (np.arange(1440)*.0625)[:, None]; T *= (.30+.70*np.exp(-(da/21.0)**2)*(1-.0*eh)+.35*(1-np.exp(-eh/9)))[..., None].astype(f4).clip(0, 1); y = lum(T)[..., None]; T = np.maximum(y+(T-y)*CIEL_SAT, 0)      # la lueur se concentre autour du levant
    T = nuages(T)
    P = lambda s, sy: cv2.GaussianBlur(np.concatenate([T[:, -160:], T, T[:, :160]], 1), (0, 0), s, sigmaY=sy, borderType=cv2.BORDER_REPLICATE)[:, 160:-160]
    _c["ciel"], _c["ciel_flou"] = np.concatenate([P(3, 2), P(3, 2)[:, :8]], 1), np.concatenate([P(12, 10), P(12, 10)[:, :8]], 1); _c["cote"] = np.load(K.DON+"/cote.npy").astype(f4); return _c
def ciel(az, el, flou=False): T = don()["ciel_flou" if flou else "ciel"]; return cv2.remap(T, ((np.degrees(az) % 360)/.125).astype(f4), np.maximum(np.degrees(el)/.0625, 0).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def rivage(o, az):
    """distance (m) du point o à la première terre, dans chaque azimut."""
    x0, x1, y0, y1, m = K.GRILLES["moyen"]; r = np.arange(60, 7000, 4.0); s, c = dirs(az); X, Y = o[0]+s[:, None]*r, o[1]+c[:, None]*r; v = cv2.remap(don()["cote"], ((X-x0)/m-.5).astype(f4), ((y1-Y)/m-.5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); t = (v > 0) & (X < x1) & (Y > y0); return np.where(t.any(1), r[np.argmax(t, 1)], 7000.0)
# ---------------------------------------------------------------- passes de Cycles, images recalées
def _warp(im, x, y, cubic=True):
    """comme reproj.warp, pour un nombre quelconque de couches."""
    if im.ndim == 2 or im.shape[2] <= 4: return _w0(im, x, y, cubic)
    return np.concatenate([_w0(np.ascontiguousarray(im[..., i:i+4]), x, y, cubic).reshape(*x.shape, -1) for i in range(0, im.shape[2], 4)], -1)
if RP.warp.__name__ != "_warp": _w0 = RP.warp; RP.warp = _warp
else: _w0 = RP.warp.__globals__["_w0"]
def lire_exr(p):
    with OpenEXR.File(p, separate_channels=True) as F: ch = {k: np.asarray(v.pixels, f4) for q in F.parts for k, v in q.channels.items() if "Noisy" not in k}
    g = lambda n, s: next(v for k, v in ch.items() if k.endswith(n+"."+s)); t = lambda n, s: [g(n, c) for c in s]
    return np.stack(t("Combined", "RGB")+[g("Combined", "A")]+t("Diffuse Color", "RGB")+t("Normal", "XYZ"), -1), np.stack(t("Position", "XYZ"), -1)
def cam_de(f): return {"matrix": K.matrice(f), "fx": K.FOC/36, "shift": (0, 0)}
_l = {}
def couche(f, d):
    if (d, f) not in _l:
        A, P = lire_exr(d+"/%04d.exr" % f); P, miss = RP.fill_pos({"rgb": A[..., :3], "alpha": A[..., 3], "pos": P}, cam_de(f)); _l[(d, f)] = {"rgba": A, "P": P, "miss": miss, "cam": cam_de(f), "f": f}
        for q in sorted(_l, key=lambda q: -abs(q[1]-f))[:-3]: del _l[q]
    return _l[(d, f)]
def couches(f, d, h, w):
    """rvb, couverture, couleur propre, normale (10 couches) et position de l'image f, calculée ou recalée entre ses deux voisines calculées."""
    F = sorted(int(x[:4]) for x in os.listdir(d) if x[4:] == ".exr" and x[:4].isdigit())
    if f in F: q = couche(f, d); return q["rgba"], q["P"]
    a, b = max([k for k in F if k < f], default=None), min([k for k in F if k > f], default=None); a = b if a is None else a; b = a if b is None else b; q = RP.middle(couche(a, d), couche(b, d), cam_de(f), h, w, .5 if a == b else (f-a)/(b-a)); A = q["rgba"].astype(f4); A[..., :7] = np.maximum(A[..., :7], 0); A[..., 3] = np.minimum(A[..., 3], 1); return A, q["P"]
def mer_pos(R, o):
    """rencontre des rayons avec la mer (Terre ronde)."""
    dh2 = R[..., 0]**2+R[..., 1]**2; dz = R[..., 2]; disc = dz*dz-4*dh2*o[2]/K.RT; return np.where((dz < 0) & (disc > 0), -dz-np.sqrt(np.maximum(disc, 0)), np.nan)/(2*dh2/K.RT), disc
# ---------------------------------------------------------------- allumage
def etats(f):
    """force de chaque lampe à l'image f : montée en deux images, léger éclat ; une lampe reste éteinte, deux hésitent."""
    L = don()["lampes"]; T = L[:, 13]; u = f-T; on = pas_(u, 0, 2.2)*(1+.50*np.exp(-np.maximum(u-1.5, 0)/2.6)*(L[:, 4] != 4)); on[T < 0] = 1.0; bv = np.where((L[:, 4] < 2) & (T >= K.F_ALLUME) & (T < K.F_FIN))[0]; bv = bv[np.argsort(T[bv])]; on[bv[9]] = 0
    for k, s in ((bv[3], 1.0), (bv[14], 2.6)):
        v = f-T[k]; on[k] = 0 if v < 0 else (.85 if v < 2.6 else .06 if v < 5.6 else .7 if v < 8.6 else .12 if v < 11.0 else 1.0)
    return on.astype(f4)
# ---------------------------------------------------------------- lumière des lampes sur la ville
def eclaire(P, nor, on):
    """éclairement (rvb) reçu des lampes par chaque point visible ; murs et sols, avec l'ombre des bâtiments (cartes préparées)."""
    D = don(); h, w = P.shape[:2]; I = np.zeros((h, w, 3), f4); fait = np.zeros((h, w), bool); X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; nn = np.maximum(np.linalg.norm(nor, axis=-1), 1e-3)[..., None]; n = nor/nn
    for g in (D["pres"], D["moyen"]):
        ok = (X > g["x0"]+2) & (X < g["x1"]-2) & (Y > g["y0"]+2) & (Y < g["y1"]-2) & ~fait; l = np.where(ok.any(1))[0]
        if not len(l): continue
        s = slice(l[0], l[-1]+1); fait |= ok; u, v = ((X[s]-g["x0"])/g["m"]-.5).astype(f4), ((g["y1"]-Y[s])/g["m"]-.5).astype(f4); r = lambda k, i=cv2.INTER_LINEAR: cv2.remap(g[k], u, v, i, borderMode=cv2.BORDER_REPLICATE); id_ = g["I"][np.clip(np.round(v).astype(int), 0, g["I"].shape[0]-1), np.clip(np.round(u).astype(int), 0, g["I"].shape[1]-1)]; p = r("P", cv2.INTER_NEAREST).astype(f4)/255; ra = p*on[id_[..., 0]]+(1-p)*on[id_[..., 1]]
        E, Vv = r("E")*ra[..., None]+r("EF"), r("V")*ra[..., None]+r("VF"); B = cv2.remap(g["B"], ((u+.5)/g["q"]-.5), ((v+.5)/g["q"]-.5), cv2.INTER_LINEAR)*ra[..., None]; hz = Z[s]-r("Z"); hf = 1-pas_(hz, 5.0, 11.0); te = E/np.maximum(E.max(-1, keepdims=True), 1e-4)
        J = E*(np.maximum(n[s][..., 2], 0)*hf)[..., None]+te*(np.maximum((Vv*n[s][..., :2]).sum(-1), 0)*hf*.8)[..., None]+B*(.16*np.exp(-np.maximum(hz, 0)/16)*(1-.35*n[s][..., 2]))[..., None]; I[s] += J*ok[s][..., None]
    return I
def lampe3d(I, P, n, vu, p, c, w_, h_, cam, R, zmin=2.5):
    """projecteur de chantier : lumière directe sur l'ouvrage (façades, dalles, grue)."""
    x, y, z = RP.project(np.array([p], f4), cam, h_, w_); r = int(R/z[0]*K.FOC/36*w_)+2; x0, x1, y0, y1 = max(0, int(x[0])-r), min(w_, int(x[0])+r), max(0, int(y[0])-r), min(h_, int(y[0])+r)
    if x0 >= x1 or y0 >= y1: return
    s = np.s_[y0:y1, x0:x1]; L = np.asarray(p, f4)-P[s]; d2 = (L*L).sum(-1); co = np.maximum((L*n[s]).sum(-1)/np.sqrt(d2), 0); I[s] += (co/(d2+25)*pas_(np.sqrt(d2), R, R*.6)*vu[s])[..., None]*np.asarray(c, f4)
# ---------------------------------------------------------------- points lumineux
def visible(x, y, d, DM, tol, r=2):
    """part visible d'un point (profondeur de la scène comparée sur un petit voisinage, pour ne pas clignoter derrière les feuilles)."""
    h, w = DM.shape; ix, iy = np.round(x).astype(int), np.round(y).astype(int); s = np.zeros(len(x), f4); t = 0.0
    for j in range(-r, r+1):
        for i in range(-r, r+1): k = math.exp(-(i*i+j*j)/(1.1*r)); jj, ii = np.clip(iy+j, 0, h-1), np.clip(ix+i, 0, w-1); s += k*(DM[jj, ii] > d-tol); t += k
    return s/t
_vis = {}
def vis_fixe(nom, p, tol, f, d, h, w, r=2):
    """part visible de points immobiles : mesurée sur les images que Cycles a calculées, puis menée en ligne droite d'une image calculée à la suivante ; une lampe derrière un feuillage ne clignote donc jamais."""
    F = sorted(int(x[:4]) for x in os.listdir(d) if x[4:] == ".exr" and x[:4].isdigit()); a, b = max([k for k in F if k <= f], default=F[0]), min([k for k in F if k >= f], default=F[-1])
    def une(k):
        q = (nom, d, k, h, w)
        if q not in _vis: L = couche(k, d); o = np.asarray(L["cam"]["matrix"])[:3, 3]; x, y, z = RP.project(np.asarray(p, f4), L["cam"], h, w); dans = (z > 5) & (x >= 0) & (x < w) & (y >= 0) & (y < h); _vis[q] = np.where(dans, visible(np.where(dans, x, 0), np.where(dans, y, 0), np.linalg.norm(p-o, axis=1), np.where(L["rgba"][..., 3] > .5, np.linalg.norm(L["P"]-o, axis=-1), 1e7), tol, r), 1.0)
        return _vis[q]
    return une(a) if a == b else une(a)+(une(b)-une(a))*(f-a)/(b-a)
def pose(L, x, y, c, s):
    """dépose des taches gaussiennes (énergie c, écart type s en pixels)."""
    h, w = L.shape[:2]; R_ = int(math.ceil(3.2*float(np.max(s)))) if len(x) else 0; ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); s = np.broadcast_to(np.asarray(s, f4), x.shape); G = 0; J, I = np.mgrid[-R_:R_+1, -R_:R_+1]; wts = []
    for j, i in zip(J.ravel(), I.ravel()): wts.append(np.exp(-((ix+i-x)**2+(iy+j-y)**2)/(2*s*s)))
    W_ = np.array(wts); W_ /= W_.sum(0)
    for q, (j, i) in enumerate(zip(J.ravel(), I.ravel())):
        a, b = ix+i, iy+j; ok = (a >= 0) & (a < w) & (b >= 0) & (b < h) & (W_[q] > 1e-4); np.add.at(L, (b[ok], a[ok]), W_[q][ok, None]*c[ok])
# ---------------------------------------------------------------- voitures
def trafic(f):
    D = don(); V, C, de = D["voitures"], D["chemins"], D["debuts"]; k = V[:, 0].astype(int); lg = (de[k+1]-de[k]-1)*2.0; s = np.mod(V[:, 1]+V[:, 2]*(f-1)/24, lg); i = np.minimum((s/2).astype(int), (lg/2).astype(int)-1); a = (s/2-i)[:, None]; A, B = C[de[k]+i], C[de[k]+i+1]; p = A*(1-a)+B*a; t = B[:, :2]-A[:, :2]; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-3)[:, None]
    n = np.stack([t[:, 1], -t[:, 0]], -1); p = p.copy(); p[:, :2] += n*V[:, 3:4]; di = t*np.sign(V[:, 2])[:, None]; bord = np.minimum(s, lg-s); return p, di, V[:, 4].astype(int), V[:, 5:8], V[:, 8], V[:, 9], pas_(bord, 0, 14)
FORME = {0: (4.3, 1.75, .95, 1.45, -1.75, .95), 1: (4.6, 1.85, 1.08, 1.78, -2.15, 1.05), 2: (5.1, 1.85, 1.02, 1.75, -.55, 1.35), 3: (5.6, 2.0, 1.2, 2.3, -2.6, 2.0)}
def caisse(img, a_, DM, p, di, mod, col, Ea, cam, h, w, op):
    """voiture dessinée en volume : ombre au sol, caisse, vitres, toit ; suréchantillonnée 4 fois."""
    lg, la, hb, hc, x0, x1 = FORME[mod]; e2 = np.array([-di[1], di[0]]); pt = lambda x, y, z: (*(p[:2]+di*x+e2*y), p[2]+z); X, Y = lg/2, la/2; o = np.asarray(cam["matrix"])[:3, 3]; v = o[:2]-p[:2]; fx, fy = 1 if v@di > 0 else -1, 1 if v@e2 > 0 else -1; am = AMBV; F = []
    F.append(([pt(-X-.35, -Y-.3, .02), pt(X+.35, -Y-.3, .02), pt(X+.35, Y+.3, .02), pt(-X-.35, Y+.3, .02)], np.zeros(3), .72))
    F += [([pt(-X, fy*Y, .22), pt(X, fy*Y, .22), pt(X, fy*Y, hb), pt(-X, fy*Y, hb)], col*(am*.42+Ea*.40), 1), ([pt(fx*X, -Y, .22), pt(fx*X, Y, .22), pt(fx*X, Y, hb), pt(fx*X, -Y, hb)], col*(am*.36+Ea*.34), 1), ([pt(-X, -Y, hb), pt(X, -Y, hb), pt(X, Y, hb), pt(-X, Y, hb)], col*(am+Ea), 1)]
    i = .42; ve = np.array([.055, .070, .10])*.55; b, t = [(x0, -Y+.06), (x1, -Y+.06), (x1, Y-.06), (x0, Y-.06)], [(x0+i, -Y+.22), (x1-i*1.3, -Y+.22), (x1-i*1.3, Y-.22), (x0+i, Y-.22)]; j = 2 if fy > 0 else 0; F.append(([pt(*b[j], hb), pt(*b[(j+1) % 4], hb), pt(*t[(j+1) % 4], hc), pt(*t[j], hc)], ve, 1)); j = 1 if fx > 0 else 3; F.append(([pt(*b[j], hb), pt(*b[(j+1) % 4], hb), pt(*t[(j+1) % 4], hc), pt(*t[j], hc)], ve*1.5, 1)); F.append(([pt(*q, hc) for q in t], col*(am+Ea), 1))
    Q = [RP.project(np.array(q, f4), cam, h, w) for q, _, _ in F]; ax, ay = np.concatenate([q[0] for q in Q]), np.concatenate([q[1] for q in Q]); u0, v0, u1, v1 = int(ax.min())-1, int(ay.min())-1, int(ax.max())+3, int(ay.max())+3
    if u0 < 1 or v0 < 1 or u1 > w-1 or v1 > h-1 or u1-u0 > 260: return
    n = 4; H, W = (v1-v0)*n, (u1-u0)*n; T = np.zeros((H, W, 4), f4)
    for (q, c, a), (x, y, _) in zip(F, Q):
        m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.round(np.stack([(x-u0+.5)*n-.5, (y-v0+.5)*n-.5], -1)*16).astype(np.int32), 255, cv2.LINE_8, 4); k = (m > 0)*np.float32(a); T = T*(1-k[..., None])+np.concatenate([np.broadcast_to(np.asarray(c, f4), (H, W, 3)), np.ones((H, W, 1), f4)], -1)*k[..., None]
    T = cv2.resize(T, (u1-u0, v1-v0), interpolation=cv2.INTER_AREA); s = np.s_[v0:v1, u0:u1]; d = float(np.linalg.norm(p-o)); T *= (DM[s] > d-2.5)[..., None]*op; img[s] = img[s]*(1-T[..., 3:])+T[..., :3]*a_[s][..., None]
# ---------------------------------------------------------------- mer
N, GRAV = 512, 9.81; VENT = math.radians(60)                              # petite brise de terre
def _spectre(L, lmin, lmax, var, seed, houle=None):
    k = 2*math.pi*np.fft.fftfreq(N, L/N); kx, ky = np.meshgrid(k[:N//2+1], k); kx[:, -1] = np.abs(kx[:, -1]); kk = np.hypot(kx, ky); kk[0, 0] = 1; lam = 2*math.pi/kk; a = np.arctan2(kx, ky); r = np.random.default_rng(seed); z = (r.normal(size=kk.shape)+1j*r.normal(size=kk.shape))
    if houle: S = np.exp(-(np.log(lam/houle[0])/.25)**2)*np.exp(-(np.angle(np.exp(1j*(a-houle[1])))/.40)**2)/kk**2
    else: S = (.30+np.cos(a-VENT)**2)/kk**2*pas_(lam, lmin*.85, lmin*1.15)*(1-pas_(lam, lmax*.8, lmax*1.2))                     # même pente par octave
    A = np.sqrt(S)/kk*z; A[0, 0] = 0; w = np.full(kk.shape, 2.0); w[:, 0] = w[:, -1] = 1; v = (np.abs(A)**2*kk**2*w).sum(); A *= math.sqrt(var/v); return A, kx, ky, np.sqrt(GRAV*kk), w
_v = {}
BANDES = np.array([84, 108, 140, 185, 245, 330, 450, 640, 950, 1600, 3200, 8000.0]); SECT = np.radians([-13.0, 0.0, 13.0])
PENTE = dict(houle=.00045, large=.0016, court=.0018, fin=.0012)           # variances de pente : mer d'estuaire presque calme, à l'aube
def vagues(f, w):
    """pentes (vers la caméra, de côté) par bande de distance et par secteur, déjà filtrées à la taille du pixel ; et variance des pentes trop fines pour être vues."""
    if "sp" not in _v: _v["sp"] = [(620.0, [_spectre(620.0, 5.2, 30, PENTE["large"], 3), _spectre(620.0, 0, 0, PENTE["houle"], 4, (38.0, math.radians(215)))]), (118.0, [_spectre(118.0, .80, 5.2, PENTE["court"], 5)])]
    t = f/24.0; out = []; tot = sum(PENTE.values()); zc = K.camera(f)[0][2]
    for D in BANDES:
        a = D/(K.FOC/36*w)*.62; b = a*D/zc; ls = []
        for s in SECT:
            cu = math.radians(K.CAP+180)+s; ux, uy = math.sin(cu), math.cos(cu); cas = []; res = np.zeros(2)
            for L, sp in _v["sp"]:
                S = 0
                for A, kx, ky, om, wt in sp: ku, kv = kx*ux+ky*uy, -kx*uy+ky*ux; F = np.exp(-.5*((ku*b)**2+(kv*a)**2)); p = np.exp(-1j*om*t)*A*F; S = S+np.stack([1j*ku*p, 1j*kv*p]); q = np.abs(A*F)**2*wt; res += [(q*ku**2).sum(), (q*kv**2).sum()]
                cas.append((L, np.pad(np.moveaxis(np.fft.irfft2(S, s=(N, N), norm="forward"), 0, -1).astype(f4), ((0, 2), (0, 2), (0, 0)), "wrap")) if np.abs(S).max() > 1e-7 else None)
            ls.append((cas, np.maximum(np.array([.5, .5])*tot-res, .00035)))
        out.append(ls)
    return out
def bruit2(X, Y, e, seed):
    if ("b", seed) not in _v: r = np.random.default_rng(seed); k = np.hypot(np.fft.fftfreq(256)[:, None], np.fft.rfftfreq(256)[None])*256; g = np.fft.irfft2(np.fft.rfft2(r.normal(size=(256, 256)))*np.where(k > 0, np.maximum(k, 1)**-1.55, 0)*(k < 60), s=(256, 256)); g = (g-g.mean())/g.std(); _v[("b", seed)] = np.pad(g, ((0, 2), (0, 2)), "wrap").astype(f4)
    return cv2.remap(_v[("b", seed)], np.mod(X/e*256, 256).astype(f4), np.mod(Y/e*256, 256).astype(f4), cv2.INTER_LINEAR)
PILE = [(1.2, 1.4), (1.8, 4.0), (2.6, 9.0), (4.0, 20.0), (6.5, 44.0), (10.0, 96.0)]      # flous (largeur, hauteur) du reflet, en pixels pour 1600
def pile(C, ech):
    """image de la ville de plus en plus étirée en hauteur : le reflet y lit la moyenne déjà faite."""
    return [cv2.GaussianBlur(C, (0, 0), max(.5, sx*ech), sigmaY=max(.6, sy*ech), borderType=cv2.BORDER_REPLICATE) for sx, sy in PILE]
def mer(f, cam, R, o, t, eau, C4, bateaux, src, w, pir=None):
    """rayonnement de la mer. C4 : ville éclairée (rvb prémultiplié, couverture) ; bateaux : même chose pour la pirogue, avec sa distance ; src : lampes reflétées (x, y, z, intensité rvb, distance d'où l'eau les voit)."""
    H_, ech = R.shape[0], w/1600; li = np.where(eau.any(1))[0]; y0, y1 = li[0], li[-1]+1; R, t, eau = R[y0:y1], t[y0:y1], eau[y0:y1]; h = y1-y0; t = np.where(eau, t, 3e4).astype(f4); X, Y = o[0]+R[..., 0]*t, o[1]+R[..., 1]*t; dh = np.sqrt(R[..., 0]**2+R[..., 1]**2); r = dh*t; cx, cy = -R[..., 0]/dh, -R[..., 1]/dh; az = np.arctan2(R[..., 0], R[..., 1]); th = np.maximum(np.arctan2(-R[..., 2], dh)-r*2/K.RT, .0012); st, ct = np.sin(th), np.cos(th)
    V = vagues(f, w); lb = np.interp(np.log(r), np.log(BANDES), np.arange(len(BANDES))); sc = np.interp(az-math.radians(K.CAP), SECT, np.arange(len(SECT))); su, sv, vu, vv = (np.zeros((h, w), f4) for _ in range(4))
    for b in range(len(BANDES)):
        kb = np.maximum(0, 1-np.abs(lb-b)); l = np.where((kb*eau).max(1) > 0)[0]
        if not len(l): continue
        for j in range(len(SECT)):
            kj = np.maximum(0, 1-np.abs(sc-j)); q = np.where(kj.max(0) > 0)[0]
            if not len(q): continue
            s = np.s_[l[0]:l[-1]+1, q[0]:q[-1]+1]; kk = (kb*kj)[s].astype(f4); cas, var = V[b][j]; vu[s] += kk*var[0]; vv[s] += kk*var[1]
            for c in cas:
                if c is None: continue
                L, im = c; g = cv2.remap(im, np.mod(X[s]/L*N, N).astype(f4), np.mod(Y[s]/L*N, N).astype(f4), cv2.INTER_LINEAR); su[s] += kk*g[..., 0]; sv[s] += kk*g[..., 1]
    # risées et nappes lisses, étirées par le vent
    a, b = X*math.cos(VENT)-Y*math.sin(VENT), X*math.sin(VENT)+Y*math.cos(VENT); n = .60*bruit2(a+f*.02, b, 900, 7)+.40*bruit2(a*2.2, b*.9+f*.05, 520, 8); m = np.clip(.95+.36*n, .34, 1.7).astype(f4); su *= np.sqrt(m); sv *= np.sqrt(m); vu *= m; vv *= m
    if pir is not None: su, sv, vu = sillage(pir, X, Y, cx, cy, r, th, w, su, sv, vu)
    # reflet de la ville et du ciel : intégrale sur les pentes trop fines pour être vues, chaque nœud lisant une image étirée d'autant
    ga = np.linspace(-.5, .5, 241)*2.2*math.atan(18/K.FOC)+math.radians(K.CAP); D = cv2.GaussianBlur(rivage(o, ga).astype(f4)[None], (0, 0), 1.6)[0]+34; Dm = np.interp(az, ga, D).astype(f4); Rm = np.maximum(Dm-r, 3.0); S, W = np.zeros((h, w, 3), f4), np.zeros((h, w), f4); sg = np.sqrt(vu); pl = pile(C4, ech); pb = [(pile(B, ech)[:5], db, bx) for B, db, bx in bateaux]
    nz = np.array([-2.3, -1.65, -1.05, -.52, 0, .52, 1.05, 1.65, 2.3], f4); pz = np.exp(-.5*nz**2); pz /= pz.sum(); kpx = K.FOC/36*w; et = np.maximum(2*.55*sg*Rm/Dm*kpx*.62, 1.4*ech)/ech; nv = np.interp(np.log(et), np.log([p[1] for p in PILE]), np.arange(len(PILE))).astype(f4); F0 = lambda c: .02+.98*(1-np.minimum(c, 1))**5
    def lire(pil, x, y, nv):
        out = np.zeros((h, w, 4), f4); i0 = np.clip(np.floor(nv).astype(int), 0, len(pil)-1); a = np.clip(nv-i0, 0, 1)
        for i in range(len(pil)):
            k = np.where(i0 == i, 1-a, 0)+np.where((i0 == i-1) | ((i0 == i) & (i == len(pil)-1)), a, 0); l = np.where(k.max(1) > 0)[0]
            if len(l): s = slice(l[0], l[-1]+1); out[s] += cv2.remap(pil[i], x[s], y[s], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)*k[s][..., None].astype(f4)
        return out
    for z, p in zip(nz, pz):
        q = su+z*sg; c = np.maximum(st+q*ct, 0)/np.sqrt(1+q*q); el = th+2*np.arctan(q); g = p*c; ea = np.abs(el); da = 2*(q+st)*sv; s_, c_ = dirs(az+da); zq = Rm*np.tan(ea); Q = np.stack([X+s_*Rm, Y+c_*Rm, zq], -1).astype(f4); x, y, _ = RP.project(Q, cam, H_, w); G = lire(pl, x, np.maximum(y, 0), nv); G *= (1-pas_(-y, 0, 40*ech))[..., None]
        L = G[..., :3]+(1-G[..., 3:])*ciel(az+da, np.maximum(ea, .003), True)
        for pil, db, (bx0, bx1) in pb:                                                              # un bateau se reflète entre lui et nous
            j = np.where((r < db).any(1))[0]
            if not len(j): continue
            s = np.s_[j[0]:h, max(0, bx0):min(w, bx1)]; rb = np.maximum(db-r[s], .5); Qb = np.stack([X[s]+s_[s]*rb, Y[s]+c_[s]*rb, rb*np.tan(ea[s])], -1).astype(f4); xb, yb, _ = RP.project(Qb, cam, H_, w); eb = np.maximum(2*.55*sg[s]*rb/db*kpx*.62, 1.4*ech)/ech; ib = int(np.clip(round(float(np.interp(np.log(np.median(eb)), np.log([p_[1] for p_ in PILE]), np.arange(len(PILE))))), 0, 4)); gb = cv2.remap(pil[ib], xb, np.maximum(yb, 0), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)*(r[s] < db)[..., None]; L[s] = L[s]*(1-gb[..., 3:])+gb[..., :3]
        S += (g*F0(c)*np.where(el < 0, .70, 1))[..., None]*L; W += g
    S = S/np.maximum(W, 1e-6)[..., None]+EAU_FOND
    # reflet de chaque lampe : colonne étirée vers nous, brisée par les vagues visibles (répartition des pentes, faces cachées comprises)
    phi = lambda x: np.exp(-.5*x*x)/2.5066; cdf = lambda x: .5*(1+np.tanh(x*(.8+.055*np.abs(x)))); Wv = np.maximum((st+su)*cdf((st+su)/sg)+sg*phi((st+su)/sg), .004); stot = math.sqrt(sum(PENTE.values())/2)
    for x_, y_, z_, c_, dm in src:
        dx, dy = x_-o[0], y_-o[1]; al = math.atan2(dx, dy); e = np.abs(az-al); M = (e < 7.0*stot*(st+1.6*stot)+.003) & eau; col = np.where(M.any(0))[0]
        if not len(col): continue
        a0, a1 = col[0], col[-1]+1; lg = np.where(M[:, a0:a1].any(1))[0]; s = np.s_[lg[0]:lg[-1]+1, a0:a1]; Lx, Ly, Lz = x_-X[s], y_-Y[s], np.float32(z_); d2 = Lx*Lx+Ly*Ly+Lz*Lz; di = np.sqrt(d2); vx, vy, vz = cx[s]*ct[s], cy[s]*ct[s], st[s]; Hx, Hy, Hz = vx+Lx/di, vy+Ly/di, vz+Lz/di; nn = np.sqrt(Hx*Hx+Hy*Hy+Hz*Hz); ch = (vx*Hx+vy*Hy+vz*Hz)/nn; pu, pv = (Hx*cx[s]+Hy*cy[s])/Hz, (-Hx*cy[s]+Hy*cx[s])/Hz      # pentes à trouver, vers nous et de côté
        eu, ev = (pu-su[s])**2, (pv+sv[s])**2; a, b = vu[s], vv[s]; p = (.82*np.exp(-.5*(eu/a+ev/b))+.18*np.exp(-.5*(eu/a+ev/b)/3.0)/3.0)/np.sqrt(a*b)/(2*math.pi); sl = Lz/di; x1 = sl/stot; g1 = sl/(sl*cdf(x1)+stot*phi(x1)); Hz = Hz/nn
        S[s] += (F0(ch)*p*g1/(4*Wv[s]*Hz**4)/d2*pas_(np.sqrt(Lx*Lx+Ly*Ly), dm*.92, dm*1.10+4)*eau[s])[..., None]*(REFLET*c_)
    return y0, y1, S, r
EAU_FOND, REFLET = np.array([.004, .007, .010], f4), 1.0
# ---------------------------------------------------------------- optique
def disque(r, n=9):
    """ouverture à neuf lames arrondies, bord un peu plus clair."""
    R_ = int(math.ceil(r))+1; y, x = np.mgrid[-R_:R_+1, -R_:R_+1]; a = np.arctan2(y, x)+.2; q = np.hypot(x, y)*(1+.022*(np.cos(n*a)-1)); k = np.clip(r+.5-q, 0, 1)*(1+.35*pas_(q, r*.72, r)); return (k/k.sum()).astype(f4)
def halo(L, w):
    """lumière étalée par l'objectif et l'air humide : somme de gaussiennes, du bord de la lampe jusqu'à un voile large."""
    H, W = L.shape[:2]; k = w/1600; A = np.zeros_like(L)
    for r, a in ((2.2, .050), (5.0, .040), (11, .030), (26, .022), (62, .015), (150, .010)):
        s = max(1, int(r*k/3.5)); q = cv2.resize(L, (max(4, W//s), max(4, H//s)), interpolation=cv2.INTER_AREA) if s > 1 else L; q = cv2.GaussianBlur(q, (0, 0), r*k/s, borderType=cv2.BORDER_CONSTANT); A += a*(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC) if s > 1 else q)
    return np.maximum(A, 0)
# ---------------------------------------------------------------- pirogue à moteur, en contre-jour
def profil():
    """silhouette de profil, étrave vers +x (m) : coque longue et fine, étrave relevée, moteur hors-bord, deux personnes assises, un peu de matériel."""
    x = np.linspace(-5.75, 5.95, 40); u = x/5.85; haut = .47+.12*np.where(u < 0, u*u, 0)+.96*np.maximum(u, 0)**2.7; xb = np.linspace(5.95, 4.55, 9); zb = haut[-1]-(haut[-1]+.12)*np.linspace(0, 1, 9)**.62; coque = np.r_[np.c_[x, haut], np.c_[xb, zb], [(-5.60, -.12)]]
    el = lambda cx, cz, rx, rz, inc=0: np.c_[cx+rx*np.cos(np.linspace(0, 6.2, 18))*math.cos(inc)-rz*np.sin(np.linspace(0, 6.2, 18))*math.sin(inc), cz+rx*np.cos(np.linspace(0, 6.2, 18))*math.sin(inc)+rz*np.sin(np.linspace(0, 6.2, 18))*math.cos(inc)]
    moteur = np.array([(-6.12, .98), (-5.78, 1.04), (-5.66, .90), (-5.70, .66), (-5.80, .60), (-5.84, -.15), (-6.00, -.15), (-6.02, .60), (-6.16, .72)])
    barreur = np.array([(-4.86, .42), (-4.20, .42), (-3.92, .60), (-3.98, .76), (-4.36, .80), (-4.30, 1.04), (-4.36, 1.24), (-4.47, 1.31), (-4.60, 1.30), (-4.74, 1.18), (-4.86, .90), (-4.92, .62)]); bras = np.array([(-4.66, 1.22), (-4.56, 1.14), (-5.02, .86), (-5.56, .92), (-5.56, 1.00), (-5.04, .96)])
    devant = np.array([(.02, .40), (.66, .40), (.98, .66), (.90, .78), (.58, .78), (.56, .98), (.46, 1.12), (.34, 1.18), (.22, 1.14), (.08, .98), (-.02, .70)]); bras2 = np.array([(.40, 1.06), (.50, 1.00), (.86, .78), (.92, .84), (.60, 1.02)])
    charge = np.array([(1.9, .42), (3.5, .50), (3.35, .72), (3.0, .80), (2.6, .74), (2.2, .78), (2.0, .66)]); bidon = np.array([(-2.9, .40), (-2.42, .40), (-2.42, .80), (-2.56, .86), (-2.86, .84)]); mat = np.array([(-5.27, .55), (-5.23, .55), (-5.235, 1.92), (-5.265, 1.92)])
    return [coque, moteur, barreur, bras, el(-4.485, 1.455, .105, .135, -.15), devant, bras2, el(.385, 1.325, .105, .132, -.28), charge, bidon, mat]
PIROGUE = True
def pirogue(f, cam, h, w):
    """couche (rvb prémultiplié, couverture) de la pirogue, sa distance, ses colonnes, son feu."""
    if not PIROGUE: return None
    (x0, y0), cap, v, lg = K.PIROGUE; a = math.radians(cap); u = np.array([math.cos(a), math.sin(a)]); p = np.array([x0, y0])+u*v*(f-1)/24; k = lg/11.7; tg, dz = .010*math.sin(f*.10+.6)+.004*math.sin(f*.23), .035*math.sin(f*.085+1.9); pt = lambda q: np.c_[p+u*(q[:, :1]*k), (q[:, 1]+dz+q[:, 0]*tg)[:, None]]; o = np.asarray(cam["matrix"])[:3, 3]; F = profil(); Q = [RP.project(pt(q).astype(f4), cam, h, w)[:2] for q in F]; ax, ay = np.concatenate([q[0] for q in Q]), np.concatenate([q[1] for q in Q]); u0, v0, u1, v1 = int(ax.min())-3, int(ay.min())-3, int(ax.max())+5, int(ay.max())+5
    if u0 < 0 or v0 < 0 or u1 >= w or v1 >= h: return None
    n = 8; T = np.zeros(((v1-v0)*n, (u1-u0)*n), np.uint8)
    for x, y in Q: cv2.fillPoly(T, [np.round(np.stack([(x-u0+.5)*n-.5, (y-v0+.5)*n-.5], -1)*16).astype(np.int32)], 255, cv2.LINE_8, 4)
    wl = RP.project(np.array([[*p, 0.0]], f4), cam, h, w)[1][0]; T[max(0, int((wl-v0+.5)*n)):] = 0; c = cv2.resize(T, (u1-u0, v1-v0), interpolation=cv2.INTER_AREA).astype(f4)/255; c = cv2.GaussianBlur(c, (0, 0), .45*max(w/1600, .7)); B = np.zeros((h, w, 4), f4); B[v0:v1, u0:u1, 3] = c; B[v0:v1, u0:u1, :3] = c[..., None]*np.array([.030, .042, .072], f4); d = float(np.hypot(*(p-o[:2]))); P3 = pt(np.array([(-5.25, 1.97)]))[0]; fx, fy, _ = q0(P3, cam, h, w); return {"B": B, "d": d, "x": (int(u0-46*w/1600), int(u1+46*w/1600)), "p": p, "u": u, "lg": lg, "P": P3, "feu": (fx, fy, (9.0, 7.4, 5.0))}
def sillage(pir, X, Y, cx, cy, r, th, w, su, sv, vu):
    """vague d'étrave en V et remous derrière l'hélice, à la taille du pixel près."""
    p, u, lg = pir["p"], pir["u"], pir["lg"]; da, db = (X-p[0])*u[0]+(Y-p[1])*u[1], -(X-p[0])*u[1]+(Y-p[1])*u[0]; av = -(da-lg/2); li = np.where(((av > 0) & (av < 95) & (np.abs(db) < 30)).any(1))[0]
    if not len(li): return su, sv, vu
    s = slice(li[0], li[-1]+1); av, db, c, d = av[s], db[s], cx[s], cy[s]; g = np.sign(db); e = np.abs(db)-(.30+.235*np.maximum(av, 0)); pas = r[s]/(K.FOC/36*w)/np.maximum(np.sin(th[s]), .01); la = np.maximum(.75, .95*pas); A = .150*(.75/la)**.75*np.exp(-np.maximum(av, 0)/34)*pas_(av, 0, 3); z = A*(e/la)*np.exp(-(e/la)**2)*2.2+.5*A*((e+2.3*la)/la)*np.exp(-((e+2.3*la)/la)**2)*2.2; nx, ny = -u[1]*g, u[0]*g; su[s] += (z*(nx*c+ny*d)).astype(f4); sv[s] += (z*(-nx*d+ny*c)).astype(f4)
    rm = np.exp(-(db/(.45+.030*np.maximum(av-lg, 0)))**2)*pas_(av-lg, -.5, 2)*np.exp(-np.maximum(av-lg, 0)/38); vu[s] *= (1+1.6*rm).astype(f4); return su, sv, vu
# ---------------------------------------------------------------- cocotiers du front de mer : dessinés à chaque image, nets sur le ciel, souples au vent
_p = []
def _cocotier(i, x, y, H, inc, vers):
    """segments (départ, arrivée, demi-largeurs, abscisses le long de la palme, numéro de palme) d'un cocotier : stipe courbe, palmes à folioles, vieilles palmes pendantes, noix."""
    r = np.random.default_rng(400+7*i); g = don()["moyen"]; z0 = float(g["Z"][int((g["y1"]-y)/g["m"]), int((x-g["x0"])/g["m"])]); v = np.array([math.cos(math.radians(vers)), math.sin(math.radians(vers)), 0.0]); dx = H*math.tan(math.radians(inc)); t = np.linspace(0, 1, 9)
    S_ = np.array([x, y, z0])+v*(dx*t**1.7)[:, None]+np.cross(v, [0, 0, 1])*(.30*np.sin(t*2.6+r.random()*3))[:, None]+np.array([0, 0, 1.0])*(H*t-.8*(1-t))[:, None]; ra = np.interp(t, [0, .06, .2, 1], [.30, .21, .17, .12]); O = [(*S_[k], *S_[k+1], ra[k], ra[k+1], -t[k], -t[k+1], 0) for k in range(8)]; T0 = S_[-1]; un = lambda q: q/max(1e-9, np.linalg.norm(q)); n = int(r.integers(22, 30)); a0 = r.random()*6.28; z = np.array([0, 0, 1.0])
    for k in range(n):
        q = k/(n-1); a = a0+k*2.39996+r.normal(0, .18); el = math.radians(80-112*q**.85+r.normal(0, 8)); bend = math.radians(r.uniform(46, 92))*(1 if q < .85 else .6); Lg = r.uniform(4.0, 5.7)*(.72+.28*min(1, q*3+.25))*(.55+.45*H/15.0); m = 13; tt = np.linspace(0, 1, m); e_ = el-bend*tt**1.35; h = np.array([math.cos(a), math.sin(a), 0.0]); P_ = T0+z*.1+np.r_[np.zeros((1, 3)), np.cumsum((h*np.cos(e_)[:, None]+z*np.sin(e_)[:, None])[:-1]*Lg/(m-1), 0)]; side = np.cross(h, z); tor = r.normal(0, .30)
        O += [(*P_[j], *P_[j+1], .038*(1-tt[j]*.75), .038*(1-tt[j+1]*.75), tt[j], tt[j+1], k+1) for j in range(m-1)]
        for u in np.linspace(.12, .99, 44):
            j = min(int(u*(m-1)), m-2); f_ = u*(m-1)-j; p0 = P_[j]*(1-f_)+P_[j+1]*f_; ax = un(P_[j+1]-P_[j]); ll = .95*math.sin(math.pi*min(1, .14+.80*u))**.7*Lg/4.8
            for sg in (-1, 1):
                if r.random() < (.07 if q < .8 else .32): continue
                d_ = un(side*sg*math.cos(tor)+ax*(.42+.5*u)+z*(-(.50+.60*r.random())+sg*tor*.6)+r.normal(0, .07, 3)); p1 = p0+d_*ll*r.uniform(.80, 1.08)-z*.12*ll; O.append((*p0, *p1, .030, .008, u, u, k+1))
    for b in r.uniform(0, 6.28, int(r.integers(5, 11))): q = T0+np.array([math.cos(b), math.sin(b), 0])*.30-z*(.35+.25*r.random()); O.append((*q, *(q-z*.22), .13, .11, 0, 0, 0))
    return np.array(O, f4), r.uniform(0, 6.28, (n+1, 3)), r.uniform(1.7, 3.1, n+1), T0, z0
def cocotiers(vi, a, f, cam, h, w, on, o, hc):
    """pose les cocotiers sur l'image de la ville (rvb prémultiplié, couverture) ; renvoie leur couverture."""
    if not _p: _p.extend(_cocotier(i, *q) for i, q in enumerate(K.PALMIERS))
    LA = don()["lampes"]; C = np.zeros((h, w), f4); ts = f/24; W_ = np.array([math.sin(VENT), math.cos(VENT), 0]); n = 6; kp = K.FOC/36*w
    for O, ph, om, T0, z0 in _p:
        d = float(np.linalg.norm(T0-o)); fr = O[:, 10].astype(int); raf = 1+.45*math.sin(ts*.9+T0[0]*.02); bat = lambda s: (np.maximum(s, 0)**2*raf)[:, None]*(W_*(.20*np.sin(om[fr]*ts+ph[fr, 0])+.09*np.sin(2.3*om[fr]*ts+ph[fr, 1]))[:, None]+np.array([0, 0, 1.0])*(.13*np.sin(1.1*om[fr]*ts+ph[fr, 2]))[:, None]); tr = W_*(.05*math.sin(1.35*ts+T0[1]*.05)); ha = lambda s: np.where(s < 0, s*s, 1)[:, None]*tr
        A, B = O[:, :3]+bat(O[:, 8])+ha(O[:, 8]), O[:, 3:6]+bat(O[:, 9])+ha(O[:, 9]); xa, ya, za = RP.project(A.astype(f4), cam, h, w); xb, yb, zb = RP.project(B.astype(f4), cam, h, w); u0, v0, u1, v1 = int(min(xa.min(), xb.min()))-3, int(min(ya.min(), yb.min()))-3, int(max(xa.max(), xb.max()))+5, int(max(ya.max(), yb.max()))+5
        if u0 < 0 or v0 < 0 or u1 >= w or v1 >= h: continue
        q = LA[(np.hypot(LA[:, 0]-T0[0], LA[:, 1]-T0[1]) < 48) & (LA[:, 4] < 4)]; oq = on[(np.hypot(LA[:, 0]-T0[0], LA[:, 1]-T0[1]) < 48) & (LA[:, 4] < 4)]; M = (A+B)/2; ch = np.zeros(len(M))
        for l, o_ in zip(q, oq): e = l[:3]-M; d2 = (e*e).sum(1); ch += o_*l[5]/(d2+14)*np.clip(.55+.45*((e[:, :2]*(o[:2]-M[:, :2])).sum(1)/np.sqrt(d2)/d), .1, 1)
        dx, dy = xb-xa, yb-ya; lg = np.maximum(np.hypot(dx, dy), 1e-3); nx, ny = -dy/lg, dx/lg; wa, wb = np.maximum(O[:, 6]*kp/d, .16), np.maximum(O[:, 7]*kp/d, .10); Q = np.stack([np.stack([xa+nx*wa, ya+ny*wa], -1), np.stack([xb+nx*wb, yb+ny*wb], -1), np.stack([xb-nx*wb, yb-ny*wb], -1), np.stack([xa-nx*wa, ya-ny*wa], -1)], 1); Q = np.round(((Q-[u0, v0]+.5)*n-.5)*16).astype(np.int32)
        T = np.zeros(((v1-v0)*n, (u1-u0)*n, 3), np.uint8); g = np.clip(ch*2600, 0, 255).astype(int); cl = np.where(O[:, 6] > .1, 150, 100)
        for k in range(len(Q)): cv2.fillConvexPoly(T, Q[k], (255, int(g[k]), int(cl[k])), cv2.LINE_8, 4)
        T = cv2.resize(T, (u1-u0, v1-v0), interpolation=cv2.INTER_AREA).astype(f4)/255; T = cv2.GaussianBlur(T, (0, 0), .42*max(w/1600, .7)); c = T[..., :1]; s = np.s_[v0:v1, u0:u1]; Tv = float(voile(d)); co = T[..., 2:]*np.array([.020, .030, .046], f4)+T[..., 1:2]*np.array([1.0, .60, .27], f4)*PALME; vi[s] = vi[s]*(1-c)+co*Tv+hc[s]*c*(1-Tv); a[s] = a[s]*(1-c[..., 0])+c[..., 0]; C[s] = np.maximum(C[s], c[..., 0])
    return C
PALME = 1.0
def poteaux(vi, a, f, cam, h, w, I, o, hc, DM):
    """mâts et crosses des lampadaires, dessinés à chaque image : au pixel près de large, ils se perdraient dans le recalage et ne paraîtraient que sur les images calculées."""
    LA = don()["lampes"]; q = LA[LA[:, 4] < 4]; d = np.hypot(q[:, 0]-o[0], q[:, 1]-o[1]); q, d = q[d < 1500], d[d < 1500]; kp = K.FOC/36*w; n = 6; up = np.array([0, 0, 1.0])
    for l, di in sorted(zip(q, d), key=lambda v: -v[1]):
        p = np.array([l[0], l[1], l[3]]); ty = int(l[4]); H = {0: 10.2, 1: 10.2, 2: 8.6, 3: 6.2}[ty]; c, s_ = l[9], l[10]; e = np.array([-s_, c, 0.0]); S_ = [(p-up*.5, p+up*(H-.7), .13, .085)]
        for sg in {0: (-1, 1), 1: (-1, 1), 2: (1,), 3: ()}[ty]: S_ += [(p+up*(H-.75), p+e*sg*1.1+up*(H-.08), .07, .06), (p+e*sg*1.1+up*(H-.08), p+e*sg*2.1+up*(H+.05), .06, .05), (p+e*sg*2.0+up*(H+.06), p+e*sg*2.9+up*(H+.06), .10, .10)]
        if ty == 3: S_ += [(p+up*(H-.7), p+up*(H-.2), .20, .24)]
        xa, ya, za = RP.project(np.array([v[0] for v in S_], f4), cam, h, w); xb, yb, zb = RP.project(np.array([v[1] for v in S_], f4), cam, h, w)
        if za.min() < 5: continue
        u0, v0, u1, v1 = int(min(xa.min(), xb.min()))-3, int(min(ya.min(), yb.min()))-3, int(max(xa.max(), xb.max()))+5, int(max(ya.max(), yb.max()))+5
        if u0 < 1 or v0 < 1 or u1 >= w-1 or v1 >= h-1: continue
        dx, dy = xb-xa, yb-ya; lg = np.maximum(np.hypot(dx, dy), 1e-3); nx, ny = -dy/lg, dx/lg; ra, rb = np.array([v[2] for v in S_])*kp/di, np.array([v[3] for v in S_])*kp/di
        Q = np.stack([np.stack([xa+nx*ra, ya+ny*ra], -1), np.stack([xb+nx*rb, yb+ny*rb], -1), np.stack([xb-nx*rb, yb-ny*rb], -1), np.stack([xa-nx*ra, ya-ny*ra], -1)], 1); Q = np.round(((Q-[u0, v0]+.5)*n-.5)*16).astype(np.int32); T = np.zeros(((v1-v0)*n, (u1-u0)*n), np.uint8)
        for k in range(len(Q)): cv2.fillConvexPoly(T, Q[k], 255, cv2.LINE_AA, 4)
        c_ = cv2.resize(T, (u1-u0, v1-v0), interpolation=cv2.INTER_AREA).astype(f4)/255; s = np.s_[v0:v1, u0:u1]; c_ = (c_*(DM[s] > np.linalg.norm(p-o)-3.0))[..., None]; b = I[int(np.clip(ya[0], 0, h-1)), int(np.clip(xa[0], 0, w-1))]*GL; Tv = float(voile(di))
        vi[s] = vi[s]*(1-c_)+c_*(.42*(AMBV*.42+b*.30)*Tv+hc[s]*(1-Tv)); a[s] = a[s]*(1-c_[..., 0])+c_[..., 0]
# ---------------------------------------------------------------- taille finale, grain d'un pixel
def finale(im, f):
    """image d'affichage portée à 1920 x 804 (même agrandissement que finish.frame_1080), puis grain très fin : un pixel, sans composante large (ni marbrure ni bande dans le ciel)."""
    if im.shape[1] < 1920: im = cv2.resize(im, (1920, 804), interpolation=cv2.INTER_LANCZOS4); im = im+.35*(im-cv2.GaussianBlur(im, (0, 0), 1.1))
    im = np.clip(im, 0, 1).astype(f4); n = np.random.default_rng(7919*f+13).standard_normal((*im.shape[:2], 4), dtype=f4); n -= cv2.GaussianBlur(n, (0, 0), 1.0); n /= n.std(); n = .8*n[..., 3:]+.45*n[..., :3]; y = np.clip(lum(im), 0, 1); return np.clip(im+n*(GRAIN_FIN*(.35+2.2*np.sqrt(y)*(1-y)))[..., None], 0, 1)
# ---------------------------------------------------------------- assemblage
AMBV = np.array([.17, .24, .42], f4); FENETRE = 14.0; EXT = 3400.0        # brume : distance d'extinction (m), au-delà des premiers 430 m
def flou_r(f): return 13.0*max(0.0, 1-(f-1)/7.5)**1.25                  # l'image s'ouvre un peu floue (suite de la fin floue du plan 3), nette à l'image 8 ; rayon en pixels pour 1600 de large
def voile(d): return np.exp(-np.maximum(np.asarray(d, f4)-430, 0)/EXT)
def feux(f):
    """feux rouges des grues (allumés avec leur chantier) et des mâts : position, couleur, intensité, reflet dans l'eau."""
    O = []; rouge = (1.0, .040, .018); bat = lambda ph, T=40.0: .30+.70*pas_(math.sin(2*math.pi*(f/T+ph)), -.25, .45)
    for i, (x, y, z, hh, cap, lf) in enumerate(don()["grues"]): c, s = math.cos(math.radians(cap)), math.sin(math.radians(cap)); b = float(pas_(f, K.F_CHANTIERS[i], K.F_CHANTIERS[i]+2.0))*bat(.30-K.F_CHANTIERS[i]/40.0); O += [((x, y, z+hh+7.6), rouge, 620*b, True), ((x+c*lf, y+s*lf, z+hh+1.2), rouge, 420*b, True), ((x-c*14, y-s*14, z+hh+1.2), rouge, 300*b, False)]
    for i, (x, y, hh) in enumerate(K.MATS): O.append(((x, y, hh+8), rouge, 700*bat(.4+.29*i, 44), False))
    return O
def fini(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; ech = w/1600; D = don(); cam = cam_de(f); A, P = couches(f, d, h, w); a = A[..., 3]; R, o = cam_rays(cam, h, w); az, el = np.arctan2(R[..., 0], R[..., 1]), np.arcsin(R[..., 2]); on = etats(f); LA = D["lampes"]; kpx = K.FOC/36*w
    t, disc = mer_pos(R, o); sk = ciel(az, el); eau = (disc > 0) & (R[..., 2] < 0); bord = float(np.median(np.abs(np.diff(R[..., 2], axis=0)))); hor = np.clip(.5-(R[..., 2]+math.sqrt(4*o[2]/K.RT))/bord, 0, 1); hc = .50*ciel(az, np.full_like(el, .022), True)*np.array([.60, .70, .82], f4)+np.array([.10, .17, .32], f4)      # air à l'horizon : couleur de la brume
    # ville : ciel d'aube + lampes
    dist = np.linalg.norm(P-o, axis=-1); DM = np.where(a > .5, dist, 1e7); nn = A[..., 7:10]/np.maximum(np.linalg.norm(A[..., 7:10], axis=-1, keepdims=True), 1e-3); I = eclaire(P, A[..., 7:10], on)
    for k in np.where((LA[:, 4] == 4) & (LA[:, 11] == -1) & (LA[:, 13] >= 0) & (on > 0))[0]: q = LA[k]; lampe3d(I, P, nn, pas_(P[..., 2]-q[3], 1.5, 5.0), q[:3], q[6:9]*q[5]*on[k]*190, w, h, cam, 70.0)
    vo = trafic(f); q = RP.project(vo[0], cam, h, w); dv = np.linalg.norm(vo[0]-o, axis=1); dans = (q[0] > 2) & (q[0] < w-3) & (q[1] > 2) & (q[1] < h-3) & (q[2] > 5) & (dv < 1500)
    vi = A[..., :3]*VILLE+A[..., 4:7]*I*GL
    for i in np.where(dans)[0][np.argsort(-dv[dans])]: caisse(vi, a, DM, vo[0][i], vo[1][i], vo[2][i], vo[3][i].astype(f4), I[int(q[1][i]), int(q[0][i])]*GL, cam, h, w, float(vo[6][i]))
    fenetres(vi, a, DM, f, cam, h, w, o, d); Tv = voile(dist)[..., None]; vi = vi*Tv+hc*a[..., None]*(1-Tv); a = a.copy(); poteaux(vi, a, f, cam, h, w, I, o, hc, DM); cc = cocotiers(vi, a, f, cam, h, w, on, o, hc)
    # points lumineux : lampes (reflétées une à une) et autres (reflétées avec l'image)
    fx = feux(f); lot = []; m = on > .004; q = LA[m]; ty = q[:, 4]; ta = np.choose(ty.astype(int), [1.0, .85, .42, .42, .30, 3.0, 0, .30]); fl = (ty == 4) & (q[:, 11] == -1); lot.append((q[:, :3], q[:, 6:9]*(np.where(fl, 1.5, ta)*np.maximum(q[:, 5], .05)*on[m])[:, None]*LAMPE, np.where(ty == 7, .8, 2.6), 0, vis_fixe("lampes", LA[:, :3], np.where(LA[:, 4] == 7, .8, 2.6), f, d, h, w)[m]))
    e = vo[6]*(q0(vo[0], cam, h, w)[2] > 5); vc = o-vo[0]; vc /= np.linalg.norm(vc, axis=1)[:, None]; co = (vc[:, :2]*vo[1]).sum(1); n = np.stack([-vo[1][:, 1], vo[1][:, 0]], -1); lgv = np.array([FORME[int(k)][0]/2 for k in vo[2]])
    for sg in (-1, 1):
        av = np.c_[vo[0][:, :2]+vo[1]*lgv[:, None]+n*sg*.66, vo[0][:, 2]+.72]; ar = np.c_[vo[0][:, :2]-vo[1]*lgv[:, None]+n*sg*.70, vo[0][:, 2]+.85]; bl = np.where(vo[4][:, None] > 0, np.array([[1, .88, .70]]), np.array([[.90, .96, 1.0]])); fo = 14+420*np.clip(co, 0, 1)**9+110*np.clip(co, 0, 1)**2
        lot.append((av, bl*(fo*pas_(co, .02, .22)*e*(.6+.8*vo[5]))[:, None], 1.6, 1, None)); lot.append((ar, np.array([[1, .030, .012]])*(26*pas_(-co, .02, .3)*e*(.7+.6*vo[5]))[:, None], 1.6, 1, None))
    vf = vis_fixe("feux", np.array([q[0] for q in fx]), 2.5, f, d, h, w)
    for (p, c, I_, _), v in zip(fx, vf): lot.append((np.array([p]), np.array([c])*I_, 2.5, 0, np.array([v])))
    LP, LB = np.zeros((h, w, 3), f4), np.zeros((h, w, 3), f4)
    for p, c, tol, autre, vx in lot:
        x, y, z = q0(p, cam, h, w); dd = np.linalg.norm(p-o, axis=1); m = (z > 5) & (x > -40) & (x < w+40) & (y > -40) & (y < h+40) & (c.max(1) > 0)
        if not m.any(): continue
        x, y, dd, p, c = x[m], y[m], dd[m], p[m], c[m]; to = np.broadcast_to(tol, m.shape)[m]; dedans = (x >= 0) & (x < w) & (y >= 0) & (y < h); v = np.where(dedans, visible(x, y, dd, DM, to), 1.0) if vx is None else vx[m]; v = pas_(v, .08, .85); en = c*((kpx/dd)**2*v*voile(dd))[:, None]; pose(LB if autre else LP, x, y, en.astype(f4), np.clip(.55+430/dd, .85, 1.35)*max(ech, .62))
    LP *= 1-cc[..., None]; LB *= 1-cc[..., None]
    # mer
    C4 = np.concatenate([vi+LB, a[..., None]], -1).astype(f4); pir = pirogue(f, cam, h, w); ba = [] if pir is None else [(pir["B"], pir["d"], pir["x"])]
    src = []; inten = LA[:, 5]*np.choose(LA[:, 4].astype(int), [1.0, .85, .42, .42, .30, 3.0, 0, .30])*on*LAMPE; inten = np.where((LA[:, 4] == 4) & (LA[:, 11] == -1), LA[:, 5]*on*1.5*LAMPE, inten)
    for k in np.where((D["reflets"] < 1500) & (inten > .004*LAMPE))[0]: src.append((*LA[k, :3], inten[k]*LA[k, 6:9].astype(f4), D["reflets"][k]))
    for p, c, I_, refl in fx:
        if refl and I_ > 0: src.append((*p, (np.array(c)*I_).astype(f4), 0.0))
    if pir is not None: src.append((*pir["P"], np.array(pir["feu"][2], f4), 0.0))
    y0, y1, S, rm = mer(f, cam, R, o, t, eau, C4, ba, src, w, pir); ea = np.zeros((h, w, 3), f4); Tm = voile(rm)[..., None]; ea[y0:y1] = S*Tm+hc[y0:y1]*(1-Tm); fd = sk*(1-hor[..., None])+ea*hor[..., None]; img = vi+(1-a[..., None])*fd; L = LP+LB
    if pir is not None: L *= 1-pir["B"][..., 3:]; img = img*(1-pir["B"][..., 3:])+pir["B"][..., :3]; pose(L, *(np.array([v], f4) for v in pir["feu"][:2]), np.array([pir["feu"][2]], f4)*(kpx/pir["d"])**2, max(1.0*ech, .7))
    r = flou_r(f)*ech
    if r > .4:                                                             # mise au point : les points deviennent des disques
        g = 1+2.0*min(1, r/ech/10); ke = disque(r); img = cv2.filter2D(img+L*g, -1, ke, borderType=cv2.BORDER_REPLICATE); L = cv2.filter2D(L, -1, ke, borderType=cv2.BORDER_CONSTANT)*.25
    img = img+L+halo(L, w)+.03*halo(np.minimum(img, 12), w)
    img = aberration(vignette(img, .26), .5*ech); return finale(to_display(img, exposure=EXPO), f)
LAMPE = 900.0
def q0(p, cam, h, w): return RP.project(np.atleast_2d(np.asarray(p, f4)), cam, h, w) if np.ndim(p) > 1 else tuple(v[0] for v in RP.project(np.atleast_2d(np.asarray(p, f4)), cam, h, w))
def vitrage(i):
    """intérieur d'une fenêtre éclairée, propre à chacune : plafond plus clair, meneau, rideau à moitié tiré, meubles sombres en bas."""
    if ("v", i % 97) not in _c:
        r = np.random.default_rng(900+i % 97); y, x = np.mgrid[0:64, 0:64].astype(f4)/64; g = .62+.75*np.exp(-(((x-r.uniform(.2, .8))/.55)**2+((y-r.uniform(.05, .3))/.45)**2)); c = np.stack([g, g*.97, g*.93], -1); k = r.random()
        if k < .62: m = (x < r.uniform(.22, .62)) if r.random() < .5 else (x > r.uniform(.38, .78)); c = np.where(m[..., None], c*np.array([.62, .50, .36], f4)*r.uniform(.5, 1.0)*(.85+.15*np.sin(x*70))[..., None], c)
        elif k < .74: c = c*np.array([.55, .50, .42], f4)
        b = r.uniform(.06, .34); m = y > 1-b*(1+.5*np.sign(np.sin(x*r.uniform(5, 14)+r.random()*6))); c = np.where(m[..., None], c*.38, c); me = np.abs(x-r.choice([.5, .33, .67]))
        c = c*np.where(me < .035, .18, 1)[..., None]; _c[("v", i % 97)] = c.astype(f4)
    return _c[("v", i % 97)]
def fenetres(img, a_, DM, f, cam, h, w, o, d):
    """vitrages éclairés : parallélogrammes lissés pour les plus proches, taches de deux pixels pour les autres."""
    F = don()["fenetres"]; nt = np.stack([-F[:, 4], F[:, 3]], -1); VF = vis_fixe("fenetres", F[:, :3]+np.c_[F[:, 3:5]*.05+nt*F[:, 5:6]/2, F[:, 6]/2], 2.0, f, d, h, w, 1); on = np.where(F[:, 11] < 0, 1, pas_(f-F[:, 11], 0, 1.6)).astype(f4); num = np.where(on > 0)[0]; F, on = F[on > 0], on[on > 0]; n = F[:, 3:5]; t = np.stack([-n[:, 1], n[:, 0]], -1); p0 = F[:, :3]+np.c_[n*.05, np.zeros(len(F))]; e1, e2 = np.c_[t*F[:, 5:6], np.zeros(len(F))], np.c_[np.zeros((len(F), 2)), F[:, 6]]; ce = p0+(e1+e2)/2; v = o-ce; dd = np.linalg.norm(v, axis=1); co = (v[:, :2]*n).sum(1)/dd; x, y, z = q0(ce, cam, h, w); k = K.FOC/36*w; ok = (z > 5) & (x > 4) & (x < w-5) & (y > 4) & (y < h-5) & (co > .03); L = np.zeros_like(img)
    lar, hau = F[:, 5]*np.abs(co)/dd*k, F[:, 6]/dd*k; col = F[:, 8:11]*(F[:, 7]*on)[:, None]*FENETRE; gros = ok & (hau > 2.0) & (lar > 2.0); pet = ok & ~gros; ip = np.where(pet)[0]
    if len(ip): vi = pas_(VF[num[ip]], .1, .9); pose(L, x[ip], y[ip], (col[ip]*(np.maximum(lar[ip]*hau[ip], .35)*vi)[:, None]).astype(f4), np.float32(.80*max(w/1600, .7)))
    for i in np.where(gros)[0]:
        q = np.array([p0[i], p0[i]+e1[i], p0[i]+e1[i]+e2[i], p0[i]+e2[i]]); u, v_, _ = q0(q, cam, h, w); u0, v0, u1, v1 = int(u.min())-1, int(v_.min())-1, int(u.max())+3, int(v_.max())+3
        if u0 < 0 or v0 < 0 or u1 > w or v1 > h: continue
        c4 = np.float32(np.stack([(u-u0+.5)*6-.5, (v_-v0+.5)*6-.5], -1)); m = cv2.warpPerspective(vitrage(int(num[i])), cv2.getPerspectiveTransform(np.float32([(-.5, 63.5), (63.5, 63.5), (63.5, -.5), (-.5, -.5)]), c4), ((u1-u0)*6, (v1-v0)*6), flags=cv2.INTER_LINEAR); m = cv2.resize(m, (u1-u0, v1-v0), interpolation=cv2.INTER_AREA); s = np.s_[v0:v1, u0:u1]; L[s] += m*((DM[s] > dd[i]-2.0)*(DM[s] < dd[i]+6))[..., None]*col[i].astype(f4)
    img += L
