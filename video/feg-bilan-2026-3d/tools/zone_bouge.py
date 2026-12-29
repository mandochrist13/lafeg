"""zone_bouge.py <plan> <a-b> [seuil .06] [sortie.jpg] : mesure, sur l'essai de mouvement (epreuves/<plan>_mvt), la zone que la recomposition ne sait pas rendre (objet qui tourne ou tombe, son ombre, son reflet) :
pour chaque image vraie t entre deux autres images vraies u et v, écart entre la vraie et la recomposée. Écrit epreuves/<plan>_mvt/zones.json {image: [x0, y0, x1, y1] en parts du cadre, ou null} et une planche."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, cv2, glob
from finish import read_exr, load_cam
from milieu_flou import milieu
P = sys.argv[1]; A, Z = (int(q) for q in sys.argv[2].split("-")); SEUIL = float(sys.argv[3]) if len(sys.argv) > 3 else .06; OUT = sys.argv[4] if len(sys.argv) > 4 else "/tmp/claude-0/s/484716051818/scratchpad/feg26/_zones.jpg"
D = "%s/../epreuves/%s_mvt/" % (H, P); S = sorted(int(os.path.basename(q)[:4]) for q in glob.glob(D + "[0-9]*.exr")); aff = lambda x, e: np.clip(x * e / (1 + x * e), 0, 1) ** .4545
E, C = {}, {}; SERIE, k_, t_ = {}, 0, None
for q in sorted(S, key=lambda q: os.path.getmtime(D + "%04d.exr" % q)):
    m_ = os.path.getmtime(D + "%04d.exr" % q); k_ += t_ is not None and m_ - t_ > 420; SERIE[q] = k_; t_ = m_
def lit(q):
    if q not in E:
        for k in list(E):
            if k < q - 24: E.pop(k)
        E[q] = read_exr(D + "%04d.exr" % q); C[q] = load_cam(D + "cams.json", q)
    return E[q]
B, V_ = {}, []
for t in [q for q in S if A <= q <= Z]:
    a, b = [q for q in S if q <= t - 2 and SERIE[q] == SERIE[t] and t - q <= 9], [q for q in S if q >= t + 2 and SERIE[q] == SERIE[t] and q - t <= 9]          # même série de calcul : la lumière ou le décor ont pu changer entre deux séries
    if not a or not b: continue
    u, v = a[-1], b[0]; X, Y, T = lit(u), lit(v), lit(t); R = milieu(X, C[u], Y, C[v], C[t], (t - u) / (v - u))["rgb"]; e = min(6, .8 / max(np.median(T["rgb"].mean(-1)), .02)); d = np.abs(aff(R, e) - aff(T["rgb"], e)).max(-1).astype(np.float32); d = cv2.GaussianBlur(d, (0, 0), 1.3)
    m = (d > SEUIL).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n, L, st, _ = cv2.connectedComponentsWithStats(m); h, w = d.shape; g = [st[i] for i in range(1, n) if st[i][4] > 40 * (w / 640) ** 2]
    z = [min(s[0] for s in g) / w, min(s[1] for s in g) / h, max(s[0] + s[2] for s in g) / w, max(s[1] + s[3] for s in g) / h] if g else None; B[t] = z and [round(float(q), 3) for q in z]
    print("%s %d (entre %d et %d) : %s, %d taches, %.1f dB" % (P, t, u, v, "rien ne bouge mal" if z is None else "%.2f,%.2f,%.2f,%.2f = %.0f %%" % (*z, 100 * (z[2] - z[0]) * (z[3] - z[1])), len(g), 10 * np.log10(1 / np.mean((aff(R, e) - aff(T["rgb"], e)) ** 2))), flush=True)
    I = (aff(T["rgb"], e) * 255).astype(np.uint8)[..., ::-1].copy(); I[m > 0] = (I[m > 0] * .5 + np.array([60, 60, 255]) * .5).astype(np.uint8)
    if z: cv2.rectangle(I, (int(z[0] * w), int(z[1] * h)), (int(z[2] * w), int(z[3] * h)), (0, 255, 255), 1)
    cv2.putText(I, "%d" % t, (6, 18), 0, .55, (0, 220, 255), 2); V_.append(cv2.resize(I, (480, int(480 * h / w))))
json.dump(B, open(D + "zones.json", "w"))
if V_:
    while len(V_) % 4: V_.append(np.zeros_like(V_[0]))
    cv2.imwrite(OUT, np.vstack([np.hstack(V_[i:i + 4]) for i in range(0, len(V_), 4)]), [1, 88])
