"""net_suite.py <plan> <a-b> [dossier de remplaçantes] : netteté horizontale image par image, pour voir si elle bat"""
import sys, os, cv2, numpy as np
p = sys.argv[1]; a, b = map(int, sys.argv[2].split("-")); alt = sys.argv[3] if len(sys.argv) > 3 else None; R = []
for f in range(a, b + 1):
    q = "/tmp/claude-0/s/484716051818/scratchpad/b3d/fini/%s/fini_%04d.png" % (p, f); r = alt and "%s/fini_%04d.png" % (alt, f)
    g = lambda s: float(np.abs(np.diff(cv2.GaussianBlur(cv2.imread(s, 0)[150:930].astype(np.float32), (0, 0), 1.), axis=1)).mean())
    R.append("%d:%.2f%s" % (f, g(q), "→%.2f" % g(r) if r and os.path.exists(r) else ""))
print(p, " ".join(R))
