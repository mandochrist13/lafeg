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
def lire3(vol, p):
    """lecture trilinéaire d'un volume périodique"""
    n = vol.shape[0]; i = np.floor(p).astype(np.int32); u = (p-i).astype(f4); u = u*u*(3-2*u); i %= n; j = (i+1) % n; a, b, c = u[..., 0], u[..., 1], u[..., 2]; g = lambda x, y, z: vol[x[..., 0], y[..., 1], z[..., 2]]
    return ((g(i, i, i)*(1-a)+g(j, i, i)*a)*(1-b)+(g(i, j, i)*(1-a)+g(j, j, i)*a)*b)*(1-c)+((g(i, i, j)*(1-a)+g(j, i, j)*a)*(1-b)+(g(i, j, j)*(1-a)+g(j, j, j)*a)*b)*c
def vapeur(r, dist, cam, f, force=1., ech=3, pas_=44):
    """volutes accrochées à l'enrobé chaud, plus denses là où l'eau du cylindre touche le tapis"""
    H, W = r.shape[:2]; h, w = H//ech, W//ech; R, o = cam_rays(cam, h, w); o = o.astype(f4); D = cv2.resize(dist, (w, h), interpolation=cv2.INTER_NEAREST); t = K.seconde(f); V1, V2 = noise3(41), noise3(42); jit = np.random.default_rng(4100+f).random((h, w), f4); ya = K.y_axe(f); fin = np.minimum(D, 16.)
    T = np.ones((h, w), f4); L = np.zeros((h, w, 3), f4); mu = (R@S_).clip(-1, 1); g = .72; ph = (1-g*g)/np.power(1+g*g-2*g*mu, 1.5)
    for i in range(pas_):
        a, b = (i/pas_)**1.9, ((i+1)/pas_)**1.9; s = .25+(fin-.25)*(a+(b-a)*jit); ds = np.maximum(fin-.25, 0)*(b-a); q = o+R*s[..., None]; x, y, z = q[..., 0], q[..., 1], q[..., 2]; ok = (z < 1.5) & (z > -.02)
        if not ok.any(): continue
        z = np.maximum(z, 0); der = A_(.30, -.12, 0)*t                                             # dérive du vent
        wx = lire3(V2, (q-der)*2.2*A_(1, 1, .6)-A_(0, 0, 1)*t*1.1)-.5; p1 = np.stack([x-der[0]+.22*wx, y-der[1]+.10*wx, z*.42-.30*t], -1); n1 = lire3(V1, p1*7.5); n2 = lire3(V2, p1*A_(1, 1, 1)*19.+7.3); m = pas(lire3(V1, np.stack([x-der[0]*.4, y, 0*z+.3], -1)*1.7+3.1), .36, .66)
        fil = np.clip(n1*.80+n2*.52-.60-.10*z, 0, 1)**1.35*7.; tapis = pas(x, -1.9, -.6)*pas(-x, -1.6, -.7)*.85+.15; dr = ya-.12-y; cont = np.exp(-np.maximum(dr, 0)/.30)*pas(dr, -.35, .0)*pas(-np.abs(x-K.X0+.25*wx), -1.45, -.55)
        rho = (tapis*m*np.exp(-z/.20)*.42+cont*np.exp(-z/.30)*1.5)*fil*ok*force; tr = np.exp(-rho*ds); vis = ombre(q, f); L += (T*(1-tr))[..., None]*(A_(.50, .55, .62)*.50+A_(1., .80, .56)*(ph*vis*1.05)[..., None]); T = T*tr
    L, T = (cv2.GaussianBlur(k, (0, 0), 1.1) for k in (L, T)); return r*cv2.resize(T, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]+cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC)
def ondule(r, dist, cam, f):
    """air chaud : l'arrière-plan vu au ras du tapis ondule de un à deux pixels"""
    H, W = r.shape[:2]; k = W/1600; R, o = cam_rays(cam, H, W); el = np.degrees(np.arcsin(R[..., 2])); t = K.seconde(f); g = np.random.default_rng(77).normal(size=(2, 256, 256)).astype(f4); g = np.stack([cv2.GaussianBlur(np.tile(q, (3, 3)), (0, 0), 2.6)[256:512, 256:512] for q in g]); g /= g.std(); y, x = np.mgrid[0:H, 0:W].astype(f4)
    def b(q, sx, sy, v): return cv2.remap(np.tile(q, (2, 2)), ((x/k/sx) % 256).astype(f4), ((y/k/sy+v*t) % 256).astype(f4), cv2.INTER_LINEAR)
    m = cv2.GaussianBlur((pas(dist, 5, 16)*np.exp(-np.maximum(el, 0)/5.5)*pas(el, -4, -.5)).astype(f4), (0, 0), 3*k)*1.5*k; return cv2.remap(r, x+m*b(g[0], 2.4, 1.1, 34.), y+m*.8*b(g[1], 2.1, 1.0, 41.), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def fini(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; k = w/1600; al = np.clip(E["alpha"], 0, 1); ouv = 1-al; P, _ = RP.clean_pos(E, cam); R, o = cam_rays(cam, h, w); dist = np.linalg.norm(P-o, axis=-1).astype(f4); hit = al > .5
    mu = (R@S_).clip(-1, 1); th = np.degrees(np.arccos(mu)); fond = ciel(cam, h, w)*A_(1.06, 1., .92)*e_("CIEL4", 1.)+A_(1, .80, .52)*(230*np.exp(-(th/.40)**4)+2.0*np.exp(-th/2.4)+.32*np.exp(-th/8.))[..., None]      # ciel, disque, couronne
    # le ciel et les objets sont voilés séparément, puis assemblés : le bord des objets garde sa part de ciel
    Pf, _ = RP.fill_pos(E, cam); Pf = Pf.astype(f4); C_ = E["rgb"]/np.maximum(al, .02)[..., None]; vide = np.zeros_like(hit)
    F = dict(density=e_("BRU", .0030), z0=0, falloff=14, floor=4, color=(.21, .245, .30), sun_color=(.46, .345, .225), sun_dir=K.SOLEIL, g=.66, steps=18, far=260, noise=dict(scale=5.5, amount=.45, flat=2., wind=(.03, .0, 0)))
    r = al[..., None]*fog(C_, Pf, ~vide, cam, F, None, f, 2)+ouv[..., None]*fog(fond, P, vide, cam, F, None, f, 2); r = ondule(r, dist, cam, f)
    r = vapeur(r, np.where(hit, dist, 99.), cam, f, e_("VAP", 1.))
    M = np.asarray(cam["matrix"], f4); v = M[:3, :3].T@S_; sx, sy = .5-v[0]/v[2]*cam["fx"], .5+v[1]/v[2]*cam["fx"]*w/h; lum = np.minimum(r, 6.)*(ouv*np.exp(-(th/13.)**2))[..., None]; r = shafts(r, np.repeat((lum@LUM)[..., None], 3, 2), (sx, sy), e_("RAY", .32), .62, 48, (1, .82, .58))
    r = bloom(r, .085, (3, 10, 32, 110), 80.); r = aberration(vignette(r, .26), .5)
    t = np.clip((np.log2(np.maximum(r@LUM, 1e-5))-np.log2(.18))/3+.5, 0, 1)[..., None]; r = r*((1-t)*A_(.93, 1., 1.10)+t*A_(1.07, 1., .90))
    r = r*(1-pas(f, 71.5, 75.2)); im = to_display(r, "AgX - Medium High Contrast", exposure=e_("EXPO", 1.0)); g = (im@LUM)[..., None]; return (g+(im-g)*1.10).clip(0, 1)*(1 if f < 75 else 0)
