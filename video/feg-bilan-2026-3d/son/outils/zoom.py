"""zoom.py : grand spectrogramme d'un passage. python -I zoom.py <son> <début> <durée> <sortie.jpg> [f_bas f_haut] [log|lin]"""
import sys, subprocess
import numpy as np, cv2
from scipy import signal
p, a, d, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
lo, hi = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (60, 16000); log = (sys.argv[7] if len(sys.argv) > 7 else "log") == "log"
r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a), "-t", str(d), "-i", p, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(r, np.float32).astype(np.float64); W, H = 1500, 620; n = 4096 if d > 4 else 1024; pas = max(1, int(len(x) / W))
f, t, S = signal.stft(x, 48000, nperseg=n, noverlap=n - min(pas, n // 2), boundary=None); S = 20 * np.log10(np.abs(S) + 1e-9)
F = np.geomspace(lo, hi, H) if log else np.linspace(lo, hi, H); T = np.linspace(0, t[-1], W); i = np.clip(np.interp(F, f, np.arange(len(f))), 0, len(f) - 1).round().astype(int); j = np.clip(np.interp(T, t, np.arange(len(t))), 0, len(t) - 1).round().astype(int)
M = S[i][:, j][::-1]; m1 = np.percentile(M, 99.7); im = np.clip((M - (m1 - 70)) / 70, 0, 1); im = cv2.applyColorMap((im * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
for k in range(0, 21):
    X = int(k * W / 20); cv2.line(im, (X, 0), (X, H), (70, 70, 70), 1); cv2.putText(im, "%.2f" % (a + k * d / 20), (X + 2, H - 5), 0, .38, (255, 255, 255), 1)
for q in (100, 200, 500, 1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 10000, 12000, 15000):
    if lo < q < hi: Y = int(np.interp(q, F, np.arange(H))); cv2.putText(im, str(q), (2, H - Y), 0, .4, (120, 255, 160), 1); cv2.line(im, (0, H - Y), (12, H - Y), (120, 255, 160), 1)
e = np.abs(x); c = np.array([e[int(k * len(e) / W):int((k + 1) * len(e) / W) + 1].max() for k in range(W)]); c = c / (c.max() + 1e-9); o = np.zeros((110, W, 3), np.uint8)
for k in range(W): cv2.line(o, (k, 55 - int(c[k] * 53)), (k, 55 + int(c[k] * 53)), (160, 220, 120), 1)
cv2.imwrite(out, np.concatenate([o, im]), [1, 82]); print(out, "crête %.1f dB" % (20 * np.log10(e.max() + 1e-9)))
