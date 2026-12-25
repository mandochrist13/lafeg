"""aperçu : plans/n10b_bande.py <sortie.jpg> <x0> <y0> <l> <h> <zoom> <colonnes> <image finie…> (coordonnées dans l'image 1600x670)"""
import sys, cv2, numpy as np
o = sys.argv[1]; x, y, l, h, z, c = map(int, sys.argv[2:8]); L = []
for p in sys.argv[8:]:
    a = cv2.resize(cv2.imread(p)[138:942], (1600, 670), interpolation=cv2.INTER_AREA)[y:y+h, x:x+l]; a = cv2.resize(a, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); cv2.putText(a, p[-8:-4], (8, 24), 0, .7, (255, 255, 255), 2); L.append(a)
while len(L) % c: L.append(L[-1]*0)
cv2.imwrite(o, np.vstack([np.hstack(L[i:i+c]) for i in range(0, len(L), c)]), [1, 92])
