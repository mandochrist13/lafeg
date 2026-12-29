"""fond_flou.py <plan> <cle1> <cle2> <x0,y0,x1,y1> <plume> <dossier> : refait, sans 3D, un morceau de FOND FLOU entre deux images calculées (mouvement estimé en basse définition, donc doux), pour effacer une déchirure de recomposition."""
import sys, os, cv2, numpy as np
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/fini"
P, A, C, Z, PL, O = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), [int(v) for v in sys.argv[4].split(",")], int(sys.argv[5]), sys.argv[6]; os.makedirs(O, exist_ok=True); cv2.setNumThreads(1)
rd = lambda i: cv2.imread("%s/%s/fini_%04d.png" % (B, P, i)).astype(np.float32); a, c = rd(A), rd(C); x0, y0, x1, y1 = Z; M = 120                                      # marge de calcul
X0, X1, Y0, Y1 = max(0, x0 - PL), min(1920, x1 + M), 138, min(942, y1 + M); ka, kc = a[Y0:Y1, X0:X1], c[Y0:Y1, X0:X1]; s = 6; pet = lambda q: cv2.resize(cv2.GaussianBlur(q, (0, 0), 5), None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA)
g = [cv2.cvtColor(np.clip(pet(q) * 1.6, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for q in (ka, kc)]; H, W = ka.shape[:2]
fl = lambda p, q: cv2.resize(cv2.GaussianBlur(cv2.calcOpticalFlowFarneback(p, q, None, .5, 4, 21, 8, 7, 1.5, cv2.OPTFLOW_FARNEBACK_GAUSSIAN), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC) * s
f, b = fl(g[0], g[1]), fl(g[1], g[0]); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
m = np.zeros((1080, 1920), np.float32); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(m, (0, 0), PL / 3.); m[:138] = 0; print("mouvement moyen", f[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0].reshape(-1, 2).mean(0).round(1), b[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0].reshape(-1, 2).mean(0).round(1))
for i in range(A + 1, C):
    t = (i - A) / (C - A); u = cv2.remap(ka, X - t * f[..., 0], Y - t * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); v = cv2.remap(kc, X - (1 - t) * b[..., 0], Y - (1 - t) * b[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    n = rd(i); r = n.copy(); w = m[Y0:Y1, X0:X1, None]; q = u * (1 - t) + v * t; q += (np.random.default_rng(i).normal(0, 1, q.shape[:2])[..., None] * 1.1); r[Y0:Y1, X0:X1] = n[Y0:Y1, X0:X1] * (1 - w) + q * w; cv2.imwrite("%s/fini_%04d.png" % (O, i), np.clip(r + .5, 0, 255).astype(np.uint8))
