"""A04, dernière retouche : le bord bleu de la Terre est adouci DANS LE SENS DU BORD seulement (jamais en travers), sur une bande de cinq pixels de part et d'autre. Les marches d'un pixel disparaissent, la ligne garde son épaisseur, le reste de l'image ne bouge pas.
    venv/bin/python plans/bf_a04_bord.py 1-156 [--part 0/2] [--essai dossier]        # après tools/pur.py ; reprend les images de fini/bf_a04 sur place, une seule fois chacune (registre : out/bf_a04_bord/)"""
import sys, os, argparse, time
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, ".."); sys.path[:0] = [H, os.path.join(B, "tools")]
import cv2, numpy as np
import bf_a04_fini as A, bf_commun as K, bl_terre as T
def bande(f, w=1920, h=804):
    """distance au bord de la Terre (en pixels) et direction du bord, calculées avec la caméra du plan"""
    cam, cib, haut, fov = A.camera(K.temps("a04", f)); d, base = T.vue(cam, cib, haut, fov, w, h); tc = -(d @ cam); tc = np.where(tc > 0, tc, 0); q = (np.sqrt(np.maximum(cam @ cam - tc * tc, 0)) - T.R) / (np.sqrt(cam @ cam - T.R ** 2) * 2 * base[3] / w); gy, gx = np.gradient(q); n = np.hypot(gx, gy) + 1e-9
    return q.astype(np.float32), (-gy / n).astype(np.float32), (gx / n).astype(np.float32)
def adoucir(f, im, s=3.0, n=8, large=4.0, force=.9):
    """renvoie l'image et la force employée : elle suit le contraste du bord (nulle tant que la brume le cache : lisser du grain seul dessinerait un arc fantôme) ; le grain retiré est remis"""
    q, tx, ty = bande(f); l = np.nonzero((np.abs(q) < 12).any(1))[0]
    if not len(l): return im, 0.
    a, b = l[0], l[-1] + 1; q, tx, ty = q[a:b], tx[a:b], ty[a:b]; z = im[138:942].astype(np.float32); zb = z[a:b]; g = zb.mean(-1); loin = (np.abs(q) > 8) & (np.abs(q) < 11); col = np.arange(q.shape[1]) // 160; F = np.zeros(col.max() + 1, np.float32)
    for c in range(len(F)):                                                                                                # contraste mesuré par colonnes de 160 pixels
        k = col == c; u, v = (np.abs(q) < 1.5) & k, loin & k
        if u.sum() > 40 and v.sum() > 40: F[c] = g[u].mean() - g[v].mean()
    F = np.clip((F - 5) / 15, 0, 1) * force; m = np.interp(np.arange(q.shape[1]), np.arange(len(F)) * 160 + 80, F).astype(np.float32)
    if m.max() <= 0: return im, 0.
    y, x = np.mgrid[a:b, 0:q.shape[1]].astype(np.float32); s0 = p = 0
    for i in range(-n, n + 1): e = np.exp(-i * i / (2 * s * s)); s0 = s0 + e * cv2.remap(z, x + i * tx, y + i * ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); p += e
    m = (np.clip((large + 1.5 - np.abs(q)) / 1.5, 0, 1) * m[None])[..., None]; h = zb - cv2.GaussianBlur(zb, (0, 0), 1.2); ec = h[loin].std(0); r = cv2.GaussianBlur(np.random.default_rng(4000 + f).normal(0, 1, zb.shape).astype(np.float32), (0, 0), .55); r = r / r.std() * ec * .9
    im = im.copy(); im[138 + a:138 + b] = np.clip(zb * (1 - m) + (s0 / p + r) * m + .5, 0, 255).astype(np.uint8); return im, float(m.max())
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("images"); ap.add_argument("--part", default="0/1"); ap.add_argument("--essai"); X = ap.parse_args(); cv2.setNumThreads(1); a, _, b = X.images.partition("-"); k, n = (int(v) for v in X.part.split("/")); reg = os.path.join(B, "out", "bf_a04_bord"); os.makedirs(reg, exist_ok=True)
    for f in range(int(a), int(b or a) + 1)[k::n]:
        p = os.path.join(B, "fini", "bf_a04", "fini_%04d.png" % f); marque = os.path.join(reg, "%04d" % f); d = "%d" % os.stat(p).st_mtime_ns
        if not X.essai and os.path.exists(marque) and open(marque).read() == d: continue                                   # déjà adoucie
        t0 = time.time(); r, l = adoucir(f, cv2.imread(p)); q = os.path.join(X.essai, "fini_%04d.png" % f) if X.essai else p
        if X.essai or l: cv2.imwrite(q + ".tmp.png", r); os.replace(q + ".tmp.png", q)
        if not X.essai: open(marque, "w").write("%d" % os.stat(p).st_mtime_ns)
        print("BORD", f, "force %.2f" % l, "%.1f s" % (time.time() - t0), flush=True)
    print("TERMINE", flush=True)
