"""« le public détient désormais PLUS DE dix pour cent du capital » : les deux mots « plus de » viennent de la même voix (phrase L08, « plus de mille six cents milliards »). Écrit L09b_plus.wav."""
import numpy as np, soundfile as sf, os
V = "/home/user/lafeg/video/bgfi-bourse-lumiere/assets/voice/"; H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
def lire(n): x, sr = sf.read(V + n + ".wav"); assert sr == SR; return x if x.ndim == 1 else x.mean(1)
def bords(s, a, b): s = s.copy(); i, j = int(a * SR), int(b * SR); s[:i] *= np.sin(np.linspace(0, np.pi / 2, i)) ** 2; s[-j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2; return s
c = lambda x, a, b=None: x[int(a * SR):None if b is None else int(b * SR)]
A, P = lire("L09b"), lire("L08"); rms = lambda s: np.sqrt((s ** 2).mean()); g = rms(c(A, 7.30, 7.55)) / rms(c(P, 5.74, 5.94)); g = float(np.clip(g, .7, 1.2)); print("gain", round(g, 3))
fond = c(A, 7.575, 7.61); fond = np.r_[fond, fond[::-1]][:int(.034 * SR)]                      # le vrai fond de la prise, pas un silence numérique
y = np.concatenate([bords(c(A, 0, 7.572), .002, .010), bords(fond, .002, .002), bords(c(P, 5.690, 5.950), .002, .010) * g, bords(c(A, 7.632), .006, .02)]); sf.write(H + "/L09b_plus.wav", y, SR, subtype="PCM_24"); print("durée", len(A) / SR, "→", len(y) / SR, "décalage de « dix »", round((len(y) - len(A)) / SR, 3))
