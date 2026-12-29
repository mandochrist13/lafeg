"""contexte.py nom… : pose chaque son court trois fois dans 4 s de silence de pièce très bas (-66 dB), comme une oreille l'entendrait ; pour les étiquettes automatiques, qui jugent mal un son de moins d'une seconde"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
E = R + "essais-atelier/"; os.makedirs(E, exist_ok=True); g = np.random.default_rng(3)
for n in sys.argv[1:]:
    p = n if n.startswith("/") else SONS + n + ".wav"; x = lis(p); q = filt(np.cumsum(g.standard_normal((n_(4), 2)), 0), 60, 8000, 1); q = q * db(-66) / np.sqrt((q ** 2).mean()); T = [.7] if len(x) > .85 * SR else [.3, 1.55, 3.05] if len(x) < .6 * SR else [.35, 2.2]
    for t in T:
        i = n_(t); m = min(len(x), len(q) - i)
        if m > 0: q[i:i + m] += x[:m] * db(-6)
    sf.write(E + "ctx-" + os.path.basename(p), q, SR, subtype="PCM_24"); print(E + "ctx-" + os.path.basename(p))
