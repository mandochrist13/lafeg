"""peau.py <image finie du plan 3> : compare la photo dans le cadre à la photo officielle (calage SIFT, mesures Lab). Aucun écart ne doit dépasser ±2."""
import os
import sys, cv2, numpy as np
a = cv2.imread((os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/public/images/président2.png"))[:, :, :3]; c = cv2.imread(sys.argv[1])[138:942]; g = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
s = cv2.SIFT_create(6000); ka, da = s.detectAndCompute(g(a), None); kc, dc = s.detectAndCompute(g(c), None); m = [x for x, y in cv2.BFMatcher().knnMatch(da, dc, k=2) if x.distance < .72 * y.distance]
H, i = cv2.findHomography(np.float32([ka[q.queryIdx].pt for q in m]), np.float32([kc[q.trainIdx].pt for q in m]), cv2.RANSAC, 3); print("points calés :", int(i.sum())); w = cv2.warpPerspective(c, np.linalg.inv(H), (a.shape[1], a.shape[0]), flags=cv2.INTER_AREA)
lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); G0 = cv2.findHomography(np.float32([[0, 0], [1, 0], [0, 1], [1, 1]]), np.float32([[0, 0], [1, 0], [0, 1], [1, 1]]))[0]
P = {"front": (600, 165, 30), "joue gauche": (470, 345, 24), "joue droite": (700, 330, 24), "menton": (590, 470, 14), "veste gauche": (300, 640, 24), "col": (500, 590, 10)}
for n, (x, y, r) in P.items(): A, C = lab(a[y - r:y + r, x - r:x + r]).mean((0, 1)), lab(w[y - r:y + r, x - r:x + r]).mean((0, 1)); print("%-13s original L %3.0f a %3.0f b %3.0f | fini L %3.0f a %3.0f b %3.0f | écart %+.0f %+.0f %+.0f" % (n, *A, *C, *(C - A)))
cv2.imwrite("out/_peau.png", np.hstack([a[:760, 230:930], w[:760, 230:930]]))
