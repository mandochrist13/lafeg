"""n2_textures.py : matières calculées de la montre du plan n2, dans lib/n2/. À lancer une fois : venv/bin/python plans/n2_textures.py [--refaire]
  cadran.png   (52 x 52 mm) R : encre ; V : fêlures de l'émail ; B : salissures
  tambour.png  (un tambour déroulé : 3,2 mm x circonférence ; chiffres 0 à 9) R : peinture ivoire ; V : creux de la gravure ; B : usure
  verre.png    (54 x 54 mm) R : voile et doigts ; V : poussières et fibres ; B : micro-rayures
  flinque.png  (15 x 15 mm) guillochage de la platine
  pouce.png    (26 x 26 mm) trace de pouce sur le verre, calculée : ce n'est l'empreinte de personne
  usure.png    (48 x 48 mm, raccordable) R : patine à grandes taches ; V : rayures et petits chocs ; B : grain fin
Police des chiffres : Gloock (Duarte Pinto, licence OFL 1.1). Traces de doigts : Fingerprints002 (Lennart Demes, ambientCG, CC0) ; les rayures sont calculées. Aucune marque, aucun autre texte que I à XII et 0 à 9."""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from n2_commun import *
ROOT = os.path.join(H, ".."); D = os.path.join(ROOT, "lib", "n2"); os.makedirs(D, exist_ok=True); REFAIRE = "--refaire" in sys.argv
POLICE = os.environ.get("N2_POLICE", os.path.join(D, "Gloock-Regular.ttf"))
g = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
def bruit(n, s, graine, octaves=4):
    """bruit lissé, moyenne 0, écart-type 1"""
    r = np.random.default_rng(graine); a = np.zeros((n, n), np.float32); w = 1.0
    for k in range(octaves):
        q = max(4, int(n/(s/2**k))); a += w*cv2.resize(r.normal(size=(q, q)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); w *= .5
    return (a-a.mean())/a.std()
def ecrire(nom, c, bits=8): q = 2**bits-1; cv2.imwrite(os.path.join(D, nom), (np.clip(np.stack(c[::-1], -1) if isinstance(c, (list, tuple)) else c, 0, 1)*q+.5).astype(np.uint8 if bits == 8 else np.uint16)); print("texture", nom, flush=True)


# ---------------------------------------------------------------- cadran
def cadran(n=8192, L=52.0, vieux=False, nom="cadran.png"):
    """vieux : variante aux fêlures et salissures plus marquées (cadran_b.png, banc d'essai n2_b)"""; v_ = lambda a, b: b if vieux else a
    k = n/L; im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im); P = lambda x, y: (n/2+x*k, n/2-y*k)
    pol = lambda r, a: P(r*math.sin(a), r*math.cos(a))
    def anneau(r, e): c = n/2; d.ellipse([c-(r+e/2)*k, c-(r+e/2)*k, c+(r+e/2)*k, c+(r+e/2)*k], outline=255, width=int(round(e*k)))
    anneau(24.35, .13); anneau(23.05, .13)
    for i in range(60):
        a = i*math.pi/30; e = .52 if i % 5 == 0 else .13; q = e/2/23.7; d.polygon([pol(23.05, a-q), pol(24.35, a-q), pol(24.35, a+q), pol(23.05, a+q)], fill=255)
    # chiffres romains peints, pieds vers le centre, traits rayonnants ; IIII comme sur les cadrans anciens
    R0, HT, RR = 17.35, 4.7, 19.6; GR, FI, SE = .74, .15, .14; W = {"I": 1.16, "V": 2.66, "X": 2.74}
    def car(c, x, a0):
        """x : bord gauche (mm) le long de l'arc ; pieds en y = 0"""
        T = lambda u, v: pol(R0+v, a0+(x+u)/RR); w = W[c]
        def bande(u0, u1, e, v0=0.0, v1=HT, m=14):
            A, B = [], []
            for i in range(m+1): t = i/m; v = v0+(v1-v0)*t; u = u0+(u1-u0)*t; A.append(T(u-e/2, v)); B.append(T(u+e/2, v))
            d.polygon(A+B[::-1], fill=255)
        def patin(u, l, haut):
            v = HT-SE if haut else 0.0; d.polygon([T(u-l/2+l*i/8, v) for i in range(9)]+[T(u+l/2-l*i/8, v+SE) for i in range(9)], fill=255); s = -1 if haut else 1; b = HT-SE if haut else SE      # congé entre le patin et le trait
            for sd in (-1, 1): d.polygon([T(u+sd*GR/2*.96, b+s*.42), T(u+sd*(GR/2+.05), b+s*.18), T(u+sd*l*.42, b), T(u, b)], fill=255)
        if c == "I": bande(w/2, w/2, GR); patin(w/2, 1.04, True); patin(w/2, 1.04, False)
        if c == "V":                                                    # deux jambages qui se rejoignent en une pointe franche
            m = 14; ba = w/2+.06; A = [(.62-GR/2, HT), (.62+GR/2, HT), (ba+.05, .95), (w-.38-FI/2, HT), (w-.38+FI/2, HT), (ba+.10, 0), (ba-.10, 0)]; Q = []
            for i in range(len(A)):
                (u0, v0), (u1, v1) = A[i], A[(i+1) % len(A)]; Q += [T(u0+(u1-u0)*j/m, v0+(v1-v0)*j/m) for j in range(m)]
            d.polygon(Q, fill=255); patin(.62, 1.16, True); d.polygon([T(w-.38-.38+.76*i/6, HT-SE) for i in range(7)]+[T(w-.0-.76*i/6, HT) for i in range(7)], fill=255)
        if c == "X":
            bande(w-.62, .62, GR); bande(.38, w-.38, FI); patin(.62, 1.16, True); patin(w-.62, 1.16, False)
            for u, v in ((w-.38, HT-SE), (.38, 0)): d.polygon([T(u-.38+.76*i/6, v) for i in range(7)]+[T(u+.38-.76*i/6, v+SE) for i in range(7)], fill=255)
    for h, s in enumerate(["XII", "I", "II", "III", "IIII", "V", None, "VII", "VIII", "IX", "X", "XI"]):
        if s is None: continue
        w = sum(W[c] for c in s); x = -w/2
        for c in s: car(c, x, h*math.pi/6+math.radians({4: -1.0, 5: -3.0, 7: 4.5, 8: 1.5}.get(h, 0))); x += W[c]      # la fenêtre pousse un peu ses voisins
    enc = np.asarray(im, np.float32)/255; b = bruit(n//4, 26, 3); b = cv2.resize(b, (n, n), interpolation=cv2.INTER_LINEAR); enc = np.clip((g(enc, 1.7)-.5+.05*b)*3.2+.5, 0, 1)                    # bord d'encre vivant
    fin = cv2.resize(np.random.default_rng(4).random((n//3+1, n//3+1)).astype(np.float32), (n, n), interpolation=cv2.INTER_LINEAR); usure = np.clip((cv2.resize(bruit(n//8, 90, 8), (n, n))-1.45)*.8, 0, .5)*(fin > .55); enc *= 1-.5*g(usure.astype(np.float32), 1.2)
    # fêlures : quelques longs cheveux qui partent du bord ou de la fenêtre, et un réseau très fin par endroits
    m = 4096; km = m/L; r = np.random.default_rng(21); fe = np.zeros((m, m), np.float32)
    def cheveu(x, y, a, lon, e, f):
        p = [(x, y)]; da = 0.0
        for _ in range(int(lon/.35)): da = .86*da+r.normal(0, .035); a += da; x += .35*math.cos(a); y += .35*math.sin(a); p.append((x, y))
        q = (np.array([[m/2+u*km, m/2-v*km] for u, v in p])*16).round().astype(np.int32); t = np.zeros((m, m), np.uint8); cv2.polylines(t, [q], False, 255, max(1, int(round(e*km))), cv2.LINE_AA, 4); t = t.astype(np.float32)/255; np.maximum(fe, t*f, out=fe); return p
    for a0, da, lon, f in ((2.62, .15, 15, .9), (3.55, -.25, 11, .8), (5.4, .3, 19, .7), (.35, -.1, 13, .75), (1.25, .35, 9, .6), (4.45, .05, 7, .7)):
        x, y = 25.6*math.sin(a0), 25.6*math.cos(a0); p = cheveu(x, y, math.atan2(-y, -x)+da, lon, v_(.016, .027), f)
        for _ in range(2): u, v = p[int(r.integers(len(p)//4, len(p)-2))]; cheveu(u, v, r.uniform(0, 2*math.pi), r.uniform(2, 6), v_(.012, .020), f*v_(.7, .75))
    for a0, lon in ((.6, 9), (2.3, 7), (3.7, 12), (5.6, 6)): cheveu(7.5*math.cos(a0), FY+7.5*math.sin(a0), a0+r.normal(0, .2), lon, v_(.014, .026), v_(.75, .9))
    pts = r.uniform(-26, 26, (2600, 2)); lab = np.zeros((m//2, m//2), np.int32); sub = cv2.Subdiv2D((0, 0, m//2, m//2))
    for u, v in pts: sub.insert((float(np.clip((u/L+.5)*m/2, 1, m//2-2)), float(np.clip((v/L+.5)*m/2, 1, m//2-2))))
    res = np.zeros((m, m), np.uint8)
    for c in sub.getVoronoiFacetList([])[0]: cv2.polylines(res, [(np.asarray(c)*2*16).round().astype(np.int32)], True, 255, 1, cv2.LINE_AA, 4)
    dx, dy = bruit(m, 60, 31)*3, bruit(m, 60, 32)*3; yy, xx = np.mgrid[0:m, 0:m].astype(np.float32); res = cv2.remap(res.astype(np.float32)/255, xx+dx, yy+dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    zone = np.clip((bruit(m, 900, 33, 3)-.35)*.9, 0, 1); fe = np.maximum(fe, res*zone*v_(.34, .50)); fe = cv2.resize(fe, (n, n), interpolation=cv2.INTER_CUBIC)
    # salissures : bord et pourtour de la fenêtre, points d'oxyde, voile
    X, Y = (xx/m-.5)*L, (.5-yy/m)*L; rr = np.hypot(X, Y); rf = np.hypot(X, Y-FY); s = .55*np.clip((rr-23.6)/2.2, 0, 1)**1.6+v_(.75, .80)*np.exp(-np.clip(rf-RO+v_(0, .05), 0, 9)/v_(.55, .80))*(rf > RI)+.25*np.exp(-np.clip(rr-2.4, 0, 9)/.9); s *= np.clip(.75+.35*bruit(m, 220, 41), .1, 1.4); s += v_(.10, .15)*np.clip(bruit(m, 700, 42, 3), 0, 2)
    pt = np.zeros((m, m), np.float32)
    for _ in range(170): cv2.circle(pt, (int(r.integers(m)), int(r.integers(m))), int(r.choice([1, 1, 1, 2, 2, 3])), float(r.uniform(.35, 1)), -1, cv2.LINE_AA)
    s = np.clip(s+.8*g(pt, .7), 0, 1); ecrire(nom, [enc, np.clip(fe, 0, 1), cv2.resize(s, (n, n), interpolation=cv2.INTER_LINEAR)])


# ---------------------------------------------------------------- tambour : chiffre k centré à la hauteur (k + 0,5)/10 de l'image (v vers le haut)
def tambour(w=640):
    k = w/PAS; h = int(round(2*math.pi*RT*k)); pas = h/10; im = np.zeros((h, w), np.float32); f = ImageFont.truetype(POLICE, 1000); b = f.getbbox("0"); f = ImageFont.truetype(POLICE, int(round(1000*HC*k/(b[3]-b[1]))))
    for c in range(10):
        t = Image.new("L", (w, int(pas)), 0); d = ImageDraw.Draw(t); q = f.getbbox(str(c)); z = f.getbbox("0"); d.text((w/2-(q[0]+q[2])/2, pas/2-(z[1]+z[3])/2), str(c), font=f, fill=255); a = np.asarray(t, np.float32)/255; y0 = int(round(h-(c+1)*pas)); im[y0:y0+a.shape[0]] = np.maximum(im[y0:y0+a.shape[0]], a)
    r = np.random.default_rng(5); n2 = lambda s, gr: cv2.resize(bruit(1024, s, gr), (w, h), interpolation=cv2.INTER_LINEAR); im = np.clip((g(im, 2.2)-.5+.035*n2(30, 6))*2.6+.5, 0, 1)
    creux = g(im, 3.5)*.6+g(im, 9)*.4; pe = im*(1-.30*np.clip(n2(16, 7)-1.75, 0, 1)); bord = np.abs(np.linspace(-1, 1, w))[None]; us = np.clip((bord-.90)/.10, 0, 1)**1.5*np.clip(.7+.5*n2(60, 9), 0, 1.3)+.35*np.clip(n2(40, 10)-1.7, 0, 1)
    sc = np.zeros((h, w), np.uint8)
    for _ in range(520): x, y, l = r.uniform(0, w), r.uniform(0, h), r.uniform(20, 420); a = r.normal(math.pi/2, .10); cv2.line(sc, (int(x), int(y)), (int(x+l*math.cos(a)), int(y+l*math.sin(a))), int(r.uniform(40, 200)), 1, cv2.LINE_AA)
    ecrire("tambour.png", [pe, creux, np.clip(us+.55*sc.astype(np.float32)/255, 0, 1)])


# ---------------------------------------------------------------- verre
def verre(n=2048):
    A = os.path.join(ROOT, "lib", "ambientcg"); L = lambda p: cv2.resize(cv2.imread(os.path.join(A, p), 0), (n, n), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    do = L("Fingerprints002/Fingerprints002_2K-JPG_Opacity.jpg"); do = np.clip((do-.16)*1.5, 0, 1)*np.clip(.5+.8*bruit(n, 700, 51, 3), 0, 1); ch = np.zeros((n, n), np.float32); r = np.random.default_rng(52)
    es = cv2.resize(r.random((n, n//40)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); M = cv2.getRotationMatrix2D((n/2, n/2), 28, 1.5); es = cv2.warpAffine(g(es, 1.0), M, (n, n), borderMode=cv2.BORDER_REFLECT); es = np.clip((es-.5)*1.6+.28, 0, 1)*np.clip(.5+.5*bruit(n, 500, 53, 3), 0, 1)      # trace d'un chiffon
    po = np.zeros((n, n), np.float32)
    for _ in range(420): cv2.circle(po, (int(r.integers(n)*8), int(r.integers(n)*8)), int(8*r.choice([.6, .8, 1, 1.3, 2.0], p=[.3, .3, .2, .15, .05])), float(r.uniform(.3, 1)), -1, cv2.LINE_AA, 3)
    for _ in range(16):
        x, y, a = r.uniform(0, n), r.uniform(0, n), r.uniform(0, 6.3); p = [(x, y)]; c = r.normal(0, .06)
        for _ in range(int(r.uniform(8, 30))): a += c+r.normal(0, .05); x += 4*math.cos(a); y += 4*math.sin(a); p.append((x, y))
        cv2.polylines(po, [(np.array(p)*16).round().astype(np.int32)], False, float(r.uniform(.35, .8)), 1, cv2.LINE_AA, 4)
    ra = np.zeros((n, n), np.float32)
    for _ in range(260):
        x, y, a, l = r.uniform(0, n), r.uniform(0, n), r.uniform(0, 3.15), r.exponential(90)+20; c = r.normal(0, .0016); p = []
        for i in range(12): p.append((x, y)); a += c*l/12; x += l/12*math.cos(a); y += l/12*math.sin(a)
        t = np.zeros((n, n), np.uint8) if False else None; cv2.polylines(ra, [(np.array(p)*16).round().astype(np.int32)], False, float(r.uniform(.25, 1)), 1, cv2.LINE_AA, 4)
    ecrire("verre.png", [np.clip(.75*do+.55*es, 0, 1), po, ra])


# ---------------------------------------------------------------- une trace de pouce sur le verre : crêtes nées d'un bruit filtré selon un champ d'orientation en boucle (aucune empreinte réelle)
def pouce(n=1024, L=26.0):
    m = 384; T = .47/L*m; yy, xx = np.mgrid[0:m, 0:m].astype(np.float32); X, Y = ((xx+.5)/m-.5)*L, (.5-(yy+.5)/m)*L; arg = lambda x0, y0: np.arctan2(Y-y0, X-x0)
    th = .5*(arg(.4, 1.6)-arg(5.6, -6.8))+math.radians(float(os.environ.get("POUCE_ANGLE", 0)))+.08*bruit(m, 170, 71, 2); r = np.random.default_rng(72); I = r.normal(size=(m, m)).astype(np.float32); K = 18; ker = []
    for k in range(K):
        a = k*math.pi/K; q = np.arange(-14, 15).astype(np.float32); u, v = np.meshgrid(q, q); c = -math.sin(a)*u+math.cos(a)*v*-1.0; e = np.exp(-(u*u+v*v)/(2*(T*.62)**2)); b = np.cos(2*math.pi*c/T)*e; b -= b.mean(); ker.append(b/np.abs(b).sum())
    w = (th % math.pi)/(math.pi/K); i0 = np.floor(w).astype(int) % K; f = w-np.floor(w)
    for _ in range(9): F = np.stack([cv2.filter2D(I, -1, k) for k in ker]); ii, jj = np.mgrid[0:m, 0:m]; I = F[i0, ii, jj]*(1-f)+F[(i0+1) % K, ii, jj]*f; I = np.tanh(I/(np.abs(I).mean()+1e-6)*1.4)
    cr = cv2.resize(I, (n, n), interpolation=cv2.INTER_CUBIC); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X, Y = ((xx+.5)/n-.5)*L, (.5-(yy+.5)/n)*L; pr = 1-np.clip((np.hypot(X/7.6, (Y-.4)/(10.2-.10*Y))-.70+.028*bruit(n, 210, 73, 3))/.36, 0, 1)
    pores = np.clip(1-1.6*np.clip(bruit(n, 15, 74, 2)-1.25, 0, 1), 0, 1); force = np.clip(.72+.34*bruit(n, 330, 75, 3)-.25*np.exp(-((X-1.2)**2+(Y+2)**2)/14), .10, 1); sec_ = np.clip(1.25-.9*np.clip(bruit(n, 34, 76, 3)-.55, 0, 1), 0, 1)
    ridge = np.clip(cr*1.7*force+.62*force-.12, 0, 1)*pores*sec_; ecrire("pouce.png", g((ridge*pr*pr*(3-2*pr)*.9+.10*pr).astype(np.float32), .8))


# ---------------------------------------------------------------- usure des métaux et de l'émail
def usure(n=2048, L=48.0):
    """patine, rayures et grain, raccordables bord à bord : une seule lecture d'image remplace plusieurs bruits calculés"""
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n, np.fft.rfftfreq(n)*n, indexing="ij")); f[0, 0] = 1; r = np.random.default_rng(31)
    def spectre(f0, f1, p): F = np.fft.rfft2(r.normal(size=(n, n)))*np.where(f < f0, 0, f**-p)*np.exp(-(f/f1)**2); q = np.fft.irfft2(F, s=(n, n)); return .5+.17*(q-q.mean())/q.std()
    pat, grain = spectre(2, 400, 1.55), spectre(18, 900, 1.15); m = 2; im = np.zeros((n*m, n*m), np.float32); k = n*m/L
    def trait(x, y, a, lg, w, v, courbe):
        t = np.linspace(-.5, .5, 14); X = x+np.cos(a)*t*lg-np.sin(a)*courbe*(t*t-.25)*lg; Y = y+np.sin(a)*t*lg+np.cos(a)*courbe*(t*t-.25)*lg; Q = np.zeros_like(im[:1, :1])
        for dx in (-L, 0, L):
            for dy in (-L, 0, L):
                P = np.stack([X+dx, Y+dy], -1)*k
                if P.max(0).min() < 0 or P.min(0).max() > n*m: continue
                if (P[:, 0].max() < 0) or (P[:, 1].max() < 0) or (P[:, 0].min() > n*m) or (P[:, 1].min() > n*m): continue
                x0, y0 = np.maximum(np.floor(P.min(0)-4).astype(int), 0); x1, y1 = np.minimum(np.ceil(P.max(0)+4).astype(int), n*m)
                if x1 <= x0 or y1 <= y0: continue
                c = np.zeros((y1-y0, x1-x0), np.uint8); cv2.polylines(c, [np.round((P-[x0, y0])*16).astype(np.int32)], False, 255, max(1, int(round(w*k))), cv2.LINE_AA, 4); np.maximum(im[y0:y1, x0:x1], c*(v/255), out=im[y0:y1, x0:x1])
    for i in range(2600): a = r.choice([.35, 1.2, 2.5])+r.normal(0, .35) if r.random() < .6 else r.uniform(0, math.pi); trait(*r.uniform(0, L, 2), a, r.lognormal(1.0, .7), .012, r.uniform(.08, .42)**1.3, r.normal(0, .12))
    for i in range(70): trait(*r.uniform(0, L, 2), r.uniform(0, math.pi), r.lognormal(.9, .6), r.uniform(.024, .05), r.uniform(.5, 1.0), r.normal(0, .15))
    for i in range(260): x, y = r.uniform(.2, L-.2, 2)*k; q = r.lognormal(-3.3, .55)*k; cv2.ellipse(im, (int(x), int(y)), (max(1, int(q)), max(1, int(q*r.uniform(.5, 1)))), r.uniform(0, 180), 0, 360, float(r.uniform(.35, 1)), -1, cv2.LINE_AA)
    ray = cv2.resize(cv2.GaussianBlur(im, (0, 0), .9), (n, n), interpolation=cv2.INTER_AREA); ecrire("usure.png", (pat, ray, grain), 16)


# ---------------------------------------------------------------- platine guillochée : rayons ondulés croisant des vagues concentriques, sous un émail bleu translucide
def flinque(n=2048, L=15.0):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X, Y = ((xx+.5)/n-.5)*L, (.5-(yy+.5)/n)*L; r = np.hypot(X, Y)+1e-6; a = np.arctan2(Y, X); w = a+.10*np.sin(r*2*math.pi/1.55); h = .5+.5*np.cos(w*72); h = h**.8; h = h*(.62+.38*np.cos(r*2*math.pi/.775)); h = np.clip(h, 0, 1); h = h*np.clip((r-.3)/1.0, 0, 1)
    ecrire("flinque.png", g(h.astype(np.float32), .8))


for nom, fn in (("cadran.png", cadran), ("tambour.png", tambour), ("verre.png", verre), ("flinque.png", flinque), ("usure.png", usure), ("pouce.png", pouce), ("cadran_b.png", lambda: cadran(vieux=True, nom="cadran_b.png"))):
    if REFAIRE or not os.path.exists(os.path.join(D, nom)): fn()
