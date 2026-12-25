"""Finition du plan n5. Deux couches rendues par Blender : le paysage et, devant, les cimes de la crête. Ici : un volume d'air unique (air bleuté, brume basse de la vallée, banc de brume que
l'appareil traverse et qui se déchire sur « Lambaréné »), le soleil sur le fleuve (pentes des rides), pirogues et bac avec leur sillage, ombres de nuages, flou de mouvement, halo, étalonnage.
Rien n'est tiré au hasard d'une image à l'autre."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import reproj as RP, n5_commun as K
GRAIN = .008; f4 = np.float32; LUM = np.array([.2126, .7152, .0722], f4); SOL = np.asarray(K.SUN, f4); LOIN = 40000.0; _c = {}
AV, DR, DEB = (np.asarray(v, f4) for v in (K.AV, K.DR, K.DEBUT))
def v3(*a): return np.array(a, f4)
def pas_(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def garde(n, fn):
    if n not in _c: _c[n] = fn()
    return _c[n]
def don(n): return garde(n, lambda: np.load(K.DON+"/"+n) if n[-1] == "y" else dict(np.load(K.DON+"/"+n)))
# ---------------------------------------------------------------- bruit : volume périodique rangé en planche, lu en bilinéaire (deux tranches mêlées)
NV = 128
def planche(seed=3, pente=1.85):
    def faire():
        r = np.random.default_rng(seed); n = NV; f = np.fft.rfftn(r.normal(size=(n, n, n)).astype(f4)); k = np.sqrt(np.add.outer(np.add.outer(np.fft.fftfreq(n)**2, np.fft.fftfreq(n)**2), np.fft.rfftfreq(n)**2))*n; v = np.fft.irfftn(f*np.where(k > .5, np.maximum(k, 1.6)**-pente, 0)*(k < n*.42), s=(n, n, n)); v = ((v-v.mean())/v.std()).astype(f4)
        P = np.pad(v, ((0, 0), (1, 1), (1, 1)), "wrap"); m = n+2; at = np.zeros((8*m, 16*m), f4)
        for i in range(n): at[(i//16)*m:(i//16+1)*m, (i % 16)*m:(i % 16+1)*m] = P[i]
        return at
    return garde(("v", seed, pente), faire)
def bruit3(q, L, seed=3, plat=1.6, pente=1.85):
    """bruit (moyenne 0, écart type 1) au point q ; L : période en mètres ; plat : étirement horizontal"""
    at = planche(seed, pente); m = NV+2; x, y, z = (np.mod(q[..., i]*(NV/L)*(plat if i == 2 else 1), NV) for i in range(3)); k = np.floor(z).astype(np.int32) % NV; a = (z-np.floor(z)).astype(f4); x, y = x+.5, y+.5
    def une(k): return cv2.remap(at, ((k % 16)*m+x).astype(f4), ((k//16)*m+y).astype(f4), cv2.INTER_LINEAR)
    return une(k)*(1-a)+une((k+1) % NV)*a
def phase(mu, g): return (1-g*g)/np.power(1+g*g-2*g*mu, 1.5)
def carte(A, g, x, y):
    """lecture bilinéaire d'une carte (n° de ligne 0 au nord) aux points x, y"""
    x0, x1, y0, y1, _ = K.GRILLES[g]; m = (x1-x0)/A.shape[1]; return cv2.remap(A, ((x-x0)/m-.5).astype(f4), ((y1-y)/m-.5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# ---------------------------------------------------------------- lumière de l'air et des brumes
EXT = v3(1/13500, 1/11200, 1/8600)
def couleur_air(mu): return v3(.270, .345, .440)+v3(1.00, .74, .47)*(.060*phase(mu, .74)+.034*phase(mu, .35))[..., None]
AMB, SOB = v3(.36, .43, .52), v3(1.20, .90, .60)
# ---------------------------------------------------------------- brume basse de la vallée ; nuages
def vallee(q, f):
    """densité relative de la brume basse ; z compté depuis le fleuve"""
    z = q[..., 2]-K.EAU; a = carte(don("brume.npy"), "loin", q[..., 0], q[..., 1]); n = bruit3(q+v3(.5*f, .3*f, 0), 1100, 3, 2.6); a = np.clip(a+.40*n-.12*np.maximum(z-30, 0)/40, 0, 1.6); return a*a*np.exp(-np.maximum(z-8, 0)/26)
def nuages(x, y, f):
    """part du soleil laissée par les nuages (0,35 à 1) : la ville et la nappe d'or restent au soleil"""
    q = np.stack([x+1.2*f, y+.6*f, np.full_like(x, 210.0)], -1); n = bruit3(q, 9000, 11, 1.0, 2.3); cl = np.exp(-(((x+600)/1500)**2+((y+300)/1300)**2)**2); return .38+.62*pas_(n+1.5*cl, -.55, .55)
# ---------------------------------------------------------------- banc de brume de la crête : l'appareil le traverse, il se déchire à partir de l'image 38
BMAX = .032
def ouverture(f): return -.14+1.5*pas_(f, 36, 76)**1.2                                       # rayon de la déchirure (radians), autour de la nappe d'or
def banc(q, f, cam_o, axe):
    s, v = (q-DEB)@AV, q[..., 2]-352.0; sc = K.avance(f)
    n = .72*bruit3(q+v3(.10*f, .06*f, 0), 300, 3, 1.5)+.42*bruit3(q+v3(.2*f, 0, .05*f), 84, 5, 1.3)
    haut = np.clip(-(v+12-8*n)/16, 0, 1)                                                        # mer de brume : dense sous les cimes, effilochée à leur hauteur
    voile = .075*np.exp(-np.maximum(v-4, 0)/34)*np.clip(.8+.9*n, 0, 2.4)                         # brume claire à la hauteur de l'appareil
    mur = .62*pas_(s-sc, 85, 230)*np.exp(-np.maximum(v-10, 0)/30)*np.clip(.95+.35*n, .3, 2)*(1-pas_(f, 40, 60))      # au loin, la vallée reste cachée
    bouf = .75*np.exp(-((s-2)/18)**2)*np.clip(.9+.5*n, 0, 2)*np.exp(-((v+2)/34)**2)+.80*np.exp(-((s-150)/26)**2)*pas_(n, -.9, .6)*np.exp(-((v+4)/40)**2)       # deux bouffées : à l'entrée, puis à la déchirure
    fin = 1-pas_(s, 200+22*n, 270+30*n)*pas_(f, 30, 44); r = (haut+voile+bouf)*fin+mur
    d = q-cam_o; d = d/np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-3); an = np.arccos((d@axe).clip(-1, 1)); R = ouverture(f); return (BMAX*r*pas_(an+.17*n, R-.12, R+.16)*(1-.95*pas_(f, 60, 80))).astype(f4)
# ---------------------------------------------------------------- volume : lumière ajoutée et part transmise, cumulées le long de chaque rayon, par tranches de distance
class Volume:
    PRES, NP, NL = 520.0, 44, 46
    def __init__(s, cam, H, W, f, S):
        w = 400; h = int(round(w*H/W)); s.h, s.w, s.H, s.W = h, w, H, W; ra, o = cam_rays(cam, h, w); mu = (ra @ SOL).clip(-1, 1); el = np.degrees(np.arcsin(ra[..., 2].clip(-1, 1))); fa = np.exp(-np.maximum(el, 0)/2.8)[..., None]; ca = couleur_air(mu); ph = (.66*phase(mu, .66)+.34*phase(mu, .12))[..., None]
        s.t = np.r_[0, s.PRES*(np.arange(1, s.NP+1)/s.NP)**1.55, s.PRES*(LOIN/s.PRES)**(np.arange(1, s.NL+1)/s.NL)]; n = len(s.t); rg = np.random.default_rng(4000+f); jit = rg.random((h, w), dtype=f4); T, L = np.ones((h, w, 3), f4), np.zeros((h, w, 3), f4); C = np.zeros((n, h, w, 3), f4); Q = np.ones((n, h, w, 3), f4)
        axe = np.asarray(K.vers(K.CAP+5.0, -9.5), f4); KB = .0036*(1+2.2*(1-pas_(f, 44, 84)))
        for i in range(n-1):
            a, b = s.t[i], s.t[i+1]; j = (jit+i*.618) % 1; q = o+ra*(a+(b-a)*j)[..., None]; lg = b-a; ex = EXT*fa*(1+1.4*pas_(b, 6000, 16000)); num, den = ex*ca, ex
            if b <= s.PRES+1:
                if f < 82:
                    rho = banc(q, f, o, axe)
                    if rho.max() > 1e-6: om = banc(q+SOL*14, f, o, axe)*28+banc(q+SOL*46, f, o, axe)*50; so = np.exp(-.75*om)[..., None]*(.45+.55*S(q)[..., None]); num = num+rho[..., None]*(AMB*(1.0+.16*np.clip((q[..., 2:]-332)/30, -1.6, 1))+SOB*.62*ph*so); den = den+rho[..., None]
            elif (q[..., 2].min() < 190):
                rho = KB*vallee(q, f)
                if rho.max() > 1e-7: om = KB*vallee(q+SOL*90, f)*110+rho*50; num = num+rho[..., None]*(AMB+SOB*.50*ph*np.exp(-om)[..., None]); den = den+rho[..., None]
            tr = np.exp(-den*lg); L += T*(1-tr)*num/np.maximum(den, 1e-9); T *= tr; C[i+1], Q[i+1] = cv2.GaussianBlur(L, (0, 0), 1.1), cv2.GaussianBlur(T, (0, 0), 1.1)
        c = 10; r = -(-n//c); m, k = h+2, w+2; s.c, s.m, s.k = c, m, k; s.n = n
        def ranger(V): V = np.pad(V, ((0, 0), (1, 1), (1, 1), (0, 0)), "edge"); A = np.zeros((r*m, c*k, 3), f4); [A.__setitem__((slice((i//c)*m, (i//c+1)*m), slice((i % c)*k, (i % c+1)*k)), V[i]) for i in range(n)]; return A
        s.L, s.T = ranger(C), ranger(Q); s.y, s.x = np.mgrid[0:H, 0:W].astype(f4); s.x = (s.x+.5)*w/W+.5; s.y = (s.y+.5)*h/H+.5
    def lire(s, D):
        """→ L, T pour une carte de distances en pleine définition"""
        k = np.interp(D, s.t, np.arange(s.n)).astype(f4); i = np.minimum(k.astype(np.int32), s.n-2); a = (k-i)[..., None]
        def une(A, i): return cv2.remap(A, ((i % s.c)*s.k+s.x).astype(f4), ((i//s.c)*s.m+s.y).astype(f4), cv2.INTER_LINEAR)
        return une(s.L, i)*(1-a)+une(s.L, i+1)*a, une(s.T, i)*(1-a)+une(s.T, i+1)*a
def dossier_cimes(d): return next((x for x in (d+"/crete", d+"_crete") if os.path.isdir(x)), d+"/crete")
def _soleil(d):
    """part du soleil qui traverse les arbres de la crête (rayons dans la brume)"""
    def charge(): p = next(x+"/soleil" for x in (d, dossier_cimes(d)) if os.path.exists(x+"/soleil.exr")); return read_exr(p+".exr")["depth"], np.array(json.load(open(p+".json"))["matrix"], f4)
    Z, M = garde("soleil", charge); k = Z.shape[0]
    def S(q): v = q @ M[:3, :3].T+M[:3, 3]; iu, iv = (v[..., 0]*k).astype(np.int32), (v[..., 1]*k).astype(np.int32); ok = (iu >= 0) & (iu < k) & (iv >= 0) & (iv < k); return np.where(ok, v[..., 2] <= Z[iv.clip(0, k-1), iu.clip(0, k-1)]+1.5, True).astype(f4)
    return S
# ---------------------------------------------------------------- fleuve : le soleil dans les rides. Pente qu'il faut à l'eau pour renvoyer le soleil vers l'appareil, comparée à la pente du lieu
def fleuve(r, eau, rays, o, f):
    """r : eau rendue sans le reflet du soleil ; eau : part d'eau par pixel"""
    m = eau > .02
    if not m.any(): return r
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; ra = rays[y0:y1, x0:x1]; t = (K.EAU-o[2])/np.minimum(ra[..., 2], -1e-3); q = o+ra*t[..., None]; X, Y = q[..., 0], q[..., 1]; W = r.shape[1]; px = t*36/30/W                         # mètres par pixel, en travers
    h = SOL-ra; h = h/np.linalg.norm(h, axis=-1, keepdims=True); hx, hy = -h[..., 0]/h[..., 2], -h[..., 1]/h[..., 2]
    G = garde("courant", lambda: cv2.imread(K.DON+"/courant.png")[..., ::-1].astype(f4)/255); g = carte(G, "fleuve", X, Y)
    def rides(L, k): u = np.stack([X+.35*f, Y+.2*f, np.full_like(X, L*(.13*k)+f*L*.012)], -1); at = np.clip(1.6-px*70/L, 0, 1); return bruit3(u, L, 21+k, 1.0, 1.3)*at, bruit3(u+v3(37*L, 11*L, 0), L, 21+k, 1.0, 1.3)*at
    a1, b1 = rides(900, 0); a2, b2 = rides(170, 1); a3, b3 = rides(38, 2); sx, sy = .012*a1+.020*a2+.030*a3, .012*b1+.020*b2+.030*b3
    sg = .050+.060*pas_(g[..., 1]*.6+g[..., 2]*.4, .28, .74)+.00002*t; dx, dy = hx-sx, hy-sy; e = np.exp(-(dx*dx+dy*dy)/(2*sg*sg))/(2*math.pi*sg*sg); co = np.clip(-ra[..., 2], .05, 1); F = .02+.98*(1-np.clip((h*SOL).sum(-1), 0, 1))**5; I = F*e/(4*co)*9.0*nuages(X, Y, f)
    I = 2.6*I/(I+9.0)+.012*I; r = r.copy(); r[y0:y1, x0:x1] += (eau[y0:y1, x0:x1]*I)[..., None]*(v3(1.0, .74, .40)*(1-pas_(I, .8, 3.2)*.35)[..., None]+v3(1, .92, .74)*(pas_(I, .8, 3.2)*.35)[..., None]); return r
# ---------------------------------------------------------------- assemblage
def flou(r, P, f, W): return RP.motion_blur(r, P, K.cam(f-1), K.cam(f+1), .5, 11, 80*W/1600)
def surface(P, a, rays, o, W):
    """distance et part d'eau de chaque pixel. Près : la passe Position. Loin, en vue rasante, elle ne vaut plus rien pixel par pixel : plan du fleuve et carte des rives, cimes comprises"""
    dz = np.minimum(rays[..., 2], -1e-4); tp = np.minimum((K.EAU-o[2])/dz, LOIN).astype(f4); bas = rays[..., 2] < -.004; D = np.where(a > .04, np.linalg.norm(P-o, axis=-1), LOIN).astype(f4); D = np.where(bas & (a > .04), np.clip(D, tp*.70, tp), np.where(a > .04, np.maximum(D, 12000), LOIN)); k = pas_(tp, 3200, 5200); D = D*(1-k)+np.minimum(D, tp)*k
    e = ((a > .5) & (np.abs(P[..., 2]-K.EAU) < .15)).astype(f4); e = cv2.GaussianBlur(e, (0, 0), .45*W/1600+.05)
    if k.max() > 0:
        z = don("relief.npz"); df = z["dl"]; q = o+rays*tp[..., None]; v = np.ones_like(e); ec = 5+tp/1333*1600/W*.8
        for h in (0, 8, 16, 24): t = tp*(1-h/(o[2]-K.EAU)); X, Y = o[0]+rays[..., 0]*t, o[1]+rays[..., 1]*t; v = np.minimum(v, np.clip(.5-carte(df, "loin", X, Y)/(2*ec), 0, 1))
        e = e*(1-k)+v*k*bas
    return D, e*(a > .5)
def fini(E, cam, f, d):
    H, W = E["rgb"].shape[:2]; rays, o = cam_rays(cam, H, W); mu = (rays @ SOL).clip(-1, 1); vide = f < K.F_PAYSAGE; far = o+rays*LOIN
    if vide: a, C, P = np.zeros((H, W), f4), np.zeros((H, W, 3), f4), far
    else: a, C = np.clip(E["alpha"], 0, 1), E["rgb"]; P = E["pos"] if "suite" in E else RP.clean_pos(E, cam, LOIN)[0]; C, a, P = np.nan_to_num(C), np.nan_to_num(a), np.nan_to_num(P)
    D, eau = surface(P, a, rays, o, W) if not vide else (np.full((H, W), LOIN, f4), None); P = o+rays*D[..., None]; V = Volume(cam, H, W, f, _soleil(d) if f < 82 else None)
    # paysage : ombres de nuages, soleil sur l'eau, air et brumes
    if not vide:
        nu = nuages(P[..., 0], P[..., 1], f)*(1-eau)+eau; C = C*(nu[..., None]*(1-(1-nu[..., None])*v3(.10, .04, -.08))); C = fleuve(C, eau, rays, o, f)
    L, T = V.lire(D); r = C*T+a[..., None]*L
    if (a < .999).any():
        L, T = V.lire(np.full((H, W), LOIN, f4)); an = np.degrees(np.arccos(mu)); disc = (14.0*(1-pas_(an, .24, .36))+1.1*np.exp(-an/.8))[..., None]*v3(1, .84, .62); r = r+(1-a[..., None])*(garde_ciel(cam, H, W)*T+disc*T**.55+L)
    r = flou(r, np.where((a > .04)[..., None], P, far), f, W)
    # cimes de la crête
    p = dossier_cimes(d)+"/%04d.exr" % f
    if f <= K.F_CRETE and os.path.exists(p):
        X = read_exr(p); ac = np.clip(X["alpha"], 0, 1)[..., None]
        if ac.max() > .01: Pc, _ = RP.fill_pos(X, cam); L, T = V.lire(np.linalg.norm(Pc-o, axis=-1).astype(f4)); q = flou(np.concatenate([X["rgb"]*T+ac*L, ac], -1).astype(f4), Pc, f, W); r = q[..., :3]+(1-q[..., 3:])*r
    r = bloom(r, .10, (3, 10, 32, 110)); r = aberration(vignette(r, .20), .4*W/1600); return etal(r, f)
def garde_ciel(cam, H, W): return RP.sky(cam, H, W, K.DON+"/ciel.hdr", K.CIEL_ROT)
def etal(r, f):
    """étalonnage : ombres un peu froides, lumières chaudes, contraste de cinéma"""
    t = np.clip((np.log2(r@LUM+1e-4)-np.log2(.20))/3.2+.5, 0, 1)[..., None]; r = r*((1-t)*v3(.93, 1., 1.10)+t*v3(1.06, 1., .91)); im = to_display(r, "AgX - Medium High Contrast", exposure=float(os.environ.get("EXPO", "-.35"))); g = (im@LUM)[..., None]; return (g+(im-g)*1.10).clip(0, 1)
