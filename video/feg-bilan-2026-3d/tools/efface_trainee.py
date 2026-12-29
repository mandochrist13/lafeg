"""efface_trainee.py : f12f_feuille, images 31 à 34 : un petit reflet blanc étiré par le flou de mouvement flottait à droite du pied de la figurine au casque. Il est repris dans le ton du papier voisin (masque doux, grain remis). Original gardé dans fini/f12f_feuille_avant_trainee/. Une seule fois."""
import os, sys, shutil, numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); O = R + "/fini/f12f_feuille"; V = O + "_avant_trainee"; os.makedirs(V, exist_ok=True); g = np.random.default_rng(5); L = []
for i in range(30, 36):
    n = "fini_%04d.png" % i; s = "%s/%s" % (V, n); s = s if os.path.exists(s) else "%s/%s" % (O, n); im = cv2.imread(s); x0, x1, y0, y1 = 640, 868, 556, 604; z = im[y0:y1, x0:x1].copy(); b = cv2.GaussianBlur(z, (0, 0), .8).min(-1).astype(np.float32); fond = cv2.medianBlur(z.min(-1), 21).astype(np.float32); m = ((b - fond > 8) & (b > 168)).astype(np.uint8)
    nb, et, st, ce = cv2.connectedComponentsWithStats(m); garde = np.zeros_like(m)
    for q in range(1, nb):
        if st[q][4] > 24: garde |= (et == q).astype(np.uint8)
    print(i, "pixels", int(garde.sum()), [tuple(int(v) for v in st[q]) for q in range(1, nb) if st[q][4] > 24]); av = z.copy()
    if garde.sum() and 31 <= i <= 34:
        d = cv2.dilate(garde, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 7))); r = cv2.inpaint(cv2.GaussianBlur(z, (0, 0), 1.2), d, 7, cv2.INPAINT_TELEA).astype(np.float32); r = cv2.GaussianBlur(r, (0, 0), 1.5) + cv2.GaussianBlur(g.normal(0, 1, z.shape[:2]).astype(np.float32), (0, 0), .7)[..., None] * 5.; k = cv2.GaussianBlur(cv2.dilate(d, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.3)[..., None]
        z = np.clip(z * (1 - k) + r * k + .5, 0, 255).astype(np.uint8); im[y0:y1, x0:x1] = z
        if "--ecrit" in sys.argv:
            if not os.path.exists("%s/%s" % (V, n)): shutil.copy2("%s/%s" % (O, n), "%s/%s" % (V, n))
            cv2.imwrite("%s/%s.e.png" % (O, n), im, [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace("%s/%s.e.png" % (O, n), "%s/%s" % (O, n))
    L.append(np.hstack([cv2.resize(a, None, fx=3.6, fy=3.6, interpolation=cv2.INTER_CUBIC) for a in (av, z)]))
cv2.imwrite("/tmp/claude-0/s/484716051818/scratchpad/feg26/v2/vues/trainee2.jpg", np.vstack(L), [1, 92])
