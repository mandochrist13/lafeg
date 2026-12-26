import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
x, SR = sf.read("pot.wav", dtype="float64"); y = x.mean(1)
for nom, lo, hi in (("grave <120", 25, 120), ("medium", 200, 2000), ("aigu", 3000, 9000)):
    z = sosfiltfilt(butter(3, [lo, hi], "bandpass", fs=SR, output="sos"), y); n = 480; e = np.sqrt(np.convolve(z ** 2, np.ones(1920) / 1920, "same")[::n]); L = np.log(e + 1e-4); d = np.maximum(L[3:] - L[:-3], 0); t = (np.arange(len(d)) + 1.5) * n / SR
    for a, b in ((0, 60), (66, 130), (157, 232)):
        s = (t >= a) & (t < b); p = np.array([d[s][np.abs((t[s] - q + 1.5) % 3 - 1.5) < .02].mean() for q in np.arange(0, 3, .03)]); o = np.argsort(-p)[:6]; print("%-10s %3d-%3d s : pics de phase %s" % (nom, a, b, [(round(float(i * .03), 2), round(float(p[i] / p.mean()), 1)) for i in o]))
