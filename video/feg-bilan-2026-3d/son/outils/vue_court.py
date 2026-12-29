"""vue_court.py <sortie.jpg> <fichier@début@durée> ... : forme d'onde et spectrogramme fin de passages très courts"""
import sys, subprocess
import numpy as np, cv2
from scipy import signal
T = []
for a in sys.argv[2:]:
    p, s, d = a.rsplit("@", 2); s, d = float(s), float(d); r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(s), "-t", str(d), "-i", p, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).astype(float); W = 740; n = 256 if d < 1.5 else 1024
    x = np.concatenate([x, np.zeros(max(0, 2 * n - len(x)))]); f, t, S = signal.stft(x, 48000, nperseg=n, noverlap=n - max(1, min(n // 4, len(x) // W)), nfft=max(n, 1024), boundary=None); S = 20 * np.log10(abs(S) + 1e-9); m = np.percentile(S, 99.8); G = np.clip((S - m + 70) / 70, 0, 1); y = np.geomspace(100, 18000, 200)[::-1]; J = np.clip(np.searchsorted(f, y), 0, len(f) - 1); I = np.linspace(0, S.shape[1] - 1, W).astype(int); G = cv2.applyColorMap((G[J][:, I] * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    for q in (200, 500, 1000, 2000, 5000, 10000): j = int(np.argmin(abs(y - q))); cv2.putText(G, str(q), (2, j), 0, .3, (140, 255, 170), 1)
    w = np.zeros((90, W, 3), np.uint8); c = abs(x).max() + 1e-9; b = np.linspace(0, len(x), W + 1).astype(int)
    for i in range(W): v = x[b[i]:max(b[i] + 1, b[i + 1])]; cv2.line(w, (i, 45 - int(v.max() / c * 42)), (i, 45 - int(v.min() / c * 42)), (160, 220, 120), 1)
    for k in range(1, 10): X = int(k * W / 10); G[::3, X] = (110, 110, 110); cv2.putText(w, "%.3f" % (s + k * d / 10), (X + 2, 88), 0, .3, (220, 220, 220), 1)
    cv2.putText(w, "/".join(p.split("/")[-2:])[-60:] + " crete %.0f" % (20 * np.log10(c)), (3, 10), 0, .35, (255, 255, 255), 1); T.append(np.concatenate([w, G, np.zeros((6, W, 3), np.uint8)]))
if len(T) % 2: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[1], np.concatenate([np.concatenate([T[i], np.zeros((T[i].shape[0], 10, 3), np.uint8), T[i + 1]], 1) for i in range(0, len(T), 2)]), [1, 84])
