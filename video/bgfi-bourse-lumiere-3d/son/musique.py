"""musique.py : montage de « Passage Of Time » (Scott Buckley, CC BY 4.0) sur le film. Le morceau est à 80 battements par minute : une mesure = 3 s = un éclat fort du phare.
Chaque mesure du film (1,8 + 3k s) reçoit une mesure entière du morceau ; les raccords tombent sur les premiers temps. Sortie : musique.flac (94 s)."""
import sys, os, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; G = 1.48; F0 = 1.80; DUR = 94.0
f = lambda k: F0 + 3 * k; m = lambda j: G + 3 * j
#      début film, début morceau
SEG = [(0.0, G - F0), (f(7), m(19)), (f(10), m(22)), (f(24), m(64)), (90.9, None)]       # mystère ; montée ; le phare (thème) ; la même fenêtre à l'aube (sommet) ; la résonance
def reverb(n, t60, seed=5):
    r = np.random.default_rng(seed); t = np.arange(n) / SR; b = r.normal(size=(n, 2)) * np.exp(-6.9 * t / t60)[:, None]
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, 3800, "lowpass", fs=SR, output="sos"), sosfilt(butter(2, 90, "highpass", fs=SR, output="sos"), b, axis=0), axis=0)
def monte():
    from scipy.signal import fftconvolve
    x, sr = sf.read(H + "/pot.wav", dtype="float64"); assert sr == SR; n = int(DUR * SR); out = np.zeros((n + SR * 8, 2)); AV = .030
    for i, (a, s) in enumerate(SEG[:-1]):
        z = SEG[i + 1][0]; q = .06 if i < 3 else .35; i0 = int(round((s - (AV if a else 0)) * SR)); L = int(round((z - a + (0 if a else 0) + q) * SR)); y = np.zeros((L, 2)); d = max(0, -i0); y[d:] = x[i0 + d:i0 + L]; r = int(.03 * SR)
        if a: y[:r] *= np.sin(np.linspace(0, np.pi / 2, r))[:, None]
        r = int((q + AV) * SR) if i < 3 else int(q * SR); y[-r:] *= np.cos(np.linspace(0, np.pi / 2, r))[:, None]; j = int(round((a - (AV if a else 0)) * SR)); out[j:j + L] += y
    # résonance de l'accord final : la salle continue de sonner après la coupe
    e = SEG[-1][0]; j = int(e * SR); src = out[j - int(1.6 * SR):j + int(.35 * SR)].copy(); src[:int(.8 * SR)] *= np.linspace(0, 1, int(.8 * SR))[:, None]; ir = reverb(int(5 * SR), 4.2); w = np.stack([fftconvolve(src[:, c], ir[:, c]) for c in (0, 1)], 1); w *= .75 * np.sqrt((out[j - SR:j] ** 2).mean()) / np.sqrt((w[int(1.7 * SR):int(2.2 * SR)] ** 2).mean()); k = j - int(1.6 * SR); fi = int(1.5 * SR); w[:fi] *= np.linspace(0, 1, fi)[:, None] ** 2; out[k:k + len(w)] += w[:len(out) - k]
    out = out[:n]; r = int(1.1 * SR); out[-r:] *= (np.cos(np.linspace(0, np.pi / 2, r)) ** 1.5)[:, None]; r = int(.35 * SR); out[:r] *= np.linspace(0, 1, r)[:, None]; return out
if __name__ == "__main__":
    y = monte(); y *= .89 / np.abs(y).max(); sf.write(H + "/musique.flac", y, SR, subtype="PCM_24"); sys.path.insert(0, H + "/../plans"); import bf_commun as K
    db = lambda a, b: 10 * np.log10((y[int(a * SR):int(b * SR)] ** 2).mean() + 1e-12)
    for p, (a, d) in K.PLANS.items(): print("  %-4s %6.2f → %6.2f  %6.1f dB" % (p, a, a + d, db(a, a + d)))
    d = np.abs(np.diff(y, axis=0)).max(1); print("clics aux raccords :", [(round(a, 2), round(float(d[int((a - .1) * SR):int((a + .1) * SR)].max() / np.percentile(d[int((a - 1) * SR):int((a + 1) * SR)], 99.9)), 2)) for a, _ in SEG[1:]])
