"""p5_logo.py : contours du logo FEG mesurés sur l'image officielle (866 x 800), pour l'extrusion en laiton du plan 5.
Lancement (une fois) : venv/bin/python plans/p5_logo.py → lib/p5/logo.json (pixels de l'image d'origine) et epreuves/p5_ref/logo_controle.png.
Rien n'est redessiné : contour à mi-valeur de l'alpha lissé (0,8 px), escalier de pixels adouci entre les angles, simplifié à 0,05 px, puis contrôlé par superposition."""
import cv2, numpy as np, json, os, sys
from scipy.ndimage import gaussian_filter1d
H = os.path.dirname(os.path.abspath(__file__)); SRC = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-kit/assets/img/feg-logo-white.png")
a = cv2.imread(SRC, -1)[..., 3].astype(np.float32)/255; h, w = a.shape; P = 12; U = 8
b = cv2.copyMakeBorder(a, P, P, P, P, cv2.BORDER_CONSTANT); b = cv2.GaussianBlur(cv2.resize(b, None, fx=U, fy=U, interpolation=cv2.INTER_LINEAR), (0, 0), .8*U)
m = (b > .5).astype(np.uint8); cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); pieces = []
def lisse(e, sg, mode):
    g = gaussian_filter1d(e, sg, axis=0, mode=mode); return g+gaussian_filter1d(e-g, sg, axis=0, mode=mode)            # deux passes : pas de rétrécissement
def clean(c):
    p = c[:, 0].astype(float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]; n = max(24, int(d[-1]/2)); t = np.linspace(0, d[-1], n, endpoint=False); q = np.r_[p, p[:1]]
    p = np.stack([np.interp(t, d, q[:, k]) for k in (0, 1)], 1); N = len(p)                                              # un point tous les 0,25 px
    v = np.roll(p, -9, 0)-p; u = p-np.roll(p, 9, 0); ang = np.degrees(np.abs(np.arctan2(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0], (u*v).sum(1)))); k = [i for i in range(N) if ang[i] > 32 and ang[i] == max(ang[(i+j) % N] for j in range(-12, 13))]; k = [i for q, i in enumerate(k) if q == 0 or i-k[q-1] > 4]
    if not k: p = lisse(p, 15, "wrap")
    else:                                                             # angles vifs : prolongement des deux bords jusqu'à leur intersection
        C = {}
        for q, i in enumerate(k):
            a = min(26, (i-k[q-1]) % N//2 or 26); b = min(26, (k[(q+1) % len(k)]-i) % N//2 or 26); s = []
            for sg, m in ((-1, a), (1, b)):
                j = (i+sg*np.arange(max(3, int(m*.45)), max(6, m)+1)) % N; g = p[j]; c0 = g.mean(0); _, _, vt = np.linalg.svd(g-c0); s.append((c0, vt[0]))
            (a0, a1), (b0, b1) = s; det = a1[0]*b1[1]-a1[1]*b1[0]; x = p[i]
            if abs(det) > .3: x = a0+a1*(((b0-a0)[0]*b1[1]-(b0-a0)[1]*b1[0])/det)
            C[i] = x if np.linalg.norm(x-p[i]) < 1.1*U else p[i]
        r = []
        for q, i in enumerate(k):
            j = k[(q+1) % len(k)]; j += N if j <= i else 0; g = p[np.arange(i, j+1) % N].copy(); n1 = len(g)-1; m = min(9, n1//3); g[0], g[-1] = C[i], C[j % N]
            for z in range(1, m): g[z] = g[0]+(g[m]-g[0])*z/m; g[n1-z] = g[-1]+(g[n1-m]-g[-1])*z/m
            if n1 > 3: sg = min(15, n1/5); e = np.r_[2*g[0]-g[1:][::-1], g, 2*g[-1]-g[:-1][::-1]]; g = lisse(e, sg, "nearest")[n1:2*n1+1]
            r.append(g[:-1])
        p = np.concatenate(r)
    p = cv2.approxPolyDP(p.astype(np.float32)[:, None], .05*U, True)[:, 0]; return (p+.5)/U-P
for i, c in enumerate(cs):
    if hi[0][i][3] != -1 or cv2.contourArea(c) < 6*U*U: continue
    o = clean(c); holes = []; j = hi[0][i][2]
    while j != -1:
        if cv2.contourArea(cs[j]) > 6*U*U: holes.append(clean(cs[j]))
        j = hi[0][j][0]
    x0, y0 = o.min(0); x1, y1 = o.max(0); A = cv2.contourArea(o.astype(np.float32)); per = cv2.arcLength(o.astype(np.float32), True); rond = 4*np.pi*A/per**2
    if y0 > 750: kind = "mention"
    elif rond > .93 and 28 < x1-x0 < 42: kind = "point"
    elif y0 > 440 and x0 > 205 and y1 > 700: kind = "lettre"
    else: kind = "bande"
    if kind == "point": c0 = o.mean(0); M = cv2.moments(o.astype(np.float32)); c0 = np.array([M["m10"], M["m01"]])/M["m00"]; r = np.sqrt(A/np.pi); t = np.arange(40)*2*np.pi/40; r /= np.sqrt(np.sin(2*np.pi/40)/(2*np.pi/40)); o = c0+r*np.stack([np.cos(t), np.sin(t)], 1)
    pieces.append(dict(kind=kind, outer=np.round(o, 3).tolist(), holes=[np.round(q, 3).tolist() for q in holes]))
n = {k: sum(p["kind"] == k for p in pieces) for k in ("bande", "point", "lettre", "mention")}; print("pièces", n, "points", {k: sum(len(p["outer"])+sum(map(len, p["holes"])) for p in pieces if p["kind"] == k) for k in n})
S = 8; r = np.zeros((h*S, w*S), np.uint8)
for p in pieces: cv2.fillPoly(r, [np.round(np.array(q)*S*16).astype(np.int32) for q in [p["outer"]]+p["holes"]], 255, shift=4)
g = cv2.resize(r, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255; A, B = a[:750] > .5, g[:750] > .5
from scipy.ndimage import distance_transform_edt as edt
bad = A ^ B; dA = np.maximum(edt(A), edt(~A)); far = bad & (dA > 1.01); print("recouvrement (globe, carte, sigle) %.4f ; pixels en désaccord %d, dont à plus d'un pixel du bord : %d" % ((A & B).sum()/(A | B).sum(), bad.sum(), far.sum()))
o = np.zeros((h*3, w*3, 3), np.uint8); big = cv2.resize((a*255).astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST); o[..., 1] = big//2; o[..., 0] = big//2
for p in pieces:
    for q in [p["outer"]]+p["holes"]: cv2.polylines(o, [np.round(np.array(q)*3*16).astype(np.int32)], True, (60, 120, 255), 1, cv2.LINE_AA, 4)
os.makedirs(H+"/../epreuves/p5_ref", exist_ok=True); cv2.imwrite(H+"/../epreuves/p5_ref/logo_controle.png", o); os.makedirs(H+"/../lib/p5", exist_ok=True); json.dump(dict(w=w, h=h, pieces=pieces), open(H+"/../lib/p5/logo.json", "w"))
