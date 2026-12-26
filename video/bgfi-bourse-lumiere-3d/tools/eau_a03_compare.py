import cv2, numpy as np, sys
sys.path[:0] = ["/tmp/claude-0/s/484716051818/scratchpad/b3d/plans"]
from concurrent.futures import ThreadPoolExecutor
import bf_a03_eau as W
B = W.R; k = np.array([.5, 1, 1, 1, .5]) / 4
def lu(d, f): return cv2.imread("%s/%s/fini_%04d.png" % (B, d, f))[138:942]
def mes(d, f):
    g = cv2.cvtColor(lu(d, f), cv2.COLOR_BGR2GRAY).astype(np.float32); m = W.masque(f) > .95; b = W.bandes(g)[0]; G = np.zeros_like(m); G[:, :960] = 1; return [[x[m & z].std() for x in b] for z in (G, ~G)]
I = list(range(97, 226))
for d in ("final/bf_a03_avant", "final/bf_a03_eau"):
    with ThreadPoolExecutor(3) as ex: M = np.array(list(ex.map(lambda f: mes(d, f), I)))
    P = np.pad(M, ((2, 2), (0, 0), (0, 0)), mode="edge"); L = sum(k[i] * P[i:i + len(M)] for i in range(5)); r = (M / L - 1) * 100; q = np.array([(f - 1) % 4 for f in I])
    for a, b in ((99, 156), (157, 188), (189, 223)):
        s = np.array([a <= f <= b for f in I]); print(d[9:], "%d-%d" % (a, b), " | ".join("%s : image calculée %s, milieu %s" % (n, " ".join("%+5.1f" % x for x in r[s & (q == 0), j].mean(0)), " ".join("%+5.1f" % x for x in r[s & (q == 2), j].mean(0))) for j, n in enumerate(("gauche", "droite"))))
T = []
for d in ("final/bf_a03_avant", "final/bf_a03_eau"):
    T.append(np.hstack([np.pad(lu(d, f)[536:796, 300:780], ((0, 0), (0, 6), (0, 0))) for f in (211, 212, 213, 214)]))
cv2.imwrite(B + "/bgfi/t1.jpg", np.vstack([T[0], np.full((8, T[0].shape[1], 3), 255, np.uint8), T[1]]), [1, 93])
D = [lu("final/bf_a03_eau", f).astype(int) - lu("final/bf_a03_avant", f).astype(int) for f in (125, 213)]; print("hors de l'eau, plus grand écart :", [int(np.abs(x)[W.masque(f) == 0].max()) for x, f in zip(D, (125, 213))], "; dans l'eau, écart moyen", [round(float(np.abs(x)[W.masque(f) > .95].mean()), 2) for x, f in zip(D, (125, 213))])
