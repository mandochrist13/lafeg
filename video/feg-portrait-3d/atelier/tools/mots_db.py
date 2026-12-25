"""mots_db.py : segments parlés (enveloppe > -42 dB) dans chaque plan, en secondes du plan."""
import json, os, sys
import numpy as np
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
import subprocess
r = subprocess.run(["ffmpeg", "-v", "error", "-i", B + "son2/voix.wav", "-ac", "1", "-ar", "24000", "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(r, np.float32); sr = 24000; n = sr // 100
e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12); act = 20 * np.log10(e) > -42; seg = []; i = 0
while i < len(act):
    if act[i]:
        j = i
        while j < len(act) and act[j:j + 7].any(): j += 1
        if j - i >= 4: seg.append((i * .01, j * .01))
        i = j
    else: i += 1
t = 0
for p, k in json.load(open(B + "son2/montage.json"))["plans"]:
    a, b = t / 24, (t + k) / 24; t += k
    print("%-4s %6.2f |" % (p, a), "  ".join("%.2f-%.2f" % (max(s, a) - a, min(f, b) - a) for s, f in seg if f > a and s < b))
