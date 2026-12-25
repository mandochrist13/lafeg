"""Finition du plan 3 : ciel de l'aube recalculé sans bruit, brume où passent les rayons entre les troncs, poussière soulevée par les roues (marche de rayons dans le monde),
mottes projetées, halo du soleil, étalonnage (latérite chaude, ombres bleutées)."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n3_commun as K, reproj as RP
G_ = lambda n, v: float(os.environ.get(n, v))
LUM = np.array([.2126, .7152, .0722], np.float32); SUN = np.array(K.SUN, np.float32); GRAIN = .016
CIEL = os.path.join(HERE, "../lib/hdri/qwantani_dawn_puresky/qwantani_dawn_puresky_4k.hdr"); CF = G_("CF", 1.1)
OR = np.array([1.0, G_("OR_V", .43), G_("OR_B", .13)], np.float32)                                # couleur du soleil dans l'air
def ciel(cam, h, w):
    """ciel photographié (même réglage que dans Cycles), disque du soleil et auréole."""
    d, _ = cam_rays(cam, h, w); S = RP.sky(cam, h, w, CIEL, K.SUN_AZ-124.8, CF*G_("CIEL", .24), (.86, .95, 1.12)); an = np.degrees(np.arccos(np.clip(d @ SUN, -1, 1)))
    return S+OR*(G_("DISQUE", 42)*np.exp(-(an/.60)**6)+1.5*np.exp(-an/1.5)+.42*np.exp(-an/6.)+.13*np.exp(-an/18))[..., None]
BOITES = [((-1.24, -1.5, 1.10), (1.24, 3.74, 2.02)), ((-1.08, 3.86, .95), (1.08, 5.36, 2.60)), ((.60, -.52, .02), (1.21, .52, 1.05)), ((-1.21, -.52, .02), (-.60, .52, 1.05)), ((.86, 4.31, .02), (1.12, 5.35, 1.05)), ((-.48, -1.5, .78), (.48, 5.4, 1.10)), ((.55, 1.28, .56), (1.05, 2.2, .98))]
def ombre_camion(q, Yf, pen=.06):
    """1 : au soleil, 0 : à l'ombre du camion (boîtes, méthode des tranches), pénombre comprise."""
    ix, iy, iz = (1/SUN).astype(np.float32); x, y, z = q[..., 0]*ix, (q[..., 1]-np.float32(Yf))*iy, q[..., 2]*iz; v = np.ones(x.shape, np.float32); mi, ma = np.minimum, np.maximum
    for lo, hi in BOITES:                                                 # le soleil a ses trois composantes positives : entrée par lo, sortie par hi
        e = ma(ma(np.float32(lo[0]*ix)-x, np.float32(lo[1]*iy)-y), ma(np.float32(lo[2]*iz)-z, 0)); b = mi(mi(np.float32(hi[0]*ix)-x, np.float32(hi[1]*iy)-y), np.float32(hi[2]*iz)-z); v *= 1-np.clip((b-e)/np.float32(pen), 0, 1)
    return v
def carte(q, sun):
    m = sun["matrix"]; u = q @ m[:3, :3].T+m[:3, 3]; D = sun["depth"]; k = D.shape[0]; iu = np.clip((u[..., 0]*k).astype(np.int32), 0, k-1); iv = np.clip((u[..., 1]*k).astype(np.int32), 0, k-1); dans = (u[..., 0] > 0) & (u[..., 0] < 1) & (u[..., 1] > 0) & (u[..., 1] < 1)
    return np.where(dans, (u[..., 2] <= D[iv, iu]+.25).astype(np.float32), 1.)
def panache(q, f):
    """densité de poussière (1/m) au point q du monde à l'image f : quatre sillages (deux trains de roues), d'autant plus larges, hauts et pâles que la roue est passée depuis longtemps."""
    y = q[..., 1]; rho = np.zeros(q.shape[:-1], np.float32); vol = noise3(5); v = float(K.vitesse(f)); z = np.maximum(q[..., 2]+.02, 0)
    for y0, force in ((0., G_("P_AR", 1.)*float(np.interp(f, (12, 26, 48, 66), (1., 1.9, 1.9, 1.)))), (K.EMPAT, .38)):
        tp_ = np.interp(y-y0+.30, K._Y, K._T); fv = np.clip(np.interp(tp_, K._T, K._V)/1.6, 0, 1); age = (f-tp_)/K.FPS; ok = age > 0; ag = np.where(ok, age, 1); et = .10+.62*np.sqrt(ag); hz = .10+.50*ag**.62; xc = K.axe(y)
        for s in (-1, 1): rho += np.where(ok, force*fv*np.exp(-((q[..., 0]-xc-s*(.92+.10*ag))/et)**2-(z/hz)**1.5)*np.exp(-ag/2.6)*(.30/et)*(.30/hz)**.5*np.clip(ag/.05, 0, 1), 0)
    ad = (f-K.DEPART-2)/K.FPS
    if ad > 0:                                                             # bouffée du démarrage : les pneus arrière mordent, la terre sèche se soulève, dérive vers l'arrière et vers nous
        rd = .14+.62*ad**.55; yd = float(K.avance(1))-.42-.70*ad
        for s in (-1, 1): rho += G_("P_DEP", .72)*min(1., ad/.25)*math.exp(-ad/G_("T_DEP", 2.4))*(.35/rd)*np.exp(-((q[..., 0]-K.axe(y)-s*(1.10+.28*ad))/rd)**2-((y-yd)/(rd*1.5))**2-(z/(rd*.9))**1.6)
    rho += float(np.interp(f, (14, 46), (1, .25)))*G_("P_LEN", .024)*np.exp(-(z/.62)**1.5)                                        # poussière de l'aube qui traîne encore au ras de la piste
    av_ = y-float(K.avance(f))-K.EMPAT; dx = q[..., 0]-K.axe(y); rho += float(np.interp(f, (40, 56, 100, 116), (0, 1, 1, .15)))*G_("P_AV", .78)*(1.5*np.exp(-((dx-1.62)/.50)**2-(z/.55)**1.6)*np.exp(-np.where(av_ > .25, (av_-.25)/.55, (av_-.25)/1.15)**2)      # la roue avant, plus chargée, soulève une gerbe qui déborde vers l'extérieur
        +.42*np.exp(-((dx-1.75)/.75)**2-(z/1.55)**2)*np.exp(-((av_+.05)/1.05)**2))                                                                   # et une buée de poussière à contre-jour devant la cabine
    p = q-np.array([0, .10*f*v/24*0, 0], np.float32); w = sample3(vol, p*np.array([64/3.0]*3, np.float32)+np.array([0, 0, -f*.9], np.float32)); w2 = sample3(vol, p*np.array([64/.95]*3, np.float32)+np.array([f*.5, 7, -f*2.2], np.float32)); n = np.clip((w*.65+w2*.35-.36)*3.1, 0, 2.2)
    return rho*n
def marche(dist, rays, o, f, sun, n, graine, pres=None):
    """marche de rayons unique : brume du matin (dense dans le vallon), air sec, poussière des roues ; ombres des arbres (carte) et du camion (boîtes). → transmittance, lumière"""
    h, w = dist.shape; jit = np.random.default_rng(graine+f).random((h, w), dtype=np.float32); T = np.ones((h, w), np.float32); L = np.zeros((h, w, 3), np.float32); Tp, Lp = T.copy(), L.copy(); mu = (rays @ SUN).clip(-1, 1); hg = lambda g: ((1-g*g)/np.power(1+g*g-2*g*mu, 1.5)).astype(np.float32)
    p1, p2, p3 = hg(.68)*.8+.2, hg(.80), hg(.52)*.6+.4; Yf = float(K.avance(f)); vol = noise3(3); BR, SEC, PO = G_("BR", .0070), G_("SEC", .0011), G_("P_DENS", 1.7)
    ab, sb = np.array([.052, .064, .088], np.float32)*G_("BR_AMB", 1.), OR*G_("BR_SOL", .15); aa, sa = np.array([.070, .080, .105], np.float32), OR*.15; ap, sp = np.array([.080, .060, .054], np.float32), np.array([2.10, .88, .35], np.float32)*G_("P_SOL", .66)
    for i in range(n):
        a, b = (i/n)**1.9, ((i+1)/n)**1.9; ds = dist*(b-a); q = o+rays*(dist*(a+(b-a)*jit))[..., None]; z = q[..., 2]
        nb = sample3(vol, q*np.array([2.4, 2.4, 6.], np.float32)+np.array([f*.02, 0, 0], np.float32))*.6+sample3(vol, q*np.array([7.3, 7.3, 15.], np.float32)+np.array([f*.05, 5, 0], np.float32))*.4
        r1 = BR*np.exp(-np.maximum(z-.2, -9.)/5.5)*(.25+1.5*nb); r2 = SEC*np.exp(-np.maximum(z-10, -20.)/60); r3 = np.zeros_like(r1); vis = carte(q, sun)
        pr = (q[..., 1] > Yf-26) & (q[..., 1] < Yf+6) & (np.abs(q[..., 0]) < 7) & (z < 5)
        if pr.any(): k = q[pr]; r3[pr] = panache(k, f)*PO; vis[pr] *= ombre_camion(k, Yf)
        rho = r1+r2+r3; tr = np.exp(-rho*ds); src = (r1[..., None]*(ab+sb*(p1*vis)[..., None])+r2[..., None]*(aa+sa*(p2*vis)[..., None])+r3[..., None]*(ap+sp*(p3*vis)[..., None]))/np.maximum(rho, 1e-9)[..., None]; L += (T*(1-tr))[..., None]*src; T *= tr
        if pres is not None: tp = np.exp(-rho*ds*np.clip((pres-dist*a)/np.maximum(ds, 1e-4), 0, 1)); Lp += (Tp*(1-tp))[..., None]*src; Tp *= tp
    return (T, L) if pres is None else (T, L, Tp, Lp)
LOIN = 900.
def distance_brume(E, cam):
    """passe Mist (moyenne juste de tous les échantillons, 0 à 900 m, ciel = 1), corrigée par la passe Position : derrière les feuilles découpées par transparence, Mist vaut n'importe quoi (0 à 80 m au hasard, d'où des taches noires pointillées) ; la distance n'a donc pas le droit de sortir de ce que touchent les pixels voisins, et les plages fautives prennent la médiane de Position."""
    a = np.clip(E["alpha"], 0, 1); o = np.asarray(cam["matrix"], np.float32)[:3, 3]; ok = np.abs(E["pos"]).sum(-1) > 1e-3; P = np.linalg.norm(E["pos"]-o, axis=-1).astype(np.float32); u = max(.5, a.shape[1]/1600); k = np.ones((5, 5), np.uint8)
    mn = cv2.erode(np.where(ok, P, 1e5).astype(np.float32), k); mx = cv2.dilate(np.where(ok, P, 0).astype(np.float32), k); vide = mx <= 0; M = np.clip((E["mist"]-(1-a))/np.maximum(a, .02), 0, 1).astype(np.float32)*900; M = np.where(a > .02, M, LOIN).astype(np.float32)
    V = np.where(ok, P, np.where(vide, M, mn)).astype(np.float32); V = cv2.GaussianBlur(cv2.medianBlur(V, 5), (0, 0), 1.2*u+.4); faux = (~vide & (a > .02) & ((M < mn*.90-.05) | (M > mx*1.10+.05))).astype(np.float32)
    g = cv2.GaussianBlur(faux, (0, 0), 2.6*u+.4); g = np.clip(np.maximum(g*4-.25, faux), 0, 1); D = M*(1-g)+V*g; D = np.where(vide, D, np.clip(D, mn*.97, mx*1.03)); return np.minimum(D, LOIN).astype(np.float32)
def couverture(E):
    """couverture (alpha) des contours : tirée sur peu d'échantillons et non débruitée, elle piquète les branches devant le ciel ; on la lisse là seulement où elle est partielle."""
    a = np.clip(E["alpha"], 0, 1).astype(np.float32); u = a.shape[1]/1600; bord = ((cv2.dilate(a, np.ones((3, 3), np.uint8)) > .02) & (cv2.erode(a, np.ones((3, 3), np.uint8)) < .98)).astype(np.float32); m = cv2.GaussianBlur(cv2.medianBlur(a, 3)*.5+a*.5, (0, 0), .55+.35*u); return a*(1-bord)+m*bord
def distance(E, cam):
    """distance de chaque pixel. La passe Position de Cycles ne garde que le premier échantillon : sur les contours elle vaut au hasard l'objet proche ou le fond (ou zéro, le ciel), sans être mélangée ; on ne la divise donc pas par la couverture, et les trous sont remplis par le voisin."""
    if "mist" in E: return distance_brume(E, cam)
    o = np.asarray(cam["matrix"], np.float32)[:3, 3]; D = np.where(np.abs(E["pos"]).sum(-1) > 1e-3, np.linalg.norm(E["pos"]-o, axis=-1), 1e5).astype(np.float32); V = cv2.erode(D, np.ones((5, 5), np.uint8)); D = np.where(D > 9e4, V, D); return np.minimum(D, LOIN)
def air(E, S, D, cam, f, sun):
    """l'objet et le ciel sont traversés séparément puis mélangés selon la couverture. Le calcul se fait en petit, à deux profondeurs par bloc (la plus proche et la plus lointaine), puis chaque pixel lit entre les deux selon sa distance, lissée là où la passe est tirée au sort : contours nets, sans dents de scie."""
    H, W = S.shape[:2]; a = np.clip(E["alpha"], 0, 1)[..., None]; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; sc = max(2, round(W/560)); h, w = H//sc, W//sc
    k = np.ones((sc*2+3, sc*2+3), np.uint8); d0 = cv2.erode(D, k); d1 = cv2.dilate(np.where(D < LOIN, D, 0), k); d1 = np.where(d1 <= 0, LOIN, d1); d0 = np.minimum(d0, d1)
    pt = lambda x: cv2.resize(x, (w, h), interpolation=cv2.INTER_NEAREST); gr = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR); d0, d1 = pt(d0), pt(d1); rays, _ = cam_rays(cam, h, w); T1, L1, T0, L0 = marche(d1, rays, o, f, sun, int(G_("PAS", 60)), 1000, d0)
    lo, hi = np.log1p(d0), np.log1p(d1); L0, L1 = joint_blur(L0, lo, 4, .12), joint_blur(L1, hi, 4, .12); T0, T1 = joint_blur(T0[..., None], lo, 4, .12), joint_blur(T1[..., None], hi, 4, .12); d0, d1 = gr(d0), gr(d1); t = np.clip((D-d0)/np.maximum(d1-d0, .02), 0, 1).astype(np.float32)
    u = W/1600; m = cv2.medianBlur(t, 5) if "mist" not in E else t; bruite = np.clip(cv2.GaussianBlur(np.abs(t-cv2.medianBlur(t, 3)), (0, 0), 2.6*max(u, .5))*(7 if "mist" not in E else 12), 0, 1); t = (cv2.GaussianBlur(m, (0, 0), .8 if "mist" not in E else .35)*(1-bruite)+cv2.GaussianBlur(t, (0, 0), (2.4 if "mist" not in E else 1.9)*max(u, .5))*bruite)[..., None]
    r = E["rgb"]*(gr(T0)[..., None]*(1-t)+gr(T1)[..., None]*t)+a*(gr(L0)*(1-t)+gr(L1)*t)
    if a.min() < .98:
        h, w = H//(sc*2), W//(sc*2); rays, _ = cam_rays(cam, h, w); T, L = marche(np.full((h, w), LOIN, np.float32), rays, o, f, sun, 56, 5000); T, L = cv2.GaussianBlur(T, (0, 0), 1.6), cv2.GaussianBlur(L, (0, 0), 1.6); r = r+(1-a)*(S*cv2.resize(T, (W, H))[..., None]+cv2.resize(L, (W, H)))
    return r
def mottes(r, dp, cam, f):
    """terre arrachée par la roue arrière droite et la roue avant : trajectoires balistiques, tracées sur la durée d'ouverture (180 degrés)."""
    H, W = r.shape[:2]; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; S = 4; masque_ = np.zeros((H, W), np.float32)
    for e in range(int(f)*3-110, int(f)*3+1):
        g = np.random.default_rng(90000+e); te = e/3
        for _ in range(6):
            av_ = g.random() < .25; y0 = K.EMPAT if av_ else 0; v = float(K.vitesse(te)); el_ = min(1., v/1.8); a = g.uniform(.15, .95); vit_ = v*g.uniform(.35, .95); p0 = np.array([K.X_EXT+g.uniform(-.13, .17), float(K.avance(te))+y0-.525*math.sin(a), .525-.525*math.cos(a)+.02]); vv = np.array([g.normal(.18, .30), v-vit_*math.cos(a)-v*.25, vit_*math.sin(a)*.95+.35*el_]); rr = g.uniform(.0011, .0036)*(1.9 if g.random() < .10 else 1); u = g.random()
            if g.random() > el_ or av_: continue                                   # à l’arrêt, rien ne vole ; et pas de mottes sombres dans la poussière claire de la roue avant
            pts = []
            for q in (f-.25, f+.25):
                t = (q-te-u*.0)/K.FPS
                if t <= 0: break
                X = p0+vv*t+np.array([0, 0, -4.9*t*t]); pts.append(X)
            if len(pts) < 2 or pts[1][2] < float(K.sol(pts[1][0], pts[1][1])): continue
            x, y, z = RP.project(np.array(pts, np.float32), cam, H, W)
            if min(z) < .15 or not (-40 < x[0] < W+40 and -40 < y[0] < H+40): continue
            l = max(1., math.hypot(x[1]-x[0], y[1]-y[0])); d_ = 2*rr*cam["fx"]*W/z.mean(); cx, cy = int(np.clip(x.mean(), 0, W-1)), int(np.clip(y.mean(), 0, H-1))
            if dp[cy, cx] < z.mean()-.02: continue
            m = np.zeros((H, W), np.float32) if False else None; ep = max(1, int(round(d_))); al = min(.85, d_/ep)*min(1., d_/(l+d_)*1.8); cv2.line(masque_, (int(x[0]*S), int(y[0]*S)), (int(x[1]*S), int(y[1]*S)), float(al), ep, cv2.LINE_AA, 2)
    masque_ = cv2.GaussianBlur(masque_, (0, 0), .5*W/960).clip(0, .95)[..., None]; return r*(1-masque_)+masque_*np.array([.075, .027, .011], np.float32)*G_("MOTTES", 1.)
def sans_points(rgb, D):
    """points blancs isolés des feuillages à contre-jour (un ou deux pixels) : ramenés près de la médiane de leur voisinage, sinon ils clignotent d'une image à l'autre. Le camion (moins de 5,5 m) n'est pas touché."""
    L = np.ascontiguousarray(rgb@LUM, np.float32); M = cv2.medianBlur(L, 5); iso = (L > 2.2*M+.06) & (np.asarray(D) > 5.5); k = np.where(iso, (1.35*M+.03)/np.maximum(L, 1e-4), 1).astype(np.float32); return rgb*np.minimum(k, 1)[..., None]
def fini(E, cam, f, d):
    if E.get("suite") and "mist" not in E and os.path.exists("%s/%04d.exr" % (d, f)): E = read_exr("%s/%04d.exr" % (d, f))    # tools/suite.py --mode fixe ne transmet pas la passe Mist : on relit l'image d'origine (rien n'est moyenné dans le temps, tout bouge)
    s = read_exr(d+"/soleil.exr"); m = json.load(open(d+"/soleil.json")); sun = {"depth": s["depth"], "matrix": np.array(m["matrix"], np.float32), "bias": .25}
    H, W = E["rgb"].shape[:2]; D = distance(E, cam); E = dict(E, alpha=couverture(E), rgb=sans_points(E["rgb"], D)); r = air(E, ciel(cam, H, W), D, cam, f, sun); r = mottes(r, D, cam, f)
    x, y, z = RP.project((np.asarray(cam["matrix"], np.float32)[:3, 3]+SUN*500)[None], cam, H, W); devant = float((np.asarray(cam["matrix"], np.float32)[:3, 2]*-1) @ SUN)
    if devant > .2 and -.4*W < x[0] < 1.4*W: lum = np.minimum(r, 12)*(1-np.clip(E["alpha"], 0, 1))[..., None]; r = shafts(r, lum, (float(x[0])/W, float(y[0])/H), G_("RAYONS", .10), .5, tint=(1., .74, .46))
    r = bloom(r, .075); r = np.maximum(aberration(vignette(r, .26), .5), 0)
    t = np.clip((np.log2(r@LUM+1e-4)-np.log2(.18))/3+.5, 0, 1)[..., None]; r = r*((1-t)*np.array([.93, 1., 1.10], np.float32)+t*np.array([1.05, 1., .92], np.float32))
    im = to_display(r, os.environ.get("LOOK", "AgX - High Contrast"), exposure=G_("EXPO", 0)+float(np.interp(f, (1, 14, 40, 58, 110, 138), (1.42, 1.32, 1.0, .70, .72, .40)))); g = (im@LUM)[..., None]; return (g+(im-g)*G_("SAT", 1.10)).clip(0, 1)
