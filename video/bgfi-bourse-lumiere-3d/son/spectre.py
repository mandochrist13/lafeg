import sys, numpy as np, soundfile as sf, cv2
O = []
for a in sys.argv[2:]:
    p, t0, t1 = a.split(","); t0, t1 = float(t0), float(t1); x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1); x = x[int(t0 * sr):int(t1 * sr)]; n = 1024; hop = max(1, int(len(x) / 1500)); k = np.arange(0, len(x) - n, hop); S = np.abs(np.fft.rfft(x[k[:, None] + np.arange(n)] * np.hanning(n), axis=1))[:, :int(6000 / sr * n)]; d = 20 * np.log10(S + 1e-4); d = np.clip((d + 45) / 75, 0, 1); im = cv2.applyColorMap((cv2.resize(d.T[::-1], (1500, 330)) * 255).astype(np.uint8), cv2.COLORMAP_MAGMA)
    for q in np.arange(np.ceil(t0 * 10) / 10, t1, .1): X = int((q - t0) / (t1 - t0) * 1500); cv2.line(im, (X, 318), (X, 330), (255, 255, 255), 1); cv2.putText(im, "%.1f" % q, (X + 2, 328), 0, .35, (255, 255, 255), 1)
    O.append(im)
cv2.imwrite(sys.argv[1], np.concatenate(O, 0))
