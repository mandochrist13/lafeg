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
def planche(seed=3, pente=1.85, fin=.42):
    def faire():
        r = np.random.default_rng(seed); n = NV; f = np.fft.rfftn(r.normal(size=(n, n, n)).astype(f4)); k = np.sqrt(np.add.outer(np.add.outer(np.fft.fftfreq(n)**2, np.fft.fftfreq(n)**2), np.fft.rfftfreq(n)**2))*n; v = np.fft.irfftn(f*np.where(k > .5, np.maximum(k, 1.6)**-pente, 0)*(k < n*fin), s=(n, n, n)); v = ((v-v.mean())/v.std()).astype(f4)
        P = np.pad(v, ((0, 0), (1, 1), (1, 1)), "wrap"); m = n+2; at = np.zeros((8*m, 16*m), f4)
        for i in range(n): at[(i//16)*m:(i//16+1)*m, (i % 16)*m:(i % 16+1)*m] = P[i]
        return at
    return garde(("v", seed, pente, fin), faire)
def bruit3(q, L, seed=3, plat=1.6, pente=1.85, fin=.42):
    """bruit (moyenne 0, écart type 1) au point q ; L : période en mètres ; plat : étirement horizontal"""
    at = planche(seed, pente, fin); m = NV+2; x, y, z = (np.mod(q[..., i]*(NV/L)*(plat if i == 2 else 1), NV) for i in range(3)); k = np.floor(z).astype(np.int32) % NV; a = (z-np.floor(z)).astype(f4); x, y = x+.5, y+.5
    def une(k): return cv2.remap(at, ((k % 16)*m+x).astype(f4), ((k//16)*m+y).astype(f4), cv2.INTER_LINEAR)
    return une(k)*(1-a)+une((k+1) % NV)*a
def phase(mu, g): return (1-g*g)/np.power(1+g*g-2*g*mu, 1.5)
def carte(A, g, x, y):
    """lecture bilinéaire d'une carte (n° de ligne 0 au nord) aux points x, y"""
    x0, x1, y0, y1, _ = K.GRILLES[g]; m = (x1-x0)/A.shape[1]; return cv2.remap(A, ((x-x0)/m-.5).astype(f4), ((y1-y)/m-.5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# ---------------------------------------------------------------- lumière de l'air et des brumes
EXT = v3(1/13500, 1/11200, 1/8600)
def couleur_air(mu): return v3(.235, .330, .455)+v3(1.00, .70, .385)*(.072*phase(mu, .76)+.050*phase(mu, .38))[..., None]
AMB, SOB = v3(.33, .42, .54), v3(1.34, .95, .555)      # vallée
AMB_C, SOB_C = v3(.235, .315, .425), v3(1.46, 1.12, .745)     # crête : plus blanche, ombres plus froides
# ---------------------------------------------------------------- brume basse de la vallée ; nuages
def colonne(z): return np.where(z < 8, z, 8+26*(1-np.exp(-np.maximum(z-8, 0)/26)))
def vallee(qa, qb, f):
    """densité relative moyenne de la brume basse entre deux points d'un rayon (profil vertical intégré exactement : aucun grain) ; z compté depuis le fleuve"""
    q = (qa+qb)/2; za, zb = qa[..., 2]-K.EAU, qb[..., 2]-K.EAU; dz = zb-za; pr = np.where(np.abs(dz) > .5, (colonne(zb)-colonne(za))/np.where(np.abs(dz) > .5, dz, 1), np.exp(-np.maximum((za+zb)/2-8, 0)/26)); z = np.clip((za+zb)/2, 0, 200)
    a = carte(don("brume.npy"), "loin", q[..., 0], q[..., 1]); u, w = q[..., 0]*.80+q[..., 1]*.60+.6*f, -q[..., 0]*.60+q[..., 1]*.80; e = np.stack([u, w, np.full_like(u, 77.0)], -1).astype(f4); u = u+130*bruit3(e, 1700, 7, 1.0, 2.2, .10); w = w+110*bruit3(e+v3(500, 900, 300), 1500, 7, 1.0, 2.2, .10)      # nappes étirées par la brise, bords tordus
    n = bruit3(np.stack([u/3.0, w, .35*z], -1).astype(f4), 1000, 3, 2.6, 1.85, .16); a = np.clip(a+.40*n-.10*np.maximum(z-30, 0)/40, 0, 1.6); return (a*a*np.maximum(pr, 0)).astype(f4)
def nuages(x, y, f):
    """part du soleil laissée par les nuages (0,35 à 1) : la ville et la nappe d'or restent au soleil"""
    q = np.stack([x+1.2*f, y+.6*f, np.full_like(x, 210.0)], -1); n = bruit3(q, 9000, 11, 1.0, 2.3); cl = np.exp(-(((x+600)/1500)**2+((y+300)/1300)**2)**2); return .38+.62*pas_(n+1.5*cl, -.55, .55)
# ---------------------------------------------------------------- banc de brume de la crête : l'appareil le traverse, il se déchire à l'image 41
BMAX = .032
def ouverture(f): return -.14+1.6*pas_(f, 26, 63)**1.15                                       # rayon de la déchirure (radians), autour de la nappe d'or
def banc(q, f, cam_o, axe):
    s, v = (q-DEB)@AV, q[..., 2]-352.0; sc = K.avance(f)
    n = .72*bruit3(q+v3(.10*f, .06*f, 0), 300, 3, 1.5, 1.85, .16)+.42*bruit3(q+v3(.2*f, 0, .05*f), 84, 5, 1.3, 1.85, .11)
    haut = np.clip(-(v+17-8*n)/15, 0, 1)                                                        # mer de brume : dense sous les cimes, effilochée à leur hauteur
    voile = .075*np.exp(-np.maximum(v-4, 0)/34)*np.clip(.8+.9*n, 0, 2.4)                         # brume claire à la hauteur de l'appareil
    mur = .62*pas_(s-sc, 85, 230)*np.exp(-np.maximum(v-10, 0)/30)*np.clip(.95+.35*n, .3, 2)*(1-pas_(f, 30, 51))      # au loin, la vallée reste cachée
    bouf = .75*np.exp(-((s-2)/18)**2)*np.clip(.9+.5*n, 0, 2)*np.exp(-((v+2)/34)**2)+.80*np.exp(-((s-150)/26)**2)*pas_(n, -.9, .6)*np.exp(-((v+4)/40)**2)       # deux bouffées : à l'entrée, puis à la déchirure
    fin = 1-pas_(s, 200+22*n, 270+30*n)*pas_(f, 26, 40); r = (haut+voile+bouf)*fin+mur
    d = q-cam_o; d = d/np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-3); an = np.arccos((d@axe).clip(-1, 1)); R = ouverture(f); return (BMAX*r*pas_(an+.17*n, R-.12, R+.16)*(1-.95*pas_(f, 50, 72))).astype(f4)
# ---------------------------------------------------------------- volume : lumière ajoutée et part transmise, cumulées le long de chaque rayon, par tranches de distance
class Volume:
    PRES, NP, NL = 520.0, 52, 46
    def __init__(s, cam, H, W, f, S):
        w = 400; h = int(round(w*H/W)); s.h, s.w, s.H, s.W = h, w, H, W; ra, o = cam_rays(cam, h, w); mu = (ra @ SOL).clip(-1, 1); el = np.degrees(np.arcsin(ra[..., 2].clip(-1, 1))); fa = np.exp(-np.maximum(el, 0)/2.8)[..., None]; ca = couleur_air(mu); ph = (.66*phase(mu, .66)+.34*phase(mu, .12))[..., None]; phc = (.24*phase(mu, .86)+.42*phase(mu, .60)+.34*phase(mu, .10))[..., None]
        s.t = np.r_[0, s.PRES*(np.arange(1, s.NP+1)/s.NP)**1.55, s.PRES*(LOIN/s.PRES)**(np.arange(1, s.NL+1)/s.NL)]; n = len(s.t); jit = np.random.default_rng(4000).random((h, w), dtype=f4); T, L = np.ones((h, w, 3), f4), np.zeros((h, w, 3), f4); C = np.zeros((n, h, w, 3), f4); Q = np.ones((n, h, w, 3), f4)
        axe = np.asarray(K.vers(K.CAP+5.0, -9.5), f4); KB = .0036*(1+1.6*(1-pas_(f, 40, 78)))
        for i in range(n-1):
            a, b = s.t[i], s.t[i+1]; q = o+ra*((a+b)/2); lg = b-a; ex = EXT*fa*(1+1.4*pas_(b, 6000, 16000)); num, den = ex*ca, ex
            if b <= s.PRES+1:
                if f < 82:
                    rho = banc(q, f, o, axe)
                    if rho.max() > 1e-6: om = banc(q+SOL*12, f, o, axe)*24+banc(q+SOL*42, f, o, axe)*52; so = np.exp(-1.05*om)[..., None]*(.30+.70*S(o+ra*(a+lg*((jit+i*.618) % 1))[..., None])[..., None]); num = num+rho[..., None]*(AMB_C*(1.0+.22*np.clip((q[..., 2:]-334)/26, -1.8, 1.2))+SOB_C*.60*phc*so); den = den+rho[..., None]
            elif (q[..., 2].min() < 190):
                qa, qb = o+ra*a, o+ra*b; rho = KB*vallee(qa, qb, f)
                if rho.max() > 1e-7: om = KB*vallee(qa+SOL*90, qb+SOL*90, f)*110+rho*50; num = num+rho[..., None]*(AMB+SOB*.50*ph*np.exp(-om)[..., None]); den = den+rho[..., None]
            tr = np.exp(-den*lg); L += T*(1-tr)*num/np.maximum(den, 1e-9); T *= tr; C[i+1], Q[i+1] = cv2.GaussianBlur(L, (0, 0), 1.3), cv2.GaussianBlur(T, (0, 0), .9)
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
def sillages(X, Y, f, t):
    """pentes (x, y), calme et écume laissés par les bateaux : ondes de Kelvin précalculées (n5_prep.py)"""
    sx, sy, calme, ecume = (np.zeros_like(X) for _ in range(4)); KE = don("kelvin.npy")
    for g, x, y, c, v in K.bateaux(f):
        fx, fy = math.sin(c), math.cos(c); a = -((X-x)*fx+(Y-y)*fy)-(4 if g == "pirogue" else 11); b = (X-x)*fy-(Y-y)*fx; ok = (a > 0) & (a < 440) & (np.abs(b) < 118)
        if not ok.any(): continue
        a = np.clip(a, 0, 500); e = max((v/5.0)**2, .35); u = cv2.remap(KE, (b/e/.5+240).astype(f4), (np.maximum(a, 0)/e/.5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)*(ok*np.clip(1.5-t/2600, 0, 1)*(.075 if g == "pirogue" else .085))[..., None]
        sx += -u[..., 0]*fx+u[..., 1]*fy; sy += -u[..., 0]*fy-u[..., 1]*fx
        lar = (.6 if g == "pirogue" else 3.4)+.018*a; k = np.exp(-np.minimum((b/lar)**2, 60))*ok*np.clip(a/3, 0, 1); calme += k*np.exp(-a/260); ecume += k*np.exp(-a/(13 if g == "pirogue" else 26))
    return sx, sy, np.minimum(calme, 1), np.minimum(ecume, 1)
def fleuve(r, eau, rays, o, f):
    """r : eau rendue sans le reflet du soleil ; eau : part d'eau par pixel"""
    m = eau > .02
    if not m.any(): return r
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; ra = rays[y0:y1, x0:x1]; t = (K.EAU-o[2])/np.minimum(ra[..., 2], -1e-3); q = o+ra*t[..., None]; X, Y = q[..., 0], q[..., 1]; W = r.shape[1]; px = t*36/30/W                         # mètres par pixel, en travers
    h = SOL-ra; h = h/np.linalg.norm(h, axis=-1, keepdims=True); hx, hy = -h[..., 0]/h[..., 2], -h[..., 1]/h[..., 2]
    G = garde("courant", lambda: cv2.imread(K.DON+"/courant.png")[..., ::-1].astype(f4)/255); g = carte(G, "fleuve", X, Y)
    def rides(L, k): u = np.stack([X+.35*f, Y+.2*f, np.full_like(X, L*(.13*k)+f*L*.012)], -1); at = np.clip(1.6-px*70/L, 0, 1); return bruit3(u, L, 21+k, 1.0, 1.3)*at, bruit3(u+v3(37*L, 11*L, 0), L, 21+k, 1.0, 1.3)*at
    a1, b1 = rides(900, 0); a2, b2 = rides(170, 1); a3, b3 = rides(38, 2); wx, wy, calme, ecume = sillages(X, Y, f, t); sx, sy = .010*a1+.018*a2+.030*a3+wx, .010*b1+.018*b2+.030*b3+wy
    ri = bruit3(np.stack([X+1.5*f, Y+.8*f, np.full_like(X, 90.0)], -1), 1500, 31, 1.0, 1.7); vent = pas_(g[..., 1]*.45+g[..., 2]*.55+.085*ri, .34, .66); sg = (.034+.078*vent+.000018*t)*(1-.35*calme); dx, dy = hx-sx, hy-sy; e = np.exp(-(dx*dx+dy*dy)/(2*sg*sg))/(2*math.pi*sg*sg); co = np.clip(-ra[..., 2], .05, 1); F = .02+.98*(1-np.clip((h*SOL).sum(-1), 0, 1))**5; I = F*e/(4*co)*9.0*nuages(X, Y, f); ea = eau[y0:y1, x0:x1]
    # le ciel dans l'eau : une face penchée vers l'horizon clair s'allume, l'autre s'éteint ; stries du courant ; écume
    hz = ra[..., :2]/np.maximum(np.linalg.norm(ra[..., :2], axis=-1, keepdims=True), 1e-4); pente = sx*hz[..., 0]+sy*hz[..., 1]; k = np.clip(1-2.4*pente, .5, 1.7)*(1+.20*(.45*g[..., 0]+.55*g[..., 1]-.5)*2-.10*(vent-.5)); r = r.copy(); z = r[y0:y1, x0:x1]; z = z*(1+ea[..., None]*(k[..., None]-1))+(ea*ecume*.42)[..., None]*v3(.95, .95, .92)
    I = OR*(I/(I+7.0))+.022*np.minimum(I, 60); k = pas_(I, 1.4, OR*1.05)[..., None]; r[y0:y1, x0:x1] = z+(ea*I)[..., None]*(v3(1.0, .64, .25)*(1-k)+v3(1.0, .79, .46)*k); return r
OR = 7.0                                                                  # force de la nappe d'or
# ---------------------------------------------------------------- pirogues et bac : quelques facettes, assez pour vingt pixels
def coque(L, B, H, n=8):
    t = np.linspace(-1, 1, n+1); b = B/2*np.clip(1-np.abs(t)**2.6, .06, 1); z = H*(.62+.38*np.abs(t)**2.2); x = t*L/2; q = []
    for i in range(n):
        for s_ in (-1, 1): q.append(([(x[i], s_*b[i]*.72, 0), (x[i+1], s_*b[i+1]*.72, 0), (x[i+1], s_*b[i+1], z[i+1]), (x[i], s_*b[i], z[i])], 0))
        q.append(([(x[i], -b[i], z[i]*.55), (x[i+1], -b[i+1], z[i+1]*.55), (x[i+1], b[i+1], z[i+1]*.55), (x[i], b[i], z[i]*.55)], 1))
    return q
def pave(x, y, z, lx, ly, lz, c): X = [(x+i*lx/2, y+j*ly/2, z+k*lz) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return [([X[i] for i in F], c) for F in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
def modele(g, k):
    if g == "pirogue":
        q = coque(12.5, 1.45, .75); P = [(-4.6, 2), (-1.2, 3), (.6, 4), (2.4, 5)][:3+k % 2]
        for x, c in P: q += pave(x, .1*(-1)**c, .35, .42, .50, .62, c)+pave(x, .1*(-1)**c, .97, .26, .26, .28, 6)
        return q+pave(-5.9, 0, .3, .5, .35, .75, 7), [v3(.075, .055, .04), v3(.11, .085, .06), v3(.42, .40, .36), v3(.30, .06, .05), v3(.07, .13, .30), v3(.45, .33, .08), v3(.03, .022, .018), v3(.05, .05, .055)]
    q = pave(0, 0, .1, 25, 8.4, 1.1, 0)+pave(14.5, 0, .7, 5.5, 5.4, .22, 0)+pave(-14.5, 0, .7, 5.5, 5.4, .22, 0)+pave(-1, 5.4, .3, 8, 2.4, 1.3, 1)+pave(-1, 5.4, 1.6, 4.6, 2.0, 2.3, 2)+pave(-4.8, -1.3, 1.2, 4.6, 1.8, 1.55, 3)+pave(2.0, 1.2, 1.2, 7.2, 2.4, 2.9, 4)+pave(6.6, -1.5, 1.2, 4.3, 1.75, 1.5, 5)
    return q, [v3(.16, .15, .14), v3(.10, .11, .13), v3(.55, .54, .50), v3(.50, .50, .48), v3(.42, .38, .30), v3(.24, .05, .04)]
def bateaux(r, cam, rays, o, f, a_eau):
    H, W = r.shape[:2]; N = 5; r = r.copy()
    for i, (g, x, y, c, v) in enumerate(K.bateaux(f)):
        q, cols = garde(("bateau", i), lambda: modele(g, i)); A, u = v3(math.sin(c), math.cos(c), 0), v3(math.cos(c), -math.sin(c), 0); V = np.array([p for p, _ in q], f4); P = v3(x, y, K.EAU)+V[..., :1]*A+V[..., 1:2]*u+V[..., 2:]*v3(0, 0, 1); n = np.cross(P[:, 1]-P[:, 0], P[:, 3]-P[:, 0]); n = n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); ve = o-P.mean(1); d = np.linalg.norm(ve, axis=-1); n = np.where((n*ve).sum(-1, keepdims=True) < 0, -n, n)
        px, py, _ = RP.project(P, cam, H, W); x0, x1, y0, y1 = int(px.min())-3, int(px.max())+4, int(py.min())-3, int(py.max())+6
        if x0 < 1 or y0 < 1 or x1 > W-2 or y1 > H-2 or a_eau[min(H-1, max(0, int(py.mean()))), min(W-1, max(0, int(px.mean())))] < .3: continue
        col = np.array([cols[c_] for _, c_ in q])*(v3(.62, .74, .90)*(.62+.38*n[:, 2:])+v3(3.0, 2.3, 1.55)*np.maximum(n @ SOL, 0)[:, None]); im = np.zeros(((y1-y0)*N, (x1-x0)*N, 4), f4); pts = lambda px, py: np.round(np.stack([(px-x0+.5)*N, (py-y0+.5)*N], -1)).astype(np.int32)
        R = P.copy(); R[..., 2] = 2*K.EAU-R[..., 2]*1.0; rx, ry, _ = RP.project(R, cam, H, W)
        for j in range(len(q)): cv2.fillConvexPoly(im, pts(rx[j], ry[j]), (.030, .030, .024, .62))
        im = cv2.GaussianBlur(im, (0, 0), N*.7)
        for j in np.argsort(-d): cv2.fillConvexPoly(im, pts(px[j], py[j]), (*(float(z) for z in col[j]), 1.0))
        im = cv2.resize(im, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA); z = r[y0:y1, x0:x1]; r[y0:y1, x0:x1] = z*(1-im[..., 3:])+im[..., :3]*np.where(im[..., 3:] > 0, 1, 0)
    return r
def aigrettes(r, cam, f):
    """petit vol d'oiseaux blancs, ailes à contre-jour"""
    A = K.aigrettes(f)
    if A is None: return r
    P, c, bat = A; H, W = r.shape[:2]; N = 6; av, dr, z = v3(math.sin(c), math.cos(c), 0), v3(math.cos(c), -math.sin(c), 0), v3(0, 0, 1); r = r.copy()
    for p, b in zip(P.astype(f4), bat):
        Q = [[p+av*.42, p+dr*.09, p-av*.48, p-dr*.09]]
        for s_ in (-1, 1): e1 = p+s_*dr*.36*math.cos(b)+z*.36*math.sin(b); b2 = b*.55-.10; e2 = e1+s_*dr*.44*math.cos(b2)+z*.44*math.sin(b2)-av*.10; Q += [[p+av*.17, e1+av*.13, e1-av*.15, p-av*.13], [e1+av*.13, e2+av*.02, e2-av*.05, e1-av*.15]]
        px, py, d = RP.project(np.array(Q, f4), cam, H, W); x0, x1, y0, y1 = int(px.min())-2, int(px.max())+3, int(py.min())-2, int(py.max())+3
        if x0 < 1 or y0 < 1 or x1 > W-2 or y1 > H-2: continue
        m = np.zeros(((y1-y0)*N, (x1-x0)*N), f4); [cv2.fillConvexPoly(m, np.round(np.stack([(qx-x0+.5)*N, (qy-y0+.5)*N], -1)).astype(np.int32), k_) for qx, qy, k_ in zip(px, py, (.62, 1.0, .92, 1.0, .92))]; m = cv2.resize(m, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA)[..., None]; r[y0:y1, x0:x1] = r[y0:y1, x0:x1]*(1-np.minimum(m*1.05, 1))+m*v3(1.02, .93, .78)
    return r
# ---------------------------------------------------------------- assemblage
def flou(r, P, f, W, n=11): return RP.motion_blur(r, P, K.cam(f-1), K.cam(f+1), .5, n, 80*W/1600)        # n = positions moyennées : 45 pour les cimes toutes proches (80 pixels de filé), sinon on voit des hachures
# (médiane 3x3 sur la part d'eau : sans elle, un pixel sur deux au bord des arbres est pris pour de l'eau et brille)
def surface(P, a, C, rays, o, W):
    """distance et part d'eau de chaque pixel. Près : la passe Position. Loin, en vue rasante, elle ne vaut plus rien pixel par pixel (elle vient en plus d'images recalées) : on suit le rayon jusqu'au
    dessus du paysage (sol et cimes, n5_prep.py), l'eau étant ce qui reste sous 21 m et qui brille"""
    H = P.shape[0]; dz = np.minimum(rays[..., 2], -1e-4); tp = np.minimum((K.EAU-o[2])/dz, LOIN).astype(f4); D = np.where(a > .04, np.linalg.norm(P-o, axis=-1), LOIN).astype(f4); lim = 2.43*W*K.FOC/36; k = pas_(tp, .78*lim, 1.15*lim)
    e = ((a > .5) & (np.abs(P[..., 2]-K.EAU) < .15)).astype(f4); e = cv2.GaussianBlur(cv2.medianBlur(e, 3), (0, 0), .75*W/1600+.05); D = np.where((a > .04) & (rays[..., 2] < -.004), np.clip(D, 0, tp), D); m = (k > 0) & (rays[..., 2] < -.004)
    if m.any():
        ys = np.nonzero(m.any(1))[0]; y0, y1 = ys.min(), ys.max()+1; R, q = rays[y0:y1], tp[y0:y1]; Z = don("toit.npz"); hau = 185*(1-np.linspace(0, 1, 30))**1.6; pre = np.full(q.shape, -1e3, f4); tk = np.zeros_like(q); T = q.copy(); fini_ = np.zeros(q.shape, bool)
        for h in hau:
            t = np.minimum(q*(1-h/(o[2]-K.EAU)), LOIN); X, Y = o[0]+R[..., 0]*t, o[1]+R[..., 1]*t; x0, x1, yy0, yy1, _ = K.GRILLES["fleuve"]; de = (X > x0+60) & (X < x1-60) & (Y > yy0+60) & (Y < yy1-60); S = np.where(de, carte(Z["f"], "fleuve", X, Y), carte(Z["l"], "loin", X, Y))-(h+K.EAU); hit = (S >= 0) & ~fini_; w = np.clip(-pre/np.maximum(S-pre, 1e-3), 0, 1); T = np.where(hit, tk+(t-tk)*w, T); fini_ |= S >= 0; pre, tk = S, t
        T = np.exp(cv2.GaussianBlur(np.log(np.maximum(T, 1)), (0, 0), .9*W/1600+.1)); k_ = k[y0:y1]; D[y0:y1] = np.where(a[y0:y1] > .04, D[y0:y1]*(1-k_)+T*k_, D[y0:y1]); v = cv2.GaussianBlur((~fini_).astype(f4), (0, 0), .45*W/1600+.05)*pas_(C[y0:y1]@LUM, .06, .15); e[y0:y1] = e[y0:y1]*(1-k_)+v*k_
    D = np.where((a > .04) & (rays[..., 2] >= -.004), LOIN*.8, D); return D, e*(a > .5)
def fini(E, cam, f, d):
    H, W = E["rgb"].shape[:2]; rays, o = cam_rays(cam, H, W); mu = (rays @ SOL).clip(-1, 1); vide = f < K.F_PAYSAGE; far = o+rays*LOIN
    if vide: a, C, P = np.zeros((H, W), f4), np.zeros((H, W, 3), f4), far
    else: a, C = np.clip(E["alpha"], 0, 1), E["rgb"]; P = E["pos"] if "suite" in E else RP.clean_pos(E, cam, LOIN)[0]; C, a, P = np.nan_to_num(C), np.nan_to_num(a), np.nan_to_num(P)
    D, eau = surface(P, a, C, rays, o, W) if not vide else (np.full((H, W), LOIN, f4), None); P = o+rays*D[..., None]; V = Volume(cam, H, W, f, _soleil(d) if f < 82 else None)
    # paysage : ombres de nuages, soleil sur l'eau, air et brumes
    if not vide:
        nu = nuages(P[..., 0], P[..., 1], f)*(1-eau)+eau; C = C*(nu[..., None]*(1-(1-nu[..., None])*v3(.10, .04, -.08))); C = C*(1+.95*(1-eau))[..., None]; C = fleuve(C, eau, rays, o, f); C = bateaux(C, cam, rays, o, f, eau)
    L, T = V.lire(cv2.GaussianBlur(cv2.medianBlur(D.astype(f4), 5), (0, 0), .6*W/1600+.05) if not vide else D); r = C*T+a[..., None]*L     # distance lissée : la brume ne pointille plus les cimes
    if (a < .999).any():
        L, T = V.lire(np.full((H, W), LOIN, f4)); an = np.degrees(np.arccos(mu)); disc = (60.0*(1-pas_(an, .22, .34))+3.0*np.exp(-an/.7)+.8*np.exp(-an/2.4))[..., None]*v3(1, .86, .64); r = r+(1-a[..., None])*(garde_ciel(cam, H, W)*T+disc*T**.55+L)
    r = aigrettes(flou(r, np.where((a > .04)[..., None], P, far), f, W), cam, f)
    # cimes de la crête
    p = dossier_cimes(d)+"/%04d.exr" % f
    if f <= K.F_CRETE and os.path.exists(p):
        X = read_exr(p); ac = np.clip(X["alpha"], 0, 1)[..., None]
        if ac.max() > .01: Pc, _ = RP.fill_pos(X, cam); L, T = V.lire(np.linalg.norm(Pc-o, axis=-1).astype(f4)); Y_ = X["rgb"]*1.35; Y_ = Y_/(1+.45*(Y_@LUM))[..., None]; q = flou(np.concatenate([Y_*T+ac*L, ac], -1).astype(f4), Pc, f, W, 45); r = q[..., :3]+(1-q[..., 3:])*r
    r = bloom(r, .10, (3, 10, 32, 110)); r = aberration(vignette(r, .20), .4*W/1600); return etal(r, f, eau)
def garde_ciel(cam, H, W): return RP.sky(cam, H, W, K.DON+"/ciel.hdr", K.CIEL_ROT)
def etal(r, f, eau=None):
    """étalonnage : ombres froides, lumières dorées, contraste de cinéma ; l'or reste doré, les blancs gardent de la matière"""
    y = np.log2(r@LUM+1e-4); t = pas_(y, -4.2, 1.0)[..., None]; k = float(pas_(f, 30, 72)); r = r*((1-t)*v3(.88, 1., 1.16)+t*(v3(1.02, 1., .965)*(1-k)+v3(1.07, 1., .88)*k)); r = r*(2.0**(.34*np.tanh((y-math.log2(.24))/1.6)))[..., None]; im = to_display(r, "AgX - Medium High Contrast", exposure=float(os.environ.get("EXPO", "0"))-.95+.40*k+.38*(1-float(pas_(f, 1, 13)))); g = (im@LUM)[..., None]; im = g+(im-g)*(1.12+.12*k)
    m = .45*k if eau is None else (.40+.60*cv2.GaussianBlur(eau, (0, 0), 2))[..., None]*k; h = m*pas_(g, .52, .92)*pas_(im[..., :1]-im[..., 2:], .015, .16); im = im*(1-h*v3(.0, .030, .135)-(1-k)*pas_(g, .55, .95)*v3(-.004, .010, .060)); g = np.maximum(im@LUM, 1e-4)[..., None]; e = np.where(g > .78, .78+.15*(1-np.exp(-(g-.78)/.15)), g); return (im*e/g).clip(0, 1)
