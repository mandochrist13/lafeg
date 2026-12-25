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
def vapeur(r, dist, cam, f, force=1.):
    """volutes de vapeur : nappes verticales posées dans le décor (2,5 D), dessinées par un bruit replié et tordu qui monte et se défait ; éclairées par le soleil à contre-jour, éteintes dans l'ombre du compacteur"""
    H, W = r.shape[:2]; e = 2 if W > 700 else 1; h, w = H//e, W//e; R, o = cam_rays(cam, h, w); o = o.astype(f4); D = cv2.resize(dist, (w, h), interpolation=cv2.INTER_AREA); t = K.seconde(f); V1, V2 = noise3(41), noise3(42); ya = K.y_axe(f); M = np.asarray(cam["matrix"], f4); av = -M[:3, 2]
    mu = (R@S_).clip(-1, 1); g = .62; ph = np.minimum((1-g*g)/np.power(1+g*g-2*g*mu, 1.5), 4.6); T = np.ones((h, w), f4); L = np.zeros((h, w, 3), f4)
    P = [(x+.10*t, y-.05*t, b, c, d*.28, q) for x, y, b, c, d, *q in TAPIS]+[(x+K.X0, y+ya, b, c, d*.42, q) for x, y, b, c, d, *q in CONT]; P = sorted(((y-o[1]), x, y, b, c, d, q) for x, y, b, c, d, q in P)
    for dy, x, y, larg, ht, de, q in P:                                                       # d'avant en arrière
        if dy < .22: continue
        s = dy/np.maximum(R[..., 1], 1e-3); X, Z = o[0]+R[..., 0]*s, o[2]+R[..., 2]*s; u, v = (X-x)/larg, Z/ht; y0, y1 = np.nonzero(((np.abs(u) < 1.5) & (v > -.02) & (v < 1)).any(1))[0][[0, -1]] if ((np.abs(u) < 1.5) & (v > -.02) & (v < 1)).any() else (0, -1)
        if y1 < y0: continue
        c = np.s_[y0:y1+1]; X, Z, u, v = X[c], np.maximum(Z[c], 0), u[c], np.clip(v[c], 0, 1); m = float(pas(dy, .22, .75))
        a = np.stack([X*1.0+q[0], Z*.62-.40*t+q[1], np.full_like(X, .10*t+q[2])], -1); w1 = lire3(V2, a*15.)-.5; w2 = lire3(V1, a*15.+11.)-.5; u = u+(.55*w1+.30)*v*1.1-.12*v; b_ = a+np.stack([.20*w1, .12*w2, 0*w1], -1); n1, n2 = lire3(V1, b_*A_(1, .46, 1)*36.), lire3(V2, b_*A_(1, .7, 1)*95.+3.)
        fil = np.clip((1-np.abs(2*n1-1)*1.35-.28)/.72, 0, 1)**2.1*(.30+1.4*n2)*.72+.42*np.clip(n1*1.25-.32, 0, 1)**1.5*(.4+1.2*n2); col = np.exp(-(u/(.42+.75*v))**2*2.2)*pas(v, -.02, .10)*(1-pas(v, .30, 1.))
        al = 1-np.exp(-force*de*m*fil*col*.75); al = al*np.clip((D[c]-s[c])/.30+.35, 0, 1); q3 = np.stack([X+1.5*w1+.7*(n1-.5), np.full_like(X, y), Z], -1); vis = sum(ombre(q3+A_(i*.13+.10*j*k_, j*.24, i*.05), f)*feuillage(q3+A_(i*.13, j*.24, 0)) for i, j, k_ in ((-2.2, -1, 1), (1.4, -.5, -1), (-1.2, .5, 1), (2.4, 1, 1), (.4, 0, -1), (-.5, 1.4, 1)))/6; vis = cv2.GaussianBlur(vis, (0, 0), 14*w/800)
        co = A_(.50, .55, .62)*.52+A_(1., .84, .63)*(ph[c]*vis*.42)[..., None]; L[c] += (T[c]*al)[..., None]*co; T[c] *= 1-al
    k = .7*w/800; L, T = (cv2.GaussianBlur(q, (0, 0), k+.3) for q in (L, T)); up = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC) if e > 1 else q; return r*up(T)[..., None]+up(L)
def ondule(r, dist, cam, f):
    """air chaud : l'arrière-plan vu au ras du tapis ondule de un à deux pixels"""
    H, W = r.shape[:2]; k = W/1600; R, o = cam_rays(cam, H, W); el = np.degrees(np.arcsin(R[..., 2])); t = K.seconde(f); g = np.random.default_rng(77).normal(size=(2, 256, 256)).astype(f4); g = np.stack([cv2.GaussianBlur(np.tile(q, (3, 3)), (0, 0), 2.6)[256:512, 256:512] for q in g]); g /= g.std(); y, x = np.mgrid[0:H, 0:W].astype(f4)
    def b(q, sx, sy, v): return cv2.remap(np.tile(q, (2, 2)), ((x/k/sx) % 256).astype(f4), ((y/k/sy+v*t) % 256).astype(f4), cv2.INTER_LINEAR)
    m = cv2.GaussianBlur((pas(dist, 5, 16)*np.exp(-np.maximum(el, 0)/5.5)*pas(el, -4, -.5)).astype(f4), (0, 0), 3*k)*1.5*k; return cv2.remap(r, x+m*b(g[0], 2.4, 1.1, 34.), y+m*.8*b(g[1], 2.1, 1.0, 41.), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def fini(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; k = w/1600; t = K.seconde(f); Pf, _ = RP.fill_pos(E, cam); df = np.linalg.norm(Pf-np.asarray(cam["matrix"], f4)[:3, 3], axis=-1).astype(f4); v_ = cercle(df, f, w); al = lisse(np.clip(E["alpha"], 0, 1).astype(f4), v_); ouv = 1-al
    P, _ = RP.clean_pos(E, cam); R, o = cam_rays(cam, h, w); dist = np.linalg.norm(P-o, axis=-1).astype(f4); hit = al > .5; mu = (R@S_).clip(-1, 1); th = np.degrees(np.arccos(mu))
    fond = ciel(cam, h, w)*A_(1.06, 1., .92)*e_("CIEL4", 1.)+A_(1, .80, .52)*(230*np.exp(-(th/.40)**4)+2.2*np.exp(-th/2.4)+.30*np.exp(-th/8.))[..., None]      # ciel, disque, couronne
    # le ciel et les objets sont voilés séparément, puis assemblés : le bord des objets garde sa part de ciel
    b_ = e_("BRU", .0034); T1, L1 = (lisse(q, v_) for q in brume(df, cam, f, b_)); T2, L2 = brume(np.full_like(df, 1e4), cam, f, b_); r = E["rgb"]*T1+al[..., None]*L1+ouv[..., None]*(fond*T2+L2); r = ondule(r, dist, cam, f)
    r = vapeur(r, np.where(hit, dist, 99.), cam, f, e_("VAP", 1.))
    M = np.asarray(cam["matrix"], f4); v = M[:3, :3].T@S_; sx, sy = .5-v[0]/v[2]*cam["fx"], .5+v[1]/v[2]*cam["fx"]*w/h; lum = np.minimum(r, 6.)*(ouv*np.exp(-(th/13.)**2))[..., None]; r = shafts(r, np.repeat((lum@LUM)[..., None], 3, 2), (sx, sy), e_("RAY", .20), .62, 48, (1, .82, .58)) if .02 > -v[2] or True else r
    r = bloom(r, .085, (3, 10, 32, 110), 80.); r = aberration(vignette(r, .26), .5);
    u = np.clip((np.log2(np.maximum(r@LUM, 1e-5))-np.log2(.18))/3+.5, 0, 1)[..., None]; r = r*((1-u)*A_(.93, 1., 1.10)+u*A_(1.07, 1., .90))
    im = to_display(r*(1-pas(f, 71., 75.2)), "AgX - Medium High Contrast", exposure=e_("EXPO", 1.0)+e_("EXPF", 1.1)*float(pas(t, 1.85, 2.5))); g = (im@LUM)[..., None]; im = (g+(im-g)*1.10).clip(0, 1); im = im-.45*np.maximum(im-.83, 0); return im*(1 if f < 75 else 0)      # blancs retenus
