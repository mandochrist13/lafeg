"""groupes.py fichier [début fin] [coupe-bas] [écart s] [seuil dB] : découpe un enregistrement de bruitage en gestes séparés par du calme ; pour chacun : début, durée, nombre de chocs, crête, silence autour, couleur"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
f = sys.argv[1]; a = float(sys.argv[2]) if len(sys.argv) > 2 else 0; b = float(sys.argv[3]) if len(sys.argv) > 3 else None; lo = float(sys.argv[4]) if len(sys.argv) > 4 else 120; ec = float(sys.argv[5]) if len(sys.argv) > 5 else .25; s = float(sys.argv[6]) if len(sys.argv) > 6 else 16
x = filt(lis(f, a, b), lo, None, 2); e = env(x, 4)[::48]; fond = np.percentile(e, 12); on = np.where(e > fond + s)[0]; G = np.split(on, np.where(np.diff(on) > ec * 1000)[0] + 1) if len(on) else []
print("%s : fond %.0f dB" % ("/".join(f.split("/")[-2:]), fond))
for g in G:
    i, j = int(g[0]), int(g[-1]); q = e[i:j + 1]; m = q.max(); k = [t for t in range(2, len(q) - 2) if q[t] == q[max(0, t - 18):t + 18].max() and q[t] > m - 22 and q[t] > q[max(0, t - 40):t + 1].min() + 6]
    w = x[i * 48:(j + 1) * 48].mean(1); F = np.abs(np.fft.rfft(w)) ** 2; fr = np.fft.rfftfreq(len(w), 1 / SR); c = (F * fr).sum() / F.sum()
    print("  %7.2f  %5.2f s  %2d chocs  crête %5.1f  centre %5.0f Hz  <400:%2.0f%%  >4k:%2.0f%%   instants %s" % (a + i / 1000, (j - i) / 1000, len(k), m, c, 100 * F[fr < 400].sum() / F.sum(), 100 * F[fr > 4000].sum() / F.sum(), " ".join("+%.2f(%d)" % (t / 1000, q[t] - m) for t in k[:9])))
