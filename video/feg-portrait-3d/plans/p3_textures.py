"""Cartes d'image du plan 3 (lancé par p3.py si elles manquent) : tirage photo, plaque, carte du Gabon, plan sur papier, pièce, usure du vernis, traces sur les verres.
usage : venv/bin/python plans/p3_textures.py [tirage] [plaque] [carte] [plan] [piece] [vernis] [verre]   → lib/texture/p3/"""
import os, sys, math
import numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "..", "lib", "texture", "p3"); os.makedirs(OUT, exist_ok=True)
KIT = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-kit")                               # portrait détouré, logo et carte (lecture seule)
PLAQUE = (156.0, 31.0); CARTE_L = 54.0; TOUR = -20.0                            # plaque et ornement en millimètres ; orientation de la pièce en degrés
# recadrage du tirage, en pixels de la photo d'origine président2.png (1120 x 881)
X0, X1, Y0, Y1 = 262, 914, -52, 716
want = sys.argv[1:] or ["tirage", "plaque", "carte", "plan", "piece", "vernis", "verre"]


def gauss(shape, sig, rng):
    a = cv2.GaussianBlur(rng.normal(size=shape).astype(np.float32), (0, 0), sig) if np.isscalar(sig) else cv2.GaussianBlur(rng.normal(size=shape).astype(np.float32), (0, 0), sigmaX=sig[0], sigmaY=sig[1])
    return (a-a.mean())/a.std()


def fbm(n, base, rng, octaves=5, gain=.55):
    """bruit fractal n x n, base : taille des plus grosses taches en pixels."""
    out = np.zeros((n, n), np.float32)
    for k in range(octaves):
        s = max(2, int(n/(base/2**k))); a = rng.normal(size=(s+3, s+3)).astype(np.float32)
        out += gain**k*cv2.resize(a, (n, n), interpolation=cv2.INTER_CUBIC)
    return (out-out.mean())/out.std()


# lumière et voile reçus par le tirage à l'image 112 (rouge, vert, bleu), mesurés par régression sur le rendu : S = LUM * tirage + VOI
LUM, VOI, GENOU = np.array([2.80, 2.50, 2.18], np.float32), np.array([.008, .006, .005], np.float32), .86


def precompense(o):
    """courbe de tons globale, la même pour tous les pixels : le tirage est tel que l'image FINIE redonne les valeurs de la photo officielle, malgré le soleil chaud et la courbe d'affichage."""
    sys.path.insert(0, H); from p3_carte import inverse
    m = o.max(-1, keepdims=True); k = np.where(m > GENOU, GENOU+(.925-GENOU)*(1-np.exp(-np.maximum(m-GENOU, 0)/(.925-GENOU))), m); o = o*k/np.maximum(m, 1e-6)      # épaule : un papier ne peut pas être plus blanc que blanc
    return np.clip((inverse(o.astype(np.float32))-VOI)/LUM, 0, 1)


def tirage():
    """portrait officiel : silhouette détourée du kit (visage intact), posée sur un fond de studio clair ; lisière reprise depuis l'intérieur pour ôter le liseré sombre."""
    c = cv2.imread(KIT+"/assets/img/president-cut.png", -1).astype(np.float32); al, im = c[..., 3]/255, c[..., :3]; h, w = al.shape; rng = np.random.default_rng(3)
    dedans = cv2.erode((al > .995).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(np.float32); num, den = np.zeros_like(im), np.zeros_like(al)
    for sg, k in ((1.6, 1.0), (4.0, 1e-3), (10.0, 1e-6)): num += k*cv2.GaussianBlur(im*dedans[..., None], (0, 0), sg); den += k*cv2.GaussianBlur(dedans, (0, 0), sg)
    pris = np.clip(cv2.GaussianBlur(dedans, (0, 0), 1.0)*1.25-.12, 0, 1)[..., None]; col = im*pris+(1-pris)*num/np.maximum(den, 1e-12)[..., None]
    mat = np.clip((cv2.GaussianBlur(al, (0, 0), .8)-.60)/.36, 0, 1); up = -Y0; H2 = h+up; pad = lambda x: np.concatenate([np.repeat(x[:1]*0, up, 0), x], 0); col, mat = pad(col), pad(mat)
    y, x = np.mgrid[0:H2, 0:w].astype(np.float32); d = np.hypot((x-520)/620, (y-300)/560); t = np.clip(1.12-.62*d**1.5, .36, 1.12)[..., None]; fond = np.array([163, 157, 151], np.float32)*t**.9                       # BVR : gris clair, à peine bleuté
    fond += 5*cv2.resize(gauss((H2//16, w//16), 5, rng), (w, H2), interpolation=cv2.INTER_CUBIC)[..., None]; voile = cv2.GaussianBlur((1-mat), (0, 0), 7)[..., None]*mat[..., None]
    full = (col*(1-.16*voile)+.16*voile*fond)*mat[..., None]+fond*(1-mat[..., None]); full += cv2.GaussianBlur(rng.normal(size=(H2, w)).astype(np.float32), (0, 0), .7)[..., None]*2.2*(1-mat[..., None])
    c = full[Y0+up:Y1+up, X0:X1]; T = precompense(c[..., ::-1].clip(0, 255)/255); e = np.where(T <= .0031308, T*12.92, 1.055*np.maximum(T, 1e-9)**(1/2.4)-.055)
    cv2.imwrite(OUT+"/p3_tirage.png", (e[..., ::-1]*65535).clip(0, 65535).astype(np.uint16)); print("tirage", c.shape, "blanc le plus fort %.2f" % T.max())


def plaque():
    """gravure de la plaque, 24 px par millimètre : blanc = lettres. Texte exact de la vraie plaque."""
    from PIL import Image, ImageDraw, ImageFont
    S = 24; W, H = PLAQUE; im = Image.new("L", (int(W*S), int(H*S)), 0); d = ImageDraw.Draw(im); info = {}
    for txt, font, cap, base in (("Alain-Claude KOUAKOUA", "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf", 8.7, 13.4), ("Président de la FEG", "/usr/share/fonts/truetype/crosextra/Carlito-Italic.ttf", 7.7, 25.6)):
        f = ImageFont.truetype(font, 1000); x0, y0, x1, y1 = f.getbbox("H"); f = ImageFont.truetype(font, 1000*cap*S/(y1-y0)); trk = .018*f.size; L = sum(f.getlength(c) for c in txt)+trk*(len(txt)-1); x = (W*S-L)/2; asc = -f.getbbox("H", anchor="ls")[1]
        for c in txt: d.text((x, base*S), c, 255, f, anchor="ls"); x += f.getlength(c)+trk
        info[txt] = "%.1f mm de large, capitales %.2f mm" % (L/S, asc/S)
    im.save(OUT+"/p3_plaque.png"); print("plaque", im.size, info)


def carte():
    """ornement : contour du Gabon (OpenStreetMap et Natural Earth, kit du portrait), adouci comme une découpe à la scie, et marquage FEG tiré du logo."""
    import json, re
    from scipy import ndimage as ndi
    g = json.load(open(KIT+"/geo/gabon.json"))["gabon"]; R = []
    for sub in re.findall(r"M[^M]*", g): R.append(np.array([float(v) for v in re.findall(r"-?\d+\.?\d*", sub)]).reshape(-1, 2))
    big = max(R, key=lambda q: abs(np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]))); S = 20.; lo, hi = big.min(0), big.max(0); mm = CARTE_L/(hi-lo)[0]; M = 80; n = (np.ceil((hi-lo)*mm*S)+2*M).astype(int)
    im = np.zeros((n[1], n[0]), np.uint8); cv2.fillPoly(im, [np.round(((big-lo)*mm*S+M)*16).astype(np.int32)], 255, cv2.LINE_AA, 4); q = cv2.GaussianBlur(im.astype(np.float32)/255, (0, 0), .75*S); lab, k = ndi.label(q > .5); q = q*(lab == 1+np.argmax(np.bincount(lab.ravel())[1:])); sd = ndi.distance_transform_edt(q > .5)-ndi.distance_transform_edt(q <= .5)
    def contour(d):
        c, _ = cv2.findContours((cv2.GaussianBlur(sd.astype(np.float32), (0, 0), 3) > d*S).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=len)[:, 0].astype(float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[c, c[:1]], axis=0).T))]; t = np.linspace(0, s[-1], int(s[-1]/S/.35), endpoint=False); p = np.stack([np.interp(t, s, np.r_[c[:, i], c[:1, i]]) for i in (0, 1)], -1)
        p = ndi.gaussian_filter1d(p, 1.3, axis=0, mode="wrap"); return np.stack([(p[:, 0]-n[0]/2)/S, (n[1]-M-p[:, 1])/S], -1)
    A, B = contour(0), contour(1.5); logo = cv2.imread(KIT+"/assets/img/feg-logo.png", -1)[..., 3]; h, w = logo.shape; bas = logo[int(.57*h):int(.94*h), int(.22*w):]; crois = logo[:int(.78*h)].copy(); lab, k = ndi.label(crois > 90)
    tail = ndi.sum(crois > 90, lab, range(1, k+1)); boxes = ndi.find_objects(lab); keep = np.zeros_like(crois); 
    for i, b in enumerate(boxes):
        ha, wa = b[0].stop-b[0].start, b[1].stop-b[1].start; rond = abs(ha-wa) < 5 and .70 < tail[i]/(ha*wa) < .86
        if tail[i] > 260 and not rond and b[1].start < .34*w: keep[lab == i+1] = crois[lab == i+1]                 # le croissant du globe, sans les points
    full = np.zeros((h, w), np.uint8); full[int(.57*h):int(.94*h), int(.22*w):] = bas; full[:int(.78*h)] = np.maximum(full[:int(.78*h)], keep); ys, xs = np.nonzero(full > 40); full = full[ys.min():ys.max()+1, xs.min():xs.max()+1]
    LW = CARTE_L*S; out = np.zeros((int(np.ptp(A[:, 1])*S), int(LW)), np.uint8); wl = int(.47*LW); hl = int(wl*full.shape[0]/full.shape[1]); r = cv2.resize(full, (wl, hl), interpolation=cv2.INTER_AREA); y1 = int((A[:, 1].max()-23.6)*S); x0 = int((-11.4-A[:, 0].min())*S); out[y1-hl:y1, x0:x0+wl] = r
    cv2.imwrite(OUT+"/p3_carte.png", out); np.savez(OUT+"/p3_carte.npz", bord=A, plaque=B); print("carte", len(A), len(B), A.min(0), A.max(0), out.shape)


def plan():
    """feuille A3 : un plan d'étage au trait, sans aucun texte ; 6 px par millimètre."""
    S = 6; W, H = 420*S, 297*S; im = np.full((H, W, 3), 246, np.float32); rng = np.random.default_rng(8); im += 2.2*fbm(2560, 500, rng, 4)[:H, :W, None]; ink = np.zeros((H, W), np.float32); F = lambda x, y: (int(round(x*S*16)), int(round(y*S*16)))
    def line(a, b, w=.35, v=.8): cv2.line(ink, F(*a), F(*b), v, max(1, int(round(w*S))), cv2.LINE_AA, 4)
    def wall(a, b, e=3.2):
        a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); n = np.array([-d[1], d[0]])*e/2; line(a+n, b+n, .5, .95); line(a-n, b-n, .5, .95); line(a+n, a-n, .5, .95); line(b+n, b-n, .5, .95)
    X, Y = [38, 96, 150, 212, 268, 330, 384], [40, 98, 142, 206, 258]
    for x in X: line((x, 24), (x, 272), .18, .35); cv2.circle(ink, F(x, 19), int(4.4*S*16), .55, 2, cv2.LINE_AA, 4)
    for y in Y: line((22, y), (398, y), .18, .35); cv2.circle(ink, F(17, y), int(4.4*S*16), .55, 2, cv2.LINE_AA, 4)
    for a, b in (((38, 40), (384, 40)), ((38, 258), (384, 258)), ((38, 40), (38, 258)), ((384, 40), (384, 258)), ((96, 40), (96, 128)), ((150, 98), (150, 206)), ((38, 142), (84, 142)), ((108, 142), (200, 142)), ((212, 40), (212, 126)), ((212, 158), (212, 258)), ((268, 98), (384, 98)), ((268, 114), (268, 206)), ((284, 206), (384, 206)), ((330, 206), (330, 244)), ((96, 206), (96, 258))): wall(a, b)
    for c, r, a in (((84, 142), 24, 0), ((212, 126), 28, 90), ((268, 98), 16, 90), ((268, 206), 16, 0), ((330, 244), 14, 90)): cv2.ellipse(ink, F(*c), (int(r*S*16), int(r*S*16)), a, 0, 90, .5, 2, cv2.LINE_AA, 4)
    for i in range(13): line((154+i*3.4, 160), (154+i*3.4, 200), .25, .6)
    for x in np.arange(290, 372, 7): line((x, 104), (x+22, 134), .2, .3)
    for x, y in ((62, 70), (240, 76), (300, 162), (356, 162), (120, 232), (180, 74)): cv2.rectangle(ink, F(x-12, y-6), F(x+12, y+6), .5, 2, cv2.LINE_AA, 4); cv2.circle(ink, F(x-18, y), int(3.2*S*16), .4, 2, cv2.LINE_AA, 4); cv2.circle(ink, F(x+18, y), int(3.2*S*16), .4, 2, cv2.LINE_AA, 4)
    ink = cv2.GaussianBlur(ink, (0, 0), .8)[..., None]; im = im*(1-ink)+ink*np.array([92, 66, 48], np.float32); pen = np.zeros((H, W), np.float32)
    t = np.linspace(0, 2*math.pi*1.08, 80); q = np.stack([246+30*np.cos(t)+2*np.sin(3*t), 78+19*np.sin(t)+1.5*np.cos(2*t)], -1); cv2.polylines(pen, [np.round(q*S*16).astype(np.int32)], False, 1., 4, cv2.LINE_AA, 4); q = np.array([(276, 88), (300, 112), (318, 118)]); cv2.polylines(pen, [np.round(q*S*16).astype(np.int32)], False, 1., 4, cv2.LINE_AA, 4)
    pen = cv2.GaussianBlur(pen, (0, 0), .9)[..., None]*.85; im = im*(1-pen)+pen*np.array([150, 52, 22], np.float32); cv2.imwrite(OUT+"/p3_plan.png", im.clip(0, 255).astype(np.uint8)); print("plan", im.shape)


def piece():
    """la pièce photographiée (Poly Haven), retournée, orientée et décolorée : reflets et lumière d'ambiance neutres ; 2048 x 1024."""
    a = cv2.imread(os.path.join(H, "..", "lib", "hdri", "photo_studio_loft_hall", "photo_studio_loft_hall_4k.hdr"), cv2.IMREAD_UNCHANGED).astype(np.float32); W2, H2 = 2048, 1024; a = cv2.resize(a, (W2, H2), interpolation=cv2.INTER_AREA)
    u = (np.arange(W2)+.5)/W2; phi = (u-.5)*2*math.pi; dx, dy = -np.cos(phi), np.sin(phi); t = math.radians(TOUR); bx, by = -dx*math.cos(t)-dy*math.sin(t), -dx*math.sin(t)+dy*math.cos(t); ui = (np.arctan2(by, -bx)/(2*math.pi)+.5)*W2-.5; i0 = np.floor(ui).astype(int); k = (ui-i0)[None, :, None]; a = a[:, i0 % W2]*(1-k)+a[:, (i0+1) % W2]*k
    Yl = a@np.array([.0722, .7152, .2126], np.float32); a = Yl[..., None]*.84+a*.16; a *= (np.minimum(.62*np.maximum(Yl, 1e-4)**.60, 7)/np.maximum(Yl, 1e-4))[..., None]        # murs clairs, fenêtres moins violentes (la lumière vraie vient des lampes)
    el = (np.arange(H2)+.5)/H2; bas = np.clip((el-.5)*5, 0, 1)[:, None, None]; a = a*(1-bas)+bas*a*np.array([.66, .90, 1.16], np.float32)
    cv2.imwrite(OUT+"/p3_piece.hdr", a.astype(np.float32)); v = np.clip(a*.55, 0, None); v = (v/(1+v))**(1/2.2)*255; cv2.imwrite(os.path.join(H, "..", "epreuves", "p3_piece.jpg"), cv2.resize(v, (1440, 720), interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8)); print("piece", a.shape, a.mean((0, 1)))


def scratches(n, count, lmin, lmax, wmin, wmax, rng, curve=.0, ang=None):
    """rayures fines, trait par trait, sur une image n x n."""
    a = np.zeros((n, n), np.float32); S = 8
    for _ in range(count):
        L = rng.uniform(lmin, lmax); t = rng.uniform(0, math.pi) if ang is None else rng.normal(ang[0], ang[1]); k = rng.normal(0, curve); x, y = rng.uniform(0, n, 2); m = max(6, int(L/24)); s = np.linspace(-.5, .5, m)*L
        th = t+k*s; px = x+np.cumsum(np.cos(th))*L/m; py = y+np.cumsum(np.sin(th))*L/m
        tmp = np.round(np.stack([px, py], -1)*S).astype(np.int32); v = rng.uniform(.25, 1)**1.6
        cv2.polylines(a, [tmp], False, float(v), 1 if rng.random() < .8 else 2, cv2.LINE_AA, 3)
    return a


def vernis():
    """R : ternissure (0 net … 1 voilé) ; V : poussière ; B : micro-rayures. 4096 px pour 0,70 m (0,17 mm par pixel)."""
    n = 4096; mm = n/700.; rng = np.random.default_rng(17)
    ter = .30+.16*fbm(n, 900, rng, 6)                                              # voile général inégal
    wipe = np.zeros((n, n), np.float32)                                            # passages de chiffon : arcs larges
    for _ in range(46):
        c = rng.uniform(-.3, 1.3, 2)*n; r = rng.uniform(.25, .9)*n; a0 = rng.uniform(0, 360); l = np.zeros((n//4, n//4), np.float32)
        cv2.ellipse(l, (int(c[0]/4), int(c[1]/4)), (int(r/4), int(r/4*rng.uniform(.8, 1))), 0, a0, a0+rng.uniform(25, 80), 1, int(rng.uniform(14, 34)*mm/4), cv2.LINE_AA)
        wipe += cv2.resize(cv2.GaussianBlur(l, (0, 0), 6), (n, n))*rng.uniform(-.10, .12)
    fine = cv2.resize(gauss((n//2, n//2), (18, 1.2), rng), (n, n)); ter += wipe*(1+.35*fine)
    # anneau laissé par un verre : trait irrégulier, deux passages décalés
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); RING = (.335*n, .60*n, 33.5*mm)
    for dx, dy, amp, w0 in ((0, 0, .46, 1.15), (2.6*mm, -1.4*mm, .20, .8)):
        rx, ry = xx-RING[0]-dx, yy-RING[1]-dy; rr = np.hypot(rx, ry); th = np.arctan2(ry, rx); mod = np.clip(.55+.5*np.sin(th*1.0+.8)+.25*np.sin(th*3+2)+.15*np.sin(th*7), 0, 1)
        ter += amp*mod*np.exp(-((rr-RING[2]-.5*mm*np.sin(th*2+1))/(w0*mm))**2)
    # empreintes de doigts et de paume, très légères
    for _ in range(26):
        cx, cy = rng.uniform(.05, .95, 2)*n; a = rng.uniform(0, math.pi); R = 60*mm/4; s = int(18*mm); x0, y0 = int(cx)-s, int(cy)-s
        if x0 < 0 or y0 < 0 or x0+2*s >= n or y0+2*s >= n: continue
        ter[y0:y0+2*s, x0:x0+2*s] += finger(2*s, mm, rng, a)*rng.uniform(.10, .28)
    dust = np.zeros((n, n), np.float32)
    for r0, cnt, v in ((1, 5200, .55), (1.6, 1500, .8), (2.4, 260, 1.)):
        for x, y in rng.uniform(0, n, (cnt, 2)): cv2.circle(dust, (int(x*8), int(y*8)), int(r0*rng.uniform(.6, 1.25)*8), float(v*rng.uniform(.4, 1)), -1, cv2.LINE_AA, 3)
    dust = np.maximum(dust, .9*scratches(n, 90, 10*mm, 30*mm, 1, 2, rng, .03)*(rng.random((n, n)) < 2))                                  # fibres
    dust = np.maximum(cv2.GaussianBlur(dust, (0, 0), .7), .10*np.clip(fbm(n, 500, rng, 5)*.5+.5, 0, 1))
    ray = scratches(n, 5200, 5*mm, 60*mm, 1, 2, rng, .0015)*.8+scratches(n, 1800, 20*mm, 160*mm, 1, 2, rng, .0006, (0.05, .35))*.6
    ray = cv2.GaussianBlur(ray, (0, 0), .6)
    cv2.imwrite(OUT+"/p3_vernis.png", (np.stack([ray, dust, ter], -1).clip(0, 1)*255).astype(np.uint8)); print("vernis", ter.mean(), ter.min(), ter.max())


def finger(s, px, rng, ang):
    """empreinte digitale dans un carré s x s ; px : pixels par millimètre."""
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32); x, y = (xx-s/2)/px, (yy-s/2)/px; c, d = math.cos(ang), math.sin(ang); x, y = x*c+y*d, -x*d+y*c
    # crêtes en boucle : distance à un arc déformé
    q = np.hypot(x*1.25, (y+3.5)*np.where(y+3.5 < 0, .62, 1.05))+.8*np.sin(y*.35+x*.15); rid = .5+.5*np.sin(q*2*math.pi/.52)
    m = np.clip(1.25-np.hypot(x/6.6, y/9.2)**3, 0, 1); pat = cv2.GaussianBlur(rng.normal(size=(s, s)).astype(np.float32), (0, 0), 1.3*px); pat = np.clip(.62+.5*pat/pat.std(), 0, 1)
    return (m*pat*(.35+.65*rid)).astype(np.float32)


def verre():
    """R : voile gras (doigts, essuyage) ; V : poussière. 1536 px pour 50 mm, un verre par moitié de l'image."""
    n = 1536; px = n/50.; out = np.zeros((n, 2*n, 3), np.float32)
    for k in (0, 1):
        rng = np.random.default_rng(41+k); g = np.zeros((n, n), np.float32)
        streak = cv2.warpAffine(gauss((n, n), (60, 2.2), rng), cv2.getRotationMatrix2D((n/2, n/2), 32-50*k, 1.45), (n, n), borderMode=cv2.BORDER_REFLECT); cloud = fbm(n, 520, rng, 5)
        g += np.clip(.05+.035*cloud, 0, 1)*(1+.55*np.clip(streak, -1.5, 2))
        for (cx, cy, a, v) in (((.76, .74, .5, .55), (.70, .20, 1.9, .26)) if k == 0 else ((.30, .68, 2.5, .40), (.66, .34, .9, .2))):
            s = int(24*px); f = finger(s, px, rng, a); x0, y0 = int(cx*n)-s//2, int(cy*n)-s//2; ys, xs = slice(max(0, y0), min(n, y0+s)), slice(max(0, x0), min(n, x0+s)); g[ys, xs] += v*f[ys.start-y0:ys.stop-y0, xs.start-x0:xs.stop-x0]
        dust = np.zeros((n, n), np.float32)
        for r0, cnt in ((2.0, 170), (3.4, 60), (5.0, 12)):
            for x, y in rng.uniform(0, n, (cnt, 2)): cv2.circle(dust, (int(x*8), int(y*8)), int(r0*rng.uniform(.6, 1.2)*8), float(rng.uniform(.4, 1)), -1, cv2.LINE_AA, 3)
        dust = np.maximum(dust, scratches(n, 5, 2*px, 6*px, 1, 2, rng, .02))
        out[:, k*n:(k+1)*n, 2] = g; out[:, k*n:(k+1)*n, 1] = cv2.GaussianBlur(dust, (0, 0), 1.0)
    cv2.imwrite(OUT+"/p3_verre.png", (out.clip(0, 1)*255).astype(np.uint8)); print("verre", out[..., 2].mean(), out[..., 2].max())


for w in want: globals()[w]()
