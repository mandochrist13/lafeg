"""n6_textures.py : textures peintes du plan n6, calculées une fois : venv/bin/python plans/n6_textures.py [alu] [pierre] [ciel]
  alu → lib/n6/alu.png : aluminium noir satiné, les neuf plaques rangées l'une sous l'autre (R : poussière, V : rugosité, B : relief) ; alu.json : rang de chaque plaque ; « laiton » : ancienne matière, abandonnée
  laiton → lib/n6/laiton.png : les neuf plaques rangées l'une sous l'autre (R : patine, V : rugosité, B : relief) ; laiton.json : rang de chaque plaque
  pierre → lib/n6/pierre_col.jpg et pierre_don.png (R : relief, V : rugosité) : travertin (ambientCG Travertine009) recoupé en panneaux, pores, humidité, coulures
  ciel   → lib/n6/rue.hdr : rue ensoleillée (Poly Haven palermo_sidewalk), réchauffée"""
import cv2, numpy as np, json, os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import n6_commun as C6
B = os.path.join(H, ".."); L6 = B+"/lib/n6"; quoi = sys.argv[1:] or ["alu", "pierre", "ciel"]; G = json.load(open(L6+"/gravures.json"))
def flou(a, sx, sy):
    """gaussienne étirée ; les grands rayons passent par une image réduite."""
    kx, ky = max(1, int(sx/4)), max(1, int(sy/4)); h, w = a.shape[:2]
    if kx > 1 or ky > 1: b = cv2.resize(a, (max(4, w//kx), max(4, h//ky)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b, (0, 0), max(.3, sx/kx), sigmaY=max(.3, sy/ky)), (w, h), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(a, (0, 0), max(.01, sx), sigmaY=max(.01, sy))
def bruit(h, w, sx, sy, g):
    """bruit lissé, moyenne 0, écart-type 1."""
    m = int(3*max(sx, sy))+4; m = min(m, 900); a = flou(np.random.default_rng(g).normal(size=(h+2*m, w+2*m)).astype(np.float32), sx, sy)[m:m+h, m:m+w]; return (a-a.mean())/max(a.std(), 1e-9)
def fbm(h, w, sx, sy, g, n=4, k=.55): a = sum(k**i*bruit(h, w, max(sx/2**i, .5), max(sy/2**i, .5), g*31+i) for i in range(n)); return a/a.std()
S = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def ecrit(p, a): cv2.imwrite(p, (np.clip(a, 0, 1)*255+.5).astype(np.uint8)[..., ::-1] if a.ndim == 3 else (np.clip(a, 0, 1)*255+.5).astype(np.uint8)); print(p, a.shape, os.path.getsize(p)//1000, "ko", flush=True)
# ================================================================ aluminium anodisé noir : presque parfait ; brossage très fin, un peu de poussière en haut des arêtes, autour des vis et des lettres, deux traces de doigts en tout
if "alu" in quoi:
    R_ = 5600; WM = .675; W = int(round(WM*R_)); doigts = cv2.imread(B+"/lib/ambientcg/Fingerprints002/Fingerprints002_2K-JPG_Color.jpg", 0).astype(np.float32)/255; rangs, info, y = [], [], 0; TRACES = {8: [(.262, .010, .40), (.246, -.012, .36)], 2: [(.232, .002, .38)]}      # plaque : (x, z en m, échelle)
    for k, g in enumerate(G):
        l, ht = (C6.T_LARG, C6.T_HAUT) if k == 8 else (C6.LARG, C6.HAUT); h = int(round(ht*R_)); X, Z = np.meshgrid((np.arange(W)+.5)/R_-WM/2, ht/2-(np.arange(h)+.5)/R_); r = np.random.default_rng(400+k); g_ = 5000+97*k; m = np.zeros((h, W), np.uint8)
        for p in g["pieces"]: cv2.fillPoly(m, [np.round((np.array(q)*[R_, -R_]+[W/2, h/2])*16-8).astype(np.int32) for q in [p["outer"]]+p["trous"]], 255, cv2.LINE_AA, 4)
        dl = cv2.distanceTransform((m < 128).astype(np.uint8), cv2.DIST_L2, 5)/R_*1000; haut = (ht/2-Z)*1000; nuage, fin = fbm(h, W, 270, 190, g_, 4), fbm(h, W, 12, 10, g_+1, 4); vis = np.full((h, W), 99., np.float32)
        for sx in (-1, 1):
            for vz in ((-.048, .048) if k == 8 else (-.0132, .0132)): vis = np.minimum(vis, np.hypot(X-sx*(C6.T_LARG/2-.0225 if k == 8 else C6.LARG/2-.0215), Z-vz)*1000)
        P = .05+.018*nuage+.012*fin+.16*np.exp(-haut/1.6)*(1+.4*fin)+.05*np.exp(-haut/9)+.10*np.exp(-np.maximum(vis-3.8, 0)/1.1)*(1+.4*fin)+.05*np.exp(-dl/.5)*(1+.4*fin)
        grains = np.zeros((h, W), np.float32)
        for _ in range(int(420*l*ht/(.6*.046))): cv2.circle(grains, (int(r.integers(0, W)*16), int(r.integers(0, h)*16)), int(16*(.5+r.exponential(.55))), float(r.uniform(.3, 1)**2), -1, cv2.LINE_AA, 4)
        for _ in range(3): a = r.uniform(0, 6.3); q = np.cumsum(np.c_[np.cos(a+np.cumsum(r.normal(0, .25, 14))), np.sin(a+np.cumsum(r.normal(0, .25, 14)))]*r.uniform(2, 5), 0)+[r.uniform(0, W), r.uniform(0, h)]; cv2.polylines(grains, [np.round(q*16).astype(np.int32)], False, .35, 1, cv2.LINE_AA, 4)      # fibres
        P += .40*cv2.GaussianBlur(grains, (0, 0), .6); br = .75*bruit(h, W, 420, .60, g_+7)+.45*bruit(h, W, 180, 1.0, g_+8); br /= br.std(); T = np.zeros((h, W), np.float32)
        for tx, tz, e in TRACES.get(k, []):
            q = 760; a, b = int(r.integers(0, 2048-q)), int(r.integers(0, 2048-q)); t = cv2.resize(doigts[a:a+q, b:b+q], None, fx=e, fy=e, interpolation=cv2.INTER_AREA); n = t.shape[0]; yy, xx = np.mgrid[:n, :n]/n*2-1; t = t*S((1-np.hypot(xx, yy))/.45); cx, cy = int((tx+WM/2)*R_), int((ht/2-tz)*R_); y0, x0 = cy-n//2, cx-n//2; ya, yb, xa, xb = max(0, y0), min(h, y0+n), max(0, x0), min(W, x0+n); T[ya:yb, xa:xb] = np.maximum(T[ya:yb, xa:xb], t[ya-y0:yb-y0, xa-x0:xb-x0])
        ray = np.zeros((h, W), np.float32)
        for _ in range(int(34*l*ht/(.6*.046))): a = r.normal(0, .3); lg = r.exponential(.007)*R_+8; cx, cy = r.uniform(0, W), r.uniform(0, h); d = np.array([math.cos(a), math.sin(a)])*lg/2; cv2.line(ray, (int((cx-d[0])*16), int((cy-d[1])*16)), (int((cx+d[0])*16), int((cy+d[1])*16)), float(r.uniform(.15, 1)**1.6), 1, cv2.LINE_AA, 4)
        V = .5+.050*br+.030*nuage+.015*fin-.30*T+.10*ray; D = .5+.10*br-.35*ray; im = cv2.copyMakeBorder(np.stack([P+.10*T, V, D], -1).clip(0, 1), 6, 6, 0, 0, cv2.BORDER_REPLICATE); rangs.append(im); info.append([y+6, h]); y += h+12
    A = np.vstack(rangs); ecrit(L6+"/alu.png", A); json.dump(dict(rangs=info, haut=A.shape[0], large=W, metre=R_, wm=WM), open(L6+"/alu.json", "w"))
# ================================================================ laiton
if "laiton" in quoi:
    R_ = 5600; WM = .675; W = int(round(WM*R_)); doigts = cv2.imread(B+"/lib/ambientcg/Fingerprints002/Fingerprints002_2K-JPG_Color.jpg", 0).astype(np.float32)/255; rangs, info, y = [], [], 0
    for k, g in enumerate(G):
        l, ht = (C6.T_LARG, C6.T_HAUT) if k == 8 else (C6.LARG, C6.HAUT); h = int(round(ht*R_)); x = (np.arange(W)+.5)/R_-WM/2; z = ht/2-(np.arange(h)+.5)/R_; X, Z = np.meshgrid(x, z); r = np.random.default_rng(100+k); g_ = 1000+97*k
        m = np.zeros((h, W), np.uint8)
        for p in g["pieces"]: cv2.fillPoly(m, [np.round((np.array(q)*[R_, -R_]+[W/2, h/2])*16-8).astype(np.int32) for q in [p["outer"]]+p["trous"]], 255, cv2.LINE_AA, 4)
        dl = cv2.distanceTransform((m < 128).astype(np.uint8), cv2.DIST_L2, 5)/R_*1000                           # distance aux lettres (mm)
        bord = np.minimum(l/2-np.abs(X), ht/2-np.abs(Z))*1000; coin = np.hypot(np.maximum(0, 12-(l/2-np.abs(X))*1000), np.maximum(0, 12-(ht/2-np.abs(Z))*1000))      # mm
        nuage, fin = fbm(h, W, 270, 190, g_, 5), fbm(h, W, 15, 12, g_+1, 4)
        vis = np.full((h, W), 99., np.float32)
        for sx in (-1, 1):
            for vz in ((-.045, .045) if k == 8 else (-.0132, .0132)): vis = np.minimum(vis, np.hypot(X-sx*(C6.T_LARG/2-.0165 if k == 8 else C6.LARG/2-.0215), Z-vz)*1000)
        P = .070+.024*nuage+.008*fin
        P += .44*np.exp(-np.maximum(bord, 0)/1.25)*(1+.30*fin)+.10*np.exp(-bord/6.)*(1+.5*nuage)+.12*S((coin-7)/9)*(1+.3*fin)                                      # le chiffon ne va pas jusqu'au bord
        P += .48*np.exp(-dl/.42)*(1+.30*fin)+.075*np.exp(-dl/2.2)*(1+.5*fin)                                      # noir resté au pied des lettres
        P += .52*np.exp(-np.maximum(vis-3.6, 0)/.75)*(1+.3*fin)+.12*np.exp(-np.maximum(vis-3.6, 0)/3.2)*(1+.5*fin)
        P = np.where(vis < 3.7, .24+.08*fin, P)                                                                  # têtes de vis
        for _ in range(int(r.integers(3, 6)*(2 if k == 8 else 1))):                                              # coulures d'eau
            cx, wd, top = r.uniform(-l/2+.02, l/2-.02), r.uniform(.0012, .0045), r.uniform(-.2, .5)*ht; c = cx+.0009*np.cumsum(bruit(h, 3, .5, 30, int(r.integers(1e6)))[:, 1])[:, None]/40; q = np.exp(-((X-c)/wd)**2); P += r.uniform(.02, .08)*q*S((ht/2-Z)/(ht*.12))*S((Z+ht/2-(0 if r.random() < .5 else top))/(ht*.25))*(1+.5*fin)
        mouche = np.zeros((h, W), np.float32)
        for _ in range(int(230*l*ht/(.6*.046))):
            a = r.uniform(.4, 1)**2; cv2.circle(mouche, (int(r.integers(0, W)*16), int(r.integers(0, h)*16)), int(16*(.7+r.exponential(.9))), float(a), -1, cv2.LINE_AA, 4)
        mouche = cv2.GaussianBlur(mouche, (0, 0), .8)*np.clip(.55+.5*bruit(h, W, 160, 60, g_+5), 0, 1.4); P += .26*mouche
        # ---- brossage horizontal : filets très longs ; on le lit surtout par l'étirement du reflet
        br = .80*bruit(h, W, 520, .65, g_+7)+.42*bruit(h, W, 260, 1.2, g_+8)+.10*bruit(h, W, 900, 3.5, g_+9); br /= br.std(); T = np.zeros((h, W), np.float32)
        for _ in range(9 if k < 8 else 16):                                                                       # traces de doigts : surtout aux bouts et sur les bords, là où on a tenu la plaque
            q = int(r.integers(520, 900)); a, b = int(r.integers(0, 2048-q)), int(r.integers(0, 2048-q)); t = cv2.resize(doigts[a:a+q, b:b+q], None, fx=(e := r.uniform(.30, .46)), fy=e, interpolation=cv2.INTER_AREA); n = t.shape[0]
            u = r.uniform(.60, .97)*r.choice([-1, 1]) if r.random() < .72 else r.uniform(-.6, .6); cx, cy = int((u*l/2+WM/2)*R_), int(h*(r.uniform(-.1, .25) if r.random() < .5 else r.uniform(.6, 1.05))); yy, xx = np.mgrid[:n, :n]/n*2-1; t = t*S((1-np.hypot(xx, yy))/.45)*r.uniform(.5, 1.)
            y0, x0 = cy-n//2, cx-n//2; ya, yb, xa, xb = max(0, y0), min(h, y0+n), max(0, x0), min(W, x0+n)
            if yb > ya and xb > xa: T[ya:yb, xa:xb] = np.maximum(T[ya:yb, xa:xb], t[ya-y0:yb-y0, xa-x0:xb-x0])
        arc = np.zeros((h, W), np.float32)
        for _ in range(26 if k < 8 else 60):                                                                      # passages de chiffon, en arcs
            R0 = r.uniform(.10, .30)*R_; cx, cy = r.uniform(-.1, 1.1)*W, h/2+r.choice([-1, 1])*R0*r.uniform(.75, 1.02); cv2.ellipse(arc, (int(cx), int(cy)), (int(R0), int(R0*r.uniform(.8, 1.))), 0, 0, 360, float(r.uniform(-1, 1)), int(r.integers(2, 14)), cv2.LINE_AA)
        arc = cv2.GaussianBlur(arc, (0, 0), 2.2); ray = np.zeros((h, W), np.float32)
        for _ in range(int(150*l*ht/(.6*.046))):                                                                  # rayures
            a = r.normal(0, .22) if r.random() < .7 else r.uniform(-1.5, 1.5); lg = r.exponential(.011)*R_+12; cx, cy = r.uniform(0, W), r.uniform(0, h); d = np.array([math.cos(a), math.sin(a)])*lg/2; c = r.normal(0, .06)*lg; pts = np.array([[cx-d[0], cy-d[1]], [cx-d[1]*c/lg, cy+d[0]*c/lg], [cx+d[0], cy+d[1]]]); t = np.linspace(0, 1, 9)[:, None]; pts = (1-t)**2*pts[0]+2*t*(1-t)*pts[1]+t*t*pts[2]
            cv2.polylines(ray, [np.round(pts*16).astype(np.int32)], False, float(r.uniform(.15, 1.)**1.6), 1, cv2.LINE_AA, 4)
        ray = cv2.GaussianBlur(ray, (0, 0), .55)
        V = .5+.036*br+.020*nuage+.010*fin+.24*T*(.8+.2*fin)+.045*arc+.16*mouche+.14*np.clip(P-.3, 0, 1)+.12*ray
        D = .5+.10*br-.42*ray-.10*mouche
        im = np.stack([P, V, D], -1).clip(0, 1); im = cv2.copyMakeBorder(im, 6, 6, 0, 0, cv2.BORDER_REPLICATE); rangs.append(im); info.append([y+6, h]); y += h+12
    A = np.vstack(rangs); ecrit(L6+"/laiton.png", A); json.dump(dict(rangs=info, haut=A.shape[0], large=W, metre=R_, wm=WM), open(L6+"/laiton.json", "w"))
# ================================================================ pierre
if "pierre" in quoi:
    R_ = 2000; X0, X1, Z0, Z1 = C6.PIERRE; W, h = int((X1-X0)*R_), int((Z1-Z0)*R_); T = cv2.imread(B+"/lib/ambientcg/Travertine009/Travertine009_2K-JPG_Color.jpg").astype(np.float32)/255; TD = cv2.imread(B+"/lib/ambientcg/Travertine009/Travertine009_2K-JPG_Displacement.jpg", 0).astype(np.float32)/255
    ech = 2048/(1.55*R_); col, dep = np.zeros((h, W, 3), np.float32), np.zeros((h, W), np.float32); vx, vz = np.meshgrid((np.arange(W)+.5)/R_+X0, Z1-(np.arange(h)+.5)/R_); r = np.random.default_rng(6)
    for i, (x0, x1, z0, z1) in enumerate(C6.PANNEAUX):                                                          # chaque panneau est scié ailleurs dans le bloc
        s = (vx >= x0-.004) & (vx < x1+.004) & (vz >= z0-.004) & (vz < z1+.004); ys, xs = np.nonzero(s)
        if not len(ys): continue
        ya, yb, xa, xb = ys.min(), ys.max()+1, xs.min(), xs.max()+1; u, v = np.meshgrid(np.arange(xa, xb), np.arange(ya, yb)); fx, fy = r.choice([-1, 1], 2); a = math.radians(r.normal(0, 1.1)); u, v = u-(xa+xb)/2, v-(ya+yb)/2; u, v = u*math.cos(a)-v*math.sin(a), u*math.sin(a)+v*math.cos(a)
        mu, mv = (fx*u*ech+r.uniform(0, 2048)).astype(np.float32), (fy*v*ech*1.12+r.uniform(0, 2048)).astype(np.float32); c = cv2.remap(T, mu % 2048, mv % 2048, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); e = cv2.remap(TD, mu % 2048, mv % 2048, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); t = np.float32([1, 1+r.normal(0, .012), 1+r.normal(0, .025)])[::-1]*(1+r.normal(0, .035)); q = s[ya:yb, xa:xb]; col[ya:yb, xa:xb][q] = (c*t)[q]; dep[ya:yb, xa:xb][q] = e[q]
    g = col.mean(-1, keepdims=True); col = g+(col-g)*.72; col = np.clip(col, 0, 1)**1.16                         # crème, un peu moins jaune : c'est le laiton qui doit être doré
    veine = cv2.GaussianBlur(dep, (0, 0), 6)-cv2.GaussianBlur(dep, (0, 0), 60); veine /= veine.std()+1e-9; dec = (veine*9).astype(np.float32); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(h, dtype=np.float32)); ond = lambda a: cv2.remap(a, gx, gy+dec, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    lit = ond(bruit(h, W, 700, 16, 61))+.55*ond(bruit(h, W, 260, 7, 62)); lit /= lit.std()                       # les pores suivent les lits de la roche
    trous = S((ond(bruit(h, W, 4.6, 1.5, 63))-(2.45-.60*lit))/.70); gros = S((ond(bruit(h, W, 12, 3.6, 64))-(3.05-.62*lit))/.55); fente = S((ond(bruit(h, W, 42, 1.3, 65))-(2.95-.55*lit))/.6); pore = np.clip(np.maximum(np.maximum(trous*.80, gros), fente*.55), 0, 1); print("pores %.2f %%" % (100*(pore > .5).mean()))
    grain = bruit(h, W, 1.1, .9, 66); grain2 = fbm(h, W, 14, 7, 67); large = fbm(h, W, 420, 300, 68, 3)
    col = col*(1+.022*grain+.030*grain2+.035*large+.035*lit)[..., None]*(1-.10*cv2.GaussianBlur(pore, (0, 0), 3)[..., None]); col = col*(1-.86*pore[..., None])+.86*pore[..., None]*np.float32([.23, .30, .38])*(.75+.25*col.mean(-1, keepdims=True))      # BVR : fond des pores, terre
    # ---- humidité et coulures
    sale = np.zeros((h, W), np.float32)
    for x, z, wd, lg, f in C6.COULURES:
        for _ in range(7): c = x+r.normal(0, wd*.45); l_ = lg*r.uniform(.35, 1.); w_ = r.uniform(.0014, .0055); q = c+.0016*np.interp(vz[:, 0], np.linspace(Z0, Z1, 60), r.normal(size=60)); e = np.exp(-((vx-q[:, None])/w_)**2)*(vz < z)*np.exp(-np.maximum(z-vz, 0)/(l_*.55)); sale += f*r.uniform(.3, 1.)*e
        sale += .45*f*np.exp(-((vx-x)/(wd*1.1))**2)*(vz < z)*np.exp(-np.maximum(z-vz, 0)/(lg*.35))
    sale *= .8+.25*fbm(h, W, 5, 26, 69); joint = np.full((h, W), 99., np.float32)
    for x0, x1, z0, z1 in C6.PANNEAUX:
        s = (vx >= x0) & (vx < x1) & (vz >= z0) & (vz < z1); joint = np.where(s, np.minimum(np.minimum(vx-x0, x1-vx), np.minimum(vz-z0, z1-vz)), joint)
    sale += .22*np.exp(-joint/.0032)*(1+.5*grain2)+.09*np.exp(-joint/.020)*(1+.6*large); sale = np.clip(sale, 0, .85); mouille = S((C6.HUMIDE[0]-vz)/C6.HUMIDE[1]+.22*large+.10*grain2)*.30
    col = col*(1-sale[..., None]*(1-np.float32([.30, .40, .44])))*(1-mouille[..., None]*(1-np.float32([.62, .70, .74]))); relief = .60+.020*grain+.035*grain2-.55*pore+.02*lit; rug = .56+.05*grain2+.05*large+.30*pore-.16*mouille/.3
    cv2.imwrite(L6+"/pierre_col.jpg", (np.clip(col, 0, 1)*255+.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96]); ecrit(L6+"/pierre_don.png", np.stack([relief, rug, pore], -1)); print("pierre", col.shape, col.reshape(-1, 3).mean(0)[::-1])
# ================================================================ rue
if "ciel" in quoi:
    I = cv2.imread(B+"/lib/hdri/palermo_sidewalk/palermo_sidewalk_4k.hdr", -1).astype(np.float32); l = I@np.float32([.0722, .7152, .2126]); chaud = S((l-1.1)/1.6)*S((I[..., 2]/np.maximum(I[..., 0], 1e-3)-.95)/.25); chaud = cv2.GaussianBlur(chaud, (0, 0), 3)[..., None]
    I = I*(1-chaud)+I*np.float32([.76, 1.0, 1.17])*chaud; vert = S((I[..., 1]/np.maximum(np.maximum(I[..., 0], I[..., 2]), 1e-4)-1.02)/.25)[..., None]; g = I.mean(-1, keepdims=True); I = I*(1-.92*vert)+(g*np.float32([.62, .92, 1.18]))*.92*vert; cv2.imwrite(L6+"/rue.hdr", I); print("rue", I.shape, "façade", (chaud > .5).mean())
