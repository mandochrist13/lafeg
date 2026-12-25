"""Finition du plan n10b « Le pays ». Blender a calculé la terre (fond transparent) et, à part, la porte et l'homme de dos. Ici, à chaque image : la mer (plan d'eau exact, houle et rides par FFT, ressac et écume de la simulation n10b_mer.c,
reflet du ciel photographié, sable mouillé), l'air, l'ombre d'un nuage, les oiseaux, la porte, l'exposition qui s'adapte, l'étalonnage. Une image dans ``suite.py --mode fixe`` ou seule (épreuve)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import reproj as RP, n10b_commun as K
GRAIN = .011; f4 = np.float32; MER = K.DON+"/mer2/"
NF, NX, NY, DX, VS0 = 260, 1200, 200, .20, -33.0; EX, EY, ED, EV0 = 3000, 350, .08, -22.0
DECAL, DV, DU = 29, -.2, 100.0                                         # image de la simulation = image du plan + DECAL ; la limite moyenne sable-bleu tombe en v = 0 ; décalage le long de la côte
E_SOL = np.array(K.C_SOLEIL, f4)*K.F_SOLEIL; E_CIEL = np.array((1.14, 1.35, 2.01), f4); E_TOT = E_SOL*K.SUN[2]+E_CIEL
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
        for q in [q for q in _pyr if abs(q[1]-k) > 6]: del _pyr[q]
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
# ------------------------------------------------------------------ ciel photographié : net pour ce qu'on voit, flou pour les reflets
CIEL = K.RACINE+"/lib/hdri/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_4k.hdr"; _ci = {}
def ciel_flou():
    if "f" not in _ci:
        im = np.maximum(cv2.imread(CIEL, cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(f4), 0); im = np.minimum(im, 5.0); im = cv2.resize(im, (1024, 512), interpolation=cv2.INTER_AREA); hor = im[222:246].mean((0, 1)); im[250:] = hor; e = np.concatenate([im[:, -128:], im, im[:, :128]], 1); _ci["f"] = cv2.GaussianBlur(np.minimum(e, 1.5), (0, 0), 9)[:, 128:-128]; _ci["t"] = cv2.GaussianBlur(e, (0, 0), 26)[:, 128:-128]; _ci["h"] = hor
    return _ci
def ciel(d, nom="f"):
    im = ciel_flou()[nom]; H, W = im.shape[:2]; a = math.radians(K.CIEL_ROT); c, s = math.cos(a), math.sin(a); x, y, z = d[..., 0]*c-d[..., 1]*s, d[..., 0]*s+d[..., 1]*c, d[..., 2]; u = (-np.arctan2(y, x)/(2*math.pi)+.5)*W-.5; v = (.5-np.arctan2(z, np.hypot(x, y))/math.pi)*H-.5; e = np.concatenate([im[:, -4:], im, im[:, :4]], 1); return cv2.remap(e, (u+4).astype(f4), v.astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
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
        q = K.DON+"/dentelle.npy"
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
# ------------------------------------------------------------------ ombre de nuages : au loin des taches qui dérivent ; en fin de vol un bord d'ombre, oblique et déchiqueté, sort par la droite avant l'image 108 : le drapeau est entier quand le mot tombe
def nuage(x, y, t):
    x0 = 119+50*(t-4.55)+.5*y+34*(nappe(x, y, 210, 61)-.5)+9*(nappe(x, y, 46, 62)-.5); fin = pas_(x, x0-9, x0+17)*pas_(t, 2.0, 3.0)*(1-pas_(x, 260, 420)); n = pas_(nappe(x-14*t, y+5*t, 520, 41), .60, .80)*pas_(np.hypot(x+40, y-10), 260, 480); return np.maximum(fin*.40, n*.85)
OMBRE = np.array((.40, .44, .53), f4)                                  # ce qui reste sous le nuage : le ciel et un peu de soleil diffus
# ------------------------------------------------------------------ mer
PROFOND, KA = np.array((.0150, .108, .262), f4), np.array((4.4, 1.35, 1.75), f4)         # couleur de l'eau profonde (radiance), absorption (1/m)
TURQUOISE = np.array((.050, .215, .165), f4); ECUME = .80*E_TOT/math.pi
def mer(f, t, x, y, d, dist, pied, sable, sec, cale):
    """radiance de l'eau et sa couverture. x, y : point du plan d'eau ; sable : radiance du fond vu par Cycles ; sec : 0 dans l'eau (hors simulation), 1 sur la terre"""
    k = int(np.clip(round(f)+DECAL, 0, NF-1)); v = K.vers_mer(x, y).astype(f4); far = np.clip(x-150, 0, None); u = x+DU+38*(1-np.cos(far/420))+21*(1-np.cos(far/173)); vs = v+DV+pas_(far, 30, 200)*(nappe(x, y, 160, 44)-.5)*3.0
    pl = np.minimum(pied/np.maximum(-d[..., 2], .06), 60*pied); pm = np.sqrt(pied*pl)
    h, eta = lire(carte("hauteur", k), u, vs, 240.0, VS0, VS0+NY*DX, pm), lire(carte("niveau", k), u, vs, 240.0, VS0, VS0+NY*DX, pm); large = vs < VS0+.3; h = np.where(large, 2.53, h)
    ua = max(0.0, t-3.0); ve = vs-(.95*(ua*ua/1.6 if ua < .8 else ua-.4)*(1-pas_(vs, -6.0, -2.8))).astype(f4)                    # la ligne du large avance vers la plage pendant que le cadre est posé
    e = lire(carte("ecume", k), u, ve, 240.0, EV0, EV0+EY*ED, pm)*(vs > EV0); g = lire(carte("luisant", k), u, vs, 240.0, VS0, VS0+NY*DX, pm)*(vs > VS0); e = e*(1+(nappe(x, y, 90, 45)-.5)*1.3*pas_(far, 40, 250))
    mouille = pas_(h, .004, .022)                                      # film d'eau
    hl = np.maximum(eta-vs*K.PENTE, .02); q = pas_(vs, -6.5, -4.0); hc = np.where(large, 9.0, hl*(1-q)+h*q); hc = hc+pas_(-v, 1.6, 9.6)*3.0
    # pentes : simulation (vagues longues) et rides
    s = np.zeros(x.shape+(2,), f4); var = np.full(x.shape, .0009, f4)
    haut_ = pas_(-d[..., 2], .82, .97)                                 # vue d'en haut : moins de rides fines (elles faisaient un grain de feutre), une houle longue plus lisible
    for (L, P, V), fin_ in zip(rides(t), (0, .22, .40)):
        a = lire2(P, x, y, L, pl)*(1-fin_*haut_)[..., None]; s += a; var += np.maximum(lire2(V, x, y, L, pl)-(a**2).sum(-1)/2, 0)
    calme = mel(.30, 1.0, pas_(hc, .05, 1.1)); s *= calme[..., None]; var *= calme**2
    ec = .35; et = lambda du, dv: lire(carte("niveau", k), u+du, vs+dv, 240.0, VS0, VS0+NY*DX, pm); gx, gy = (et(ec, 0)-et(-ec, 0))/(2*ec), (et(0, ec)-et(0, -ec))/(2*ec); m_ = (~large)*pas_(h, .01, .06); s[..., 0] += np.clip(gx, -.5, .5)*m_; s[..., 1] += np.clip(gy, -.5, .5)*m_
    # reflet : les facettes tournées vers l'œil comptent davantage aux angles rasants
    cz = np.clip(-d[..., 2], .004, 1); az = d[..., :2]/np.maximum(np.hypot(d[..., 0], d[..., 1]), 1e-4)[..., None]; sg = np.sqrt(var); tg = np.minimum(var*np.sqrt(np.maximum(1-cz*cz, 0))/cz, 1.1*sg); n = np.stack([-s[..., 0]-az[..., 0]*tg, -s[..., 1]-az[..., 1]*tg, np.ones_like(x)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); c = np.maximum(-(d*n).sum(-1), .02); r = d+2*c[..., None]*n; r[..., 2] = np.maximum(r[..., 2], .015); F = fresnel(c)
    ref = ciel(r, "f")*(1-pas_(sg, .03, .16))[..., None]+ciel(r, "t")*pas_(sg, .03, .16)[..., None]; hv = np.asarray(K.SUN, f4)-d; sh = -hv[..., :2]/hv[..., 2:]; e2 = ((sh+.72*s)**2).sum(-1); vr = np.clip(var*2.0+.40*(gx*gx+gy*gy)*m_, .0080, None); hn = hv[..., 2]/np.linalg.norm(hv, axis=-1); eclat = F*np.exp(-e2/(2*vr))/(2*math.pi*vr)/(4*np.maximum(cz, .15)*hn**4)*(1-.55*m_*pas_(np.hypot(gx, gy), .05, .20)*pas_(-vs, 5.0, 7.5))
    # corps de l'eau : fond de sable vu à travers, puis bleu profond ; les faces tournées vers le soleil sont plus claires
    face = 1+.95*(-(s[..., 0]*K.SUN[0]+s[..., 1]*K.SUN[1]))/K.SUN[2]*pas_(hc, .1, .8); T = np.exp(-hc[..., None]*KA/np.maximum(cz, .45)[..., None]); grain_ = 1+.10*(nappe(x, y, 34, 46)-.5)+.12*(nappe(x, y+.4*x, 150, 47)-.5); hou = y+1.4*np.sin(x/31+.6)+.9*np.sin(x/13.7+2.1)+3.0*nappe(x, y, 60, 53)+3.9*t; grain_ = grain_+(1+.6*haut_)*(.055*np.sin(hou*2*np.pi/10.5)+.034*np.sin(hou*2*np.pi/6.3+x/19))*(.35+1.3*nappe(x+3*t, y, 70, 54))*pas_(-v, 5, 11)*(1-pas_(pl, 1.2, 4)); L_ = (PROFOND+TURQUOISE*np.exp(-hc/1.25)[..., None])*(face*grain_)[..., None]*(1-T)+sable*np.array((.66, .66, .64), f4)*T
    nu = nuage(x, y, t); so = 1-nu[..., None]*(1-OMBRE); L_ = L_*so+ref*F[..., None]*.92+ECLAT*(1-np.exp(-eclat/ECLAT))[..., None]*E_SOL*(1-nu)[..., None]*(.38*mel(1, .05, pas_(cz, .30, .66)))[..., None]
    # écume : filets de la simulation (bord de l'eau et vagues qui se brisent), en voile fin, troué par deux dentelles d'échelles différentes ; rien au large
    fr = front(k); q_ = (u/DX-.5) % NX; bo = cv2.remap(np.concatenate([fr, fr[:2]]).reshape(1, -1), (q_ % 16000).astype(f4) if NX < 16000 else q_, np.zeros_like(q_, f4), cv2.INTER_LINEAR); av = vs-bo; vd = vs-bo*pas_(vs, -7.0, -1.0)
    ds = lire(carte("ecume", k), u, ve, 240.0, EV0, EV0+EY*ED, np.maximum(pm, .55))*(vs > EV0); b1, b2 = nappe(u, vd, 7.5, 48, 2), nappe(u, vd, 2.3, 49, 2)
    de = .5*lire_dentelle(u+.35*vd, vd*1.25, pm*.8)+.5*lire_dentelle(.62*u-.41*vd+7.3, .55*vd+.33*u+3.1, pm*.6); loin_ = 1-pas_(vs, -7.5, -5.0); de = mel(pas_(de, .22, .80), .5, pas_(pm, mel(.16, .5, loin_), mel(.8, 2.0, loin_))); den = np.clip(.62*e+.62*ds, 0, 1)*np.exp(1.1*(b1-.5)+.6*(b2-.5))
    ee = np.clip(1.08*pas_(den, .03, .92)*(.34+.86*de), 0, .86); b3 = nappe(1.0*u, vd*2.2, 62, 63, 2)                                            # au large : un voile troué, coupé en tronçons de quelques mètres, jamais un aplat ; les gouttes isolées (densité moyenne faible) disparaissent
    ds2 = lire(carte("ecume", k), u, ve, 240.0, EV0, EV0+EY*ED, np.maximum(pm, 1.6))*(vs > EV0); d3 = .55*lire_dentelle(.34*u+.10*vd, .46*vd+.05*u+2.2, pm*.35)+.45*lire_dentelle(.71*u-.2*vd+5.1, .85*vd+.2*u+9.4, pm*.7); lam = pas_(ee, .10, .80)*pas_(d3+.30*(b3-.5), .60, .98)*(.30+.70*pas_(de, .25, .75))*(.25+.75*pas_(b3, .30, .62))*pas_(ds2, .04, .22); ee = mel(ee, mel(.30, .55, pas_(cz, .70, .96))*lam, loin_)
    li = np.exp(-((av+.08)/np.maximum(.10, pm*.55))**2)*pas_(nappe(u, vd*0, 6.0, 50, 2)+.25*(b2-.5), .22, .60)*pas_(ds, .02, .18); ee = np.maximum(ee, li*.66)*(av < .35+pm); rel = 1+.16*np.clip(-(s[..., 0]*K.SUN[0]+s[..., 1]*K.SUN[1])*2.0, -1, 1); L_ = L_*(1-ee[..., None])+ECUME*rel[..., None]*so*ee[..., None]
    # sable que la vague vient de quitter : plus sombre, luisant comme un miroir terni
    gl = np.clip(g*1.25, 0, 1)*(1-mouille); Fs = fresnel(cz, 1.33); rs = d.copy(); rs[..., 2] = np.maximum(-rs[..., 2], .02); Ls = sable*(1-gl[..., None]*(1-np.array((.60, .575, .55), f4)))*1.0+(ciel(rs, "t")*(Fs*gl)[..., None])*.85*(so if so.ndim == 3 else 1); Ls = Ls*(1-ee[..., None])+ECUME*rel[..., None]*so*ee[..., None]
    w = np.where(large | (v < -9), 1.0, mouille)[..., None]; return L_*w+Ls*(1-w), np.maximum(w[..., 0], np.maximum(ee, gl))
# ------------------------------------------------------------------ oiseaux : aigrettes et sternes blanches, à 25-45 m au-dessus de l'eau
def vol():
    r = np.random.default_rng(8); V = np.array((11.8, 4.6)); L = []
    for i, (a, b) in enumerate(((0, 0), (-3.6, 2.0), (-3.2, -2.6), (-7.4, 3.6), (-6.8, -4.9), (-10.8, 5.9), (-10.4, -.6), (-14.6, 7.9), (-13.4, -3.4))): L.append(dict(p=np.array((a, b))+r.normal(0, .55, 2), z=33+r.normal(0, 1.6), ph=r.random()*6.28, w=2*math.pi*r.uniform(2.3, 2.8), k=r.uniform(.90, 1.12), der=r.normal(0, .25, 2)))
    return V, L
VOL, T_VOL, P_VOL = vol(), 5.35, np.array((-43.0, -22.5))            # le groupe entre par le bord gauche de l'image (dès la 95) et passe au-dessus de l'eau, de gauche à droite, au milieu du temps posé
def oiseau(b, t):
    """polygones (points 3D, éclairement) d'un oiseau à l'instant t : corps, queue, ailes en deux segments cambrés"""
    V, _ = VOL; c = P_VOL+V*(t-T_VOL)+b["p"]+b["der"]*(t-T_VOL); a = math.atan2(V[1], V[0])+.06*math.sin(t*1.3+b["ph"]); ax, ay, up = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)), np.array((0, 0, 1.0)); bat = .35+.65*max(0, math.sin(t*1.1+b["ph"]*2)); q, q2 = bat*math.sin(b["w"]*t+b["ph"])+.10, bat*math.sin(b["w"]*t+b["ph"]-.9); o = np.array((c[0], c[1], b["z"]+.08*bat*math.cos(b["w"]*t+b["ph"]))); k = b["k"]
    G = lambda x, y, z=0: o+k*(ax*x+ay*y+up*z); out = [(np.array([G(.47, 0), G(.40, .035), G(.26, .045), G(.08, .078), G(-.16, .066), G(-.30, .035), G(-.47, .085), G(-.50, 0), G(-.47, -.085), G(-.30, -.035), G(-.16, -.066), G(.08, -.078), G(.26, -.045), G(.40, -.035)]), .93)]
    for s in (-1, 1):
        t1, t2 = .55*q, .55*q+.50*q2; y1, z1 = .34*math.cos(t1), .34*math.sin(t1); P2 = lambda l: (y1+l*math.cos(t2), z1+l*math.sin(t2)); (ya, za), (yb, zb), (yc, zc) = P2(.20), P2(.40), P2(.47); e = [.50+.50*max(0.0, float(np.dot(up*math.cos(u)-s*ay*math.sin(u), K.SUN)))/K.SUN[2] for u in (t1, t2)]
        out.append((np.array([G(.15, s*.04), G(.21, s*y1*.55, z1*.55), G(.235, s*y1, z1), G(.02, s*y1, z1), G(-.07, s*y1*.5, z1*.5), G(-.11, s*.05)]), e[0])); out.append((np.array([G(.235, s*y1, z1), G(.19, s*ya, za), G(.08, s*yb, zb), G(-.04, s*yc, zc), G(-.03, s*yb, zb), G(.00, s*ya, za), G(.02, s*y1, z1)]), e[1]*.96))
    return out
def oiseaux(im, cam, t, h, w):
    """dessin suréchantillonné, flou de l'obturateur compris : ombres (presque rien : l'eau profonde les boit, plus fortes elles passaient pour des taches), puis oiseaux"""
    S = 8; ta, te, to = (np.zeros((h, w), f4) for _ in range(3)); n = 5
    for i in range(n):
        tt = t+(i/(n-1)-.5)*.5/K.FPS; cm = K.cam(tt*K.FPS+1)
        for b in VOL[1]:
            for P, ecl in oiseau(b, tt):
                for omb, Q in ((False, P), (True, P-np.asarray(K.SUN)*((P[:, 2]-.1)/K.SUN[2])[:, None])):
                    X, Y, _ = RP.project(Q.astype(f4), cm, h, w)
                    if X.max() < -4 or X.min() > w+4 or Y.max() < -4 or Y.min() > h+4: continue
                    x0, y0, x1, y1 = int(X.min())-2, int(Y.min())-2, int(X.max())+3, int(Y.max())+3; m = np.zeros(((y1-y0)*S, (x1-x0)*S), np.uint8); cv2.fillPoly(m, [np.round(np.stack([(X-x0+.5)*S, (Y-y0+.5)*S], -1)).astype(np.int32)], 255); m = cv2.resize(m, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA).astype(f4)/255/n; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1); q = m[b0-y0:b1-y0, a0-x0:a1-x0]
                    if b1 <= b0 or a1 <= a0: continue
                    if omb: to[b0:b1, a0:a1] += q
                    else: ta[b0:b1, a0:a1] += q; te[b0:b1, a0:a1] += q*ecl
    to = cv2.GaussianBlur(np.clip(to, 0, 1), (0, 0), max(.5, .13*w*K.FOC/K.CAPTEUR/120)); k = np.clip(ta, 0, 1)[..., None]; e = (te/np.maximum(ta, 1e-4))[..., None]; return im*(1-(1-OMBRE*.95)*np.clip(to, 0, 1)[..., None]*.16)*(1-k)+k*e*E_TOT/math.pi*np.array((.80, .80, .79), f4)
# ------------------------------------------------------------------ image
def expo(t):
    """l'œil s'adapte en sortant de la porte (diaphragmes)"""
    return .55*(1-pas_(t, .30, .75))+.62*(1-pas_(t, 1.5, 3.7))                 # éblouissement léger, puis un reste de lumière tant que la lisière est vue à contre-jour
def oklab(c):
    c = np.where(c <= .04045, c/12.92, ((np.maximum(c, .04045)+.055)/1.055)**2.4); m = np.cbrt(np.maximum(c@np.array(((.4122214708, .2119034982, .0883024619), (.5363325363, .6806995451, .2817188376), (.0514459929, .1073969566, .6299787005)), f4), 0)); return m@np.array(((.2104542553, 1.9779984951, .0259040371), (.7936177850, -2.4285922050, .7827717662), (-.0040720468, .4505937099, -.8086757660)), f4)
def srgb(L):
    m = L@np.array(((1, 1, 1), (.3963377774, -.1055613458, -.0894841775), (.2158037573, -.0638541728, -1.2914855480)), f4); c = np.maximum((m**3)@np.array(((4.0767416621, -1.2684380046, -.0041960863), (-3.3077115913, 2.6097574011, -.7034186147), (.2309699292, -.3413193965, 1.7076147010)), f4), 0); return np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, .0031308)**(1/2.4)-.055)
# étalonnage par teinte, comme au banc : (teinte centrale, demi-largeur, décalage de teinte, gain de chroma, gain et gamma de clarté)
TEINTE = ((78, 24, 8, 1.22, 1.00, 1.00), (128, 36, 8, 1.12, 1.10, .92), (243, 38, 4, .73, 1.06, .97))
def reglage(y, force=1.0):
    """AgX adoucit l'or, le vert et le bleu : on rend à chaque matière sa franchise, sans toucher aux gris ni aux blancs"""
    q = oklab(y.astype(f4)); L, a, b = q[..., 0], q[..., 1], q[..., 2]; C = np.hypot(a, b); H = np.degrees(np.arctan2(b, a)) % 360; k = pas_(C, .008, .035); dh, gc, gl, ga = 0, 1, 1, 1
    for h0, l, d, c, g, e in TEINTE: w = np.exp(-(((H-h0+180) % 360-180)/l)**4)*k*(1 if h0 > 100 else force*pas_(L, .50, .76)); dh = dh+w*d; gc = gc*(1+w*(c-1)); gl = gl*(1+w*(g-1)); ga = ga*(1+w*(e-1))
    haut = 1-pas_(L, .90, 1.0); C = C*mel(1, gc, haut); C = np.where(C > .155, .155+(C-.155)/(1+(C-.155)/.06), C); L = np.clip(L, 0, 1)**ga*mel(1, gl, haut); H = np.radians(H+dh); return np.clip(srgb(np.stack([L, C*np.cos(H), C*np.sin(H)], -1).astype(f4)), 0, 1)
def mot(y, foret, eau, k):
    """au moment du mot (de 3,8 à 4,5 s) la lumière monte d'un rien sur le pays : tons moyens de la forêt et francs du vert et du bleu ; les ombres sous les arbres, l'écume et les oiseaux ne bougent pas"""
    if k <= 0: return y
    q = oklab(y.astype(f4)); L, a, b = q[..., 0], q[..., 1], q[..., 2]; g = foret*pas_(L, .10, .32)*(1-pas_(L, .60, .90)); bleu = eau*pas_(-b, .015, .05); lu = 1+k*(VERT[0]*g+.05*bleu*(1-pas_(L, .55, .80))); ch = lu*(1+k*VERT[1]*foret)*(1+k*BLEU*bleu); return np.clip(srgb(np.stack([L*lu, a*ch, b*ch], -1).astype(f4)), 0, 1)
OR = tuple(float(x) for x in os.environ.get("OR", ".34,7,.0").split(","))      # sable : saturation, glissement de teinte vers le jaune (degrés), clarté
def dore(y, foret, eau, k):
    """quand les trois bandes se mettent en place, le soleil dore le sable : la bande du milieu devient la bande jaune du drapeau, sans quitter la couleur d'un vrai sable ; l'écume, la pirogue et les ombres ne bougent pas"""
    if k <= 0: return y
    q = oklab(y.astype(f4)); L, a, b = q[..., 0], q[..., 1], q[..., 2]; m = k*(1-foret)*(1-eau)*pas_(b, .025, .060)*pas_(L, .50, .70); t_ = np.radians(OR[1])*m; c, s = np.cos(t_), np.sin(t_); a, b = a*c-b*s, a*s+b*c
    return np.clip(srgb(np.stack([L*(1+OR[2]*m), a*(1+OR[0]*m), b*(1+OR[0]*m)], -1).astype(f4)), 0, 1)
VERT, BLEU = (.15, .10), .11                                          # forêt : clarté des tons moyens, saturation ; mer : saturation (et 5 % de clarté)
def lisse_porte(c, a, P=None):
    """la porte et lui sont flous : la couverture, seule passe non débruitée, est lissée (médiane puis gaussienne) ; la couleur du bord est celle de la pierre prise une dizaine de pixels à l'intérieur, étendue sans jamais tomber à zéro : ni pointillé, ni liseré clair, ni frange sombre"""
    k = c.shape[1]/1600; a = np.clip(a, 0, 1).astype(f4); G = lambda q, s_: cv2.GaussianBlur(q.astype(f4), (0, 0), s_*k); plein = (a > .97).astype(np.uint8); r = 2*int(round(9*k))+1
    dedans = cv2.erode(plein, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))); un, n = 0, 0
    for m_, s_, p in ((dedans, 7, 1.0), (dedans, 16, 1e-2), (plein, 10, 1e-4), (plein, 30, 1e-5)): q = G(m_, s_); un = un+p*G(c*m_[..., None], s_); n = n+p*q        # du plus près au plus loin : le large ne parle que là où le serré n'a plus rien à dire
    un = un/np.maximum(n, 1e-9)[..., None]; P = np.zeros_like(c) if P is None else P; hom = plein*((np.abs(P[..., 0]-K.LUI_X) < .42) & (np.abs(P[..., 1]-K.LUI_Y) < .34) & (P[..., 2] > .20)); n_ = G(plein, 7)+1e-4*G(plein, 24); lui = np.clip(G(hom, 7)/np.maximum(n_, 1e-9), 0, 1)[..., None]; pres = (G(c*plein[..., None], 7)+1e-4*G(c*plein[..., None], 24))/np.maximum(n_, 1e-9)[..., None]; un = un*(1-lui)+pres*lui       # lui : sa propre couleur au plus près, sans baisse (nuque et col restent à leur place)
    m = G(cv2.medianBlur(a, 5), 3.2); bord = G(cv2.dilate(((a > .01) & (a < .99)).astype(f4), np.ones((5, 5), np.uint8)), 1.5)[..., None]; un = un*(1-.20*np.clip(2*(1-m), 0, 1)[..., None]*(1-lui))
    return a[..., None]*(1-bord)+m[..., None]*bord, c*(1-bord)+un*m[..., None]*bord
def raccord(X_, ap, g_, h, w):
    """raccord avec la fin de n9c, où le soleil entre par la porte : dalles du seuil éclairées vers le dehors, costume bleu nuit lisible, cheveux gris, liseré de jour sur la tête et les épaules"""
    k = w/1600; P = X_["pos"]; a0 = X_["alpha"]; R_ = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR) if q.shape[0] != h else q; dur = (a0 > .06).astype(f4); fl_ = lambda m, r: (lambda n: cv2.GaussianBlur(R_((m*dur).astype(f4)), (0, 0), r*k)/np.maximum(n, .04))(cv2.GaussianBlur(R_(dur), (0, 0), r*k))
    lui = fl_((np.abs(P[..., 0]-K.LUI_X) < .42) & (np.abs(P[..., 1]-K.LUI_Y) < .34) & (P[..., 2] > .20), 3.0)*ap[..., 0]; dalle = fl_((P[..., 2] < .215) & (np.abs(P[..., 0]) < 1.9), 4.0)*(1-lui); y_ = fl_(P[..., 1], 6.0); z_ = fl_(P[..., 2], 6.0)
    g_ = g_*(1+(SEUIL-1)*(dalle*pas_(y_, -.6, 2.3))[..., None]*np.array((1.0, .985, .95), f4)); gris = pas_(z_, 1.60, 1.78)[..., None]
    g_ = g_*(1+1.6*lui[..., None]); fond = lui[..., None]*(COSTUME*(1-gris)+CHEVEUX*gris)*(.72+.28*pas_(z_, .7, 1.5))[..., None]
    m = (lui*ap[..., 0]).astype(f4); A1, A2 = cv2.GaussianBlur(m, (0, 0), 7*k), cv2.GaussianBlur(m, (0, 0), 15*k); gx, gy = cv2.Sobel(A2, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(A2, cv2.CV_32F, 0, 1, ksize=3); n = np.hypot(gx, gy); haut = np.clip((.86*gy+.40*gx)/(n+.10*float(n.max())+1e-6)+.05, 0, 1)      # normale du contour : le jour vient du haut, un peu de la gauche
    bord = cv2.GaussianBlur((np.clip(1-A1, 0, 1)**1.6*haut*pas_(z_, .9, 1.5)).astype(f4), (0, 0), 3*k)*m; return g_+fond+LISERE*bord[..., None]
SEUIL, COSTUME, CHEVEUX, LISERE = 3.5, np.array((.0135, .0205, .047), f4), np.array((.026, .026, .027), f4), np.array((.80, .76, .70), f4)
ECLAT = .7                                                          # plafond doux des éclats du soleil sur l'eau
ROUX = ((-27.5, 25.5, 5.2), (63.0, 23.0, 4.8))                          # les deux seuls arbres qui gardent leurs fleurs rousses : x, y, rayon (m)
def olive(L_, fo, P, dist):
    """les fleurs rousses, semées trop régulièrement, sentaient la maquette : dans la canopée, l'orangé rejoint l'olive des feuilles voisines, à peine plus clair qu'elles ; le sable n'est pas touché"""
    lum = L_@np.array((.30, .60, .10), f4); m = lambda q: cv2.GaussianBlur(q.astype(f4), (0, 0), 7*L_.shape[1]/1600); garde = 0
    for x, y, r in ROUX: garde = np.maximum(garde, 1-pas_(np.hypot(P[..., 0]-x, P[..., 1]-y), r, r+1.6))
    w = pas_(L_[..., 0]/np.maximum(L_[..., 1], 1e-5), .86, 1.16)*fo*(1-.85*garde); loc = m(lum*fo)/np.maximum(m(fo), 1e-3); cible = np.where(lum > loc, loc+(lum-loc)*.72, lum); w = w*mel(.86, .55, pas_(dist, 115, 175)); return L_*(1-w[..., None])+w[..., None]*cible[..., None]*np.array((.75, 1.17, .38), f4)
def feuilles(L_, fo, dist, t):
    """au-delà de 120 m, une feuille très claire tient dans un pixel et le flou de vitesse l'étirait en trait de pluie : genou doux au-dessus de deux fois la clarté moyenne alentour"""
    lum = np.maximum(L_@np.array((.30, .60, .10), f4), 1e-6); s_ = 6*L_.shape[1]/1600; m = lambda q: cv2.GaussianBlur((q*fo).astype(f4), (0, 0), s_)/np.maximum(cv2.GaussianBlur(fo, (0, 0), s_), 1e-3); moy = m(np.minimum(lum, 2.5*m(lum))); g = GENOU*moy; c = np.where(lum > g, g+.55*g*(1-np.exp(-(lum-g)/(.55*g+1e-6))), lum)
    c = c*np.clip(m(lum)/np.maximum(m(c), 1e-6), 1, 1.35)**.7; return L_*mel(1, c/lum, fo*pas_(dist, 95, 135)*mel(.35, 1, pas_(t, .4, 1.1)))[..., None]             # la clarté ôtée aux points revient en partie à la couronne
GENOU = 2.0
def fini(E, cam, f, d_, brut=False):
    h, w = E["rgb"].shape[:2]; t = K.seconde(f); al = np.clip(E["alpha"], 0, 1).astype(f4); P = E["pos"] if E.get("suite") else RP.fill_pos(E, cam)[0]; d, o = cam_rays(cam, h, w); d = d.astype(f4); a = 1/(cam["fx"]*w); terre = E["rgb"]/np.maximum(al, 1e-3)[..., None]
    v = K.vers_mer(P[..., 0], P[..., 1]).astype(f4); dist = np.where(al > .04, np.linalg.norm(P-o, axis=-1), 1e6).astype(f4)
    fo = cv2.GaussianBlur((pas_(P[..., 2], 1.6, 4.0)*(v > 22)).astype(f4), (0, 0), 1.6*w/1600+.4); terre = terre*(1+fo[..., None]*np.array((.28, .34, .10), f4))       # la canopée renvoie plus de vert que nos feuilles
    terre = feuilles(olive(terre, fo, P, dist), fo, dist, t)
    # ombre des nuages et air sur la terre
    nu = nuage(P[..., 0], P[..., 1], t); terre = terre*(1-nu[..., None]*(1-OMBRE))
    HOR = ciel_flou()["h"]*HORIZON; air = lambda L_, D, tb=0.0: (lambda T_: L_*T_+HOR*(1-T_))(np.exp(-D[..., None]/AIR-(tb[..., None] if isinstance(tb, np.ndarray) else tb)))
    # mer : tous les pixels dont le rayon touche le plan d'eau avant la terre, et la frange de sable que l'eau atteint
    SV = 3 if t < 3.5 else 1; dd, _ = cam_rays(cam, h, w) if SV == 1 else (None, None)
    if SV > 1:                                                             # vue rasante : trois lignes par pixel
        M = np.asarray(cam["matrix"], f4); u_ = ((np.arange(w, dtype=f4)+.5)/w-.5); v_ = -((np.arange(h*SV, dtype=f4)+.5)/SV-h/2)/w; dd = np.stack(np.broadcast_arrays(u_[None]/cam["fx"], v_[:, None]/cam["fx"], f4(-1)), -1)@M[:3, :3].T; dd /= np.linalg.norm(dd, axis=-1, keepdims=True)
    rep = lambda q: np.repeat(q, SV, 0) if SV > 1 else q; bas = dd[..., 2] < -1.2e-3; tt = np.where(bas, -o[2]/np.minimum(dd[..., 2], -1.2e-3), 5e4).astype(f4); X, Y = o[0]+dd[..., 0]*tt, o[1]+dd[..., 1]*tt; sol = rep((P[..., 2] < np.maximum(K.profil(v), -.9)+.30) & (v < 7.5) & (P[..., 0] < 2200) & ((al > .5) | ((al > .02) & (P[..., 2] < -.45)))); X, Y = np.where(sol & (rep(v) > -1.0), rep(P[..., 0]), X), np.where(sol & (rep(v) > -1.0), rep(P[..., 1]), Y)
    lig = np.nonzero((bas & (sol | (rep(al) < .985))).any(1))[0]; eau = np.zeros((h*SV, w, 3), f4); cou = np.zeros((h*SV, w), f4)
    if len(lig):
        s0, s1 = lig[0], lig[-1]+1; q = slice(s0, s1); sab = np.where(sol[q][..., None], rep(terre)[q], np.array((.72, .47, .20), f4)); L_, c_ = mer(f, t, X[q].astype(f4), Y[q].astype(f4), dd[q].astype(f4), tt[q], tt[q]*a, sab, None, None); ax = o[2]/np.maximum(-dd[q][..., 2], 1.2e-3); eau[q] = air(L_, np.minimum(ax, 6e4)); cou[q] = c_*bas[q]
    if (~bas).any():
        C2 = dict(cam); dn = dd; im4 = _ci.get("net")
        if im4 is None: im4 = np.minimum(np.maximum(cv2.imread(CIEL, cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(f4), 0), 30); _ci["net"] = im4
        H4, W4 = im4.shape[:2]; r_ = math.radians(K.CIEL_ROT); x_, y_ = dn[..., 0]*math.cos(r_)-dn[..., 1]*math.sin(r_), dn[..., 0]*math.sin(r_)+dn[..., 1]*math.cos(r_); uu = (-np.arctan2(y_, x_)/(2*math.pi)+.5)*W4-.5; vv = (.5-np.arctan2(np.maximum(dn[..., 2], .004), np.hypot(x_, y_))/math.pi)*H4-.5; ci = cv2.remap(np.concatenate([im4, im4[:, :8]], 1), (uu % W4).astype(f4), vv.astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); br = np.exp(-np.maximum(dn[..., 2], 0)/.055)[..., None]*.80; eau = np.where(bas[..., None], eau, ci*CIEL_K*(1-br)+HOR*br); cou = np.where(bas, cou, 1)
    red = (lambda q: q.reshape((h, SV, w)+q.shape[2:]).mean(1)) if SV > 1 else (lambda q: q); sm = red(sol.astype(f4)); fond_ = red(eau)
    # brume du matin, basse, dans les creux de la forêt lointaine
    zp, D_ = np.maximum(P[..., 2], 0), np.where(dist > 9e5, 0, dist); D_, zp = cv2.medianBlur(D_.astype(f4), 5), cv2.medianBlur(zp.astype(f4), 5); dz = zp-o[2]; pr = np.abs(dz) < .5; mo = np.where(pr, np.exp(-zp/H_BR), np.clip(H_BR/np.where(pr, 1.0, dz)*(np.exp(-o[2]/H_BR)-np.exp(-zp/H_BR)), 0, 1)); br_ = K_BR*np.maximum(D_-240, 0)*mo*(.55+.9*nappe(P[..., 0], P[..., 1], 2600, 52))
    # terre : sable de la frange remplacé par l'eau là où elle passe ; ailleurs, la terre vue par Cycles, puis l'air
    terre_a = air(terre, D_, br_.astype(f4)); T = np.where(sm[..., None] > .5, fond_, terre_a) if SV == 1 else terre_a*(1-sm[..., None])+red(np.where(sol[..., None], eau, 0)); T = np.where((sm > 0)[..., None] & (red((cou*1.0)) <= 0)[..., None], terre_a, T); im = T*al[..., None]+fond_*(1-al)[..., None]
    if 3.65 < t: im = oiseaux(im, cam, t, h, w)                             # aucun oiseau n'est encore dans le cadre à cet instant : personne ne surgit en pleine mer
    if E.get("cams") or True:
        ca, cb = K.cam(max(1, f-1)), K.cam(f+1); Q = np.where((al < .5)[..., None], o+d*np.minimum(np.where(d[..., 2] < -1e-3, -o[2]/np.minimum(d[..., 2], -1e-3), 9e3), 9e3)[..., None], P).astype(f4); im = RP.motion_blur(im.astype(f4), Q, ca, cb, .30, 13, 60*w/1600)
    # la porte, devant
    x_p = expo(t); p = next((q for q in (d_+"/porte/%04d.exr" % f, d_+"_seuil/%04d.exr" % f) if os.path.exists(q)), None); im = im*2**x_p; franc = 1.0
    if p and f <= K.F_PORTE: X_ = read_exr(p); ap, g_ = lisse_porte(X_["rgb"], X_["alpha"], X_["pos"]); (ap, g_) = (ap, g_) if ap.shape[0] == h else (cv2.resize(ap, (w, h))[..., None], cv2.resize(g_, (w, h))); g_ = raccord(X_, ap, g_, h, w); im = g_*PORTE_K*2**(x_p*.35)+im*(1-ap); franc = 1-pas_(4*ap[..., 0]*(1-ap[..., 0]), .05, .6)*.9
    fl = 1-pas_(t, .45, 1.0); im = bloom(im, .045+.17*fl, (3, 10, 34, 120), 40); im = vignette(im, .15+.10*fl)
    if brut: return im
    y = reglage(to_display(aberration(im, .5*w/1600), exposure=EXPO), franc); return dore(mot(y, fo*al, pas_(-v, .5, 5.0), pas_(t, 3.8, 4.5)), fo*al, pas_(-v, -1.0, 3.0), pas_(t, 3.05, 4.25))
PORTE_K, EXPO = .55, -.35
HORIZON, CIEL_K, AIR = np.array((2.10, 2.06, 1.96), f4), np.array((1.62, 1.62, 1.66), f4), np.array((7600, 6700, 5500), f4)      # air du matin : clair, à peine bleuté au loin
H_BR, K_BR = 26.0, .0013                                              # brume basse : épaisseur (m), densité
