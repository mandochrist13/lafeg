"""n10_pierre.py : grand appareil de pierre sans répétition visible (16 x 16 m, 4096 px), recomposé à partir des 17 pierres photographiées de
Poly Haven « medieval_blocks_03 » (CC0), déjà réduites dans lib/texture/p2_mur. Écrit lib/n10/mur_diff.jpg, mur_nor.jpg, mur_haut.png. À lancer une fois."""
import numpy as np, os
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"); D = B+"/n10"; os.makedirs(D, exist_ok=True); rng = np.random.default_rng(5)
# rectangles des pierres (x0, x1, y0, y1) sur 2048 px ; un x1 > 2048 se poursuit au bord gauche (la photo se raccorde)
RECT = [(289, 953, 13, 422), (953, 1582, 13, 422), (1582, 2337, 13, 422), (93, 583, 422, 835), (583, 1346, 422, 835), (1346, 1721, 422, 835), (1721, 2141, 422, 835), (44, 781, 835, 1261), (781, 1179, 835, 1261), (1179, 2092, 835, 1261),
        (1931, 2693, 1261, 1668), (645, 1543, 1261, 1668), (1543, 1931, 1261, 1668), (15, 370, 1668, 2037), (370, 1050, 1668, 2037), (1050, 1301, 1668, 2037), (1301, 2063, 1668, 2037)]
if __name__ == "__main__":
    import cv2
    n = 512; lire = lambda f: np.concatenate([cv2.resize(cv2.imread(B+"/texture/p2_mur/"+f).astype(np.float32), (n, n), interpolation=cv2.INTER_AREA)]*2, 1); C, Nn = lire("p2_mur_diff_3k.jpg"), lire("p2_mur_nor_gl_3k.jpg")
    PX, T = 256, 4096; diff = np.zeros((T, T, 3), np.float32); nor = np.zeros((T, T, 3), np.float32); haut = np.zeros((T, T), np.float32); q = n/2048
    lum = [C[int(b[2]*q)+4:int(b[3]*q)-4, int(b[0]*q)+4:int(b[1]*q)-4].mean() for b in RECT]; moy = np.mean(lum)
    y, rangs = 0, []
    while y < T: h = int(rng.choice([.30, .34, .38, .42, .46], p=[.12, .25, .30, .22, .11])*PX*rng.uniform(.95, 1.05)); h = T-y if T-y-h < .28*PX else h; rangs.append((y, h)); y += h
    
    def grain(r, s):                                                     # bruit lissé qui se raccorde d'un bord à l'autre
        m = int(4*r)+2; x = np.pad(np.random.default_rng(s).normal(size=(T, T)).astype(np.float32), m, mode="wrap"); x = cv2.GaussianBlur(x, (0, 0), r)[m:-m, m:-m]; return x/x.std()
    gros, fin, mid = grain(60, 1), grain(1.1, 2), grain(9, 3)
    diff[:] = (np.array([118, 132, 140], np.float32)*.62)*(1+.10*fin+.10*mid)[..., None]; nor[:] = (252, 127, 127); nor[..., 1] += 12*fin; nor[..., 2] += 12*np.roll(fin, 7, 0)
    for y, h in rangs:
        x, L, lim = 0, [], T
        while x < lim: w = int(np.clip(rng.normal(.68, .20), .34, 1.15)*PX); w = lim-x if lim-x-w < .34*PX else w; L.append((x, w)); x += w
        dec = rng.integers(0, T)
        for x, w in L:
            a = w/h; k = int(rng.choice(np.argsort([abs(np.log((b[1]-b[0])/(b[3]-b[2])/a)) for b in RECT])[:5])); b = RECT[k]; m = 5; s = (slice(int(b[2]*q)+m, int(b[3]*q)-m), slice(int(b[0]*q)+m, int(b[1]*q)-m)); j = rng.integers(2, 5, 4); W, Hh = w-j[0]-j[1], h-j[2]-j[3]
            c = cv2.resize(C[s], (W, Hh), interpolation=cv2.INTER_CUBIC); u = cv2.resize(Nn[s], (W, Hh), interpolation=cv2.INTER_CUBIC)
            if rng.random() < .5: c, u = c[:, ::-1], u[:, ::-1].copy(); u[..., 2] = 255-u[..., 2]                          # ordre BVR : le canal 2 est x
            if rng.random() < .35: c, u = c[::-1], u[::-1].copy(); u[..., 1] = 255-u[..., 1]
            g = (moy/lum[k])**.85*np.exp(rng.normal(0, .105))*(.78 if rng.random() < .05 else 1); teinte = 1+np.array([-1, 0, 1])*rng.normal(0, .020); c = c*g*teinte
            # contour usé : distance au bord, coins rongés
            yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32); d = np.minimum(np.minimum(xx, W-1-xx), np.minimum(yy, Hh-1-yy)); r = rng.uniform(5, 13); cx, cy = np.maximum(r-np.minimum(xx, W-1-xx), 0), np.maximum(r-np.minimum(yy, Hh-1-yy), 0); d = np.where((cx > 0) & (cy > 0), r-np.hypot(cx, cy), d)
            Y, X = np.arange(y+j[2], y+j[2]+Hh) % T, (np.arange(x+j[0], x+j[0]+W)+dec) % T; ix = np.ix_(Y, X); d = d+1.6*mid[ix]+.7*fin[ix]; A = np.clip(d/1.6+.2, 0, 1)[..., None]; R = np.clip(d/7, 0, 1); R = np.sqrt(np.clip(1-(1-R)**2, 0, 1))
            e = .80+.20*np.clip(d/6, 0, 1)
            diff[ix] = diff[ix]*(1-A)+c*e[..., None]*A; nor[ix] = nor[ix]*(1-A)+u*A; haut[ix] = np.maximum(R*(.75+.25*rng.random()), 0)
    haut = np.clip(haut+.03*mid+.015*fin, 0, 1.2)/1.2; gx = (np.roll(haut, -1, 1)-np.roll(haut, 1, 1))*.5; gy = (np.roll(haut, -1, 0)-np.roll(haut, 1, 0))*.5; k = 1.2*.022*PX                  # joints creusés de 2 cm environ
    v = nor/127.5-1; v = np.stack([v[..., 0], v[..., 1]*1.0+gy*k, v[..., 2]*1.0-gx*k], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); diff *= (1+.05*gros)[..., None]
    cv2.imwrite(D+"/mur_diff.jpg", np.clip(diff, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); cv2.imwrite(D+"/mur_nor.jpg", np.clip((v+1)*127.5+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(D+"/mur_haut.png", (haut*255).astype(np.uint8))
    cv2.imwrite(B+"/../epreuves/n10/etude/mur.jpg", np.concatenate([cv2.resize(diff, (1000, 1000), interpolation=cv2.INTER_AREA), diff[:1000, :1000], (v[:1000, :1000]+1)*127.5], 1)); print("assises", len(rangs), "moyenne", diff.mean((0, 1))[::-1])
