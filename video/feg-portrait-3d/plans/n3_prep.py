"""Prépare une fois les textures propres au plan 3 → lib/n3/ : panneau de ridelle (bois peint bleu, écaillé, lettres au pochoir, clous, boue, poussière) et bouteilles de gaz recolorées sans marque.
venv/bin/python plans/n3_prep.py"""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import n3_commun as K
LIB = os.path.join(H, "..", "lib"); D = os.path.join(LIB, "n3"); T = os.path.join(LIB, "texture"); rng = np.random.default_rng(3)
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4); srgb = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.clip(a, 1e-9, None)**(1/2.4)-.055)
def lire(p, gris=False): im = cv2.imread(p, cv2.IMREAD_GRAYSCALE if gris else cv2.IMREAD_COLOR).astype(np.float32)/255; return im if gris else im[..., ::-1]
def bruit(h, w, tailles, seed, asp=1.0):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); s = 0
    for t, a in tailles: g = r.random((max(2, int(h/t)+2), max(2, int(w/t/asp)+2)), dtype=np.float32); out += a*cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); s += a
    return out/s
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))

# ---------------------------------------------------------------- panneau de ridelle
PX = 1400; Y0, Y1, Z0, Z1 = -1.5, 3.75, 1.24, 1.868; W, Hh = int((Y1-Y0)*PX), int((Z1-Z0)*PX)
P = os.path.join(T, "blue_painted_planks", "blue_painted_planks_%s_4k.jpg"); col0, dis0, rug0 = lire(P % "diff"), lire(P % "disp", True), lire(P % "rough", True); n = 4096
ROWS = [(a/784*n, b/784*n) for a, b in ((92, 212), (224, 345), (356, 475), (487, 602), (614, 732))]
col, dis, rug = np.zeros((Hh, W, 3), np.float32), np.full((Hh, W), .5, np.float32), np.full((Hh, W), .8, np.float32); ph = .147; pas = .153
for p in range(4):
    zb = K.RID[0]+p*pas; r1 = int((Z1-zb)*PX); r0 = int((Z1-zb-ph)*PX); h = r1-r0; u = 0; ech = n/.905/PX; prev = None
    acc = [np.zeros((h, W, 3), np.float32), np.zeros((h, W), np.float32), np.zeros((h, W), np.float32)]; wt = np.zeros((1, W), np.float32)
    while u < W:                                                       # morceaux de planches différents, fondus bout à bout : aucune répétition visible
        L = int(rng.uniform(.75, 1.25)*PX); k = rng.integers(0, 5) if prev is None else rng.choice([q for q in range(5) if q != prev]); prev = k; a, b = ROWS[k]; off = rng.integers(0, n); fl = rng.random() < .5; F = int(.16*PX); x0, x1 = max(0, u-F), min(W, u+L)
        gx = ((np.arange(x0, x1)-u)*ech+off) % n; gx = n-1-gx if fl else gx; gy = np.linspace(a, b, h); mx, my = np.meshgrid(gx.astype(np.float32), gy.astype(np.float32))
        w_ = np.clip((np.arange(x0, x1)-x0+1)/F, 0, 1).astype(np.float32)[None] if u else np.ones((1, x1-x0), np.float32)
        for A_, src in zip(acc, (col0, dis0, rug0)): s = cv2.remap(src, mx, my, cv2.INTER_AREA if ech > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); ww = w_[..., None] if s.ndim == 3 else w_; A_[:, x0:x1] = A_[:, x0:x1]*(1-ww)+s*ww
        u += L
    ton = rng.uniform(.88, 1.10); col[r0:r1] = acc[0]*ton; dis[r0:r1] = acc[1]; rug[r0:r1] = acc[2]
    if p < 3: col[r0-int((pas-ph)*PX)-1:r0] = .06                      # joint entre planches (caché par la géométrie)
L_ = lin(np.clip(col, 0, 1)); y = L_@np.array([.2126, .7152, .0722], np.float32)
peint = sm(L_[..., 2]-L_[..., 0], .004, .035)[..., None]                # là où il reste de la peinture (le reste : bois gris et vieux vert dessous)
bleu = y[..., None]/.155*np.array([.040, .125, .205], np.float32); C = L_*(1-peint)*np.array([1.05, .95, .80], np.float32)+(.80*bleu+.20*L_)*peint
gz, gy = np.meshgrid(Z1-(np.arange(Hh)+.5)/PX, Y0+(np.arange(W)+.5)/PX, indexing="ij"); hz = (gz-K.RID[0])/(K.RID[1]-K.RID[0])
pal = bruit(Hh, W, ((900, 1), (300, .6), (90, .3)), 5); C = C*(.80+.42*pal[..., None])+.045*sm(hz+.5*(pal-.5), .62, 1.05)[..., None]*np.array([.8, 1, 1.05], np.float32)   # soleil : le haut est plus pâle
# lettres au pochoir : chaque lettre est posée une à une, un peu de travers, peinture plus ou moins chargée
fin = np.abs(dis-cv2.GaussianBlur(dis, (0, 0), 7)); relief = dis-cv2.GaussianBlur(dis, (0, 0), 12)
def mot(txt, y_a, y_b, cap, police, z_bas, serre=1.0):
    S = 3; f = ImageFont.truetype(police, 1000); bb = [f.getbbox(c) for c in txt]; hc = f.getbbox("I")[3]-f.getbbox("I")[1]; k = cap*PX*S/hc; adv = [f.getlength(c)*k*serre for c in txt]; tot = sum(adv); esp = ((y_b-y_a)*PX*S-tot)/max(1, len(txt)-1); M = np.zeros((Hh, W), np.float32); x = (y_a-Y0)*PX*S; f = ImageFont.truetype(police, int(round(1000*k)))
    for c, a in zip(txt, adv):
        w = int(a/serre+80*S); h = int(cap*PX*S+160*S); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); b = f.getbbox(c); d.text((40*S-b[0]*0, 80*S-f.getbbox("I")[1]), c, font=f, fill=255); g = np.asarray(im, np.float32)/255
        g = cv2.resize(g, (int(w*serre/S), int(h/S)), interpolation=cv2.INTER_AREA); th = rng.normal(0, .006); R = cv2.getRotationMatrix2D((g.shape[1]/2, g.shape[0]/2), math.degrees(th), 1); R[1, 2] += rng.normal(0, .0025*PX); g = cv2.warpAffine(g, R, (g.shape[1], g.shape[0]))
        cx = int(x/S-40*serre); cy = int((Z1-z_bas-cap)*PX-80); X0, X1 = max(0, cx), min(W, cx+g.shape[1]); Y_0, Y_1 = max(0, cy), min(Hh, cy+g.shape[0]); q = g[Y_0-cy:Y_1-cy, X0-cx:X1-cx]*rng.uniform(.90, 1.0); M[Y_0:Y_1, X0:X1] = np.maximum(M[Y_0:Y_1, X0:X1], q); x += a+esp
    return M
POL = os.environ.get("POLICE", os.path.join(D, "polices", "AllertaStencil-Regular.ttf"))
M = np.maximum(mot("MIKA", -1.00, .18, .345, POL, K.RID[0]+.135, .96), mot("TRANSPORTS", .74, 3.56, .345, POL, K.RID[0]+.135, .88))
flou = cv2.GaussianBlur(M, (0, 0), 1.3); bav = cv2.GaussianBlur(M, (0, 0), 9)
use = bruit(Hh, W, ((160, 1), (60, .8), (22, .6)), 8, 3.0); ecaille = sm(fin*9+.9*(use-.5)+.35*(1-peint[..., 0]), .26, .46); rayures = sm(bruit(Hh, W, ((14, 1), (5, .7)), 9, 14.0), .66, .80)
enc = np.clip(flou*1.05, 0, 1)*(1-.88*ecaille)*(1-.45*rayures)*(.86+.14*use); enc = np.maximum(enc, .10*bav*(1-ecaille))
creme = np.array([.66, .56, .37], np.float32)*(.80+.35*pal[..., None])*(.86+.5*(y[..., None]/.155-.6).clip(-.2, .5)); C = C*(1-enc[..., None])+creme*enc[..., None]
# clous et boulons : tête sombre, coulure de rouille dessous
B = []
for a, b in K.SECT:
    for yb in np.linspace(a+.10, b-.10, 3 if b-a < 2.5 else 4):
        for p in range(4): B += [(yb+rng.normal(0, .004), K.RID[0]+p*pas+.045), (yb+rng.normal(0, .004), K.RID[0]+p*pas+.105)]
np.save(os.path.join(D, "clous.npy"), np.array(B)); rouille = np.zeros((Hh, W), np.float32)
for yb, zb in B:
    cx, cy = (yb-Y0)*PX, (Z1-zb)*PX; L = int(rng.uniform(.03, .20)*PX); w = rng.uniform(4, 9); a0, a1 = int(max(0, cx-40)), int(min(W, cx+40)); b0, b1 = int(max(0, cy-20)), int(min(Hh, cy+L)); gx, gy_ = np.meshgrid(np.arange(a0, a1), np.arange(b0, b1)); t = np.clip((gy_-cy)/L, 0, 1)
    rouille[b0:b1, a0:a1] = np.maximum(rouille[b0:b1, a0:a1], np.exp(-((gx-cx-3*np.sin(gy_*.02))/(w*(1-.5*t)))**2)*(1-t)**1.3*(gy_ > cy)*rng.uniform(.4, .95)); rouille[b0:b1, a0:a1] = np.maximum(rouille[b0:b1, a0:a1], .85*np.exp(-((gx-cx)**2+(gy_-cy)**2)/18.**2))
rouille *= .55+.9*bruit(Hh, W, ((8, 1), (30, 1)), 12); C = C*(1-.80*np.clip(rouille, 0, 1)[..., None])+np.array([.13, .045, .014], np.float32)*.80*np.clip(rouille, 0, 1)[..., None]
# coulures sombres, poussière de latérite (bas et creux), éclaboussures de boue près de la roue
cou = sm(bruit(Hh, W, ((520, 1), (210, .5)), 14, .030), .60, .84)*sm(hz, .0, .9); C *= 1-.20*cou[..., None]
lat = np.array([.265, .098, .040], np.float32); ps = bruit(Hh, W, ((500, 1), (140, .8), (40, .6), (12, .4)), 15)
pou = np.clip(sm(1-hz+.95*(ps-.5), .52, 1.22)*.74+.12+.55*sm(-relief, .015, .075), 0, .90); C = C*(1-pou[..., None]*.92)+lat*(.75+.5*ps[..., None])*pou[..., None]*.92
ecl = np.zeros((Hh, W), np.float32)
for _ in range(5200):
    yb = rng.normal(-.15, .66); zb = K.RID[0]+abs(rng.normal(0, .19)); r = max(.7, rng.lognormal(.30, .72)); c = (int((yb-Y0)*PX), int((Z1-zb)*PX)); a = rng.uniform(30, 150); cv2.ellipse(ecl, c, (int(r*rng.uniform(1.2, 2.8))+1, int(r)+1), a, 0, 360, float(rng.uniform(.5, 1)), -1, cv2.LINE_AA)
ecl = np.clip(ecl, 0, 1); ecl = sm(cv2.GaussianBlur(ecl, (0, 0), 1.6)+.55*(bruit(Hh, W, ((7, 1), (3, .6)), 16)-.5), .30, .62)*(.45+.7*ps); C = C*(1-.88*ecl[..., None])+lat*.80*(.7+.5*ps[..., None])*.88*ecl[..., None]
cv2.imwrite(os.path.join(D, "ridelle_col.png"), (np.clip(srgb(np.clip(C, 0, 1)), 0, 1)*255+.5).astype(np.uint8)[..., ::-1])
ht = np.clip(.5+(dis-.5)*.9+.02*enc-.05*ecaille*flou+.10*ecl, 0, 1); cv2.imwrite(os.path.join(D, "ridelle_haut.png"), (ht*65535).astype(np.uint16))
rg = np.clip(.42+.45*rug+.10*pou-.12*enc*(1-pou), 0, 1); cv2.imwrite(os.path.join(D, "ridelle_rug.png"), (rg*255).astype(np.uint8))
print("ridelle", C.shape, "couverture des lettres", round(float(enc.mean()), 3))

# ---------------------------------------------------------------- bouteilles de gaz : marque et avertissements effacés, puis repeintes
A = lire(os.path.join(LIB, "model", "propane_tank", "textures", "propane_tank_diff_2k.jpg")); s = A.shape[0]/784
def tampon(x0, y0, x1, y1, dy):
    x0, y0, x1, y1, dy = (int(v*s) for v in (x0, y0, x1, y1, dy)); src = A[y0+dy:y1+dy, x0:x1].copy(); m = np.zeros((y1-y0, x1-x0), np.float32); m[8:-8, 8:-8] = 1; m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]; A[y0:y1, x0:x1] = A[y0:y1, x0:x1]*(1-m)+src*m
tampon(215, 385, 310, 470, -150); tampon(318, 395, 362, 465, -140); tampon(60, 505, 116, 565, 130)
L_ = lin(A); y = L_@np.array([.2126, .7152, .0722], np.float32); rouge = sm(L_[..., 0]-1.9*L_[..., 1], .02, .09)[..., None]; g = cv2.GaussianBlur(y, (0, 0), 90); v = (y/np.maximum(g, 1e-3))[..., None]
for nom, c in (("bleu", (.030, .105, .235)), ("vert", (.040, .150, .070)), ("orange", (.47, .130, .018))):
    N = L_*(1-rouge)*.8+np.asarray(c, np.float32)*np.clip(v, .35, 1.8)*rouge; cv2.imwrite(os.path.join(D, "bouteille_%s.png" % nom), (np.clip(srgb(np.clip(N, 0, 1)), 0, 1)*255+.5).astype(np.uint8)[..., ::-1])
