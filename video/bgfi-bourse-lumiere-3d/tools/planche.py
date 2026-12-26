"""planche.py <sortie.jpg> <colonnes> <largeur d'une case> <images…> : images 1920x1080 → bande utile 1920x804, assemblées."""
import sys, cv2, numpy as np
o, c, w, F = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; h = int(round(w * 804 / 1920)); O = []
for p in F:
    a = cv2.imread(p); a = np.zeros((1080, 1920, 3), np.uint8) if a is None else a; a = a[138:942] if a.shape[0] == 1080 else a; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); O.append(a)
while len(O) % c: O.append(np.zeros((h, w, 3), np.uint8))
cv2.imwrite(o, np.concatenate([np.concatenate(O[i:i + c], 1) for i in range(0, len(O), c)], 0), [1, 88])
