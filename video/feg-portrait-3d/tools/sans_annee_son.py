"""sans_annee_son.py : dans la voix et les deux mixages, « Né en mille neuf cent cinquante-neuf, » devient « Il y a quelques années, » (N13), à la même place.
Les sons d'origine du mixage ne sont pas dans le dépôt : la pièce ajoutée à la voix (gain et réverbération) est mesurée entre C04 et la piste de voix, puis appliquée à N13. Seule la voix change :
la différence est ajoutée aux deux mixages. À lancer une seule fois sur les pistes d'avant le changement (historique git) ; s'arrête si c'est déjà fait."""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/son-complet/"; SR = 48000; POSE, POSE2, A, Z = 21.30, 21.33, 21.22, 23.07
PH = json.load(open(D + "phrases.json")); any(p["fichier"] == "C04.wav" for p in PH) or sys.exit("déjà fait")
st, _ = sf.read(D + "pistes/voix.flac"); c4 = sf.read(D + "voix/C04.wav")[0]; n = sf.read(D + "voix/N13.wav")[0]
AV = 4096
def piece(x, y, n_=int(.5 * SR), eps=1e-6):
    """réponse (gain, filtres et réverbération) qui fait passer de x à y ; elle commence AV échantillons plus tôt, car les filtres du mixage sont à phase nulle"""
    N = 1 << 18; y = np.r_[y, np.zeros(len(x))][:max(len(x), len(y))]; k = min(len(x), len(y)); g = (x[:k] @ y[:k]) / (x[:k] @ x[:k]); r = y.copy(); r[:k] -= g * x[:k]
    X, Y = np.fft.rfft(x, N), np.fft.rfft(r, N); P = np.abs(X) ** 2; h = np.fft.irfft(Y * np.conj(X) / (P + eps * P.max()), N); h = np.r_[h[-AV:] * np.linspace(0, 1, AV) ** .3, h[:n_] * np.r_[np.ones(n_ // 2), np.linspace(1, 0, n_ - n_ // 2)]]; h[AV] += g; return h
i = int(round(POSE * SR)); seg = st[i:int(Z * SR)]; H = [piece(c4, seg[:, c]) for c in (0, 1)]
val = np.stack([fftconvolve(c4, h)[AV:AV + len(seg)] for h in H], 1); print("C04 refait par le calcul : reste %.1f dB" % (20 * np.log10(np.std(val - seg) / np.std(seg)))); assert np.std(val - seg) < .08 * np.std(seg)
niv = lambda s: (lambda e: np.median(e[e > e.max() - 18]))(10 * np.log10((s[:len(s) // 2400 * 2400].reshape(-1, 2400) ** 2).mean(1) + 1e-10))
m = int(.003 * SR); n[:m] *= np.linspace(0, 1, m); m = int(.03 * SR); n[-m:] *= np.linspace(1, 0, m); g = 10 ** ((niv(c4) - niv(n)) / 20); y = np.stack([fftconvolve(n * g, h)[AV:] for h in H], 1)
a, z = int(A * SR), int(Z * SR); neuf = st.copy(); m = int(.02 * SR); w = np.zeros(z - a); w[-m:] = np.linspace(0, 1, m); w[:m] = np.linspace(1, 0, m); neuf[a:z] *= w[:, None]; j = int(round(POSE2 * SR)); k = min(len(y), z - j); fo = np.ones(k); fo[-m:] = np.linspace(1, 0, m) if k == z - j else 1; neuf[j:j + k] += y[:k] * fo[:, None]
dif = neuf - st; print("gain %.1f dB ; la voix change de %.2f à %.2f s" % (20 * np.log10(g), *(np.nonzero(np.abs(dif).max(1) > 1e-5)[0][[0, -1]] / SR)))
for f in ("pistes/voix.flac", "pistes/mixage.flac", "variante/mixage.flac"): x, _ = sf.read(D + f); x = x + dif; print("%-22s crête %.2f dBFS" % (f, 20 * np.log10(np.abs(x).max())), " dans le passage %.2f" % (20 * np.log10(np.abs(x[a:z]).max()))); sf.write(D + f, x, SR, subtype="PCM_24")
v = np.nonzero(np.sqrt(np.convolve((n * g) ** 2, np.ones(480) / 480, "same")) > 10 ** (-38 / 20))[0]; e = dict(plan="n2", debut=round(POSE2 + v[0] / SR, 3), fin=round(POSE2 + v[-1] / SR, 3), pose=POSE2, fichier="N13.wav", coupe=[0.0, 1.2], gain=round(20 * np.log10(g), 2), texte="Il y a quelques années,"); print(e)
for f in ("phrases.json", "variante/phrases.json"):
    if os.path.exists(D + f): P = json.load(open(D + f)); json.dump([e if p["fichier"] == "C04.wav" else p for p in P], open(D + f, "w"), ensure_ascii=False, indent=1)
for f in ("soustitres.ass", "soustitres.srt", "variante/soustitres.ass", "variante/soustitres.srt"): s = open(D + f, encoding="utf8").read(); assert s.count("Né en 1959,") == 1; open(D + f, "w", encoding="utf8").write(s.replace("Né en 1959,", "Il y a quelques années,"))
