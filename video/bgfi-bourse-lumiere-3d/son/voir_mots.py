"""énergie et silences de la voix autour des coupes possibles (L08 « plus de mille six cents », L09b « plus de cent milliards », « détient désormais dix pour cent »)"""
import numpy as np, soundfile as sf
V = "/home/user/lafeg/video/bgfi-bourse-lumiere/assets/voice/"
def env(n, a, b, pas=.02):
    x, sr = sf.read(V + n + ".wav"); x = x if x.ndim == 1 else x.mean(1); o = []
    for t in np.arange(a, b, pas): s = x[int(t * sr):int((t + pas) * sr)]; o.append(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-6))
    return o
for n, a, b in (("L08", 5.3, 6.5), ("L09b", 3.6, 4.9), ("L09b", 6.4, 8.9)):
    e = env(n, a, b); print(n, a, b); print(" ".join("%.2f:%d" % (a + .02 * i, v) for i, v in enumerate(e)))
