"""musique.py : montage de « Epic Vista » (John Bartmann, CC0) sur le film complet. Les sauts tombent sur les temps forts de la musique (mesure = 2,55 s) ; les
grandes articulations du film (T0…T5, en images) sont posées sur ces temps. Sortie : musique.flac, à la durée du film."""
import numpy as np, soundfile as sf, sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; MES = 2.55
F = json.load(open(H + "/montage.json"))["plans"]; deb = {}; t = 0
for n, k in F: deb[n] = t / 24; t += k
for a_, b_ in (("n9b", "n9c"), ("n10", "n10b")): deb.setdefault(a_, deb.get(b_))      # deux plans ont une autre version : même place dans le film
QUEUE = 24 / 24; DUR = t / 24 + QUEUE                                                    # une seconde de plus que les plans : fondu au noir, puis noir (CORRECTIONS n°8)
T0, T1, T2, T4, T5 = deb["p3"], deb["n3"], deb["n7"], deb["n10"], deb["p5"]
A0, D0, E0, G0 = 20.808, 71.807, 102.407, 140.784                                       # attaques mesurées dans le morceau : entrée du thème, percussions, sommet, final calme
#        début film, début source, durée, fondu d'entrée, fondu de sortie (s), queue laissée sous la suite (s)
SEG = [(0.0, A0 - T0, T1, 1.2, .05, .9), (T1, D0, T2 - T1, .004, .05, .5), (T2, E0, T4 - T2, .004, .06, .8), (T4, E0 + 3 * MES, T5 + .08 - T4, .004, .05, .75), (T5 + .08, G0, DUR - T5 - .08, .02, 1.7, 0)]
def monte():
    x, sr = sf.read(H + "/ev.wav"); assert sr == SR; out = np.zeros((int(round(DUR * SR)) + SR * 3, 2)); AV = .022        # on coupe 22 ms avant l'attaque
    for a, s, d, fi, fo, q in SEG:
        i0 = int(max(0, s - AV) * SR); n = int((d + q) * SR); y = x[i0:i0 + n].copy(); y = np.pad(y, ((0, n - len(y)), (0, 0)))
        k = max(1, int(fi * SR)); y[:k] *= np.linspace(0, 1, k)[:, None] ** 1.5
        if q > 0: m = int(q * SR); y[-m:] *= (np.linspace(1, 0, m) ** 3)[:, None]                                       # queue courte, pour ne pas couper une résonance net
        else: m = int(fo * SR); y[-m:] *= (np.linspace(1, 0, m) ** 1.6)[:, None]
        j = int(max(0, a - (AV if a > 0 else 0)) * SR); out[j:j + n] += y
    return out[:int(round(DUR * SR))]
if __name__ == "__main__":
    y = monte(); sf.write(H + "/musique.flac", y, SR, subtype="PCM_24"); print("durée %.3f s ; T0 %.3f T1 %.3f T2 %.3f T4 %.3f T5 %.3f" % (DUR, T0, T1, T2, T4, T5))
    r = lambda a, b: 10 * np.log10((y[int(a * SR):int(b * SR)] ** 2).mean() + 1e-12); t = 0
    for n, k in F: print("  %-4s %6.2f → %6.2f  %6.1f dB" % (n, t / 24, (t + k) / 24, r(t / 24, (t + k) / 24))); t += k
