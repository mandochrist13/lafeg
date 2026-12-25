"""n9b_apercu.py : aperçu du mouvement sans Blender (feuilles, impression, caméra exactes ; lumière simplifiée) → epreuves/n9b/apercu.mp4 et planche. venv/bin/python plans/n9b_apercu.py 1-77 [pas]"""
import sys, os, math, ctypes, numpy as np, cv2, subprocess
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); import n9b_commun as K
B = os.path.join(H_, ".."); D = B + "/lib/n9b"; so = ctypes.CDLL(D + "/apercu.so"); f4 = np.float32; W, H = 960, 402; M = np.load(D + "/maillage.npz"); EP = K.EP
def pc2(p): a = np.fromfile(p, np.uint8); n, = np.frombuffer(a[16:20], "<i4"); t, = np.frombuffer(a[28:32], "<i4"); return np.memmap(p, "<f4", "r", 32, (t, n, 3))
FE, DE = pc2(D + "/feuilles.pc2"), pc2(D + "/page258.pc2"); q, q2, R5, R2 = M["q"], M["q2"], M["R5"], M["R2"]; nq, nr = len(q), len(R5) + 2
def grille(ni, nj, base=0): i, j = np.meshgrid(np.arange(ni - 1), np.arange(nj - 1), indexing="ij"); a = base + i * nj + j; return np.stack([a, a + 1, a + nj + 1, a + nj], -1).reshape(-1, 4)
QF, UV, TX, CO = [], [], [], []; P_ = (.80, .76, .67)
def ajoute(F, uv, t, c): QF.append(F); UV.append(uv if uv is not None else np.zeros((len(F), 4, 2))); TX.append(np.full(len(F), t)); CO.append(np.broadcast_to(np.asarray(c, float), (len(F), 3)))
al = np.random.default_rng(1)
for n_, k in enumerate(range(K.K0, K.NB)):
    b = n_ * nq * nr; ajoute(grille(2, nq, b), None, -1, np.array([.62, .56, .45]) * al.uniform(.6, 1.1)); ga = k >= K.NB - 12; c, l, nc, nl = ((k - K.NB + 12) % 4, (k - K.NB + 12) // 4, 4, 3) if ga else ((k - K.K0) % 13, (k - K.K0) // 13, 13, int(np.ceil((K.NB - 12 - K.K0) / 13)))
    U, V = np.meshgrid(q / K.W, (R5 + K.H / 2) / K.H); G = np.stack([(c + U) / nc, 1 - (l + 1 - V) / nl], -1).reshape(-1, 2); F = grille(nr - 2, nq, 0); ajoute(F + b + 2 * nq, G[F], 0 if ga else 1, P_)
N1 = FE.shape[1]; U, V = np.meshgrid(q2 / K.W, (R2 + K.H / 2) / K.H); G = np.stack([U, V], -1).reshape(-1, 2); F = grille(len(R2), len(q2)); ajoute(F + N1, G[F], 2, P_); N2 = N1 + DE.shape[1]
fx = M["fixes"]; FX = []; b = N2
for i in range(len(fx)): FX += [np.stack([fx[i, j, :, 0], np.full(nq, -K.H / 2), fx[i, j, :, 1]], -1) for j in (0, 1)]; ajoute(grille(2, nq, b), None, -1, np.array([.62, .56, .45]) * al.uniform(.6, 1.1)); b += 2 * nq
hp = fx[-1, 0]; FX += [np.stack([hp[:, 0], np.full(nq, y), hp[:, 1]], -1) for y in (-K.H / 2, K.H / 2)]; ajoute(grille(2, nq, b), None, -1, P_); b += 2 * nq
def carre(x0, x1, y0, y1, z, c):
    global b
    FX.append(np.array([(x0, y0, z), (x1, y0, z), (x0, y1, z), (x1, y1, z)])); QF.append(np.array([[b, b + 1, b + 3, b + 2]])); UV.append(np.zeros((1, 4, 2))); TX.append(np.array([-1])); CO.append(np.array([c])); b += 4
carre(-.28, .244, -.084, .084, -.0003, (.012, .06, .03)); carre(-.34, .33, -.19, .106, -.003, (.16, .07, .03)); FIX = np.concatenate(FX); QF, UV, TX, CO = np.concatenate(QF), np.concatenate(UV), np.concatenate(TX), np.concatenate(CO)
TRI = np.concatenate([QF[:, [0, 1, 2]], QF[:, [0, 2, 3]]]).astype(np.int32); TUV = np.concatenate([UV[:, [0, 1, 2]], UV[:, [0, 2, 3]]]).astype(f4); TT = np.concatenate([TX, TX]).astype(np.int32); TC = np.concatenate([CO, CO]).astype(f4)
TEX = [cv2.imread(D + "/planche_a.png", 0), cv2.imread(D + "/planche_b.png", 0), 255 - cv2.imread(D + "/page258.png", 0)]; TP = (ctypes.c_void_p * 3)(*[t.ctypes.data for t in TEX]); TW = (ctypes.c_int * 3)(*[t.shape[1] for t in TEX]); TH = (ctypes.c_int * 3)(*[t.shape[0] for t in TEX]); LP = np.array([.30, .13, .36])
def cam(f):
    t = (f - 1) / (K.LAST - 1); e = K.smooth(.16 + .84 * t) if t < 1 else 1.; e = (e - K.smooth(.16)) / (1 - K.smooth(.16)); L = lambda a, b: a + (b - a) * e; d, az, el, c, ro = L(.925, .845), math.radians(L(10.5, 8.)), math.radians(L(45., 46.)), np.array([L(.060, .076), L(.012, .013), 0]), math.radians(L(-3.6, -3.)); p = c + d * np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); fw = (c - p) / d; r = np.cross(fw, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, fw); return p, r * math.cos(ro) + u * math.sin(ro), u * math.cos(ro) - r * math.sin(ro), fw
def image(f, ns=6, ob=.5):
    acc = np.zeros((H, W, 3)); p, r, u, fw = cam(f)
    for s in (np.arange(ns) + .5) / ns * ob - ob / 2:
        t = min(max((f + s) * 8, 0), len(FE) - 1.001); i = int(t); w = t - i; A = np.concatenate([FE[i] * (1 - w) + FE[i + 1] * w, DE[i] * (1 - w) + DE[i + 1] * w, FIX]); v = A - p; z = v @ fw; X = (v @ r) / z * 75 / 36 * W + W / 2; Y = H / 2 - (v @ u) / z * 75 / 36 * W; V = np.stack([X, Y, z], -1).astype(f4)
        a, b_, c = A[TRI[:, 0]], A[TRI[:, 1]], A[TRI[:, 2]]; n = np.cross(b_ - a, c - a); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; m = (a + b_ + c) / 3; l = LP - m; dl = np.linalg.norm(l, axis=1, keepdims=True); l /= dl; k = (n * l).sum(1); at = (.40 / dl[:, 0]) ** 2; se = -((m - p) * n).sum(1); Lr = np.stack([at * (np.maximum(k, 0) + .22 * np.maximum(-k, 0)) + .05, at * (np.maximum(-k, 0) + .22 * np.maximum(k, 0)) + .05], -1).astype(f4)
        im, zb = np.zeros((H, W, 3), f4), np.zeros((H, W), f4); im[:] = (.012, .02, .04); C_ = lambda x: np.ascontiguousarray(x).ctypes.data_as(ctypes.c_void_p); se = np.ascontiguousarray(se.astype(f4)); so.trace(C_(V), C_(TRI), len(TRI), C_(TUV), C_(TT), C_(TC), C_(Lr), C_(se), TP, TW, TH, C_(im), C_(zb), W, H); acc += im
    return (np.clip(acc / ns, 0, 1) ** (1 / 2.2) * 255)[..., ::-1].astype(np.uint8)
if __name__ == "__main__":
    a, b0 = map(int, sys.argv[1].split("-")); pas = int(sys.argv[2]) if len(sys.argv) > 2 else 1; g = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H), "-r", str(24 // pas), "-i", "-", "-pix_fmt", "yuv420p", "-crf", "18", B + "/epreuves/n9b/apercu.mp4"], stdin=subprocess.PIPE); L = []
    for f in range(a, b0 + 1, pas): im = image(f); cv2.putText(im, str(f), (8, 24), 0, .8, (80, 200, 255), 2); g.stdin.write(im.tobytes()); L.append(cv2.resize(im, (480, 201), interpolation=cv2.INTER_AREA))
    g.stdin.close(); g.wait(); L += [np.zeros_like(L[0])] * (-len(L) % 4); cv2.imwrite(B + "/epreuves/n9b/apercu.jpg", np.vstack([np.hstack(L[i:i + 4]) for i in range(0, len(L), 4)]))
