import numpy as np, soundfile as sf, sys
V = "/home/user/lafeg/video/bgfi-bourse-lumiere/assets/voice/"
def f0(n, a, b, pas=.01, x=None, sr=48000):
    if x is None: x, sr = sf.read(V + n + ".wav"); x = x if x.ndim == 1 else x.mean(1)
    for t in np.arange(a, b, pas):
        s = x[int((t - .02) * sr):int((t + .02) * sr)] * np.hanning(int(.04 * sr) if int((t + .02) * sr) - int((t - .02) * sr) == int(.04 * sr) else int((t + .02) * sr) - int((t - .02) * sr)); r = np.correlate(s, s, "full")[len(s) - 1:]; r = r / (r[0] + 1e-12); l0, l1 = int(sr / 260), int(sr / 65); k = l0 + int(np.argmax(r[l0:l1])); S = np.abs(np.fft.rfft(s)); f = np.fft.rfftfreq(len(s), 1 / sr); c = (S * f).sum() / S.sum(); print("%.2f:%s%d/%d" % (t, "" if r[k] > .45 else "~", sr / k if r[k] > .3 else 0, c), end=" ")
    print()
if __name__ == "__main__":
    for n, a, b in (("L08", 5.68, 6.24), ("L09b", 4.08, 4.62), ("L09b", 7.04, 7.60), ("L09b", 7.62, 8.10)): print(n); f0(n, a, b)
