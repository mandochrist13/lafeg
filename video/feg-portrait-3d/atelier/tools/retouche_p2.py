"""retouche_p2.py <dossier> <sortie> — p2, images 56, 58 et 60 : tache noire à filets jaunes dans un joint du dallage (reste des images déduites) ; reprise des images voisines calculées, recalées au pixel près. Une seule fois."""
import sys, os, numpy as np, cv2; cv2.setNumThreads(1); f4 = np.float32; E, S = sys.argv[1:3]; assert os.path.realpath(E) != os.path.realpath(S); os.makedirs(S, exist_ok=True); lire = lambda f: cv2.imread("%s/fini_%04d.png" % (E, f)).astype(f4)
x0, y0, x1, y1, m = 960, 878, 1022, 912, 16
for f in (56, 58, 60):
    im = lire(f); Z = slice(y0 - m, y1 + m), slice(x0 - m, x1 + m); c = im[Z].copy(); k = np.ones(c.shape[:2], np.uint8); k[m + 4:-m - 4, m + 8:-m - 8] = 0; L = []
    for v in (f - 1, f + 1):
        q = lire(v)
        for dy in range(-4, 5):
            for dx in range(-4, 5): s = q[y0 - m + dy:y1 + m + dy, x0 - m + dx:x1 + m + dx]; L.append((float((np.abs(s - c).mean(-1) * k).sum() / k.sum()), v, dx, dy, s))
    e, v, dx, dy, s = min(L, key=lambda a: a[0]); w = np.zeros(c.shape[:2], f4); w[m:-m, m:-m] = 1; w = cv2.GaussianBlur(w, (0, 0), 4)[..., None]; im[Z] = c * (1 - w) + s * w; cv2.imwrite("%s/fini_%04d.png" % (S, f), np.clip(im + .5, 0, 255).astype(np.uint8)); print("p2", f, "← image", v, "décalage", dx, dy, "écart du pourtour %.1f" % e)
