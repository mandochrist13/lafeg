"""retouches.py <dossier des plans finis> <mêmes images sans grain> <dossier de sortie> : dernières retouches 2D, sur les images finies, sans nouveau calcul 3D.
  p3 1-14  : le détail fin de la dernière image du plan 2 est reposé sur le reflet, puis s'efface peu à peu (sinon l'image perd un tiers de sa finesse d'un coup au raccord)
  p3 55-63 : le moucheté dans le verre droit des lunettes est retiré ; la monture n'est pas touchée
  p5 14-32 : les pixels isolés au bord des lettres floues sont remplacés par la médiane de leurs voisins
Sans grain (sinon le grain de l'image 90 se figerait une fraction de seconde au raccord) :
  GRAIN=0 venv/bin/python tools/suite.py p2f 90-90 final/p2 out/net/p2 --mode fixe
  GRAIN=0 venv/bin/python tools/suite.py p3 1-14 final/p3 out/net/p3 --mode fixe --r 0
Entrée : <dossier>/p2, p3 et p5. Sortie : <sortie>/p3 et p5, seulement les images retouchées (à copier par-dessus)."""
import sys, os
import numpy as np, cv2
S, N, D = sys.argv[1:4]; cv2.setNumThreads(2); [os.makedirs(D + "/" + p, exist_ok=True) for p in ("p3", "p5")]; HB = 138
lire = lambda p, f, d=None: cv2.imread("%s/%s/fini_%04d.png" % (d or S, p, f)).astype(np.float32)
def ecrire(p, f, im): cv2.imwrite("%s/%s/fini_%04d.png" % (D, p, f), np.clip(im + .5, 0, 255).astype(np.uint8))
g = lambda x: cv2.cvtColor(np.clip(x, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); flou = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); fin = lambda a: float((g(a) - flou(g(a), 1.5)).std())
# ---------------------------------------------------------------- raccord plan 2 → plan 3
A = lire("p2", 90, N)[HB:1080 - HB]; W = np.eye(3, dtype=np.float32); print("raccord : détail fin du plan 2 %.2f" % fin(A))
for i in range(1, 15):
    im = lire("p3", i); B = im[HB:1080 - HB].copy(); C = lire("p3", i, N)[HB:1080 - HB]; _, W = cv2.findTransformECC(g(C), g(A), W.copy(), cv2.MOTION_HOMOGRAPHY, (3, 80, 1e-7), None, 5)
    w = cv2.warpPerspective(A, W, (B.shape[1], B.shape[0]), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); d = (w - flou(w, 4)) - (C - flou(C, 4)); t = (i - 1) / 14; k = 1 - t * t * (3 - 2 * t)
    e = np.abs(flou(w, 6) - flou(C, 6)).max(-1); m = np.clip(1 - (e - 6) / 10, 0, 1)[..., None]          # seulement là où les deux images se ressemblent : la monture qui entre n'est pas touchée
    R = B + k * m * d; im[HB:1080 - HB] = R; ecrire("p3", i, im); print("  p3 %d : %.2f → %.2f" % (i, fin(B), fin(R)))
# ---------------------------------------------------------------- moucheté dans le verre
CX, CY, RX, RY, INCL = 1053, 547, 226, 206, 3
for i in range(55, 64):
    im = lire("p3", i); q = im.astype(np.uint8); med = cv2.medianBlur(q, 5); net = cv2.bilateralFilter(med, 0, 30, 5).astype(np.float32); net += np.random.default_rng(i).normal(0, 1.9, im.shape[:2]).astype(np.float32)[..., None]
    z = np.zeros(im.shape[:2], np.float32); cv2.ellipse(z, (CX, CY), (RX - 6, RY - 6), INCL, 0, 360, 1, -1, cv2.LINE_AA); z = flou(z, 2)      # intérieur du verre : tout est lissé
    b = np.zeros(im.shape[:2], np.uint8); cv2.ellipse(b, (CX, CY), (RX + 3, RY + 3), INCL, 0, 360, 1, -1); p = (np.abs(im - med).max(-1) > 9) & (b > 0)                    # tout au bord : seulement les pixels isolés
    m = np.maximum(z, flou(p.astype(np.float32), .6) * (b > 0))[..., None]; R = im * (1 - m) + net * m; h = lambda x: float((g(x) - flou(g(x), 2))[470:560, 840:886].std()); ecrire("p3", i, R); print("verre : p3 %d : grain %.1f → %.1f" % (i, h(im), h(R)))
# ---------------------------------------------------------------- pixels isolés au bord des lettres
for i in range(14, 33):
    im = lire("p5", i); med = cv2.medianBlur(im.astype(np.uint8), 3).astype(np.float32); e = np.abs(g(im) - g(med)); n = int((e > 12).sum()); m = np.clip((e - 8) / 4, 0, 1)[..., None]; R = im * (1 - m) + med * m; ecrire("p5", i, R)
    print("lettres : p5 %d : %d pixels isolés → %d" % (i, n, int((np.abs(g(R) - g(cv2.medianBlur(np.clip(R, 0, 255).astype(np.uint8), 3).astype(np.float32))) > 12).sum())))
print("RETOUCHES TERMINEES")
