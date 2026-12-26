"""retouche_n9a.py <images finies> <dossier du calcul (cams.json, homme/)> <dossier de sortie> [première-dernière] : un point clair de quatre pixels, entre la pointe gauche du col du veston et le col de la chemise (la poursuite éclaire le devant du veston par cette fente). Il reprend le bleu du veston juste dessous. L'endroit est relevé sur huit images et suivi avec la caméra du plan, l'écart dû au mouvement de l'homme étant interpolé. À appliquer une seule fois, sur les images sorties de tools/suite.py."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, cv2, reproj as RP
from finish import load_cam
S, D, O = sys.argv[1:4]; a, b = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "1-107").split("-")); os.makedirs(O, exist_ok=True); cv2.setNumThreads(1); W, Hh, E, HB = 1600, 670, 1.2, 138
VU = {20: (187.3, 491.8), 30: (216.3, 508), 40: (246, 523), 50: (286.7, 538), 62: (339, 552.3), 80: (410.3, 564.7), 95: (440, 572), 105: (448.3, 573.7)}      # le point, relevé à l'œil sur huit images finies (colonne, ligne sans la bande noire)
cam = {f: load_cam(D + "/cams.json", f) for f in range(1, 108)}; P = np.array([-.06, .10, 1.55])
def ecart(P): return np.concatenate([[RP.project(np.array([P], np.float32), cam[f], Hh, W)[0][0] * E - u, RP.project(np.array([P], np.float32), cam[f], Hh, W)[1][0] * E - v] for f, (u, v) in VU.items()]).astype(float)
for _ in range(25): e = ecart(P); J = np.stack([(ecart(P + d) - e) / .004 for d in np.eye(3) * .004], 1); P = P - np.linalg.lstsq(J, e, rcond=None)[0]
print("point du plan :", P.round(4), "écarts en pixels :", ecart(P).round(1).tolist())
RE = ecart(P).reshape(-1, 2); F_ = list(VU); k0 = None
for f in range(a, b + 1):
    im = cv2.imread("%s/fini_%04d.png" % (S, f)); c = cam[f]; x, y, p = RP.project(np.array([P], np.float32), c, Hh, W); x, y, k = float(x[0]) * E - np.interp(f, F_, RE[:, 0]), float(y[0]) * E + HB - np.interp(f, F_, RE[:, 1]), 1 / float(p[0]); c62 = cam[62]
    if k0 is None: k0 = 1 / float(RP.project(np.array([P], np.float32), c62, Hh, W)[2][0])
    k /= k0; r = int(16 * max(k, 1)); i, j = int(round(x)), int(round(y))
    if f in (89, 91, 92, 93, 94):      # les anneaux verts s'allument : le point vire au bleu et le tri par la couleur le manque ; ici, tout ce qui est clair et plus petit que 5 pixels, à 4 pixels du point
        r = 16; s_ = np.s_[j - r:j + r + 1, i - r:i + r + 1]; v = im[s_].astype(np.float32); KL = np.array([.0722, .7152, .2126], np.float32); L = v @ KL; yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); d = np.hypot(xx - (x - i), yy - (y - j)); n5 = np.ones((5, 5), np.uint8); op = cv2.dilate(cv2.erode(L, n5), n5)
        m = np.clip(1.5 - d / 4.5, 0, 1) * np.clip((L - op - 4) / 8, 0, 1); m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)) * np.clip(1.6 - d / 5, 0, 1), (0, 0), .6)[..., None]; bas = np.median(v[r + 8:r + 13, r - 6:r + 7].reshape(-1, 3), 0); fin = np.clip(v - cv2.GaussianBlur(v, (0, 0), 1.), -3, 3)
        im[s_] = np.clip(v * (1 - m) + (bas * (np.clip(op, bas @ KL, 60) / max(bas @ KL, 1))[..., None] * .5 + bas * .5 + fin) * m + .5, 0, 255).astype(np.uint8); cv2.imwrite("%s/fini_%04d.png" % (O, f), im); continue
    if r < i < 1919 - r and 138 + r < j < 941 - r:
        v = im[j - r:j + r + 1, i - r:i + r + 1].astype(np.float32); yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); pres = np.clip(1.6 - np.hypot(xx - (x - i), yy - (y - j)) / (6.2 * k), 0, 1); chaud = np.clip((v[..., 2] - v[..., 0] + 9) / 12, 0, 1); m = cv2.dilate((pres * chaud).astype(np.float32), np.ones((3, 3), np.uint8)) * np.clip(pres * 1.5, 0, 1); m = cv2.GaussianBlur(m, (0, 0), .7)[..., None]
        bas = v[int(r + 9 * k):int(r + 14 * k), int(r - 5 * k):int(r + 6 * k)].reshape(-1, 3); bleu = np.median(bas, 0); fin = v - cv2.GaussianBlur(v, (0, 0), 1.); im[j - r:j + r + 1, i - r:i + r + 1] = np.clip(v * (1 - m) + (bleu + np.clip(fin, -3, 3)) * m + .5, 0, 255).astype(np.uint8)
        if f in (a, 20, 40, 62, 80, 100, b): print(f, "centre", i, j, "échelle %.2f" % k, "touché", int((m > .3).sum()), "pixels", "bleu", bleu.round().tolist())
    cv2.imwrite("%s/fini_%04d.png" % (O, f), im)
