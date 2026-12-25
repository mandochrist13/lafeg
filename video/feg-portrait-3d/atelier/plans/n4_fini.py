"""Finition du plan n4 : ciel recalculé sans bruit, disque du soleil derrière le feuillage, brume du matin, vapeur qui monte de l'enrobé et de l'eau du cylindre (marche de rayons, ombre du compacteur),
air chaud qui ondule au ras du tapis, halo, étalonnage, noir final."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n4_commun as K, reproj as RP
f4 = np.float32; LUM = np.array([.2126, .7152, .0722], f4); e_ = lambda k, d: float(os.environ.get(k, d)); GRAIN = e_("GRAIN4", .010); A_ = lambda *v: np.array(v, f4)
CIEL = os.path.join(HERE, "../lib/hdri/qwantani_morning_puresky/qwantani_morning_puresky_4k.hdr"); S_ = np.asarray(K.SOLEIL, f4)
def pas(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def rot_ciel():
    """monde → HDRI : même rotation que dans n4.py (le soleil du HDRI est ramené à la hauteur voulue)"""
    s = K.SOLEIL; k = np.cross(s, [0, 0, 1.]); k /= np.linalg.norm(k); a = math.radians(20.17)-K.EL; X = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R1 = np.eye(3)+math.sin(a)*X+(1-math.cos(a))*X@X; b = math.radians(-36.08)-math.atan2(s[1], s[0]); return np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1.]])@R1
def ciel(cam, h, w):
    M = np.asarray(cam["matrix"], float).copy(); M[:3, :3] = rot_ciel()@M[:3, :3]; return np.minimum(RP.sky({**cam, "matrix": M.tolist()}, h, w, CIEL), A_(7, 6.4, 5.6))
def ombre(P, f):
    """1 en plein soleil, 0 dans l'ombre du compacteur (quatre boîtes)"""
    ya = K.y_axe(f); v = np.ones(P.shape[:-1], bool)
    for x0, x1, y0, y1, z0, z1 in ((-1.10, 1.10, -.62, .62, .05, 1.32), (-1.22, 1.22, -.25, .95, 1.30, 2.11), (-1.1, 1.1, .6, 4.1, .30, 2.05), (-.85, .85, .95, 2.8, 2.0, 3.1)):
        lo, hi = np.zeros(P.shape[:-1], f4), np.full(P.shape[:-1], 1e6, f4)
        for k, (a, b) in enumerate(((x0+K.X0, x1+K.X0), (y0+ya, y1+ya), (z0, z1))): t0, t1 = (a-P[..., k])/S_[k], (b-P[..., k])/S_[k]; lo, hi = np.maximum(lo, np.minimum(t0, t1)), np.minimum(hi, np.maximum(t0, t1))
        v &= lo >= hi
    return v.astype(f4)
_carte = {}
def feuillage(P):
    """part de soleil qui passe entre les arbres (carte de profondeur vue du soleil, calculée une fois par n4.py → lib/n4/soleil)"""
    if not os.path.exists(os.path.join(HERE, "../lib/n4/soleil.exr.json")) and not os.path.exists(os.path.join(HERE, "../lib/n4/soleil.json")): return np.ones(P.shape[:-1], f4)
    if not _carte:
        p = os.path.join(HERE, "../lib/n4/soleil"); d = read_exr(p+".exr")["depth"]; _carte.update(d=d, m=np.array(json.load(open(p+".json"))["matrix"], f4))
    m, D = _carte["m"], _carte["d"]; n = D.shape[0]; q = P@m[:3, :3].T+m[:3, 3]; u, v = q[..., 0]*n, q[..., 1]*n; i, j = np.clip(u.astype(np.int32), 0, n-1), np.clip(v.astype(np.int32), 0, n-1); return np.where((u >= 0) & (u < n) & (v >= 0) & (v < n), (q[..., 2] <= D[j, i]+.25).astype(f4), 1.)
def lire3(vol, p):
    """lecture trilinéaire d'un volume périodique"""
    n = vol.shape[0]; i = np.floor(p).astype(np.int32); u = (p-i).astype(f4); u = u*u*(3-2*u); i %= n; j = (i+1) % n; a, b, c = u[..., 0], u[..., 1], u[..., 2]; g = lambda x, y, z: vol[x[..., 0], y[..., 1], z[..., 2]]
    return ((g(i, i, i)*(1-a)+g(j, i, i)*a)*(1-b)+(g(i, j, i)*(1-a)+g(j, j, i)*a)*b)*(1-c)+((g(i, i, j)*(1-a)+g(j, i, j)*a)*(1-b)+(g(i, j, j)*(1-a)+g(j, j, j)*a)*b)*c
def brume(dist, cam, f, dens=.0034, haut=15., pas_=40, loin=230.):
    """brume du matin : (transmission, lumière) jusqu'à la distance donnée ; le soleil n'y entre que par les trouées du feuillage et hors de l'ombre du compacteur"""
    H, W = dist.shape; h, w = H//2, W//2; R, o = cam_rays(cam, h, w); o = o.astype(f4); D = cv2.resize(np.minimum(dist, loin), (w, h), interpolation=cv2.INTER_NEAREST); jit = np.random.default_rng(900+f).random((h, w), f4); T, L = np.ones((h, w), f4), np.zeros((h, w, 3), f4); mu = (R@S_).clip(-1, 1); g = .70; ph = (1-g*g)/np.power(1+g*g-2*g*mu, 1.5); V = noise3(1); amb, sol = A_(.33, .365, .42), A_(.62, .455, .285)
    for i in range(pas_):
        a, b = (i/pas_)**1.9, ((i+1)/pas_)**1.9; s = D*(a+(b-a)*jit); ds = D*(b-a); q = o+R*s[..., None]; n = lire3(V, (q+A_(.6, 0, 0)*K.seconde(f))*A_(1, 1, 2)/5.5*3); rho = dens*np.exp(-np.maximum(q[..., 2], 0)/haut)*(.45+1.1*n); tr = np.exp(-rho*ds); vis = feuillage(q)*(ombre(q, f) if D.min() >= 0 and a*D.max() < 12 else 1.); L += (T*(1-tr))[..., None]*(amb+sol*(ph*vis)[..., None]); T = T*tr
    ld = np.log1p(D); bo = lambda x: cv2.copyMakeBorder(x, 8, 8, 8, 8, cv2.BORDER_REPLICATE); L = joint_blur(bo(L), bo(ld), 6, .08)[8:-8, 8:-8]; T = joint_blur(bo(T)[..., None], bo(ld), 6, .08)[8:-8, 8:-8, 0]; gh = np.log1p(np.minimum(dist, loin)).astype(f4); return joint_up(T[..., None], ld, gh), joint_up(L, ld, gh)
def cercle(dobj, f, w):
    """un quart du diamètre du cercle de flou, en pixels : rien de plus fin n'existe dans l'image à cet endroit"""
    s_ = K.point(f); d = cv2.medianBlur(dobj, 5); c = (K.FOCALE/1000)**2/K.diaphragme(f)*np.abs(d-s_)/np.maximum(d*s_, 1e-4)/.036*w; return cv2.GaussianBlur(np.clip(.27*c, 0, 7.5*w/1600).astype(f4), (0, 0), 1.5)
def guide(A, rgb, n, zone, eps=2e-6):
    """la couleur est débruitée ; la couverture et la distance ne le sont pas : on les recale localement sur la couleur (filtre guidé à trois canaux), seulement dans les contours, sinon ils se couvrent de points"""
    A = np.atleast_3d(A).astype(f4); b = lambda x: cv2.boxFilter(x, -1, (2*n+1, 2*n+1), borderType=cv2.BORDER_REFLECT); I = np.minimum(rgb, 1.5).astype(np.float64); C = A.shape[2]; el = lambda z, m: cv2.dilate(z.astype(np.uint8), np.ones((2*m+1, 2*m+1), np.uint8)) > 0; zone = el(zone, 1); g = el(zone, n)
    mI, mA = b(I), np.atleast_3d(b(A.astype(np.float64))); cov = np.stack([np.stack([b(I[..., i]*A[..., c])-mI[..., i]*mA[..., c] for c in range(C)], -1)[g] for i in range(3)], -2); V = np.zeros((int(g.sum()), 3, 3))
    for i in range(3):
        for q in range(i, 3): V[:, i, q] = V[:, q, i] = (b(I[..., i]*I[..., q])-mI[..., i]*mI[..., q])[g]
    k_ = np.linalg.solve(V+np.eye(3)*eps, cov); out = A.copy()
    for c in range(C):
        k = np.zeros(I.shape); k[g] = k_[..., c]; o = mA[..., c]-(k*mI).sum(-1); q = (b(k)*I).sum(-1)+b(o); lo, hi = cv2.erode(A[..., c], np.ones((2*n+1,)*2)), cv2.dilate(A[..., c], np.ones((2*n+1,)*2)); out[..., c] = np.where(zone, np.clip(q, lo, hi), A[..., c])
    return out.astype(f4)
def lisse(a, v):
    """flou gaussien d'écart type v, variable d'un point à l'autre. Sert à débruiter couverture et brume là où l'image est floue (le débruiteur de Cycles ne traite que la couleur)"""
    w = a.shape[1]; v = v if a.ndim == 2 else v[..., None]; q, o = a.copy(), 0.
    for n in (.6, 1.1, 1.9, 3.2, 5.2, 8.):
        n = n*w/1600; g = cv2.GaussianBlur(a, (0, 0), max(n, .3)); g = g if g.ndim == a.ndim else g[..., None]; k = np.clip((v-o)/(n-o), 0, 1); q = q*(1-k)+g*k; o = n
    return q
def lire3(vol, p):
    """lecture trilinéaire d'un volume périodique"""
    n = vol.shape[0]; i = np.floor(p).astype(np.int32); u = (p-i).astype(f4); u = u*u*(3-2*u); i %= n; j = (i+1) % n; a, b, c = u[..., 0], u[..., 1], u[..., 2]; g = lambda x, y, z: vol[x[..., 0], y[..., 1], z[..., 2]]
    return ((g(i, i, i)*(1-a)+g(j, i, i)*a)*(1-b)+(g(i, j, i)*(1-a)+g(j, j, i)*a)*b)*(1-c)+((g(i, i, j)*(1-a)+g(j, i, j)*a)*(1-b)+(g(i, j, j)*(1-a)+g(j, j, j)*a)*b)*c
def brume(dist, cam, f, dens=.0034, haut=15., pas_=40, loin=230.):
    """brume du matin : (transmission, lumière) jusqu'à la distance donnée ; le soleil n'y entre que par les trouées du feuillage et hors de l'ombre du compacteur"""
    H, W = dist.shape; h, w = H//2, W//2; R, o = cam_rays(cam, h, w); o = o.astype(f4); D = cv2.resize(np.minimum(dist, loin), (w, h), interpolation=cv2.INTER_NEAREST); jit = np.random.default_rng(900+f).random((h, w), f4); T, L = np.ones((h, w), f4), np.zeros((h, w, 3), f4); mu = (R@S_).clip(-1, 1); g = .70; ph = (1-g*g)/np.power(1+g*g-2*g*mu, 1.5); V = noise3(1); amb, sol = A_(.33, .365, .42), A_(.62, .455, .285)
    for i in range(pas_):
        a, b = (i/pas_)**1.9, ((i+1)/pas_)**1.9; s = D*(a+(b-a)*jit); ds = D*(b-a); q = o+R*s[..., None]; n = lire3(V, (q+A_(.6, 0, 0)*K.seconde(f))*A_(1, 1, 2)/5.5*3); rho = dens*np.exp(-np.maximum(q[..., 2], 0)/haut)*(.45+1.1*n); tr = np.exp(-rho*ds); vis = feuillage(q)*(ombre(q, f) if D.min() >= 0 and a*D.max() < 12 else 1.); L += (T*(1-tr))[..., None]*(amb+sol*(ph*vis)[..., None]); T = T*tr
    ld = np.log1p(D); bo = lambda x: cv2.copyMakeBorder(x, 8, 8, 8, 8, cv2.BORDER_REPLICATE); L = joint_blur(bo(L), bo(ld), 6, .08)[8:-8, 8:-8]; T = joint_blur(bo(T)[..., None], bo(ld), 6, .08)[8:-8, 8:-8, 0]; gh = np.log1p(np.minimum(dist, loin)).astype(f4); return joint_up(T[..., None], ld, gh), joint_up(L, ld, gh)
def couverture(E, dobj, f):
    """couverture (alpha) débruitée : le débruiteur de Cycles ne traite que la couleur. Rien de plus fin que le cercle de flou n'existe dans l'image : on lisse donc à un quart de son diamètre, connu en chaque point"""
    a = np.clip(E["alpha"], 0, 1).astype(f4); w = a.shape[1]; s_ = K.point(f); c = (K.FOCALE/1000)**2/K.diaphragme(f)*np.abs(dobj-s_)/np.maximum(dobj*s_, 1e-4)/.036*w; v = np.clip(.27*c, 0, 7.5*w/1600).astype(f4); v = cv2.GaussianBlur(v, (0, 0), 1.5)
    q, o = a.copy(), 0.
    for n in (.6, 1.1, 1.9, 3.2, 5.2, 8.):
        n = n*w/1600*1.; g = cv2.GaussianBlur(a, (0, 0), max(n, .3)); k = np.clip((v-o)/(n-o), 0, 1); q = q*(1-k)+g*k; o = n
    return q
_rg = np.random.default_rng(404); N_T, N_C = 34, 17
TAPIS = np.c_[_rg.uniform(-1.0, 1.25, N_T), -.35+4.6*_rg.random(N_T)**1.25, _rg.uniform(.26, .55, N_T), _rg.uniform(.22, .55, N_T), _rg.uniform(.25, 1., N_T), _rg.random((N_T, 3))*50]      # x, y, largeur, hauteur, densité, décalages
CONT = np.c_[np.linspace(-1.10, 1.05, N_C)+_rg.normal(0, .05, N_C), _rg.uniform(-.38, -.16, N_C), _rg.uniform(.34, .60, N_C), _rg.uniform(.35, .80, N_C), _rg.uniform(.30, 1., N_C), _rg.random((N_C, 3))*50]        # le long du contact, liées au compacteur
SIM = np.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib/n4/vapeur.npy"), mmap_mode="r")                   # plans/n4_vapeur.py : [fumée, image, z, x], case de 6,25 mm
_rv = np.random.default_rng(12)
#        y        fumée  décalage x           sens                 avance dans le temps     échelle   densité
NAPPES = [(y, int(_rv.integers(0, 3)), _rv.uniform(0, 3.2), _rv.choice([-1, 1]), int(_rv.integers(0, 6)), _rv.uniform(*e), d) for y, e, d in ((-.62, (.55, .65), .55), (-.30, (.55, .7), .6), (.02, (.6, .75), .8), (.32, (.6, .8), .8), (.62, (.65, .85), .9), (.92, (.7, .9), 1.), (1.25, (.75, .95), 1.), (1.6, (.8, 1.), 1.), (2.0, (.9, 1.1), 1.), (2.45, (.9, 1.1), 1.), (3.0, (1., 1.2), 1.))]
PIED = [(y, 3 if k % 2 else 1, _rv.uniform(0, 3.2), _rv.choice([-1, 1]), int(_rv.integers(0, 6)), e, d) for k, (y, e, d) in enumerate(((-.16, .55, 1.2), (-.22, .50, 1.1), (-.30, .62, 1.), (-.40, .75, .8)))]          # au pied du cylindre, avancent avec lui
def vapeur(r, dist, cam, f, force=1.):
    """vapeur : nappes verticales de vrai fluide (2,5 D) posées dans le décor à plusieurs profondeurs, éclairées à contre-jour, éteintes dans l'ombre du compacteur, floues selon la mise au point"""
    H, W = r.shape[:2]; e = 2 if W > 700 else 1; h, w = H//e, W//e; R, o = cam_rays(cam, h, w); o = o.astype(f4); D = cv2.resize(dist, (w, h), interpolation=cv2.INTER_AREA); t = K.seconde(f); ya = K.y_axe(f)
    mu = (R@S_).clip(-1, 1); g = .60; ph = np.minimum((1-g*g)/np.power(1+g*g-2*g*mu, 1.5), 4.2); T = np.ones((h, w), f4); L = np.zeros((h, w, 3), f4); nf = K.point(f)
    P = sorted([(y-o[1], y, 0, *q) for y, *q in NAPPES]+[(y+ya-o[1], y+ya, 1, *q) for y, *q in PIED])
    for dy, y, pied, k, dx, sens, dt, ech, dens in P:                                      # d'avant en arrière
        m = float(pas(dy, .16, .60))*dens
        if dy < .16 or (not pied and y > ya+.1): continue
        s = dy/np.maximum(R[..., 1], 1e-3); X, Z = o[0]+R[..., 0]*s, o[2]+R[..., 2]*s; ou = np.nonzero(((Z > -.01) & (Z < 1.24*ech)).any(1))[0]
        if not len(ou): continue
        c = np.s_[ou[0]:ou[-1]+1]; X, Z = X[c], Z[c]; ca = max(1., .00625*ech*w/(dy*36/K.FOCALE)); n = min(int(f)-1+dt, SIM.shape[1]-1); a = 0.
        for q in (0, 1): j_ = (k+q) % 4 if not pied else k; img = (.6*SIM[j_, max(n-2*q, 0)].astype(f4)+.4*SIM[j_, max(n-2*q-1, 0)])/255; img = np.concatenate([img, img[:, :8]], 1); a = a+.5*cv2.remap(img, (((X-K.X0)*(sens if q == 0 else -sens)/ech+dx+1.13*q)/.00625 % 512).astype(f4), (Z/ech/.00625-.5).astype(f4), cv2.INTER_LINEAR, borderValue=0)
        a = a*pas(X, -2.3, -1.2)*(1-pas(X, 1.15, 1.45))*(.25+.75*pas(Z, .0, .09)); fl = .27*(K.FOCALE/1000)**2/K.diaphragme(f)*abs(dy-nf)/(dy*nf)/.036*w; a = cv2.GaussianBlur(a.astype(f4), (0, 0), min(max(fl, .5), 16))
        al = 1-np.exp(-force*e_("DENS", .25)*(1.25 if pied else 1.)*m*a); al = al*cv2.GaussianBlur(np.clip((D[c]-s[c])/.22+.4, 0, 1).astype(f4), (0, 0), 1.1*w/800+.25); q3 = np.stack([X, np.full_like(X, y), Z], -1); vis = sum(ombre(q3+A_(i*.10, j*.10, i*.05), f)*feuillage(q3+A_(i*.10, j*.10, 0)) for i, j in ((-1.3, -1), (1, -.5), (-.6, .5), (1.6, 1), (.2, 0)))/5; vis = cv2.GaussianBlur(vis, (0, 0), 7*w/800)
        co = A_(.50, .55, .62)*e_("VAMB", .50)+A_(1., .84, .63)*(ph[c]*vis*e_("VSOL", .55))[..., None]; L[c] += (T[c]*al)[..., None]*co; T[c] *= 1-al
    L, T = (cv2.GaussianBlur(q, (0, 0), .6*w/800+.2) for q in (L, T)); up = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC) if e > 1 else q; return r*up(T)[..., None]+up(L)
def ondule(r, dist, cam, f):
    """air chaud : l'arrière-plan vu au ras du tapis ondule de un à deux pixels"""
    H, W = r.shape[:2]; k = W/1600; R, o = cam_rays(cam, H, W); el = np.degrees(np.arcsin(R[..., 2])); t = K.seconde(f); g = np.random.default_rng(77).normal(size=(2, 256, 256)).astype(f4); g = np.stack([cv2.GaussianBlur(np.tile(q, (3, 3)), (0, 0), 2.6)[256:512, 256:512] for q in g]); g /= g.std(); y, x = np.mgrid[0:H, 0:W].astype(f4)
    def b(q, sx, sy, v): return cv2.remap(np.tile(q, (2, 2)), ((x/k/sx) % 256).astype(f4), ((y/k/sy+v*t) % 256).astype(f4), cv2.INTER_LINEAR)
    m = cv2.GaussianBlur((pas(dist, 5, 16)*np.exp(-np.maximum(el, 0)/5.5)*pas(el, -4, -.5)).astype(f4), (0, 0), 3*k)*1.5*k; return cv2.remap(r, x+m*b(g[0], 2.4, 1.1, 34.), y+m*.8*b(g[1], 2.1, 1.0, 41.), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def fini(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; k = w/1600; t = K.seconde(f); Pf, _ = RP.fill_pos(E, cam); df = np.linalg.norm(Pf-np.asarray(cam["matrix"], f4)[:3, 3], axis=-1).astype(f4); v_ = cercle(df, f, w); al = np.clip(E["alpha"], 0, 1).astype(f4); al = guide(al, E["rgb"], max(1, round(2*k)), (al > .004) & (al < .996))[..., 0]; al = lisse(al, v_*.6); ouv = 1-al
    P, _ = RP.clean_pos(E, cam); R, o = cam_rays(cam, h, w); dist = np.linalg.norm(P-o, axis=-1).astype(f4); hit = al > .5; mu = (R@S_).clip(-1, 1); th = np.degrees(np.arccos(mu))
    fond = ciel(cam, h, w)*A_(1.06, 1., .92)*e_("CIEL4", 1.)+A_(1, .80, .52)*(230*np.exp(-(th/.40)**4)+2.2*np.exp(-th/2.4)+.30*np.exp(-th/8.))[..., None]      # ciel, disque, couronne
    # le ciel et les objets sont voilés séparément, puis assemblés : le bord des objets garde sa part de ciel
    b_ = e_("BRU", .0034); T1, L1 = brume(df, cam, f, b_); B1 = np.concatenate([np.atleast_3d(T1), L1], -1).astype(f4); y_ = L1@LUM; n_ = np.ones((3, 3), np.uint8); B1 = guide(B1, E["rgb"], max(2, round(4*k)), cv2.dilate(y_.astype(f4), n_)-cv2.erode(y_.astype(f4), n_) > .10*y_+.004); B1 = lisse(B1, np.maximum(v_*.7, .7)); T1, L1 = B1[..., :1], B1[..., 1:]; T2, L2 = brume(np.full_like(df, 1e4), cam, f, b_); r = E["rgb"]*T1+al[..., None]*L1+ouv[..., None]*(fond*T2+L2); r = ondule(r, cv2.medianBlur(dist, 5), cam, f)
    r = vapeur(r, cv2.medianBlur(np.where(hit, dist, 99.).astype(f4), 5), cam, f, e_("VAP", 1.))
    M = np.asarray(cam["matrix"], f4); v = M[:3, :3].T@S_; sx, sy = .5-v[0]/v[2]*cam["fx"], .5+v[1]/v[2]*cam["fx"]*w/h; lum = np.minimum(r, 6.)*(ouv*np.exp(-(th/13.)**2))[..., None]; r = shafts(r, np.repeat((lum@LUM)[..., None], 3, 2), (sx, sy), e_("RAY", .20), .62, 48, (1, .82, .58)) if .02 > -v[2] or True else r
    r = bloom(r, .085, (3, 10, 32, 110), 80.); r = aberration(vignette(r, .26), .5);
    u = np.clip((np.log2(np.maximum(r@LUM, 1e-5))-np.log2(.18))/3+.5, 0, 1)[..., None]; r = r*((1-u)*A_(.93, 1., 1.10)+u*A_(1.07, 1., .90))
    im = to_display(r*(1-pas(f, 71., 75.2)), "AgX - Medium High Contrast", exposure=e_("EXPO", 1.0)+e_("EXPF", 1.1)*float(pas(t, 1.85, 2.5))); g = (im@LUM)[..., None]; im = (g+(im-g)*1.10).clip(0, 1); im = im-.45*np.maximum(im-.83, 0); return im*(1 if f < 75 else 0)      # blancs retenus
