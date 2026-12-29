"""coups.py fichier [début fin] [coupe-bas] [seuil dB au-dessus du fond] : liste les chocs isolés d'un enregistrement : instant, crête, durée jusqu'à -20 dB, silence avant/après, couleur (centre du spectre, part < 400 Hz)"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
f = sys.argv[1]; a, b = (float(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, None); lo = float(sys.argv[4]) if len(sys.argv) > 4 else 120; s = float(sys.argv[5]) if len(sys.argv) > 5 else 18
x = filt(lis(f, a, b), lo, None, 2); e = env(x, 4)[::48]; fond = np.percentile(e, 15); n = len(e); out = []; i = 5
while i < n - 5:
    if e[i] > fond + s and e[i] == e[max(0, i - 25):i + 25].max():
        j = i
        while j < n - 1 and e[j] > e[i] - 12: j += 1
        h = i
        while h > 0 and e[h] > e[i] - 12: h -= 1
        av = e[max(0, h - 120):h].max() if h > 5 else 0; ap = e[j:j + 150].max() if j < n - 5 else 0
        q = x[max(0, h * 48 - 48):j * 48 + 48].mean(1); F = np.abs(np.fft.rfft(q * np.hanning(len(q)), 1 << 15)) ** 2; fr = np.fft.rfftfreq(1 << 15, 1 / SR); out.append((a + i / 1000, e[i], (i - h), (j - i), e[i] - av, e[i] - ap, (F * fr).sum() / F.sum(), 100 * F[fr < 400].sum() / F.sum())); i = j
    i += 1
print("%s : fond %.0f dB, %d chocs" % ("/".join(f.split("/")[-2:]), fond, len(out)))
for o in out: print("  %7.3f s  %5.1f dB  montée %3d ms  chute %4d ms  isolé avant %3.0f après %3.0f dB  centre %5.0f Hz  grave %2.0f%%" % o)
