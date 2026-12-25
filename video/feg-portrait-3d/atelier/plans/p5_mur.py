"""p5_mur.py : prépare le mur du plan 5 à partir d'une vraie pierre photographiée (Poly Haven « medieval_blocks_03 », CC0).
Lancement (une fois ; environ 1 min 30) : venv/bin/python plans/p5_mur.py
La carte de relief livrée est vide (toute blanche) et la carte de normales a ses axes X et Y échangés : le relief est donc reconstruit
par intégration (Fourier) de la carte de normales aux axes remis dans l'ordre. Chaque pierre photographiée est ensuite détourée le long de ses joints et
reposée dans un nouvel appareillage : aucune répétition visible. Écrit dans lib/p5/ :
  pierre_col.jpg (couleur assombrie, 8k)  pierre_fin.png (relief fin, 16 bits, 8k)  pierre_rug.jpg  mur.npz (maillage des blocs)  mur_masque.png (humidité, salissure, mousse)  laiton_*.jpg (brossage, patine, traces de doigts)"""
import cv2, numpy as np, os, time, sys
from scipy.ndimage import map_coordinates, gaussian_filter1d
H_ = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H_, "..", "lib"); SRC = L + "/texture/medieval_blocks_03/medieval_blocks_03_"; OUT = L + "/p5"; os.makedirs(OUT, exist_ok=True)
cv2.setNumThreads(3); T0 = time.time(); say = lambda *a: print("%5.1f s" % (time.time()-T0), *a, flush=True)
SIZE = 2.0; K = .82                                                   # largeur réelle de la photo (m) ; réduction appliquée aux pierres (blocs de 33 cm de haut)

def gw(a, sig):
    """flou gaussien d'une image qui se répète (bords raccordés)."""
    b = int(3.5*sig)+2; n, m = a.shape; return cv2.GaussianBlur(cv2.copyMakeBorder(a, b, b, b, b, cv2.BORDER_WRAP), (0, 0), sig)[b:b+n, b:b+m]
def integrate(N):
    n = cv2.imread(SRC + "nor_gl_8k.jpg")[..., ::-1].astype(np.float32)/127.5 - 1
    if N != n.shape[0]: n = cv2.resize(n, (N, N), interpolation=cv2.INTER_AREA)
    nz = np.maximum(n[..., 2], .12); p = n[..., 1]/nz; q = n[..., 0]/nz; del n, nz; p -= p.mean(); q -= q.mean(); d = SIZE/N
    fx = (np.fft.rfftfreq(N, d)*2*np.pi).astype(np.float32)[None]; fy = (np.fft.fftfreq(N, d)*2*np.pi).astype(np.float32)[:, None]
    H = np.fft.rfft2(p)*(-1j*fx); del p; H += np.fft.rfft2(q)*(-1j*fy); del q
    k2 = fx**2 + fy**2; k2[0, 0] = 1; H = (H/k2).astype(np.complex64); H[0, 0] = 0
    return np.fft.irfft2(H, s=(N, N)).astype(np.float32)
def paths(h, N):
    """centre des joints : 5 horizontaux (ligne selon la colonne) et les verticaux de chaque assise."""
    k = N/1400; g = gw(h, 2.2*k); g = cv2.resize(g, (1400, 1400), interpolation=cv2.INTER_AREA)
    def walk(c, r0, w=13):                                            # c : coût (longueur, 2w+1), chemin lisse de moindre hauteur
        n, m = c.shape; D = c.copy(); B = np.zeros((n, m), int); off = np.arange(m)
        for i in range(1, n):
            best = np.full(m, 1e9); arg = np.zeros(m, int)
            for s in (-1, 0, 1):
                j = np.clip(off+s, 0, m-1); v = D[i-1][j] + abs(s)*.0011
                u = v < best; best[u] = v[u]; arg[u] = j[u]
            D[i] += best; B[i] = arg
        p = [int(np.argmin(D[-1]))]
        for i in range(n-1, 0, -1): p.append(B[i][p[-1]])
        return gaussian_filter1d(np.array(p[::-1], float)-w, 5, mode="nearest") + r0
    rows = [walk(np.stack([np.roll(g, 0, 0)[(r+o) % 1400] for o in range(-13, 14)], 1), r) for r in (3, 288, 566, 855, 1135)]; rows.append(rows[0]+1400)
    cols = {0: (192, 657, 1087), 1: (57, 392, 928, 1182), 2: (22, 527, 800), 3: (435, 1050, 1328), 4: (5, 258, 724, 898)}; V = {}
    for c, xs in cols.items():
        y0, y1 = int(rows[c].mean()), int(rows[c+1].mean()); ys = np.arange(y0, y1) % 1400
        V[c] = [walk(np.stack([g[ys, (x+o) % 1400] for o in range(-13, 14)], 1), x) for x in xs]
        V[c].append(V[c][0]+1400)
    return rows, V, g

if not os.path.exists(OUT+"/h4k.npy") or "--tout" in sys.argv:
    h8 = integrate(8192); say("relief 8k reconstruit, écart-type %.1f mm" % (h8.std()*1e3))
    h4 = cv2.resize(h8, (4096, 4096), interpolation=cv2.INTER_AREA); np.save(OUT+"/h4k.npy", h4)
    lo = gw(h8, 1.25e-3/(SIZE/8192)); f = h8-lo; del h8, lo                          # relief plus fin que le maillage
    say("relief fin : écart-type %.3f mm, bornes %.2f %.2f" % (f.std()*1e3, f.min()*1e3, f.max()*1e3)); f = np.clip(f/3e-3*.5+.5, 0, 1); cv2.imwrite(OUT+"/pierre_fin.png", (f*65535+.5).astype(np.uint16)); del f
h4 = np.load(OUT+"/h4k.npy"); rows, V, g = paths(h4, 4096); say("joints repérés")
if "--joints" in sys.argv:
    im = cv2.cvtColor((np.clip((g+.025)/.04, 0, 1)*255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    for r in rows[:-1]:
        for x in range(1400): im[int(r[x]) % 1400, x] = (0, 0, 255)
    for c in V:
        y0 = int(rows[c].mean())
        for v in V[c][:-1]:
            for i, x in enumerate(v): im[(y0+i) % 1400, int(x) % 1400] = (0, 255, 0)
    cv2.imwrite(os.path.join(H_, "../epreuves/p5_ref/joints.jpg"), im)
hs = gw(h4, 1.0e-3/(SIZE/4096)); HN = 4096

# ------------------------------------------------------------------ couleur : pierre sombre, mortier éteint, contraste adouci
if not os.path.exists(OUT+"/pierre_col.jpg") or "--tout" in sys.argv:
    c = cv2.imread(SRC+"diff_8k.jpg").astype(np.float32)/255; c = c**2.2; lum = c@np.array([.0722, .7152, .2126], np.float32); m = float(np.median(lum)); say("luminance médiane de la photo %.3f" % m)
    big = cv2.resize(gw(cv2.resize(lum, (1024, 1024), interpolation=cv2.INTER_AREA), 24), (8192, 8192), interpolation=cv2.INTER_LINEAR)
    k = (np.clip(lum/m, .02, 6)**.95)*(m/big)**.45*.118/np.maximum(lum, 1e-4); c *= k[..., None]; gr = (c@np.array([.0722, .7152, .2126], np.float32))[..., None]; c = gr+(c-gr)*.80; c *= np.array([.93, .985, 1.06], np.float32)
    cv2.imwrite(OUT+"/pierre_col.jpg", (np.clip(c, 0, 1)**(1/2.2)*255+.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); del c, lum, big, k, gr; say("couleur")
    r = cv2.imread(SRC+"rough_4k.jpg", 0); cv2.imwrite(OUT+"/pierre_rug.jpg", r, [cv2.IMWRITE_JPEG_QUALITY, 93]); say("rugosité moyenne %.2f ec %.2f" % (r.mean()/255, r.std()/255))

# ------------------------------------------------------------------ nouvel appareillage
def wob(seed, n=6):
    r = np.random.default_rng(seed); f, p, a = r.uniform(2, 34, n), r.uniform(0, 6.28, n), r.uniform(.3, 1, n); a /= a.sum()
    return lambda s: sum(a[i]*np.sin(f[i]*s+p[i]) for i in range(n))
# lettre = pierre d'origine ; majuscule = même pierre retournée de gauche à droite ; * = tête en bas
NAMES = {"a": (0, 0), "b": (0, 1), "c": (0, 2), "d": (1, 0), "e": (1, 1), "f": (1, 2), "g": (1, 3), "h": (2, 0), "i": (2, 1), "j": (2, 2), "k": (3, 0), "l": (3, 1), "m": (3, 2), "n": (4, 0), "o": (4, 1), "p": (4, 2), "q": (4, 3)}
Z = [-.955, -.612, -.272, .068, .402, .738, 1.06]                      # joints horizontaux (m)
ROWS = [(-2.52, "m B* n a l* E* f j"), (-2.40, "g Q c* D h i* O m*"), (-2.62, "i O a e F* J* g b* H"), (-2.33, "h* q f C m* N B d* Q*"), (-2.55, "l* A d b J n* o* G* c"), (-2.35, "E k* i H* a* q l O*")]
FAR = ["A* e i* Q M* f", "e* b G k n*", "q* l c E", "a* i J* o p", "M h* q L*", "c* E* g h"]
rng = np.random.default_rng(5); W = [wob(100+i) for i in range(len(Z))]; blocks = []; tot = 0
def lerp1(a, x): x = np.clip(x, 0, len(a)-1.001); i = x.astype(int); return a[i]+(a[i+1]-a[i])*(x-i)
def block(tok, r, X0, X1, wl, wr, step):
    global tot
    up = "*" in tok; t0 = tok.strip("*"); mir = t0.isupper(); c, q = NAMES[t0.lower()]; n = V[c][q].size
    nx, nz = max(8, int(round((X1-X0)/step))), max(8, int(round((Z[r+1]-Z[r])/step))); s, t = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, nz+1)); z = Z[r]+t*(Z[r+1]-Z[r])
    xl, xr = X0+.0028*wl(z*9), X1+.0028*wr(z*9); x = xl+(xr-xl)*s; z = Z[r]+.0034*W[r](x*3)+t*(Z[r+1]-Z[r]+.0034*(W[r+1](x*3)-W[r](x*3)))
    ss = 1-s if mir else s; tt = t if up else 1-t                     # tt : 0 en haut de la photo
    ul, ur = lerp1(V[c][q], tt*(n-1)), lerp1(V[c][q+1], tt*(n-1)); u = ul+(ur-ul)*ss; um = u % 1400; ext = np.r_[rows[c], rows[c][:2]]; ex2 = np.r_[rows[c+1], rows[c+1][:2]]; va, vb = lerp1(ext, um), lerp1(ex2, um); v = va+(vb-va)*tt
    h = map_coordinates(hs, [v*HN/1400-.5+.5*HN/4096, u*HN/1400-.5], order=1, mode="grid-wrap")
    xm, zm = (x-X0), (z-Z[r]); inner = (s > .06) & (s < .94) & (t > .1) & (t < .9); A = np.c_[s[inner]-.5, t[inner]-.5, np.ones(inner.sum())]; co, *_ = np.linalg.lstsq(A, h[inner], rcond=None)
    h = h-(co[0]*(s-.5)+co[1]*(t-.5))*.75-co[2]; h = np.where(h > .010, .010+(h-.010)*.35, h)*K
    dx, dz = np.minimum(x-xl, xr-x), np.minimum(z-z[0], z[-1]-z); e = np.minimum(dx, dz); face = np.clip(e/.026, 0, 1); face = face*face*(3-2*face)
    h = h + face*(rng.normal(0, .0021)+(s-.5)*rng.normal(0, .0022)+(t-.5)*rng.normal(0, .0016))
    j = -.0175+.0022*np.sin(x*21+z*17)+.0012*np.sin(x*63-z*51+2); wj = np.exp(-(e/.0065)**2); h = h*(1-wj)+j*wj         # fond de joint commun aux blocs voisins
    P = np.stack([x, -h, z], -1).astype(np.float32); U = np.stack([u/1400, 1-v/1400], -1).astype(np.float32); blocks.append((P.reshape(-1, 3), U.reshape(-1, 2), nx+1, nz+1, float(rng.random()), float(face.mean()))); tot += (nx+1)*(nz+1); return P, U
def width(tok): c, q = NAMES[tok.strip("*").lower()]; return float((V[c][q+1]-V[c][q]).mean())/1400*SIZE*K
prev = []
for r, (x0, seq) in enumerate(ROWS):
    toks = seq.split()+FAR[r].split(); ws = [width(t)*rng.uniform(.95, 1.05) for t in toks]; vis = lambda X: [v for v in X+np.r_[0, np.cumsum(ws)] if -1.9 < v < 1.9]
    score = lambda X: min([abs(v-w) for v in vis(X) for w in prev] or [0])-.02*abs(X-x0); x = max(np.arange(x0-.34, x0+.34, .01), key=score); prev = vis(x)      # joints verticaux croisés d'une assise à l'autre
    wl = wob(1000+r*50)
    for q, (tok, w) in enumerate(zip(toks, ws)):
        wr = wob(1001+r*50+q); near = -1.45 < x+w/2 < -.10 and 1 < r < 5
        step = .00125 if near else .0021 if abs(x+w/2) < 2.15 and 0 < r < 5 else .0036 if x+w/2 < 2.6 else .008
        block(tok, r, x, x+w, wl, wr, step); x += w; wl = wr
    print("assise %d (z %.2f) : joints verticaux %s" % (r, Z[r], " ".join("%.2f" % v for v in prev)))
np.savez(OUT+"/mur.npz", P=np.concatenate([b[0] for b in blocks]), U=np.concatenate([b[1] for b in blocks]), N=np.array([(b[2], b[3]) for b in blocks]), R=np.array([b[4] for b in blocks]), Z=np.array(Z)); say("%d blocs, %.2f M points" % (len(blocks), tot/1e6))

# ------------------------------------------------------------------ masque : humidité (R), salissure (V), mousse et lichen (B) ; x de -2,6 à 6,6 m, z de -1 à 1,1 m
MX, MZ = (-2.6, 6.6), (-1.0, 1.1); PM = 460; w, h = int((MX[1]-MX[0])*PM), int((MZ[1]-MZ[0])*PM); r = np.random.default_rng(21)
def noise(sx, sz, seed, o=4):
    q = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); k = 1.0
    for i in range(o):
        gx, gz = max(3, int((MX[1]-MX[0])/sx*2**i)+3), max(3, int((MZ[1]-MZ[0])/sz*2**i)+3); a += k*cv2.resize(q.random((gz, gx)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); k *= .5
    return (a-a.mean())/a.std()
streak = np.zeros((h, w), np.float32); yy = np.arange(h)[:, None]/PM
for i in range(190):                                                  # coulures : partent d'un joint ou du haut, s'élargissent et s'effacent
    x0 = r.uniform(*MX); z0 = r.choice(Z[2:]+[1.1])+r.normal(0, .01); ln = r.uniform(.10, .62)*(1.4 if z0 > 1 else 1); ww = r.uniform(.004, .022); am = r.uniform(.25, 1)
    t = ((MZ[1]-yy[:, 0])*-1+z0)/ln; k = np.where((t > 0) & (t < 1), np.minimum(t*14, 1)*np.clip(1-t, 0, 1)**.8, 0); xs = x0+.010*np.sin(yy[:, 0]*r.uniform(4, 11)+r.uniform(0, 6))+.004*np.sin(yy[:, 0]*r.uniform(20, 40)+r.uniform(0, 6)); wd = ww*(1+1.2*np.clip(t, 0, 1))
    a, b = max(0, int((x0-.12-MX[0])*PM)), min(w, int((x0+.12-MX[0])*PM)); xx = MX[0]+np.arange(a, b)[None]/PM; streak[:, a:b] = np.maximum(streak[:, a:b], am*k[:, None]*np.exp(-((xx-xs[:, None])/wd[:, None])**2))
zz = MZ[1]-yy; wet = np.clip(.62*noise(.55, .75, 3)-.35+.55*np.clip((-zz-.15)/.8, 0, 1), 0, 1); wet = np.clip(wet*.8+streak*(.55+.35*np.clip(noise(.12, .3, 5, 3)*.5+.5, 0, 1)), 0, 1)
dirt = np.clip(.5+.30*noise(.42, .30, 8)+.12*noise(.05, .05, 9, 3), 0, 1)*.75+.45*streak*np.clip(.6+.4*noise(.2, .2, 14, 3), 0, 1); moss = np.clip((noise(.30, .22, 11, 5)*.55-.62), 0, 1)
M = np.stack([moss, np.clip(dirt, 0, 1), wet], -1); cv2.imwrite(OUT+"/mur_masque.png", (M*255+.5).astype(np.uint8)); say("masque %dx%d : humide %.2f, sale %.2f, mousse %.3f" % (w, h, wet.mean(), dirt.mean(), moss.mean()))

# ------------------------------------------------------------------ laiton : cartes tirées de matières photographiées d'ambientCG (CC0)
AC = L+"/ambientcg/"; g = lambda a, m: cv2.imread(AC+a+"/%s_2K-JPG_%s.jpg" % (a, m), 0).astype(np.float32)/255; nz = lambda a, lo=1, hi=99: np.clip((a-np.percentile(a, lo))/(np.percentile(a, hi)-np.percentile(a, lo)), 0, 1)
sv = lambda n, a: cv2.imwrite(OUT+"/"+n, (np.clip(a, 0, 1)*255+.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
br = nz(g("Metal009", "Displacement"), .2, 99.8); sv("laiton_brosse.jpg", br*.9-.5*np.clip(g("Scratches005", "Opacity")*1.6, 0, 1)*.5+.06)
sv("laiton_patine.jpg", .55*nz(g("Metal048B", "Roughness"))+.60*nz(g("SurfaceImperfections003", "Opacity"), 1, 98)**.8-.08)
fp = g("Fingerprints002", "Opacity"); lo = cv2.resize(np.random.default_rng(4).random((9, 9)).astype(np.float32), (2048, 2048), interpolation=cv2.INTER_CUBIC); sv("laiton_doigts.jpg", nz(fp, 5, 99.7)*np.clip((lo-.52)*4, 0, 1)); say("laiton")
