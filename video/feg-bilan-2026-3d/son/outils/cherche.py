"""cherche.py étiquettes durée pas fichier[@début@fin]… : promène une fenêtre courte dans des enregistrements ; chaque morceau est posé trois fois dans une pièce calme puis jugé par l'étiqueteur ; donne les meilleurs instants pour chaque étiquette (à lancer avec le python de audio-tools2)"""
import sys, numpy as np; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/audio-tools2")
from tag import dec, tags
L = sys.argv[1].split(","); d = float(sys.argv[2]); pas = float(sys.argv[3]); g = np.random.default_rng(3); n = 16000; q0 = np.cumsum(g.standard_normal(4 * n)); q0 = q0 - np.convolve(q0, np.ones(400) / 400, "same"); q0 = q0 / np.sqrt((q0 ** 2).mean()) * 10 ** (-66 / 20)
for a in sys.argv[4:]:
    p, *r = a.split("@"); s = float(r[0]) if r else 0.; x = dec(p, s, float(r[1]) - s if len(r) > 1 else None); x = np.array(x); X = np.fft.rfft(x); X[:int(120 * len(x) / n)] = 0; x = np.fft.irfft(X, len(x)); O = []; m = int(d * n)
    for i in range(0, max(1, len(x) - m + 1), int(pas * n)):
        w = x[i:i + m].copy(); f = min(160, len(w) // 4); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f); e = np.abs(w).max()
        if e < 10 ** (-46 / 20): continue
        q = q0.copy(); w = w / e * .5; T = [1.0] if d >= .9 else np.arange(.25, 4 - .2, max(1.2, d + .35))
        for t in T: k = int(t * n); u = min(len(w), len(q) - k); q[k:k + u] += w[:u]
        R = dict(tags(q)); O.append((s + i / n, 20 * np.log10(e), R))
    print("##", "/".join(p.split("/")[-2:]), len(O), "morceaux", flush=True)
    for l in L:
        B = sorted(O, key=lambda o: -o[2].get(l, 0))[:4]; print("   %-9s" % l, " | ".join("%.2f s %.2f (%.0f dB ; %s)" % (t, R.get(l, 0), e, ", ".join("%s %.2f" % (k[:14], v) for k, v in sorted(R.items(), key=lambda z: -z[1])[:2])) for t, e, R in B if R.get(l, 0) > .02), flush=True)
    c = {}
    for t, e, R in O:
        for k, v in R.items(): c[k] = c.get(k, 0) + v / len(O)
    print("   ensemble  " + ", ".join("%s %.2f" % (k, v) for k, v in sorted(c.items(), key=lambda z: -z[1])[:9]), flush=True)
