"""n4_prep.py : textures du plan n4, calculées une fois → lib/n4/. Lancement : venv/bin/python plans/n4_prep.py
  capot_<livrée>.png  face avant du capot (2,46 x 0,60 m) : peinture usée et logo MIKA SERVICES (contour du fichier officiel, non redessiné, en une couleur)
  capot_data.png      R rugosité, V métal à nu, B relief
  tambour.png         R film de bitume et poussière, V rugosité, B part mouillée ; tambour_h.png (16 bits) relief : gouttes, coulures, rayures"""
import os, sys, math
import numpy as np, cv2
H_ = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H_, "..", "lib", "n4"); os.makedirs(D, exist_ok=True)
LOGO = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-kit/assets/img/logos/mika-services-blanc.png")
rng = np.random.default_rng(4)
def bruit(h, w, b=1.6, seed=0, ax=1., ay=1., lo=1., hi=1e9):
    """bruit périodique en 1/f^b, moyenne 0, écart type 1 ; ay < 1 : étiré dans le sens vertical de l'image (rapport 1/ay)"""
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.normal(size=(h, w)).astype(np.float32)); k = np.sqrt((np.fft.fftfreq(h)[:, None]*h/ay)**2+(np.fft.rfftfreq(w)[None]*w*ax)**2)
    a = np.where((k >= lo) & (k < hi), 1/np.maximum(k, 1e-6)**b, 0); v = np.fft.irfft2(f*a, s=(h, w)).astype(np.float32); return (v-v.mean())/v.std()
def pas(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def ecrit(n, a, bits=8): cv2.imwrite(os.path.join(D, n), (np.clip(a, 0, 1)*(65535 if bits == 16 else 255)+.5).astype(np.uint16 if bits == 16 else np.uint8)[..., ::-1] if a.ndim == 3 else (np.clip(a, 0, 1)*(65535 if bits == 16 else 255)+.5).astype(np.uint16 if bits == 16 else np.uint8))
def srgb(c): c = np.asarray(c, np.float32); return np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)

def capot():
    W, H = 4096, 1000; LW, LH = 2.46, .60; m = W/LW                     # 1665 px par mètre
    a = cv2.imread(LOGO, -1)[..., 3].astype(np.float32)/255; a = a[14:522, 44:1504]           # MIKA + SERVICES, sans les trois dômes ni la mention qui les accompagne
    lw = int(1.30*m); lh = int(round(lw*a.shape[0]/a.shape[1])); L = cv2.resize(cv2.GaussianBlur(a, (0, 0), .7), (lw, lh), interpolation=cv2.INTER_CUBIC); L = pas(L, .38, .62)
    M = np.zeros((H, W), np.float32); x0 = (W-lw)//2; y0 = int(H*.5-lh/2+.004*m); M[y0:y0+lh, x0:x0+lw] = L
    X, Y = np.meshgrid((np.arange(W)+.5)/m-LW/2, LH-(np.arange(H)+.5)/m); X, Y = X.astype(np.float32), Y.astype(np.float32); bord = np.minimum(np.minimum(X+LW/2, LW/2-X), np.minimum(Y, LH-Y))
    n1, n2, n3, n4 = bruit(H, W, 1.7, 1), bruit(H, W, 1.2, 2, lo=8), bruit(H, W, .75, 3, lo=40), bruit(H, W, 1.4, 4, ax=1.0, ay=.045, lo=2)      # nuages, taches, grain fin, coulures verticales
    # éclats de peinture : près des arêtes, plus en bas ; bords nets
    e = n2*.62+n3*.55+1.9*np.exp(-bord/.010)+.75*np.exp(-Y/.055)-.25*M; ec = pas(e, 2.45, 2.62); prim = pas(e, 2.05, 2.22)
    # rayures : traits fins
    S = np.zeros((H, W), np.float32)
    for _ in range(420):
        p = rng.random(2)*[W, H]; an = rng.normal(0, .35)+(math.pi/2 if rng.random() < .35 else 0); l = rng.exponential(90)+15; q = p+l*np.array([math.cos(an), math.sin(an)]); cv2.line(S, tuple(np.int32(p*16)), tuple(np.int32(q*16)), float(rng.uniform(.15, .8)), 1, cv2.LINE_AA, 4)
    S = cv2.GaussianBlur(S, (0, 0), .6)*(n1 > -.6)
    # projections de bitume : points noirs, surtout en bas
    B = np.zeros((H, W), np.float32)
    for _ in range(1500):
        y = H*(1-min(1, rng.exponential(.20))); x = rng.random()*W; r = rng.lognormal(.35, .6); cv2.circle(B, (int(x*16), int(y*16)), int(max(.6, r)*16), 1., -1, cv2.LINE_AA, 4)
    B = np.clip(cv2.GaussianBlur(B, (0, 0), .7), 0, 1)
    pous = np.clip(.10+.42*np.exp(-Y/.10)+.25*np.exp(-bord/.03)+.10*n1+.10*n4+.05*n3, 0, .85); coul = np.clip(pas(n4, .7, 2.4)*(.35+.65*pas(Y, .0, .5)), 0, 1)
    for nom, base in (("jaune", (.80, .335, .010)), ("marine", (.012, .034, .078)), ("anthracite", (.030, .031, .034))):
        C = np.ones((H, W, 3), np.float32)*np.array(base, np.float32)*(1+.07*n1+.03*n3)[..., None]
        blanc = np.array([.80, .79, .76], np.float32)*(1+.03*n1)[..., None]; C = C*(1-M[..., None])+blanc*M[..., None]
        def pose(c, k): return C*(1-k[..., None])+np.array(c, np.float32)*k[..., None]
        C = pose((.12, .105, .09), prim*.75); C = pose(((.17, .085, .045)), ec*(n3 > .1)); C = pose((.34, .33, .32), ec*(n3 <= .1)); C = pose((.62, .55, .45) if nom != "jaune" else (.70, .50, .24), np.clip(S*.35, 0, 1))
        C = pose((.30, .19, .115), pous*.40*(1-.25*M)); C = pose((.16, .10, .065), coul*.30); C = pose((.012, .010, .009), B*.92); ecrit("capot_%s.png" % nom, srgb(np.clip(C, 0, 1)))
    ecrit("capot_data.png", np.stack([np.clip(.30+.30*pous+.06*n3+.10*S+.25*prim-.12*B, .12, .9), ec*(n3 <= .1), np.clip(.5+.10*M-.22*prim-.18*ec+.06*n3*.3+.20*B-.05*S, 0, 1)], -1))
    v = cv2.imread(D+"/capot_jaune.png"); cv2.imwrite(H_+"/../out/n4_vues/capot.jpg", np.vstack([cv2.resize(cv2.imread(D+"/capot_%s.png" % q), (2048, 500), interpolation=cv2.INTER_AREA) for q in ("jaune", "marine", "anthracite")]))

def tambour():
    """v : tour du cylindre (4,398 m, 8192 px), u : largeur (2,10 m, 4096 px) ; l'image est rangée [tour, largeur]"""
    H, W = 8192, 4096; pu, pv = 2.10/W, 4.398/H; h, w = 2048, 1024; up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
    u = ((np.arange(W)+.5)*pu).astype(np.float32); bord = np.minimum(u, 2.10-u)[None]
    larg = up(bruit(h, w, 1.5, 21, ax=1., ay=.35)); band = up(bruit(h, w, 1.25, 22, ax=1., ay=.10, lo=1.5)); fil = bruit(H, W, .55, 23, ax=1., ay=.016, lo=30); tache = up(bruit(h, w, 1.35, 24, ax=1., ay=.55, lo=5)); fin = bruit(H, W, .7, 25, lo=150)
    # film noir : traînées dans le sens du roulement, bandes de bitume séché aux deux bords, plaques de fines collées
    film = np.clip(.10+.10*band+.06*fil+.07*larg, 0, 1)+.62*np.exp(-(bord/.030)**1.6)*(.75+.25*tache)+.30*np.exp(-(bord/.095)**2)*(.6+.4*band); pl = pas(tache+.45*fin+.25*band, 2.15, 2.55); film = np.clip(film+.55*pl, 0, 1)
    # rayures fines du racleur et du sable
    ray = np.zeros((H, W), np.float32)
    for _ in range(2600):
        x = rng.random()*W; y = rng.random()*H; l = rng.exponential(900)+60; d = rng.normal(0, .004)*l; cv2.line(ray, (int(x*16), int(y*16)), (int((x+d)*16), int((y+l)*16)), float(rng.uniform(.1, 1.)), 1, cv2.LINE_AA, 4)
    ray = np.clip(ray, 0, 1)
    # eau : nappes mouillées en lés verticaux, gouttes, coulures
    mou = pas(band*.8+larg*.55+up(bruit(h, w, 1.1, 26, ax=1., ay=.05, lo=6))*.5, -.75, .9)
    T = 2048; G = np.zeros((T, T), np.float32); n = 46000; P = rng.random((n, 2))*T; R = np.clip(np.exp(rng.normal(math.log(1.9), .52, n)), .9, 9.5)          # tuile de 1,05 x 1,10 m ; rayon en pixels de 0,53 mm
    for (cx, cy), r in zip(P[np.argsort(R)], np.sort(R)):
        k = int(r*1.5)+2; xs, ys = np.arange(int(cx)-k, int(cx)+k+1), np.arange(int(cy)-k, int(cy)+k+1); ex = 1+.12*math.sin(cx*7.3); dx, dy = (xs-cx)[None]*ex, (ys-cy)[:, None]/(1.05+.05*r*.6)
        d = np.sqrt(dx*dx+dy*dy)/r; c = .52*r*np.sqrt(np.clip(1-d*d, 0, 1)); ix = np.ix_(ys % T, xs % T); G[ix] = np.maximum(G[ix], c)
    G = np.tile(G, (H//T, W//T))
    C = np.zeros((H, W), np.float32)
    for _ in range(230):                                                # rares coulures, de largeur changeante, interrompues
        x, y = rng.random()*W, rng.random()*H; r0 = rng.uniform(1.6, 4.0); r = r0
        for k in range(int(rng.exponential(30))+5):
            r = np.clip(r+rng.normal(0, .35), r0*.45, r0*1.5); x += rng.normal(0, 1.5); y += r*1.1
            if rng.random() < .94: cv2.circle(C, (int(x*16), int(y*16)), int(r*16), float(r*.42), -1, cv2.LINE_AA, 4)
    C = cv2.GaussianBlur(C, (0, 0), 1.3); eau = np.maximum(G*pas(mou, .05, .55)*(1-pas(film, .45, .75)*.7), C); eau = cv2.GaussianBlur(eau, (0, 0), .75)
    haut = eau/6.5; rel = np.clip(.12+.85*haut+.012*fil-.045*ray+.020*larg+.05*pl*(.6+.4*fin), 0, 1)                                                      # 1 = environ 3,7 mm
    rug = np.clip(.23+.045*fil+.05*larg+.16*np.clip(film, 0, 1)+.10*ray-.10*mou-.10*pas(eau, .1, .6), .04, 1)
    ecrit("tambour.png", np.stack([film, rug, np.clip(mou*.7+.3*pas(eau, .1, .5), 0, 1)], -1)); ecrit("tambour_h.png", rel, 16)
    v = np.dstack([film, rug, mou])[:2600]; cv2.imwrite(H_+"/../out/n4_vues/tambour.jpg", np.hstack([cv2.resize((v*255).astype(np.uint8), (1024, 650), interpolation=cv2.INTER_AREA), cv2.cvtColor((rel[:650, :1024]*255).astype(np.uint8), cv2.COLOR_GRAY2BGR)]))
if __name__ == "__main__":
    q = sys.argv[1:] or ["capot", "tambour"]
    if "capot" in q: capot()
    if "tambour" in q: tambour()
    print({f: os.path.getsize(D+"/"+f)//1000 for f in sorted(os.listdir(D))})
