"""retouche_p5.py <images finies> <dossier des caméras (cams.json)> <dossier de sortie> [première-dernière] : deux traces du dernier plan, sur les images finies.
  - pied du premier K : le petit biseau du bas reflétait le noir de la barre (filet noir de 44 x 4 pixels) ; il reprend le laiton de la jambe, un peu plus sombre
  - logo de la FEG : un point gris-bleu de 6 x 4 pixels entre l'arc et les perles ; le bois voisin le recouvre
Les deux endroits sont repérés dans l'image 138 et suivis avec la caméra du plan. À appliquer une seule fois, sur les images sorties de tools/suite.py et de tools/retouches.py."""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, cv2, reproj as RP
from finish import load_cam
S, D, O = sys.argv[1:4]; a, b = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "36-138").split("-")); os.makedirs(O, exist_ok=True); cv2.setNumThreads(2)
W, Hh, E, HB, Y = 1600, 670, 1.2, 138, -.0704


def monde(px, py, cam):
    """point du plan des faces (y = Y) vu au pixel fini (px, py)"""
    M = np.asarray(cam["matrix"], float); f = cam["fx"] * W; d = M[:3, :3] @ np.array([((px + .5) / E - W / 2) / f - cam["shift"][0], (Hh / 2 - (py - HB + .5) / E) / f - cam["shift"][1], -1.0]); o = M[:3, 3]; return o + d * (Y - o[1]) / d[1]


def ecran(P, cam): x, y, _ = RP.project(np.array(P, np.float32), cam, Hh, W); return np.stack([x * E, y * E + HB], 1)


c = load_cam(D + "/cams.json", 138); PIED = [monde(x, y, c) for x, y in ((385.5, 551.5), (429.0, 551.5), (433.5, 558.0), (389.5, 558.0))]; POINT = monde(922.3, 652.6, c); print("contrôle, retour à l'image 138 :", ecran(PIED + [POINT], c).round(1).tolist())
e0 = np.linalg.norm(np.diff(ecran(PIED[:2], c), axis=0)); g = np.random.default_rng(5)
for f in range(a, b + 1):
    p = "%s/fini_%04d.png" % (S, f); im = cv2.imread(p).astype(np.float32); cam = load_cam(D + "/cams.json", f); q = ecran(PIED + [POINT], cam); k = float(np.linalg.norm(q[1] - q[0]) / e0); av = im.copy()
    # pied du K : seulement ce qui est plus sombre que la jambe, juste au-dessus
    z = np.zeros(im.shape[:2], np.float32); cv2.fillPoly(z, [np.round(q[:4] * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4); up = z.copy(); up = cv2.warpAffine(z, np.float32([[1, 0, -3.5 * k], [0, 1, -8 * k]]), (z.shape[1], z.shape[0])); m = (up > .9) & (z < .1)
    if m.sum() > 20 and 0 < q[0, 0] < 1900:
        laiton = np.median(im[m], 0); L = im @ np.array([.114, .587, .299], np.float32); Ll = float(laiton @ np.array([.114, .587, .299])); bas = np.clip((L / max(Ll, 1) - .80) / .12, 0, 1); w = (z * (1 - bas))[..., None]; fin = im - cv2.GaussianBlur(im, (0, 0), 1.0); im = im * (1 - w) + (laiton * .87 + .5 * np.clip(fin, -4, 4)) * w
    # point du logo
    z = np.zeros(im.shape[:2], np.uint8); cv2.ellipse(z, tuple(int(round(v * 16)) for v in q[4]), (int(4.6 * k * 16), int(3.3 * k * 16)), -12, 0, 360, 255, -1, cv2.LINE_8, 4); x, y = int(q[4, 0]), int(q[4, 1])
    if 20 < x < 1900 and 160 < y < 920:
        s = np.s_[y - 16:y + 17, x - 16:x + 17]; v = im[s]; yy, xx = np.mgrid[-16:17, -16:17].astype(np.float32); d = np.hypot((xx - (q[4, 0] - x)) / 1.25, yy - (q[4, 1] - y)) / k; an = (d > 4.5) & (d < 9.5); L = v @ np.array([.114, .587, .299], np.float32); l0, l1 = np.percentile(L[an], (6, 24)); bois = np.median(v[an & (L >= l0) & (L <= l1)], 0)      # le bois est plus sombre que le laiton de l'arc et des perles
        n = float((v - cv2.GaussianBlur(v, (0, 0), 1.0))[an].std()); r = bois + cv2.GaussianBlur(g.normal(0, 1, L.shape).astype(np.float32), (0, 0), .7)[..., None] * min(n, 3); t = cv2.GaussianBlur((z[s] > 0).astype(np.float32), (0, 0), .6)[..., None]; im[s] = v * (1 - t) + r * t if f >= 46 else v      # avant 46 le logo est flou et sombre : le point ne s'y voit pas, la pastille se verrait
    cv2.imwrite("%s/fini_%04d.png" % (O, f), np.clip(im + .5, 0, 255).astype(np.uint8))
    if f in (a, 57, 80, 100, b): print(f, "échelle %.2f" % k, "pied", q[0].round(0).tolist(), "point", q[4].round(0).tolist(), "pixels changés", int((np.abs(im - av).max(-1) > 3).sum()))
