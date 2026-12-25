"""aperçus rapides (rayons sur la carte d'altitude) : python n5_vue2.py nom x y z cap assiette focale az_soleil haut_soleil [nom ...]"""
import sys, math, numpy as np, cv2
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/"; D = np.load(B+"lib/n5_donnees/reperage.npz"); eau, z, bat, rte = D["eau"], D["z"], D["bat"], D["rte"]; X0, X1, Y0, Y1, m = D["cadre"]
r = np.random.default_rng(1); n = cv2.resize(r.random((z.shape[0], z.shape[1])).astype(np.float32), None, fx=1, fy=1); n = cv2.GaussianBlur(n, (0, 0), .8); n = (n-n.mean())/n.std()
sol = np.where(eau > 0, 21, np.maximum(z-6, 23)); dens = cv2.GaussianBlur((bat > 0).astype(np.float32), (0, 0), 6); foret = (eau == 0) & (bat == 0) & (rte == 0); h = sol+np.where(foret, (16+6*n)*(1-.6*np.clip(dens*6, 0, 1)), np.where(bat > 0, 5, 0)); h = h.astype(np.float32)
def lire(im, X, Y, inter=cv2.INTER_LINEAR): return cv2.remap(im, ((X-X0)/m-.5).astype(np.float32), ((Y1-Y)/m-.5).astype(np.float32), inter, borderMode=cv2.BORDER_REPLICATE)
def vue(nom, x, y, hz, cap, ass, foc, saz, sel, w=960, hh=402):
    a, p = math.radians(cap), math.radians(ass); F = np.array([math.sin(a)*math.cos(p), math.cos(a)*math.cos(p), math.sin(p)]); Rr = np.array([math.cos(a), -math.sin(a), 0]); U = np.cross(Rr, F)
    u = ((np.arange(w)+.5)/w-.5)*36/foc; v = -((np.arange(hh)+.5)-hh/2)/w*36/foc; d = F+u[None, :, None]*Rr+v[:, None, None]*U; d /= np.linalg.norm(d, axis=-1, keepdims=True); d = d.astype(np.float32)
    t = np.full((hh, w), 60., np.float32); hit = np.zeros((hh, w), bool)
    for k in range(700):
        P = (x+d[..., 0]*t, y+d[..., 1]*t, hz+d[..., 2]*t); s = lire(h, P[0], P[1]); q = P[2]-s; hit |= q <= 0; t = np.where(hit | (t > 16000), t, t+np.maximum(np.maximum(q*.5, 2), t*.004))
    X, Y = x+d[..., 0]*t, y+d[..., 1]*t; e = lire(eau, X, Y, cv2.INTER_NEAREST) > 0; b = lire(bat, X, Y, cv2.INTER_NEAREST) > 0; ro = lire(rte, X, Y, cv2.INTER_NEAREST) > 0; hit &= t < 16000
    S = np.array([math.sin(math.radians(saz))*math.cos(math.radians(sel)), math.cos(math.radians(saz))*math.cos(math.radians(sel)), math.sin(math.radians(sel))])
    ciel = lambda D_: (np.array([.62, .70, .80])*(.55+.45*np.exp(-np.maximum(D_[..., 2:], 0)*4))+np.array([1.0, .78, .5])*(1.4*np.exp(-(1-(D_@S)[..., None])*18)+3*np.exp(-(1-(D_@S)[..., None])*160)))
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0)/8/m; gy = -cv2.Sobel(h, cv2.CV_32F, 0, 1)/8/m; N = np.stack([-lire(gx, X, Y), -lire(gy, X, Y), np.ones_like(X)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); L = np.maximum(N@S, 0)[..., None]
    alb = np.where(b[..., None], [.5, .48, .45], np.where(ro[..., None], [.32, .2, .13], [.045, .075, .03])); c = alb*(L*2.2*np.array([1, .85, .62])+.35*np.array([.7, .85, 1.0]))
    refl = d*np.array([1, 1, -1]); rr = 0
    for j in range(24): sl = r.normal(0, .045, (hh, w, 2)); dn = refl+np.concatenate([2*sl*(-1), np.zeros((hh, w, 1))], -1); dn[..., 2] = np.abs(refl[..., 2]+2*sl[..., 0]*.7); dn /= np.linalg.norm(dn, axis=-1, keepdims=True); rr = rr+ciel(dn)+60*(np.clip((dn@S)[..., None]-.9995, 0, 1) > 0)*np.array([1, .8, .55])
    fr = .02+.98*(1-np.minimum(-d[..., 2], 1))**5; wat = rr/24*np.maximum(fr*2.2, .10)[..., None]+np.array([.045, .05, .03]); c = np.where(e[..., None], wat, c); sky = ciel(d)
    tr = np.exp(-t/9000)[..., None]; haze = np.array([.60, .68, .78])*.8+np.array([.9, .7, .45])*np.exp(-(1-(d@S)[..., None])*10)*.8; c = np.where(hit[..., None], c*tr+haze*(1-tr), sky); im = np.clip(c*.9, 0, None); im = im/(1+im*.55); im = np.clip(im, 0, 1)**(1/2.2)
    im = (im[..., ::-1]*255).astype(np.uint8).copy()
    for (xa, ya), (xb, yb) in (((-1378, 390), (-1440, -90)), ((-478, -1156), (-170, -1470))):
        q = [];
        for px_, py_ in ((xa, ya), (xb, yb)): v_ = np.array([px_-x, py_-y, 32-hz]); zc = v_@F; q.append((int((v_@Rr)/zc*foc/36*w+w/2), int(hh/2-(v_@U)/zc*foc/36*w)))
        cv2.line(im, q[0], q[1], (0, 0, 255), 1, cv2.LINE_AA)
    cv2.putText(im, nom, (8, 18), 0, .5, (0, 0, 255), 1); return im
if __name__ == "__main__":
    a = sys.argv[1:]; out = []
    for i in range(0, len(a), 9): out.append(vue(a[i], *map(float, a[i+1:i+9])))
    cv2.imwrite(B+"epreuves/n5/vues.jpg", np.vstack(out))
