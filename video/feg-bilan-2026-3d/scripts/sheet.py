"""sheet.py <sortie.jpg> <colonnes> <plan:img,img,…> [<plan:img,…> …] : planche des vraies images finies (b3d/fini/<plan>/fini_%04d.png)"""
import cv2, sys, numpy as np, os
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/fini/"; N = int(sys.argv[2]); L = []; w = 1920 // N
for q in sys.argv[3:]:
    p, I = q.split(":")
    for i in I.split(","):
        f = "%s%s/fini_%04d.png" % (B, p, int(i)); im = cv2.imread(f)
        if im is None: im = np.zeros((1080, 1920, 3), np.uint8)
        im = cv2.resize(im[138:942], (w, int(w * 804 / 1920)), interpolation=cv2.INTER_AREA); cv2.putText(im, "%s %s" % (p, i), (8, 26), 0, .7, (0, 0, 0), 4); cv2.putText(im, "%s %s" % (p, i), (8, 26), 0, .7, (255, 255, 255), 2); L.append(im)
while len(L) % N: L.append(np.zeros_like(L[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[k:k + N]) for k in range(0, len(L), N)]), [1, 88])
