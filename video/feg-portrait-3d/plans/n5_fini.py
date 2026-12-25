"""Finition du plan n5 : air bleuté, brume basse en nappes sur la forêt et l'eau, banc de brume que l'appareil traverse et qui se déchire sur « Lambaréné »,
scintillement du soleil sur le fleuve, pirogues et bac avec leur sillage, disque du soleil dans la brume, flou de mouvement, halo, étalonnage. Rien n'est tiré au hasard d'une image à l'autre."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import reproj as RP, n5_commun as K
GRAIN = .008; f4 = np.float32; LUM = np.array([.2126, .7152, .0722], f4); SOL = np.asarray(K.SUN, f4); _c = {}
AV, DR, DEB = (np.asarray(v, f4) for v in (K.AV, K.DR, K.DEBUT))
def pas_(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def don(n):
    if n not in _c: _c[n] = np.load(K.DON+"/"+n)
    return _c[n]
# ---------------------------------------------------------------- bruit : volume périodique rangé en planche, lu en bilinéaire (deux tranches mêlées)
NV = 128
def planche(seed=3, pente=1.85):
    if ("v", seed) not in _c:
        r = np.random.default_rng(seed); n = NV; f = np.fft.rfftn(r.normal(size=(n, n, n)).astype(f4)); k = np.sqrt(np.add.outer(np.add.outer(np.fft.fftfreq(n)**2, np.fft.fftfreq(n)**2), np.fft.rfftfreq(n)**2))*n; v = np.fft.irfftn(f*np.where(k > .5, np.maximum(k, 1.6)**-pente, 0)*(k < n*.42), s=(n, n, n)); v = ((v-v.mean())/v.std()).astype(f4)
        P = np.pad(v, ((0, 0), (1, 1), (1, 1)), "wrap"); m = n+2; at = np.zeros((8*m, 16*m), f4)
        for i in range(n): at[(i//16)*m:(i//16+1)*m, (i % 16)*m:(i % 16+1)*m] = P[i]
        _c[("v", seed)] = at
    return _c[("v", seed)]
def bruit3(q, L, seed=3, plat=1.6):
    """bruit (moyenne 0, écart type 1) au point q ; L : période en mètres ; plat : étirement horizontal"""
    at = planche(seed); m = NV+2; x, y, z = (np.mod(q[..., i]*(NV/L)*(plat if i == 2 else 1), NV) for i in range(3)); k = np.floor(z).astype(np.int32) % NV; a = (z-np.floor(z)).astype(f4); x, y = x+.5, y+.5
    def une(k): return cv2.remap(at, ((k % 16)*m+x).astype(f4), ((k//16)*m+y).astype(f4), cv2.INTER_LINEAR)
    return une(k)*(1-a)+une((k+1) % NV)*a
def phase(mu, g): return (1-g*g)/np.power(1+g*g-2*g*mu, 1.5)
# ---------------------------------------------------------------- air : perspective aérienne, plus dense près du sol
HAZE = np.array([.300, .375, .465], f4); HSOL = np.array([1.00, .74, .47], f4); EXT = np.array([1/12500, 1/10500, 1/8200], f4)
def couleur_air(mu): return HAZE+HSOL*(.055*phase(mu, .72)+.030*phase(mu, .35))[..., None]
def air(r, dist, mu, f): T = np.exp(-dist[..., None]*EXT*1.0); return r*T+couleur_air(mu)*(1-T)
def ciel(cam, h, w, rays):
    """ciel de la scène, voilé vers l'horizon par le même air que le paysage ; disque du soleil"""
    S = RP.sky(cam, h, w, K.DON+"/ciel.hdr"); mu = (rays @ SOL).clip(-1, 1); el = np.degrees(np.arcsin(rays[..., 2].clip(-1, 1))); k = np.exp(-np.maximum(el, 0)/3.4)[..., None]; return S*(1-k)+couleur_air(mu)*k
# ---------------------------------------------------------------- brume basse : nappes posées sur la forêt et l'eau
def brume_basse(q, f):
    """densité (1/m) ; z compté depuis le fleuve"""
    B = don("brume.npy"); x0, x1, y0, y1, m = K.GRILLES["loin"]; m = (x1-x0)/B.shape[1]; a = cv2.remap(B, ((q[..., 0]-x0)/m-.5).astype(f4), ((y1-q[..., 1])/m-.5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); z = q[..., 2]-K.EAU; n = bruit3(q+np.array([.5*f, .3*f, 0], f4), 900, 3, 2.6); a = np.clip(a+.42*n-.10*np.maximum(z-30, 0)/40, 0, 1.6); return a*a*np.exp(-np.maximum(z-8, 0)/26)
def marche(o, rays, t0, t1, dens, n, lum_, jit, seuil=None, p=1.0):
    """intègre une brume le long des rayons : → lumière ajoutée, part transmise. dens(q) → densité ; lum_(q, rho, mu) → couleur de source"""
    h, w = rays.shape[:2]; T = np.ones((h, w), f4); L = np.zeros((h, w, 3), f4); lg = np.maximum(t1-t0, 0)
    for i in range(n):
        a, b = (i/n)**p, ((i+1)/n)**p; q = o+rays*(t0+lg*(a+(b-a)*jit))[..., None]; rho = dens(q); tr = np.exp(-rho*lg*(b-a)).astype(f4); L += (T*(1-tr))[..., None]*lum_(q, rho); T *= tr
    return L, T
# ---------------------------------------------------------------- banc de brume de la crête : l'appareil le traverse, il se déchire entre les images 36 et 66
BMAX = .030
def ouverture(f): return -.10+1.55*pas_(f, 33, 66)**1.25                                      # rayon de la déchirure (radians), autour de la nappe d'or
def banc(q, f, cam_o, axe):
    s, u, v = (q-DEB)@AV, (q-DEB)@DR, q[..., 2]-352.0
    n = .72*bruit3(q+np.array([.10*f, .06*f, 0], f4), 300, 3, 1.5)+.42*bruit3(q+np.array([.2*f, 0, .05*f], f4), 84, 5, 1.3)
    haut = np.clip(-(v+15-7*n)/17, 0, 1)                                                        # mer de brume : dense sous les cimes, effilochée à leur hauteur
    voile = .10*np.exp(-np.maximum(v-4, 0)/30)*np.clip(.75+.7*n, 0, 2)                           # brume claire à la hauteur de l'appareil
    bouf = .80*np.exp(-((s-2)/20)**2)*np.clip(.9+.5*n, 0, 2)*np.exp(-((v+2)/34)**2)+.95*np.exp(-((s-176)/30)**2)*pas_(n, -.75, .55)*np.exp(-((v+6)/42)**2)       # deux bouffées : à l'entrée, puis juste avant la déchirure
    fin = 1-pas_(s, 196+22*n, 262+30*n); r = (haut+voile+bouf)*fin*(1-.0*u)
    d = q-cam_o; d = d/np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-3); an = np.arccos((d@axe).clip(-1, 1)); R = ouverture(f); r = r*pas_(an+.16*n, R-.12, R+.16)*(1-.92*pas_(f, 58, 84)); return (BMAX*r).astype(f4)
def fini(E, cam, f, d):
    H, W = E["rgb"].shape[:2]; rays, o = cam_rays(cam, H, W); a = np.clip(E["alpha"], 0, 1)
    P = E["pos"] if "suite" in E else RP.clean_pos(E, cam, 40000.0)[0]; hit = a > .5; dist = np.where(hit, np.linalg.norm(P-o, axis=-1), 40000.0).astype(f4); mu = (rays @ SOL).clip(-1, 1)
    r = air(E["rgb"], dist, mu, f)
    if "suite" not in E: r = r*1.0+(1-a[..., None])*ciel(cam, H, W, rays)
    # brumes, à demi-définition
    h, w = H//2, W//2; ra, _ = cam_rays(cam, h, w); D = cv2.resize(dist, (w, h), interpolation=cv2.INTER_NEAREST); m2 = (ra @ SOL).clip(-1, 1); rg = np.random.default_rng(4000+f); jit = rg.random((h, w), dtype=f4); ph = (.62*phase(m2, .66)+.38*phase(m2, .15))[..., None]
    zt = 150.0; dz = ra[..., 2]; t0 = np.where(dz < -1e-4, np.maximum((zt-o[2])/np.minimum(dz, -1e-4), 0), 1e6).astype(f4); t1 = np.minimum(D, 16000).astype(f4); KB = .0062*(1+1.3*(1-pas_(f, 48, 100)))
    amb, so = np.array([.40, .47, .56], f4), np.array([1.15, .86, .57], f4)
    def lum_basse(q, rho): return amb+so*.42*ph*np.exp(-rho*KB*55)[..., None]
    L, T = marche(o, ra, np.minimum(t0, t1), t1, lambda q: KB*brume_basse(q, f), 30, lum_basse, jit)
    if f < 88:
        S = _soleil(d); axe = np.asarray(K.vers(K.CAP+5.0, -9.5), f4); tb = np.minimum(D, 460).astype(f4)
        def lum_banc(q, rho):
            om = banc(q+SOL*16, f, o, axe)*30+banc(q+SOL*48, f, o, axe)*46; ts = np.exp(-.60*om)[..., None]*(.55+.45*S(q)[..., None]); return amb*(1.02+.10*np.clip((q[..., 2:]-335)/30, -1, 1))+so*.55*ph*ts
        L2, T2 = marche(o, ra, 0*tb, tb, lambda q: banc(q, f, o, axe), 40, lum_banc, jit, p=1.55); L, T = L2+T2[..., None]*L, T*T2
    ld = np.log1p(D); L = joint_blur(L, ld, 4, .10); T = joint_blur(T[..., None], ld, 4, .10); gd = np.log1p(dist); L, T = joint_up(L, ld, gd), joint_up(T[..., None] if T.ndim == 2 else T, ld, gd); r = r*T+L
    # disque du soleil, à travers la brume
    an = np.degrees(np.arccos(mu)); r = r+((1-a)*(9.0*(1-pas_(an, .25, .33))+.9*np.exp(-an/1.1)))[..., None]*np.array([1, .86, .66], f4)*np.clip(T, 0, 1)**.35
    ca, cb = (K.cam(f-1), K.cam(f+1)); r = RP.motion_blur(r, np.where(hit[..., None], P, o+rays*3000), ca, cb, .5, 11, 70*W/1600)
    r = bloom(r, .10, (3, 10, 32, 110)); r = aberration(vignette(r, .20), .4); return etal(r, f)
def _soleil(d):
    """part du soleil qui traverse les arbres de la crête (rayons dans la brume)"""
    if "sol" not in _c: s = read_exr(d+"/soleil.exr"); m = json.load(open(d+"/soleil.json")); _c["sol"] = (s["depth"], np.array(m["matrix"], f4))
    Z, M = _c["sol"]; k = Z.shape[0]
    def S(q): v = q @ M[:3, :3].T+M[:3, 3]; iu, iv = (v[..., 0]*k).astype(np.int32), (v[..., 1]*k).astype(np.int32); ok = (iu >= 0) & (iu < k) & (iv >= 0) & (iv < k); return np.where(ok, v[..., 2] <= Z[iv.clip(0, k-1), iu.clip(0, k-1)]+1.5, True).astype(f4)
    return S
def etal(r, f):
    """étalonnage : ombres un peu froides, lumières chaudes, contraste de cinéma"""
    t = np.clip((np.log2(r@LUM+1e-4)-np.log2(.20))/3.2+.5, 0, 1)[..., None]; r = r*((1-t)*np.array([.93, 1., 1.10], f4)+t*np.array([1.06, 1., .91], f4)); im = to_display(r, "AgX - Medium High Contrast", exposure=float(os.environ.get("EXPO", "-.35"))); g = (im@LUM)[..., None]; return (g+(im-g)*1.10).clip(0, 1)
