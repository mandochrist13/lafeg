"""suite.py <sortie.jpg> <plan> <a-b> <x0,y0,x1,y1 en parts de l'image utile> [colonnes] : images consécutives, recadrées (pour voir un défaut d'une image à l'autre), avec l'écart moyen à l'image d'avant"""
import cv2, sys, numpy as np
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/fini/"; p = sys.argv[2]; a, b = map(int, sys.argv[3].split("-")); x0, y0, x1, y1 = (float(v) for v in sys.argv[4].split(",")); N = int(sys.argv[5]) if len(sys.argv) > 5 else 4; L = []; w = 1920 // N; av = None
for i in range(a, b + 1):
    im = cv2.imread("%s%s/fini_%04d.png" % (B, p, i))
    if im is None: im = np.zeros((1080, 1920, 3), np.uint8)
    im = im[138:942]; c = im[int(y0 * 804):int(y1 * 804), int(x0 * 1920):int(x1 * 1920)]; d = 0 if av is None else float(np.abs(c.astype(np.float32) - av).mean()); av = c.astype(np.float32); c = cv2.resize(c, (w, int(w * c.shape[0] / c.shape[1])), interpolation=cv2.INTER_AREA if c.shape[1] > w else cv2.INTER_CUBIC); cv2.putText(c, "%d  %.1f" % (i, d), (8, 26), 0, .7, (0, 0, 0), 4); cv2.putText(c, "%d  %.1f" % (i, d), (8, 26), 0, .7, (255, 255, 255), 2); L.append(c)
while len(L) % N: L.append(np.zeros_like(L[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[k:k + N]) for k in range(0, len(L), N)]), [1, 88])
