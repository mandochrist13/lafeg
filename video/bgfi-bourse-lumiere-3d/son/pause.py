"""pause.py : L03_pause.wav = la phrase L03 avec une pause allongée de 0,35 s avant l'énumération (« des usines, des routes, des logements »).
À l'image, l'usine s'allume à 17,42 s ; dans la prise, « des usines » finissait à 16,86 s et l'usine s'éclairait sur « des routes ». Aucun mot n'est touché : on ajoute du silence de la même prise (son souffle), au milieu du silence."""
import os, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; x, sr = sf.read("/home/user/lafeg/video/bgfi-bourse-lumiere/assets/voice/L03.wav", dtype="float64"); assert sr == SR; x = x if x.ndim == 1 else x[:, 0]
db = lambda s: 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9); i, n, q = int(3.30 * SR), int(.35 * SR), int(.030 * SR); pas = int(.01 * SR)
fort = lambda j: max(db(x[k:k + pas]) for k in range(j, j + n, pas)); j = min(range(int(4.6 * SR), int(5.8 * SR), pas), key=fort); s = x[j:j + n]; print("souffle pris à %.2f s, au plus %.0f dB (10 ms)" % (j / SR, fort(j))); assert fort(j) < -54
r = np.sin(np.linspace(0, np.pi / 2, q)); m = s.copy(); m[:q] = m[:q] * r + x[i:i + q] * r[::-1]; m[-q:] = m[-q:] * r[::-1] + x[i - q:i] * r                # fondus croisés de 30 ms : la suite du silence d'avant, puis le début du silence d'après
y = np.concatenate([x[:i], m, x[i:]]); sf.write(H + "/L03_pause.wav", y, SR, subtype="PCM_24"); d = np.abs(np.diff(y[i - SR // 10:i + n + SR // 10])).max()
print("%.3f s → %.3f s ; plus grand saut d'un échantillon à l'autre autour de la pause : %.0f dB ; niveau dans la pause %.0f dB" % (len(x) / SR, len(y) / SR, 20 * np.log10(d + 1e-9), db(m)))
