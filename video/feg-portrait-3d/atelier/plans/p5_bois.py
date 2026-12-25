"""p5_bois.py : prépare une fois pour toutes les matières du plan 5 (environ 40 s) → lib/p5/
  bois_col.jpg   feuille d'okoumé verni de 5,12 x 2,048 m, fil horizontal continu, sans répétition visible (0,417 mm par pixel)
  bois_fin.jpg   relief fin des pores (gris moyen = surface)
  laiton_*.jpg   brossage, patine et traces de doigts du laiton, traces de doigts du vernis
Lancement : venv/bin/python plans/p5_bois.py
Source du bois : okoume_veneer (Poly Haven, Jenelle van Heerden, CC0), une feuille photographiée de 1 m. On en tire des morceaux décalés, retournés, fondus à variance constante :
la figure change le long du mur comme sur un vrai placage à fil continu."""
import cv2, numpy as np, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, "..", "lib"); OUT = os.path.join(L, "p5"); os.makedirs(OUT, exist_ok=True); cv2.setNumThreads(2); T0 = time.time(); say = lambda *a: print("%5.1f s" % (time.time()-T0), *a, flush=True)
W, HH, PX = 12288, 4915, 5.12/12288                                   # étendue : x de -2,56 à 2,56, z de -0,80 à 1,248
rng = np.random.default_rng(1959+55)
im = cv2.imread(L+"/texture/okoume_veneer/okoume_veneer_diff_4k.jpg"); k = np.zeros(im.shape[:2], np.uint8)
for cx, cy, r in ((3429, 2815, 46), (2215, 3891, 40)): cv2.circle(k, (cx, cy), r, 255, -1)            # deux petits nœuds retirés : placage choisi « sans nœud », et rien qui se répète
im = cv2.inpaint(im, k, 12, cv2.INPAINT_TELEA).astype(np.float32)/255; lin = np.where(im <= .04045, im/12.92, ((im+.055)/1.055)**2.4); n = int(round(1.0/PX)); lin = cv2.resize(lin, (n, n), interpolation=cv2.INTER_AREA); D = np.log(np.maximum(lin, 1e-3)); D -= D.mean((0, 1)); say("feuille source", n, "px, écart type", D.std((0, 1)))
def noise(x, z, lx, lz, k):
    """bruit doux (longueurs lx, lz en mètres), écart type voisin de 1."""
    r = np.random.default_rng(7000+k); g = r.standard_normal((64, 64)).astype(np.float32); return 1.9*cv2.remap(g, np.mod(x/lx+31.7*k, 60).astype(np.float32)+1, np.mod(z/lz+17.3*k, 60).astype(np.float32)+1, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
# morceaux : colonnes de 0,85 m, rangs de 0,26 m, pris surtout dans les bandes calmes de la feuille (fil droit)
CX, CZ = .85, .26; CALME = [(.07, .38), (.46, .34), (.765, .20), (.30, .08)]
def rang(j, fz, s): c = CALME[rng.choice(4, p=[q for _, q in CALME])][0]+rng.uniform(-.025, .025); return (c-(j+.5)*CZ*fz*s) % 1
 
cells = [(i, j) for i in range(-1, int(5.12/CX)+2) for j in range(-1, int(2.048/CZ)+2)]; P = {}
for c in cells: fz, sc = rng.choice([-1, 1]), rng.uniform(.90, 1.10); P[c] = dict(ox=rng.uniform(0, 1), oz=rang(c[1], fz, sc), fx=rng.choice([-1, 1]), fz=fz, s=sc)
sm = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
GAIN = np.array([2.85, 2.65, 2.35], np.float32)                       # le vernis « mouille » le bois : contraste et saturation montent (ordre b, v, r)
MIEL = np.array([.118, .262, .492], np.float32)                       # couleur moyenne linéaire du bois verni (b, v, r)
col, fin = np.empty((HH, W, 3), np.uint8), np.empty((HH, W), np.uint8); step = 485
for y0 in range(0, HH, step):
    y1 = min(HH, y0+step); zz, xx = np.mgrid[y0:y1, 0:W].astype(np.float32); x, z = xx*PX, (HH-1-zz)*PX
    zw = z+.020*noise(x, z, 1.5, .8, 1)+.006*noise(x, z, .45, .35, 2); xb = x+.10*noise(x, z, .5, .09, 3); zb = zw+.022*noise(x, z, .9, .5, 4)
    acc = np.zeros(x.shape+(3,), np.float32); w2 = np.zeros(x.shape, np.float32)
    for (i, j), p in P.items():
        cx, cz = (i+.5)*CX, (j+.5)*CZ
        if cz+CZ < z.min()-.15 or cz-CZ > z.max()+.15: continue
        a = int(max(0, (cx-CX*.95-.35)/PX)); b = int(min(W, (cx+CX*.95+.35)/PX))
        if b <= a: continue
        q = slice(a, b); w = sm((CX/2+.17-np.abs(xb[:, q]-cx))/.34)*sm((CZ/2+.045-np.abs(zb[:, q]-cz))/.09)
        if w.max() <= 0: continue
        u = np.mod((x[:, q]*p["fx"]*p["s"]+p["ox"])*n, n); v = np.mod((zw[:, q]*p["fz"]*p["s"]+p["oz"])*n, n); s = cv2.remap(D, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); acc[:, q] += s*w[..., None]; w2[:, q] += w*w
    d = acc/np.sqrt(np.maximum(w2, 1e-4))[..., None]
    band = .060*noise(x, zw, 3.2, .085, 5)+.055*noise(x, zw, 2.6, .30, 6)+.045*noise(x, zw, 1.1, .030, 7); hue = -.32*np.minimum(band, .10)+.010*noise(x, zw, 3.0, .22, 8)      # veines larges, plus claires ou plus rousses
    c = MIEL*np.exp(d*GAIN+band[..., None]+hue[..., None]*np.array([-1.6, -.4, .5], np.float32)); c = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055); col[y0:y1] = np.clip(c*255+rng.random(c.shape)*.9, 0, 255)
    g = d.mean(-1); hp = g-cv2.GaussianBlur(g, (0, 0), 7); fin[y0:y1] = np.clip(128+hp*900, 0, 255)
cv2.imwrite(OUT+"/bois_col.jpg", col, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(OUT+"/bois_fin.jpg", fin, [cv2.IMWRITE_JPEG_QUALITY, 93]); say("bois", col.shape, "moyenne sRVB", col[::8, ::8].reshape(-1, 3).mean(0)[::-1].round(0), "écart type", col[::8, ::8].reshape(-1, 3).std(0)[::-1].round(1))
# ------------------------------------------------------------------ laiton et vernis : cartes tirées de matières photographiées d'ambientCG (CC0)
AC = L+"/ambientcg/"; g = lambda a, m: cv2.imread(AC+a+"/%s_2K-JPG_%s.jpg" % (a, m), 0).astype(np.float32)/255; nz = lambda a, lo=1, hi=99: np.clip((a-np.percentile(a, lo))/(np.percentile(a, hi)-np.percentile(a, lo)), 0, 1)
sv = lambda m, a: cv2.imwrite(OUT+"/"+m, (np.clip(a, 0, 1)*255+.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
br = nz(g("Metal009", "Displacement"), .2, 99.8); sv("laiton_brosse.jpg", br*.9-.5*np.clip(g("Scratches005", "Opacity")*1.6, 0, 1)*.5+.06)
sv("laiton_patine.jpg", .55*nz(g("Metal048B", "Roughness"))+.60*nz(g("SurfaceImperfections003", "Opacity"), 1, 98)**.8-.08)
lo = cv2.resize(np.random.default_rng(4).random((9, 9)).astype(np.float32), (2048, 2048), interpolation=cv2.INTER_CUBIC); sv("laiton_doigts.jpg", nz(g("Fingerprints002", "Opacity"), 5, 99.7)*np.clip((lo-.52)*4, 0, 1)); say("laiton")
if "--voir" in sys.argv: cv2.imwrite(H+"/../out/p5_tmp/bois_tout.jpg", cv2.resize(col, (2048, 819), interpolation=cv2.INTER_AREA)); cv2.imwrite(H+"/../out/p5_tmp/bois_100.jpg", col[2300:3100, 3000:4600])
