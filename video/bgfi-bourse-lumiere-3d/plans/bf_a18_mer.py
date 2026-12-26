"""Mer du plan bf_a18, vue à la verticale au petit jour. Outils copiés de n10b_fini.py (lecture de la simulation du ressac, houle par transformée de Fourier, dentelle d'écume, oklab) ; la fonction mer() est refaite pour ce plan :
soleil rasant venant de la terre, côte ondulée, ombres du phare et des arbres sur l'écume. numpy, cv2, scipy."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from finish import *
import bf_a18_commun as K
f4 = np.float32; MER = K.MER + "/mer2/"
NF, NX, NY, DX, VS0 = 260, 1200, 200, .20, -33.0; EX, EY, ED, EV0 = 3000, 350, .08, -22.0
DECAL, DV, DU = 40, -.2, 100.0                                         # image de la simulation = image du plan + DECAL ; décalages le long et en travers de la côte
def pas_(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mel(a, b, t): return a*(1-t)+b*t
# ------------------------------------------------------------------ cartes de la simulation
_mm, _pyr = {}, {}
def pyramide(a, n=7):
    P = [a]
    while len(P) < n and P[-1].shape[0] >= 8: h, w = P[-1].shape[:2]; P.append(cv2.resize(P[-1], (w//2, h//2), interpolation=cv2.INTER_AREA))
    return P
def carte(nom, k):
    if (nom, k) not in _pyr:
        if nom not in _mm: _mm[nom] = np.memmap(MER+nom+(".u8" if nom in ("ecume", "luisant") else ".f32"), np.uint8 if nom in ("ecume", "luisant") else f4, "r", shape=(NF, EY, EX) if nom == "ecume" else (NF, NY, NX))
        a = np.array(_mm[nom][k], f4)
        if nom in ("ecume", "luisant"): a /= 255
        _pyr[nom, k] = pyramide(a)
        while len(_pyr) > 14: del _pyr[next(iter(_pyr))]
    return _pyr[nom, k]
def lire(P, u, v, larg, v0, v1, pied):
    """lecture trilinéaire d'une pyramide : u périodique (larg, m), v de v0 à v1 ; pied : taille du pixel au sol (m)"""
    L = np.clip(np.log2(np.maximum(pied*P[0].shape[1]/larg, 1e-3)), 0, len(P)-1.001); out = np.zeros(u.shape, f4); i0, i1 = int(L.min()), int(np.ceil(L.max()))
    for i in range(i0, i1+1):
        w = np.clip(1-np.abs(L-i), 0, 1); a = P[i]; h, l = a.shape[:2]; a = np.concatenate([a, a[:, :2]], 1); out += w*cv2.remap(a, ((u/larg*l-.5) % l).astype(f4), ((v-v0)/(v1-v0)*h-.5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out
# ------------------------------------------------------------------ houle et rides : pentes de vagues par transformée de Fourier, trois tuiles
TUILES = [(230.4, 384, 1), (53.0, 384, 2), (13.0, 256, 3)]; VENT = np.array((.30, .954)); _oc = {}
def spectre(L, n, g):
    kx = np.fft.fftfreq(n, 1/n)*2*np.pi/L; KX, KY = np.meshgrid(kx, kx); k = np.hypot(KX, KY); k[0, 0] = 1e-6; U = 4.6; Lp = U*U/9.81*2.6; c = (KX*VENT[0]+KY*VENT[1])/k; S = np.exp(-1/(k*Lp)**2)/k**4*(.12+.88*np.maximum(c, 0)**2+.04*np.maximum(-c, 0)); S[0, 0] = 0
    bas = 0 if L > 200 else 2*np.pi/TUILES[g-2][0]*TUILES[g-2][1]*.42; S = S*pas_(k, bas*.8, bas*1.2) if bas else S; S = S*(1-pas_(k, np.pi*n/L*.82, np.pi*n/L)); r = np.random.default_rng(100+g); return (r.normal(size=(n, n))+1j*r.normal(size=(n, n)))*np.sqrt(S)*2*np.pi/L, KX, KY, np.sqrt(9.81*k*(1+(k/370)**2))
def rides(t, cible=(.052, .070, .062)):
    """pentes (n, n, 2) et variance de chaque tuile à l'instant t ; cible : pente efficace par axe de chaque tuile"""
    out = []
    for (L, n, g), c in zip(TUILES, cible):
        if g not in _oc: h0, KX, KY, w = spectre(L, n, g); s = np.fft.ifft2((1j*KX-KY)*h0)*n*n; _oc[g] = (h0/np.sqrt((s.real**2+s.imag**2).mean()/2)*c, KX, KY, w)
        h0, KX, KY, w = _oc[g]; h = h0*np.exp(-1j*w*t); m = np.conj(np.roll(np.flip(h, (0, 1)), 1, (0, 1))); H_ = (h+m)*.7071; s = np.fft.ifft2(1j*KX*H_+1j*(1j*KY*H_))*n*n; S = np.stack([s.real, s.imag], -1).astype(f4); out.append((L, pyramide(S, 9), pyramide((S**2).sum(-1)/2, 9)))
    return out
def lire2(P, x, y, L, pied):
    q = np.clip(np.log2(np.maximum(pied*P[0].shape[1]/L, 1e-3)), 0, len(P)-1.001); out = 0
    for i in range(int(q.min()), int(np.ceil(q.max()))+1):
        w = np.clip(1-np.abs(q-i), 0, 1); a = P[i]; n = a.shape[0]; a = np.concatenate([a, a[:1]], 0); a = np.concatenate([a, a[:, :1]], 1); r = cv2.remap(a, ((x/L*n) % n).astype(f4), ((y/L*n) % n).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); out = out+(w[..., None] if r.ndim == 3 else w)*r
    return out
def fresnel(c, n=1.333): c = np.clip(c, 0, 1); g = np.sqrt(n*n-1+c*c); return .5*((g-c)/(g+c))**2*(1+((c*(g+c)-1)/(c*(g-c)+1))**2)
_br = {}
def nappe(x, y, L, g, o=3):
    """bruit doux périodique (256 x L), 0..1"""
    if g not in _br: r = np.random.default_rng(g).normal(size=(256, 256)); q = sum(cv2.GaussianBlur(np.tile(r, (3, 3)).astype(f4), (0, 0), 3.2/2**k)[256:512, 256:512]/(3.2/2**k)**-1*.5**k for k in range(o)); q = (q-q.mean())/q.std(); _br[g] = np.pad((.5+.5*np.tanh(q*.8)).astype(f4), ((0, 1), (0, 1)), "wrap")
    return cv2.remap(_br[g], ((x/L*8) % 256).astype(f4), ((y/L*8) % 256).astype(f4), cv2.INTER_LINEAR)
# ------------------------------------------------------------------ dentelle d'écume : parois de bulles à trois échelles, seuil réglé par la densité que donne la simulation
def cellules(n, cote, pas_m, g, k=2):
    """F2-F1 périodique (n x n pixels, cote en m) : 0 sur les parois des cellules, de taille moyenne pas_m"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(g); m = int(round(cote/pas_m)); gx, gy = np.meshgrid(np.arange(m), np.arange(m)); q = np.stack([gx.ravel()+r.uniform(.06, .94, m*m), gy.ravel()+r.uniform(.06, .94, m*m)], 1)/m; Q = np.concatenate([q+np.array((a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1)]); Q = Q[(np.abs(Q-.5) < .62).all(1)]; t = (np.arange(n)+.5)/n; X, Y = np.meshgrid(t, t); w = sum(np.sin(2*np.pi*(a*X+b*Y)+c)[..., None]*np.array((d, e)) for a, b, c, d, e in ((3, 2, .4, .010, -.006), (-5, 4, 1.7, .006, .008), (8, -7, 2.9, -.004, .004), (13, 11, .9, .0025, -.003))); d, _ = cKDTree(Q).query(np.stack([X, Y], -1)+w*k, k=2, workers=1); return ((d[..., 1]-d[..., 0])*cote).astype(f4)
_de = {}
def dentelle():
    """carte 768 x 768 (19,2 m) à histogramme plat : 1 sur les nœuds des filets, 0 au cœur des grandes bulles"""
    if "d" not in _de:
        q = K.MER+"/dentelle.npy"
        if os.path.exists(q): a = np.load(q)
        else:
            L, n = 19.2, 768; h = -(1.0*np.sqrt(cellules(n, L, 1.05, 5)/.55)+.75*np.sqrt(cellules(n, L, .46, 6)/.24)+.42*np.sqrt(cellules(n, L, .21, 7)/.11)); r = np.random.default_rng(9); b = lambda s_: (lambda z: z/z.std())(cv2.GaussianBlur(np.tile(r.normal(size=(n, n)).astype(f4), (3, 3)), (0, 0), s_)[n:2*n, n:2*n]); h = h+.34*b(26)+.20*b(9)+.10*b(2.0); a = np.empty(n*n, f4); a[np.argsort(h.ravel(), kind="stable")] = (np.arange(n*n)+.5)/(n*n); a = a.reshape(n, n); np.save(q, a)
        P = pyramide(a, 6); _de["d"] = [np.pad(x, ((0, 1), (0, 1)), "wrap") for x in P]
    return _de["d"]
def lire_dentelle(u, v, pied):
    P = dentelle(); q = np.clip(np.log2(np.maximum(pied*768/19.2, 1e-3)), 0, len(P)-1.001); out = np.zeros(u.shape, f4)
    for i in range(int(q.min()), int(np.ceil(q.max()))+1): w = np.clip(1-np.abs(q-i), 0, 1); n = P[i].shape[0]-1; out += w*cv2.remap(P[i], ((u/19.2*n) % n).astype(f4), ((v/19.2*n) % n).astype(f4), cv2.INTER_LINEAR)
    return out
_bo = {}
def front(k):
    """position vs du bord de l'eau le long de la côte (NX valeurs), un peu lissée"""
    if k not in _bo:
        h = np.array(carte("hauteur", k)[0]) > .010; j = NY-1-np.argmax(h[::-1], 0); b = VS0+(j+1)*DX; e = cv2.GaussianBlur(np.concatenate([b[-20:], b, b[:20]]).astype(f4).reshape(1, -1), (0, 0), 1.6)[0, 20:-20]; _bo[k] = e
        for q in [q for q in _bo if abs(q-k) > 6]: del _bo[q]
    return _bo[k]
def oklab(c):
    c = np.where(c <= .04045, c/12.92, ((np.maximum(c, .04045)+.055)/1.055)**2.4); m = np.cbrt(np.maximum(c@np.array(((.4122214708, .2119034982, .0883024619), (.5363325363, .6806995451, .2817188376), (.0514459929, .1073969566, .6299787005)), f4), 0)); return m@np.array(((.2104542553, 1.9779984951, .0259040371), (.7936177850, -2.4285922050, .7827717662), (-.0040720468, .4505937099, -.8086757660)), f4)
def srgb(L):
    m = L@np.array(((1, 1, 1), (.3963377774, -.1055613458, -.0894841775), (.2158037573, -.0638541728, -1.2914855480)), f4); c = np.maximum((m**3)@np.array(((4.0767416621, -1.2684380046, -.0041960863), (-3.3077115913, 2.6097574011, -.7034186147), (.2309699292, -.3413193965, 1.7076147010)), f4), 0); return np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, .0031308)**(1/2.4)-.055)
HOULE, L_BR, T_BR = .074, 15.5, 4.6                                    # pente de la houle ; brisants : distance entre deux vagues (m), période (s)
# ------------------------------------------------------------------ la mer du plan : réflectances (radiance = r x éclairement / pi)
R_EAU, R_HAUT, KA = np.array((.0040, .052, .098), f4), np.array((.020, .090, .078), f4), np.array((4.4, 1.35, 1.75), f4)         # eau profonde, hauts-fonds, absorption (1/m)
SN = np.array((-K.SUN[1], K.SUN[0], K.SUN[2]), f4)                      # le soleil dans le repère de la côte (le long, vers la terre, haut)
_ho = {}
def houle(X, v, t):
    """longue houle venue du large, qui se range le long de la plage et se resserre en approchant : somme de trains de vagues à crêtes courtes. Rend les pentes (le long, vers la terre) et la hauteur relative (-1..1 environ)"""
    if "p" not in _ho:
        r = np.random.default_rng(12); L = np.array((41., 34., 29., 25., 21., 18., 15.5, 13., 11.)); th = np.radians(8 + np.array((-3., 2., -1., 5., -6., 9., -12., 15., -18.))); a = np.array((.55, .85, 1.0, .95, .85, .70, .55, .42, .32)); _ho["p"] = (2 * np.pi / L, th, a / np.sqrt((a * a).sum() / 2), r.uniform(0, 6.28, len(L)))
    k, th, a, ph = _ho["p"]; ve = v + 13.0 * np.exp(np.clip(v, -80, 4) / 15.0); serre = 1 + .87 * np.exp(np.clip(v, -80, 4) / 15.0); w1, w2 = (nappe(X, v, 260, 81) - .5) * 12.0, (nappe(X + 40, v, 118, 82) - .5) * 5.0; sx, sv, h = np.zeros(X.shape, f4), np.zeros(X.shape, f4), np.zeros(X.shape, f4)
    for k_, t_, a_, p_ in zip(k, th, a, ph): c, s_ = math.cos(t_), math.sin(t_); q = k_ * (ve * c + X * s_) - math.sqrt(9.81 * k_) * t + p_ + (w1 + w2) * k_; co = np.cos(q, dtype=f4) if q.dtype == f4 else np.cos(q).astype(f4); sv += a_ * c * co; sx += a_ * s_ * co; h += a_ * np.sin(q).astype(f4) / (k_ / k[2])
    return sx * serre, sv * serre, h
def brisants(X, v, t, pm):
    """les vagues qui cassent au large de la plage : par morceaux, bord net côté terre, traînée de dentelle côté large. Rend (écume 0..1, pente vers la terre)"""
    w = (nappe(X, 0 * v, 230, 91) - .5) * 11 + (nappe(X, .4 * v, 62, 92) - .5) * 3.4; q = (v + w + X * .045) / L_BR - t / T_BR; n = np.floor(q).astype(f4); d = (q - n) * L_BR      # d : mètres devant la crête n (vers la terre) ; L_BR - d : mètres derrière la crête n + 1
    vb = -(12.5 + 17 * pas_(nappe(X, 0 * v, 88, 95), .15, .85)); zone = pas_(v, vb - 2.5, vb + 1.5) * (1 - pas_(v + 6.5 * (nappe(X, v, 13, 98) - .5) + 2.2 * (nappe(X, v, 3.1, 99, 2) - .5), -11.2, -6.4)); casse = lambda m: pas_(nappe(X + 97.3 * m, 0 * v + 41.7 * m, 74, 93), .44, .60) * zone; c1 = casse(n + 1); c0 = casse(n)
    a = L_BR - d - 1.45 + 1.5 * (nappe(X, v, 4.2, 94, 2) - .5) + .8 * (nappe(X, v, 1.3, 96, 2) - .5) + .4 * (nappe(X, v, .55, 89, 2) - .5); de = .5 * lire_dentelle(X + .3 * v, v * 1.2, pm * .7) + .5 * lire_dentelle(.55 * X - .4 * v + 3.3, .5 * v + .3 * X + 8.1, pm * .5)
    pres = 1 - pas_(pm, .10, .24); mousse = np.exp(-np.maximum(a, 0) / (.55 + 1.5 * nappe(X, 0 * v + 7 * n, 19, 97))); trace = np.exp(-np.maximum(a, 0) / 4.6); ec = pas_(a, 0, .30 + pm) * (np.clip(1.25 * mousse, 0, 1) * mel(.62 + .38 * de, .12 + .88 * pas_(de + .42 * mousse, .30, .92), pres) + .62 * trace * pas_(de + .30 * trace, .58, .98)); return np.clip(ec, 0, .92) * c1, -.26 * (np.exp(-((d + .5) / 1.3) ** 2) * c0 + np.exp(-((d - L_BR + .5) / 1.3) ** 2) * c1) + .085 * (np.exp(-((d + 3.8) / 2.2) ** 2) * c0 + np.exp(-((d - L_BR + 3.8) / 2.2) ** 2) * c1)
def mer(f, t, x, y, pied, sable, Ec, Es, so, ciel=(.02, .028, .04)):
    """x, y : point du plan d'eau ; pied : taille d'un pixel au sol (m) ; sable : radiance du fond vue par Cycles ; Ec, Es : éclairement horizontal du ciel et du soleil ; so : 1 au soleil, 0 à l'ombre. Rend la radiance de l'eau et sa couverture"""
    k = int(np.clip(round(f) + DECAL, 0, NF - 1)); v = K.vers_terre(x, y).astype(f4); X = (-y).astype(f4); u = X + DU; vs = (v + DV).astype(f4); pm = np.full(x.shape, max(pied, .02), f4); Ec, Es = np.asarray(Ec, f4), np.asarray(Es, f4); so = so[..., None]; E = Ec + Es * so
    lz = lambda n, a, b, p: lire(carte(n, k), a, b, 240.0, VS0, VS0 + NY * DX, p); h, eta = lz("hauteur", u, vs, pm), lz("niveau", u, vs, pm); large = vs < VS0 + .3; h = np.where(large, 2.53, h); ec_ = lambda b, p: lire(carte("ecume", k), u, b, 240.0, EV0, EV0 + EY * ED, p) * (vs > EV0); e = ec_(vs, pm); g = lz("luisant", u, vs, pm) * (vs > VS0)
    mouille = pas_(h, .004, .022); hl = np.maximum(eta - vs * K.PENTE, .02); q = pas_(vs, -6.5, -4.0); hc = np.where(large, 9.0, hl * (1 - q) + h * q); hc = hc + pas_(-v, 1.6, 9.6) * 3.0
    s = np.zeros(x.shape + (2,), f4)
    for (L, P, V), kk in zip(rides(t), (1.0, .85, .55)): s += lire2(P, X, v, L, pm) * kk
    hx, hv, hh = houle(X, v, t); am = HOULE * mel(1.0, 1.35, pas_(v, -45, -14)) * (1 - pas_(v, -9, -4)) * mel(.55, 1.25, nappe(X + 1.5 * t, v - 3.0 * t, 190, 83)); br_e, br_p = brisants(X, v, t, pm); s[..., 0] += hx * am; s[..., 1] += hv * am + br_p
    calme = mel(.30, 1.0, pas_(hc, .05, 1.1)); s *= calme[..., None]; gx = (lz("niveau", u + .35, vs, pm) - lz("niveau", u - .35, vs, pm)) / .7; gy = (lz("niveau", u, vs + .35, pm) - lz("niveau", u, vs - .35, pm)) / .7; m_ = (~large) * pas_(h, .01, .06); s[..., 0] += np.clip(gx, -.5, .5) * m_; s[..., 1] += np.clip(gy, -.5, .5) * m_
    # le soleil rasant modèle la houle : faces vers la terre plus claires, dos plus sombres ; le ciel de l'est s'y reflète un peu
    inc = -(s[..., 0] * SN[0] + s[..., 1] * SN[1]); face = np.clip(1 + .78 * np.tanh(inc / SN[2] * .62) * pas_(hc, .1, .8), .3, 1.9)[..., None]; T = np.exp(-hc[..., None] * KA); gr = 1 + .16 * (nappe(X, v, 34, 46) - .5) + .22 * (nappe(X, v + .4 * X, 150, 47) - .5) + .10 * (nappe(X * .35, v, 26, 55) - .5)
    corps = (R_EAU + R_HAUT * np.exp(-hc / 1.25)[..., None]) * (Ec * (1 + .45 * (face - 1)) + Es * (.45 + .55 * so) * face) / math.pi * (1 + .10 * np.tanh(hh * .7) * (1 - pas_(v, -9, -4)))[..., None]; L_ = corps * gr[..., None] * (1 - T) + sable * np.array((.66, .66, .64), f4) * T + .021 * (np.asarray(ciel, f4) * (1 + 3.0 * np.clip(inc, -.15, .3))[..., None])
    # écume : filets de la simulation, trouée par deux dentelles ; voile plus fin au large
    fr = front(k); q_ = (u / DX - .5) % NX; bo = cv2.remap(np.concatenate([fr, fr[:2]]).reshape(1, -1), q_.astype(f4), np.zeros_like(q_, f4), cv2.INTER_LINEAR); av = vs - bo; vd = vs - bo * pas_(vs, -7.0, -1.0); ds = ec_(vs, np.maximum(pm, .55)); b1, b2 = nappe(u, vd, 7.5, 48, 2), nappe(u, vd, 2.3, 49, 2)
    de = .5 * lire_dentelle(u + .35 * vd, vd * 1.25, pm * .8) + .5 * lire_dentelle(.62 * u - .41 * vd + 7.3, .55 * vd + .33 * u + 3.1, pm * .6); loin_ = 1 - pas_(vs, -7.5, -5.0); de = mel(pas_(de, .22, .80), .5, pas_(pm, mel(.16, .5, loin_), mel(.8, 2.0, loin_))); den = np.clip(.62 * e + .62 * ds, 0, 1) * np.exp(1.1 * (b1 - .5) + .6 * (b2 - .5)); ee = np.clip(1.08 * pas_(den, .03, .92) * (.34 + .86 * de), 0, .86)
    b3 = nappe(u, vd * 2.2, 62, 63, 2); ds2 = ec_(vs, np.maximum(pm, 1.6)); d3 = .55 * lire_dentelle(.34 * u + .10 * vd, .46 * vd + .05 * u + 2.2, pm * .35) + .45 * lire_dentelle(.71 * u - .2 * vd + 5.1, .85 * vd + .2 * u + 9.4, pm * .7); lam = pas_(ee, .10, .80) * pas_(d3 + .30 * (b3 - .5), .60, .98) * (.30 + .70 * pas_(de, .25, .75)) * (.25 + .75 * pas_(b3, .30, .62)) * pas_(ds2, .04, .22); ee = mel(ee, .85 * lam, loin_)
    ee = np.maximum(ee, br_e)
    li = np.exp(-((av + .08) / np.maximum(.10, pm * .55)) ** 2) * pas_(nappe(u, vd * 0, 6.0, 50, 2) + .25 * (b2 - .5), .22, .60) * pas_(ds, .02, .18); ee = np.maximum(ee, li * .66) * (av < .35 + pm); EC = .78 / math.pi * (Ec + Es * so * (1.25 + 1.2 * np.clip(inc, -.4, .8))[..., None]); L_ = L_ * (1 - ee[..., None]) + EC * ee[..., None]
    gl = np.clip(g * 1.25, 0, 1) * (1 - mouille); Ls = sable * (1 - gl[..., None] * (1 - np.array((.60, .575, .55), f4))) + (np.asarray(ciel, f4) * .021) * gl[..., None]; Ls = Ls * (1 - ee[..., None]) + EC * ee[..., None]; w = np.where(large | (v < -9), 1.0, mouille)[..., None]
    return L_ * w + Ls * (1 - w), np.maximum(w[..., 0], np.maximum(ee, gl))
