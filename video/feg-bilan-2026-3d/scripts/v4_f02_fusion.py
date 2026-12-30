"""f02_fusion.py : pose la nouvelle fenêtre (final/f02_fenetre : les voisins sans chapeau) dans les copies légères de f02_nuit (final/f02_nuit_c). Relançable : la fenêtre est toujours remplacée par le même calcul."""
import sys, os, glob, json, numpy as np
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d"; sys.path[:0] = [B + "/tools", B + "/plans"]
from finish import read_exr, load_cam
from f02_fenetre import pose
C, N = B + "/final/f02_nuit_c", B + "/final/f02_fenetre"; ca, cb = (json.load(open(q)) for q in (B + "/final/f02_nuit/cams.json", N + "/cams.json")); k, n = (int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "0/1").split("/"))
for i, p in enumerate(sorted(glob.glob(C + "/[0-9]*.npz"))):
    if i % n != k: continue
    f = int(os.path.basename(p)[:4]); q = "%s/%04d.exr" % (N, f); assert os.path.exists(q), q; assert np.abs(np.array(ca[str(f)]["matrix"]) - np.array(cb[str(f)]["matrix"])).max() < 1e-5, f
    Z = dict(np.load(p)); Z2 = pose(Z, read_exr(q), load_cam(B + "/final/f02_nuit/cams.json", f)); np.savez_compressed(p + ".tmp.npz", **Z2); os.replace(p + ".tmp.npz", p); print("fenêtre posée", f, "%.4f" % float(np.abs(Z2["rgb"].astype(np.float32) - Z["rgb"].astype(np.float32)).mean()), flush=True)
print("TERMINE")
