"""Finition du plan n4, de nuit : ciel calculé sans bruit, halo des projecteurs dans l'air humide (formule exacte, sans tirage), vapeur basse en volume (marche de rayons, ombre du compacteur),
machine détourée d'après sa propre géométrie (bords nets, sans points), air chaud, éblouissement, étalonnage, puis la vapeur emplit tout."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n4_commun as K
f4 = np.float32; LUM = np.array([.2126, .7152, .0722], f4); e_ = lambda k, d: float(os.environ.get(k, d)); GRAIN = e_("GRAIN4", .010); A_ = lambda *v: np.array(v, f4); N4 = os.path.join(HERE, "../lib/n4")
BLANC = A_(232, 224, 212)/255
def pas(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
# ------------------------------------------------------------------ lampes : position, couleur, intensité (W/sr)
LAMPES = [(K.CLE, (1., .90, .75), 1500.), (K.LOIN, (1., .87, .70), 1900.), (K.FROID, K.C_FROID, 190.)]+[(q, K.C_PHARES, 90.) for q in K.PHARES]
BOITES = ((-1.10, 1.10, -.62, .62, .05, 1.32), (-1.10, 1.10, -.25, .95, 1.30, 2.11), (-1.0, 1.0, .6, 3.4, .60, 2.05), (-.85, .85, 1.15, 2.8, 2.0, 3.1))
def traverse(o, d, bornes, f):
    """rayon o + s d contre une boîte de la machine : entrée et sortie"""
    lo, hi = np.zeros(d.shape[:-1], f4), np.full(d.shape[:-1], 1e6, f4); ya = K.y_axe(f)
    for k, (a, b) in enumerate(((bornes[0]+K.X0, bornes[1]+K.X0), (bornes[2]+ya, bornes[3]+ya), (bornes[4], bornes[5]))):
        q = np.where(np.abs(d[..., k]) < 1e-5, 1e-5, d[..., k]); t0, t1 = (a-o[..., k])/q, (b-o[..., k])/q; lo, hi = np.maximum(lo, np.minimum(t0, t1)), np.minimum(hi, np.maximum(t0, t1))
    return lo, hi
def eclaire(P, L, f):
    """1 si la lampe voit le point, 0 dans l'ombre de la machine"""
    d = (L-P).astype(f4); v = np.ones(P.shape[:-1], bool)
    for b in BOITES: lo, hi = traverse(P, d, b, f); v &= (lo >= hi) | (lo > 1)
    return v.astype(f4)
# ------------------------------------------------------------------ détourage exact de la machine, avec le flou de l'objectif et du mouvement
_T = {}
def detourage(cam, f, h, w, n=40):
    if "T" not in _T: _T["T"] = np.load(N4+"/rouleau.npz")["T"].astype(f4)
    M = np.asarray(cam["matrix"], np.float64); I = np.linalg.inv(M).astype(f4); P = _T["T"].reshape(-1, 3)+A_(K.X0, K.y_axe(f), 0); r_ = np.random.default_rng(50+f); C0 = P@I[:3, :3].T+I[:3, 3]; dv = I[:3, 1]; fx = cam["fx"]*w; F = K.point(f); ray = K.FOCALE/1000/(2*K.diaphragme(f)); acc = np.zeros((h, w), f4)
    for i in range(n):
        q = (i+.5)/n; a = 2.399963*i; ax, ay = ray*math.sqrt(q)*math.cos(a), ray*math.sqrt(q)*math.sin(a); C = C0+dv*f4(-K.V/24*K.obturateur(f)*(((i*.618) % 1)-.5)); Z = np.maximum(-C[:, 2], 1e-3); k = 1/F-1/Z; jx, jy = r_.random(2)-.5
        u = (C[:, 0]/Z+ax*k)*fx+w/2-.5+jx; v = -(C[:, 1]/Z+ay*k)*fx+h/2-.5+jy; U = np.stack([u, v], 1).reshape(-1, 3, 2); z = Z.reshape(-1, 3).min(1); ar = (U[:, 1, 0]-U[:, 0, 0])*(U[:, 2, 1]-U[:, 0, 1])-(U[:, 1, 1]-U[:, 0, 1])*(U[:, 2, 0]-U[:, 0, 0])
        ok = (z > .06) & (ar < 0) & (U.max(1) > -2).all(1) & (U[..., 0].min(1) < w+2) & (U[..., 1].min(1) < h+2); m = np.zeros((h, w), np.uint8); L = np.clip(U[ok]*16, -4e5, 4e5).astype(np.int32)
        for t in L: cv2.fillConvexPoly(m, t, 1, cv2.LINE_8, 4)
        acc += m
    return acc/n
def decor(cam, h, w, quoi, n=10):
    """silhouette nette de l'ouvrier ou du camion, d'après leur géométrie (lib/n4/decor.npz) : la finition leur rend leur vraie distance dans la brume"""
    if quoi not in _T: z = np.load(N4+"/decor.npz"); _T.update(gens=z["gens"].astype(f4), camion=z["camion"].astype(f4))
    I = np.linalg.inv(np.asarray(cam["matrix"], np.float64)).astype(f4); C = _T[quoi].reshape(-1, 3)@I[:3, :3].T+I[:3, 3]; fx = cam["fx"]*w; Z = np.maximum(-C[:, 2], 1e-3); U0 = np.stack([C[:, 0]/Z*fx+w/2-.5, -C[:, 1]/Z*fx+h/2-.5], 1).reshape(-1, 3, 2); U0 = U0[(Z.reshape(-1, 3).min(1) > .5) & (np.abs(U0-[[w/2, h/2]]) < [[w, h]]).all((1, 2))]; r_ = np.random.default_rng(9); acc = np.zeros((h, w), f4)
    if len(U0) == 0: return acc
    for i in range(n):
        m = np.zeros((h, w), np.uint8)
        for t in ((U0+(r_.random(2)-.5)*1.6*w/1600)*16).astype(np.int32): cv2.fillConvexPoly(m, t, 1, cv2.LINE_8, 4)
        acc += m
    return cv2.GaussianBlur(acc/n, (0, 0), .9*w/1600)
def flanc(R, o, f):
    """1 là où le rayon tombe sur le flanc gauche du cylindre avant"""
    y = K.y_axe(f); q = np.where(np.abs(R[..., 0]) < 1e-5, 1e-5, R[..., 0]); tx = (K.X0-K.L/2-o[0])/q; return ((tx > .02) & ((o[1]+tx*R[..., 1]-y)**2+(o[2]+tx*R[..., 2]-K.R)**2 < K.R**2)).astype(f4)
def cote(E, M, f, h, w):
    """1 sur le côté gauche de la machine (voile boulonné, moyeu, bras jaune, second cylindre), d'après la position rendue de chaque pixel"""
    P = E.get("pos")
    if P is None: return np.zeros((h, w), f4)
    y = K.y_axe(f); q = (P[..., 0] < K.X0-K.L/2-.003) | (np.hypot(P[..., 1]-y, P[..., 2]-K.R) < K.R-.02); g = lambda a, r: cv2.GaussianBlur(a, (0, 0), r*w/1600); a = cv2.medianBlur((q & (M > .4)).astype(np.uint8)*255, 2*int(6*w/1600)+3).astype(f4)/255; loin = ((P[..., 1] > y+K.R*1.05) & (M > .4)).astype(f4); return np.maximum(np.maximum(g(a, 5), g(a, 26)*(M > .5)), .7*g(loin, 5))      # bord fondu : la passe de position n'est pas lissée
def profondeur(R, o, f, vide=None):
    """distance de la machine le long de chaque rayon (formes simples) ; à défaut, celle de sa face avant"""
    y = K.y_axe(f); s = np.full(R.shape[:-1], 1e6, f4); a = R[..., 1]**2+R[..., 2]**2; oy, oz = o[1]-y, o[2]-K.R; b = oy*R[..., 1]+oz*R[..., 2]; D = b*b-a*(oy*oy+oz*oz-K.R**2); t = (-b-np.sqrt(np.maximum(D, 0)))/a; X = o[0]+t*R[..., 0]; ok = (D > 0) & (t > .02) & (np.abs(X-K.X0) < K.L/2); s[ok] = t[ok]
    for q in BOITES[1:]: lo, hi = traverse(o, R, q, f); s = np.where((lo < hi) & (hi > 0), np.minimum(s, lo), s)
    tx = (K.X0-K.L/2-.1-o[0])/np.where(np.abs(R[..., 0]) < 1e-5, 1e-5, R[..., 0]); py, pz = o[1]+tx*R[..., 1]-y, o[2]+tx*R[..., 2]-K.R; s = np.where((tx > .02) & (py**2+pz**2 < K.R**2), np.minimum(s, tx), s)
    q = np.maximum((y-.5-o[1])/np.maximum(R[..., 1], .05), .3); return np.where(s > 1e5, q if vide is None else vide, s).astype(f4)
# ------------------------------------------------------------------ halo des lampes dans l'air humide
def halo(R, o, D, sig):
    """lumière diffusée vers nous entre l'appareil et la distance D par une lampe ponctuelle : intégrale exacte de 1/d² le long du rayon"""
    L = np.zeros(R.shape, f4)
    for p, c, I in LAMPES:
        v = np.asarray(p, f4)-o; t0 = R@v.astype(f4); h2 = np.maximum((v@v)-t0*t0, 0); h_ = np.sqrt(h2+.30**2*(np.linalg.norm(v)/18)**2); a = (np.arctan((D-t0)/h_)+np.arctan(t0/h_))/h_; mu = t0/np.linalg.norm(v); L += (I*sig/(4*math.pi)*a*(.45+1.1*np.maximum(mu, 0)**6))[..., None]*np.asarray(c, f4)
    return L
# ------------------------------------------------------------------ vapeur : volume bas et large qui rampe sur l'enrobé, puis gonfle
def lire(vol, p):
    """lecture trilinéaire d'un volume périodique"""
    n = vol.shape[0]; i = np.floor(p).astype(np.int32); u = (p-i).astype(f4); u = u*u*(3-2*u); i %= n; j = (i+1) % n; fl = vol.ravel(); X0, X1, Y0, Y1, Z0, Z1 = i[..., 0]*n*n, j[..., 0]*n*n, i[..., 1]*n, j[..., 1]*n, i[..., 2], j[..., 2]; a, b, c = u[..., 0], u[..., 1], u[..., 2]; g = lambda x, y, z: fl[x+y+z]
    return ((g(X0, Y0, Z0)*(1-a)+g(X1, Y0, Z0)*a)*(1-b)+(g(X0, Y1, Z0)*(1-a)+g(X1, Y1, Z0)*a)*b)*(1-c)+((g(X0, Y0, Z1)*(1-a)+g(X1, Y0, Z1)*a)*(1-b)+(g(X0, Y1, Z1)*(1-a)+g(X1, Y1, Z1)*a)*b)*c
def gonfle(t): return float(np.clip((t-2.53)/.47, 0, 1))**1.15
def densite(P, f, V, W_):
    """nappe au sol plus dense près du cylindre ; l'eau l'alimente à partir de 1,55 s, elle monte et s'étale"""
    t = K.seconde(f); yc = K.y_axe(f); g = float(pas(t, 1.45, 2.05)); g2 = gonfle(t); x, y, z = P[..., 0], P[..., 1], np.maximum(P[..., 2], 0); lat = pas(x, -3.2, -.7)*(1-pas(x, 1.0, 1.6)); con = np.exp(-((y-yc+.25)/(.30+.22*g+.7*g2))**2)*pas(x, K.X0-1.6-.6*g, K.X0-.8)*(1-pas(x, K.X0+.9, K.X0+1.7))
    H = .06+.05*con+g*(.02+.075*con); A = (.10+.30*lat)*(1+.5*g)+con*(1.8+e_("VCON", 13.)*g)
    q = (P-A_(.10, -.32*(.5+.5*g), .16)*t*A_(1, 1, 1))*A_(1/2.3, 1/2.3, 1/1.15)*64; d = lire(W_, q*.45+7.)-.5; q = q+d[..., None]*A_(9, 7, 6); n = lire(V, q)+e_("VFINE", .06)*(lire(W_, q*2.6+11.)-.5); r = A*np.exp(-(z/H)**1.25)*pas(n, .46, .80)
    if g2 > 0:                                                                                # la bouffée : elle part du contact du cylindre et roule vers nous
        rg = .22+2.9*g2**1.35; D = np.sqrt(((x-K.X0+.45)/1.15)**2+((y-yc+.35)/1.1)**2+(z/.80)**2)/rg; n = n+.16*(lire(W_, q*5.1+23.)-.5)*pas(y, .15, .6); u_ = n-.42*np.minimum(D, 3.)**2+.10+.22*g2; r = r+e_("VBOUF", 26.)*(.25+.75*g2)*pas(u_, .40, .66)
    return r
def vapeur(cam, f, h, w, pas_=58, loin=11.):
    """deux résultats : ce qui est devant la machine et ce qui est devant le fond → (T, L) chacun, en petit"""
    R, o = cam_rays(cam, h, w); o = o.astype(f4); V, W_ = noise3(3), noise3(8); Sg = np.where(R[..., 2] < -1e-3, -o[2]/np.minimum(R[..., 2], -1e-3), 1e6); g_ = gonfle(K.seconde(f)); Sm = profondeur(R, o, f, np.minimum(Sg, 4.)); Sm = cv2.GaussianBlur(np.minimum(Sm, 12.).astype(f4), (0, 0), (3+26*g_)*w/400);      # sous le cylindre, la distance se raccorde au sol : pas de liseré clair au contact
    jit = cv2.GaussianBlur(np.random.default_rng(700+f).random((h, w), f4), (0, 0), .01); s0, k = .16, math.log(loin/.16); T = [np.ones((h, w), f4) for _ in "ab"]; L = [np.zeros((h, w, 3), f4) for _ in "ab"]; rho_ = e_("VAP", .62); hp, wp = h//2, w//2; Rp = cv2.resize(R, (wp, hp), interpolation=cv2.INTER_AREA); Lu = None; am = A_(*K.ciel_nuit(.25)); am = (.4*am+.6*(am@LUM)*A_(1.06, 1., .92))*e_("VAMB", .30); VOMB = e_("VOMB", .10); t_ = K.seconde(f); g2 = gonfle(t_);  pres = (.45-.38*min(1, 1.5*g2), 1.05-.80*min(1, 1.5*g2))
    for i in range(pas_):
        s = s0*np.exp(k*(i+jit)/pas_); ds = s*k/pas_; P = o+R*s[..., None]; d = densite(P, f, V, W_)*rho_*(s < Sg)*pas(s, *pres)
        if i % 3 == 0 or Lu is None:
            sp = s0*math.exp(k*(i+1.5)/pas_); Pp = o+Rp*sp; c = np.zeros((hp, wp, 3), f4); dc = densite(Pp, f, V, W_)
            for kl, (p, col, I) in enumerate(LAMPES):
                v = np.asarray(p, f4)-Pp; d2 = (v*v).sum(-1); omb = np.exp(-VOMB*(.5*dc+densite(Pp+v/np.sqrt(d2)[..., None]*f4(.10), f, V, W_))) if kl < 2 else 1.      # la volute se fait de l'ombre : bord clair du côté de la lampe, cœur sombre
                mu = (Rp*v).sum(-1)/np.sqrt(d2); ph = np.minimum((1-.55**2)/np.power(1+.55**2-1.1*mu, 1.5), 3.4); vis = sum(eclaire(Pp+A_(*j), np.asarray(p, f4), f) for j in ((0, 0, 0), (-.16, .1, .12), (.16, -.1, .22)))/3; vis = vis*(1-.8*g2)+.8*g2*.45;             # vapeur épaisse : la lumière diffuse dans la masse et comble les ombres
                c += (I*(1+(e_("VLAMPE", 4.)-1)*float(pas(t_, 1.45, 1.95)) if kl < 2 else 1.)/d2*ph*vis*omb/(4*math.pi))[..., None]*np.asarray(col, f4)
            zs = K.R-np.sqrt(np.maximum(K.R**2-(Pp[..., 1]-K.y_axe(f))**2, 0)); coin = 1-.55*(1-pas(zs, .0, .20))*(1-g2)*pas(Pp[..., 0], K.X0-K.L/2-.35, K.X0-K.L/2+.65)*(1-pas(Pp[..., 0], K.X0+K.L/2-.65, K.X0+K.L/2+.35))      # le coin entre l'acier et le sol reste à l'ombre
            c += coin[..., None]*A_(1., .94, .855)*(e_("VFIN", 2.3)*float(np.clip((K.seconde(f)-2.53)/.47, 0, 1))*np.exp(-np.minimum(VOMB*.8*densite(Pp+A_(-.03, .07, .11), f, V, W_), 1.5))+e_("VRAMPE", 1.7)*(.25+.75*float(pas(t_, 1.4, 1.9)))*np.exp(-VOMB*1.3*densite(Pp+A_(0, .02, .10), f, V, W_))*(1+2.4*float(pas(K.seconde(f), 1.5, 2.2)))*np.exp(-np.maximum(Pp[..., 2], 0)/.55)*np.exp(-((Pp[..., 1]-K.y_axe(f)+.8)/.7)**2)*np.exp(-np.abs(Pp[..., 0]-K.X0)/1.6))[..., None]; Lu = cv2.resize(cv2.GaussianBlur(c, (0, 0), (1.6+7*g2)*w/400), (w, h), interpolation=cv2.INTER_LINEAR)
        co = max(.35*g2, e_("VCOEUR", .40)*float(pas(t_, 1.4, 1.9))); om = (co+(1-co)*np.exp(-1.3*d/rho_*.35))[..., None]      # cœur des volutes un peu plus sombre : la lumière y diffuse
        for q, lim in ((0, Sm), (1, 1e6)): al = 1-np.exp(-d*ds*np.clip((lim-s)/ds+.5, 0, 1)); L[q] += (T[q]*al)[..., None]*(Lu*om+am); T[q] = T[q]*(1-al)
    g = lambda a: cv2.GaussianBlur(a, (0, 0), 1.5*w/400); return [(g(t), g(l)) for t, l in zip(T, L)]
def ondule(r, m, cam, f):
    """air chaud : seul le lointain de la route neuve, au-delà de 12 m, ondule, de moins d'un demi-pixel et par larges cellules ; rien sur les herbes ni sur l'ouvrier"""
    H, W = r.shape[:2]; k = W/1600; R, o = cam_rays(cam, H, W); el = np.degrees(np.arcsin(R[..., 2])); t = K.seconde(f); g = np.random.default_rng(77).normal(size=(2, 256, 256)).astype(f4); g = np.stack([cv2.GaussianBlur(np.tile(q, (3, 3)), (0, 0), 2.6)[256:512, 256:512] for q in g]); g /= g.std(); y, x = np.mgrid[0:H, 0:W].astype(f4); xs = o[0]+R[..., 0]/np.maximum(R[..., 1], .05)*18.
    def b(q, sx, sy, v): return cv2.remap(np.tile(q, (2, 2)), ((x/k/sx) % 256).astype(f4), ((y/k/sy+v*t) % 256).astype(f4), cv2.INTER_LINEAR)
    a = (1-m)*(np.exp(-np.maximum(el, 0)/2.5)*pas(el, -.75, -.35)*pas(xs, -3.6, -2.6)*(1-pas(xs, 2.4, 3.2))).astype(f4)*.4*k; return cv2.remap(r, x+a*b(g[0], 13., 6., 6.), y+a*.8*b(g[1], 11.5, 5.5, 7.5), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def blanchit(im, cam, f):
    """la masse éclairée passe au blanc chaud, d'abord ses parties claires, en gardant des volutes jusqu'à l'image 73 ; blanc uni à partir de l'image 75"""
    t = K.seconde(f); p = float(np.clip((t-2.72)/(3.11-2.72), 0, 1))
    if p <= 0: return im
    h, w = im.shape[:2]; k = w/1600; q = float(pas(t, 2.66, 2.95)); big = cv2.resize(cv2.GaussianBlur(cv2.resize(im.astype(f4), (160, 67), interpolation=cv2.INTER_AREA), (0, 0), 20), (w, h), interpolation=cv2.INTER_CUBIC); big = np.maximum(big, big.mean((0, 1))*(.9+.1*q)); im = im*(1-.40*q)+big*.40*q; im = im+.75*q*np.maximum(big*.93-im, 0)      # la lumière diffuse dans la masse
    y, x = np.mgrid[0:h//4, 0:w//4].astype(f4)/(h//4); z_ = 1+1.3*(t-2.6)/.45; P = np.stack([(x-1.45)/z_*15, (y-.85)/z_*17+4*(t-2.6), np.full_like(x, 9.*t)], -1); V, W_ = noise3(3), noise3(8); P = P+(lire(W_, P*.6+3)-.5)[..., None]*A_(9, 9, 3); v = lire(V, P)+.35*(lire(W_, P*1.9+5)-.5); vo = v-lire(V, P-A_(1.3, 1.6, 0)); v = 1+(.20*(v-.5)+.30*vo)*q*(1-float(pas(t, 2.97, 3.08))); im = im*cv2.resize(cv2.GaussianBlur(v.astype(f4), (0, 0), 1.5*w/1600), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]      # dernières volutes : bord clair en haut à gauche, creux plus sombre
    g = cv2.GaussianBlur((im@LUM).astype(f4), (0, 0), 9*k); a = np.clip(pas(np.float64(p), 0, 1)**1.5*(1+.6*(g-.72)), 0, 1)[..., None]; b = float(pas(t, 2.99, 3.08)); return im*(1-a)*(1-b)+BLANC*(1-(1-a)*(1-b))
def fini(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; k = w/1600; t = K.seconde(f); R, o = cam_rays(cam, h, w); o = o.astype(f4); al = cv2.GaussianBlur(np.clip(E["alpha"], 0, 1).astype(f4), (0, 0), .8*k+.2)
    if t < 3.12:
        M = detourage(cam, f, h, w); Dm = profondeur(R, o, f); Dm = cv2.GaussianBlur(np.minimum(Dm, 12.), (0, 0), 6*k); Db = np.minimum(np.where(R[..., 2] < -1e-3, -o[2]/np.minimum(R[..., 2], -1e-3), 1e6), e_("LOIN", 60.)); fond = K.ciel_nuit(R[..., 2]).astype(f4)*(.12+.88*pas(R[..., 2], .004, .075))[..., None]
        P_ = E.get("pos")
        if P_ is not None:                                                                    # l'herbe est debout : la distance passe peu à peu, du pied à la pointe, de la sienne (5 à 10 m) à celle du fond ; sans cela, une ligne droite la coupait à l'horizon
            dp = np.linalg.norm(P_-o, axis=-1); bord = pas(P_[..., 0], 1.28, 1.55)*((M < .02) & (dp > .5) & (dp < 60))*(1-pas(dp, 10, 16)); l_ = np.log(np.maximum(Db, .1)); u = pas(P_[..., 2], -.05, e_("HERBE", .62))**.75; c = np.where(bord > 0, l_+bord*(np.log(np.maximum(dp, .1))*(1-u)+math.log(e_("LOIN", 60.))*u-l_), l_).astype(f4)
            va = ((M < .02)*1.).astype(f4); fl = lambda q: cv2.GaussianBlur(q.astype(f4), (0, 0), 9*k); Db = np.exp(l_+(fl(c*va)/np.maximum(fl(va), 1e-3)-l_)*np.clip(1.6*fl(bord), 0, 1)).astype(f4)
        for quoi, dq in (("camion", 40.), ("gens", 13.5)): mq = decor(cam, h, w, quoi); Db = Db*(1-mq)+np.minimum(Db, dq)*mq
        n = cv2.resize(noise3(5)[:, :, (int(t*3)) % 64], (w, h), interpolation=cv2.INTER_CUBIC); n = cv2.GaussianBlur(n, (0, 0), 30*k); sig = e_("SIG", .0008); bas = 1+.9*np.exp(-np.maximum(np.degrees(np.arcsin(R[..., 2])), 0)/7); c_ = E["rgb"]; md = cv2.medianBlur(np.minimum(c_, 40).astype(f4), 5); tete = np.zeros((h, w), bool); Mi = np.linalg.inv(np.asarray(cam["matrix"]))
        for p_, *_ in LAMPES:                                                                 # loin des lampes, un point isolé plus clair que son voisinage est un grain de calcul
            q_ = Mi[:3, :3]@p_+Mi[:3, 3]
            if q_[2] < 0: yy, xx = np.ogrid[:h, :w]; tete |= np.hypot(xx-(.5-q_[0]/q_[2]*cam["fx"])*w, yy-(h/2+q_[1]/q_[2]*cam["fx"]*w)) < 60*k
        c_ = np.where(((c_@LUM > 3*(md@LUM)+.02) & (M < .02) & ~tete & (R[..., 2] > .005))[..., None], md, c_)
        g_ = cv2.resize(cv2.medianBlur(cv2.medianBlur(cv2.resize(np.minimum(c_, 40).astype(f4), (w//4, h//4), interpolation=cv2.INTER_AREA), 5), 5), (w, h), interpolation=cv2.INTER_LINEAR); ly, lg = c_@LUM, 4.*(g_@LUM)+.05; ha = pas(R[..., 2], .05, .09)*(M < .02)*(1-tete); c_ = c_*(1-ha*(1-np.minimum(1, lg/np.maximum(ly, 1e-5))))[..., None]      # feuilles isolées qui éblouissent dans le noir
        sg = np.where(R[..., 2] < -1e-3, -o[2]/np.minimum(R[..., 2], -1e-3), 0); gx, gy = o[0]+sg*R[..., 0], o[1]+sg*R[..., 1]; ya = K.y_axe(f); ta = pas(gx, -.99, -.89)*(1-pas(gx, 1.12, 1.25))*(sg > 0)*(1-M)*(1-pas(gy, 14, 22)); ly = c_@LUM; ecl = pas(ly/(cv2.GaussianBlur(ly, (0, 0), 7*k)+1e-5), 1.2, 4.); omb = .60*np.exp(-np.abs(ya-.02-gy)/.11)*pas(gx, K.X0-K.L/2-.10, K.X0-K.L/2+.06)*(1-pas(gx, K.X0+K.L/2-.06, K.X0+K.L/2+.10))
        gr = float(pas(t, 1.45, 1.8)); tp = .58+(e_("TAPIS", .92)-.58)*gr; lo = cv2.GaussianBlur(ly, (0, 0), 5*k)*2.+1e-5; borne = 1-gr*(1-np.where(ly > lo, (lo+.3*(ly-lo))/np.maximum(ly, 1e-5), 1))      # de près : on garde les facettes des grains, on retient les éclats isolés
        c_ = c_*(1-ta*(1-(tp*(1-ecl)+ecl*(1-(1-e_("ECLAT", .70))*gr))*borne*(1-omb)))[..., None]                       # enrobé neuf : noir et gras, les éclats restent ; ombre au contact du cylindre
        sous = pas(gx, -1.30, -.55)*(1-pas(gx, K.X0+K.L/2-.35, K.X0+K.L/2+.30))*pas(gy, ya-.05, ya+1.)*(1-pas(gy, ya+3., ya+4.3))*(sg > 0)*(1-M)*(1-float(pas(t, 2.6, 2.85))); c_ = c_*(1-.72*sous)[..., None]      # sous la machine : ombre portée sur le sol seul, à bords fondus ; la brume et la vapeur passent devant
        r = c_+(1-al)[..., None]*fond; r = ondule(r, M, cam, f); am = K.ciel_nuit(np.zeros((1, 1)))[0, 0].astype(f4)
        def voile(D): Tr = np.exp(-sig*1.4*D*bas)[..., None]; return r*Tr+(1-Tr)*am+halo(R, o, D, sig)*((.75+.5*n)*bas)[..., None]
        a, b = voile(Dm), voile(Db); (T0, L0), (T1, L1) = vapeur(cam, f, h//4, w//4); up = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC); m = M[..., None]
        lg = (1-e_("VCOTE", .85)*cote(E, M, f, h, w)*(1-float(pas(t, 2.68, 2.84))))[..., None]      # devant le flanc boulonné, le moyeu et le bras : presque rien
        ls = (1-(sg > 0)*(1-float(pas(t, 2.55, 2.75)))*e_("VSOL", .78)*(1-pas(sg, .60, 1.2)))[..., None]      # le gravier des derniers centimètres reste lisible
        kc = (sg > 0)*np.exp(-((gy-ya)/.40)**2)*pas(gx, K.X0-K.L/2-.05, K.X0-K.L/2+.25); Mq = M*(1-kc)+cv2.GaussianBlur(M.astype(f4), (0, 0), 16*k)*kc      # à la ligne de contact, la même vapeur couvre l'acier et le sol : aucun liseré
        T0, L0, T1, L1 = up(T0), up(L0), up(T1), up(L1); Tq, Lq = T0*Mq+T1*(1-Mq), L0*Mq[..., None]+L1*(1-Mq)[..., None]
        def pose(x, T, L, lg):
            """la vapeur devant x : jamais plus sombre que ce qu'elle cache (elle est éclairée à contre-jour)"""
            T, L = T[..., None].clip(0, 1), np.maximum(L, 0); A = 1-T; gs = lambda u: cv2.GaussianBlur(u.astype(f4), (0, 0), 45*k); S = (L+.06*gs(L)/np.maximum(gs(A[..., 0])[..., None], 1e-3))/(A+.06); blc = .6*float(pas(t, 1.4, 1.8)); S = S*(1-blc)+(S@LUM)[..., None]*A_(1.02, 1., .965)*blc; S = S/(1+(S@LUM)[..., None]*e_("VGENOU", .9)); fl = (cv2.GaussianBlur(np.minimum(x, .35).astype(f4), (0, 0), 20*k)@LUM)*(1-float(pas(t, 2.6, 2.8))); S = S*np.maximum(1, e_("VPLANCHER", 1.2)*fl/np.maximum(S@LUM, 1e-4))[..., None]; A = 1-(1-A*lg)*(1-.93*float(pas(t, 2.70, 2.85))); return x*(1-A)+S*A
        r = m*pose(a, Tq, Lq, lg)+(1-m)*pose(b, Tq, Lq, ls); r = np.maximum(r, 0)
        r = bloom(r, .10, (3, 10, 34, 120), 60.); r = aberration(vignette(r, .24), .5); u = np.clip((np.log2(np.maximum(r@LUM, 1e-5))-np.log2(.18))/3+.5, 0, 1)[..., None]; r = r*((1-u)*A_(.95, 1., 1.06)+u*A_(1.04, 1., .93))
        im = to_display(r, "AgX - High Contrast", exposure=e_("EXPO", .45)); g = (im@LUM)[..., None]; im = (g+(im-g)*1.10).clip(0, 1); im = im-.35*np.maximum(im-.85, 0)
    else: im = np.zeros((h, w, 3), f4)
    im = blanchit(im, cam, f)
    return im.clip(0, 1)
