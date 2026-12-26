"""n6_logos.py : contours des quatre vrais logos (Holding ACK, Mika Services, Soleo, Trans'Form), pour la gravure des plaques du plan n6.
Lancement (une fois) : venv/bin/python plans/n6_logos.py → lib/n6/logos.json (pixels des images d'origine) et epreuves/n6/ref/logos_controle.png.
Rien n'est redessiné : contour à mi-valeur de l'encre lissée, escalier de pixels adouci entre les angles (méthode de p5_logo.py), contrôle par superposition.
La ligne « FILIALE DE HOLDING ACK » (deux pixels de haut à l'image finale) n'est pas gravée ; tout le reste l'est."""
import cv2, numpy as np, json, os
from scipy.ndimage import gaussian_filter1d
H = os.path.dirname(os.path.abspath(__file__)); D = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-kit/assets/img/logos/"); P = 12; U = 8
def encre(nom):
    a = cv2.imread(D+nom+".png", -1).astype(np.float32)/255
    if a.shape[2] == 4:
        blanc = np.clip((a[..., :3].min(-1)-.55)/.35, 0, 1); return a[..., 3]*(1-blanc)                 # un filet blanc sépare deux pièces : ce n'est pas de l'encre
    return np.clip((1-a[..., :3].min(-1))/.93, 0, 1)
def lisse(e, sg, mode): g = gaussian_filter1d(e, sg, axis=0, mode=mode); return g+gaussian_filter1d(e-g, sg, axis=0, mode=mode)
def clean(c, eps):
    p = c[:, 0].astype(float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1))]; n = max(24, int(d[-1]/2)); t = np.linspace(0, d[-1], n, endpoint=False); q = np.r_[p, p[:1]]
    p = np.stack([np.interp(t, d, q[:, k]) for k in (0, 1)], 1); N = len(p)
    v = np.roll(p, -9, 0)-p; u = p-np.roll(p, 9, 0); ang = np.degrees(np.abs(np.arctan2(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0], (u*v).sum(1)))); k = [i for i in range(N) if ang[i] > 38 and ang[i] == max(ang[(i+j) % N] for j in range(-12, 13))]; k = [i for q, i in enumerate(k) if q == 0 or i-k[q-1] > 4]
    if not k: p = lisse(p, 14, "wrap")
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
            if n1 > 3: sg = min(14, n1/5); e = np.r_[2*g[0]-g[1:][::-1], g, 2*g[-1]-g[:-1][::-1]]; g = lisse(e, sg, "nearest")[n1:2*n1+1]
            r.append(g[:-1])
        p = np.concatenate(r)
    p = cv2.approxPolyDP(p.astype(np.float32)[:, None], eps*U, True)[:, 0]; return (p+.5)/U-P
# haut de la ligne « FILIALE… » (en part de la hauteur), à laisser de côté ; tolérance de simplification en pixels d'origine
REGLE = {"holding-ack": (9., .10), "mika-services": (.925, .08), "soleo": (9., .06), "transform": (.875, .07)}
OUT, planche = {}, []
for nom, (coupe, eps) in REGLE.items():
    a = encre(nom); h, w = a.shape; b = cv2.copyMakeBorder(a, P, P, P, P, cv2.BORDER_CONSTANT); b = cv2.GaussianBlur(cv2.resize(b, None, fx=U, fy=U, interpolation=cv2.INTER_CUBIC), (0, 0), .7*U); m = (b > .5).astype(np.uint8); cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); pieces = []
    for i, c in enumerate(cs):
        if hi[0][i][3] != -1 or cv2.contourArea(c) < 14*U*U: continue
        o = clean(c, eps); y0, y1 = o[:, 1].min(), o[:, 1].max()
        if y0 > coupe*h: continue
        holes = []; j = hi[0][i][2]
        while j != -1:
            if cv2.contourArea(cs[j]) > 10*U*U: holes.append(clean(cs[j], eps))
            j = hi[0][j][0]
        pieces.append(dict(outer=np.round(o, 3).tolist(), holes=[np.round(q, 3).tolist() for q in holes]))
    A = np.concatenate([np.array(p["outer"]) for p in pieces]); lo, hh = A.min(0), A.max(0); OUT[nom] = dict(w=w, h=h, boite=[*map(float, lo), *map(float, hh)], pieces=pieces)
    r = np.zeros((h*4, w*4), np.uint8)
    for p in pieces: cv2.fillPoly(r, [np.round(np.array(q)*4*16).astype(np.int32) for q in [p["outer"]]+p["holes"]], 255, shift=4)
    g = cv2.resize(r, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255; y = int(min(h, hh[1]+1)); A_, B_ = a[:y] > .5, g[:y] > .5
    print("%-14s %d pièces, %d points, boîte %s, recouvrement %.4f" % (nom, len(pieces), sum(len(p["outer"])+sum(map(len, p["holes"])) for p in pieces), np.round([*lo, *hh], 1), (A_ & B_).sum()/max(1, (A_ | B_).sum())))
    s = 900/w; big = cv2.resize((a*255).astype(np.uint8), None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); o = np.stack([big//2]*3, -1)
    for p in pieces:
        for q in [p["outer"]]+p["holes"]: cv2.polylines(o, [np.round((np.array(q)*s-.0)*16).astype(np.int32)], True, (60, 160, 255), 1, cv2.LINE_AA, 4)
    planche.append(cv2.copyMakeBorder(o, 6, max(6, 470-o.shape[0]), 6, 6, cv2.BORDER_CONSTANT, value=(60, 60, 60))[:476])
os.makedirs(H+"/../lib/n6", exist_ok=True); json.dump(OUT, open(H+"/../lib/n6/logos.json", "w")); cv2.imwrite(H+"/../epreuves/n6/ref/logos_controle.png", np.vstack([np.hstack(planche[:2]), np.hstack(planche[2:])]))
