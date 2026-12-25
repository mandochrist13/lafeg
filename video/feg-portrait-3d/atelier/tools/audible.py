"""audible.py <dossier des pistes> [montage.json] : les bruits importants s'entendent-ils ? Pour chaque événement : niveau du bruitage (30 ms) ou de l'ambiance (90 ms) contre voix + musique au même instant, large bande et bande la plus favorable."""
import sys, json, os, numpy as np, soundfile as sf
from scipy import signal
H = os.path.dirname(os.path.abspath(__file__)) + "/.."; sys.path.insert(0, H + "/plans"); P = sys.argv[1]; F = json.load(open(sys.argv[2] if len(sys.argv) > 2 else H + "/son2/montage.json"))["plans"]; D, n = {}, 0
for k, c in F: D[k] = n / 24; n += c
x = {k: sf.read("%s/%s.wav" % (P, k))[0].mean(1) for k in ("voix", "ambiances", "bruitages", "musique")}; SR = 48000
def com(p, k, v):
    try: return getattr(__import__(p + "_commun"), k, v)
    except Exception: return v
E = [("n2", "la montre repart", com("n2", "T_REPART", (4.17, 4.5))[0], "bruitages"), ("n2", "1959 en place", com("n2", "T_CLIC", 3.85), "bruitages"), ("n3", "bouteilles de gaz", com("n3", "T_GAZ", 4.48), "bruitages"),
     ("n4", "la vapeur", 1.50, "bruitages"), ("n4", "le rouleau passe", 2.35, "bruitages"), ("n5", "vent et fleuve", 3.6, "ambiances")]
E += [("n6", "plaque %d" % (i + 1), t, "bruitages") for i, t in enumerate(com("n6", "IMPACTS", [1.596, 1.915, 2.234, 2.553, 2.872, 3.191, 3.511, 3.830]))] + [("n6", "Holding ACK", com("n6", "IMPACT_ENTETE", 4.468), "bruitages"),
     ("n7", "foule", 4.0, "ambiances"), ("n7", "enfants", 5.8, "ambiances"), ("n8", "la pince", com("n8", "T_PINCE", 2.33), "bruitages"), ("n9a", "son micro", (95 - 1) / 24, "bruitages"), ("n10b", "la mer", 5.0, "ambiances")]
if "n9c" in D: E += [("n9c", "le souffle", com("n9c", "T_SOUFFLE", 1.46) + .45, "bruitages")]
if "n9b" in D: E += [("n9b", "la page se pose", (com("n9b", "F_POSE", 23.8) - 1) / 24, "bruitages")]
db = lambda v: 10 * np.log10(v + 1e-12); Q = [(100, 300), (300, 900), (900, 2500), (2500, 6000), (6000, 12000)]
B_ = {q: signal.butter(4, q, "bp", fs=SR, output="sos") for q in Q}; faible = 0
for p, nom, t, piste in sorted(E, key=lambda e: D.get(e[0], 1e9) + e[2]):
    if p not in D: continue
    i = int((D[p] + t) * SR); bref = piste == "bruitages"; a, b = max(0, i - int((.03 if bref else .2) * SR)), i + int((.20 if bref else .34) * SR); s = x[piste][a:b]; m = (x["voix"] + x["musique"])[a:b]; k = int((.03 if bref else .09) * SR); nv = lambda y: db(np.convolve(y ** 2, np.ones(k) / k, "valid")); j = nv(s).argmax(); large = nv(s)[j] - nv(m)[j]
    best = max((nv(signal.sosfilt(B_[q], s))[j] - nv(signal.sosfilt(B_[q], m))[j], q) for q in Q); ok = best[0] > -3; faible += not ok
    print("%-5s %-20s %6.2f s  %6.1f dB, contre voix + musique %+5.1f dB ; meilleure bande %5d-%d Hz : %+5.1f dB  %s" % (p, nom, D[p] + t, nv(s)[j], large, *best[1], best[0], "" if ok else "FAIBLE"))
print("événements faibles :", faible)
