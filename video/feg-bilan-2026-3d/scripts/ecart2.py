"""ecart2.py <sortie.jpg> <plan> <dossier des anciennes> <images,…> [n] : pour chaque image, les n zones où la nouvelle diffère le plus de l'ancienne, ancienne au-dessus, nouvelle dessous, taille réelle x1,5"""
import sys, cv2, numpy as np
o, p, d, im = sys.argv[1:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 4; R = []
for i in map(int, im.split(",")):
    a = cv2.imread("%s/fini_%04d.png" % (d, i))[138:942]; b = cv2.imread((sys.argv[6] if len(sys.argv) > 6 else "/tmp/claude-0/s/484716051818/scratchpad/b3d/fini/" + p) + "/fini_%04d.png" % i)[138:942]; e = cv2.GaussianBlur(np.abs(cv2.GaussianBlur(a, (0, 0), 1.2).astype(np.float32) - cv2.GaussianBlur(b, (0, 0), 1.2)).max(-1), (0, 0), 3); m = cv2.boxFilter(np.maximum(e - 4, 0), -1, (150, 110)); L = []
    for k in range(n):
        y, x = np.unravel_index(np.argmax(m), m.shape); x0, y0 = int(np.clip(x - 120, 0, 1920 - 240)), int(np.clip(y - 80, 0, 804 - 160)); m[max(0, y - 120):y + 120, max(0, x - 170):x + 170] = 0; A, B = (cv2.resize(q[y0:y0 + 160, x0:x0 + 240], None, fx=1.98, fy=1.98, interpolation=cv2.INTER_CUBIC) for q in (a, b)); cv2.putText(A, "%d  %d,%d" % (i, x0, y0), (6, 22), 0, .7, (255, 255, 255), 2); L.append(np.vstack([A, B]))
    R.append(np.hstack(L)); print(i, "écart moyen %.2f, pixels changés de plus de 8 : %.2f %%" % (e.mean(), 100 * (e > 8).mean()))
cv2.imwrite(o, np.vstack(R), [1, 92])
