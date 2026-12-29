"""pl.py <plan> <images 1,20,40|tout> [colonnes 2] [largeur 800] : planche des images finies (zone utile) → feg26/_pl.jpg"""
import sys, cv2, numpy as np, glob, os
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/epreuves/"; p = sys.argv[1]; F = sorted(glob.glob(B + p + "/fini_*.png")) if sys.argv[2] == "tout" else [B + p + "/fini_%04d.png" % int(i) for i in sys.argv[2].split(",")]
c = int(sys.argv[3]) if len(sys.argv) > 3 else 2; w = int(sys.argv[4]) if len(sys.argv) > 4 else 800; R = []
for f in F:
    im = cv2.imread(f); im = im[138:942] if im.shape[0] == 1080 else im; im = cv2.resize(im, (w, int(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(im, os.path.basename(f)[5:9], (8, 22), 0, .6, (0, 200, 255), 2); R.append(im)
while len(R) % c: R.append(np.zeros_like(R[0]))
cv2.imwrite("/tmp/claude-0/s/484716051818/scratchpad/feg26/_pl.jpg", np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)]), [1, 85])
