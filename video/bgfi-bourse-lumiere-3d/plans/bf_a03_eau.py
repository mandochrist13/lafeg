"""A03, dernière retouche : l'eau ne bat plus. Une image sur quatre est calculée en 3D, et ses petites vagues sont plus nettes que celles des trois images reconstruites entre elles :
le contraste de l'eau montait et descendait six fois par seconde (jusqu'à 22 % sous l'usine). Ici, bande de détails par bande de détails et région par région, on mesure ce battement
(écart à la moyenne de quatre images, moyenné sur les images de même rang) et on l'annule. Le reste de l'image, et les vraies variations de l'eau, ne changent pas.
    venv/bin/python plans/bf_a03_eau.py [--sortie final/bf_a03_eau]      # lit final/bf_a03_avant (les images sans la retouche), puis ./ranger.sh final/bf_a03_eau bf_a03 93-228"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from finish import load_cam, save_png
from reproj import project
import bf_a03_commun as A
R = os.path.normpath(os.path.join(H, "..")); S = (0, 1., 2., 4., 8.); F0, F1 = 93, 228; f4 = np.float32; cv2.setNumThreads(1); M0, M1 = F0 - 6, F1 - 2
def rivage(f, h=804, w=1920):
    """hauteur du rivage dans chaque colonne de l'image utile"""
    cam = load_cam(R + "/final/bf_a03/cams.json", f); x = np.linspace(-900, 900, 7201); P = np.stack([x, A.rive(x), 0 * x], -1).astype(f4)[None]; px, py, z = (np.asarray(v)[0] for v in project(P, cam, h, w)); ok = (z > 1) & (px > -40) & (px < w + 40); c = np.clip(np.round(px[ok]).astype(int), 0, w - 1); y = np.full(w, -1., f4); np.maximum.at(y, c, py[ok]); q = np.flatnonzero(y >= 0)
    return np.interp(np.arange(w), q, y[q]).astype(f4)
def masque(f, h=804, w=1920): return np.clip((np.arange(h, dtype=f4)[:, None] - cv2.blur(rivage(f), (1, 41)).reshape(1, -1) - 6) / 16., 0, 1)
def lit(f): return cv2.imread("%s/final/bf_a03_avant/fini_%04d.png" % (R, f))
def bandes(k): G = [k if s == 0 else cv2.GaussianBlur(k, (0, 0), s) for s in S]; return [G[i] - G[i + 1] for i in range(4)], G[-1]
def energie(f):
    """logarithme du contraste de l'eau, par bande, en une carte de 1/8 de l'image, très lissée"""
    g = cv2.cvtColor(lit(f)[138:942], cv2.COLOR_BGR2GRAY).astype(f4); m = masque(f); p = lambda v: cv2.GaussianBlur(cv2.resize(v, (240, 101), interpolation=cv2.INTER_AREA), (0, 0), sigmaX=16, sigmaY=5); d = np.maximum(p(m), 1e-3); return np.stack([.5 * np.log(p(m * b * b) / d + 1e-2) for b in bandes(g)[0]])
def gains():
    I = list(range(M0, M1 + 1)); ex = ThreadPoolExecutor(3); E = dict(zip(I, ex.map(energie, I))); k = (.125, .25, .25, .25, .125); D = {f: E[f] - sum(q * E[f + i - 2] for i, q in enumerate(k)) for f in I if f - 2 >= M0 and f + 2 <= M1}; G = {}
    for f in range(F0, F1 + 1):
        v = [(j, D[f + 4 * i]) for i, j in ((-2, 1.), (-1, 2.), (0, 3.), (1, 2.), (2, 1.)) if f + 4 * i in D]; force = min(1., (f - F0 + 1) / 8., (F1 + 1 - f) / 3.); G[f] = np.exp(-force * np.clip(sum(j * x for j, x in v) / sum(j for j, _ in v), -.28, .28)).astype(f4)
    return G
def corrige(f, G):
    a = lit(f); u = a[138:942].astype(f4); m = masque(f)[..., None]; b, base = bandes(u); o = base + sum(cv2.resize(G[f][i], (1920, 804), interpolation=cv2.INTER_LINEAR)[..., None] * x for i, x in enumerate(b)); a = a.copy(); a[138:942] = np.clip(u * (1 - m) + o * m + .5, 0, 255).astype(np.uint8); return a
if __name__ == "__main__":
    O = sys.argv[sys.argv.index("--sortie") + 1] if "--sortie" in sys.argv else R + "/final/bf_a03_eau"; os.makedirs(O, exist_ok=True); G = gains()
    print("gain moyen sur l'image calculée : %.3f ; au milieu de deux : %.3f" % tuple(np.mean([G[f][:, 60:].mean() for f in range(193, 226) if (f - 1) % 4 == r]) for r in (0, 2)))
    def un(f): p = "%s/fini_%04d.png" % (O, f); cv2.imwrite(p + ".tmp.png", corrige(f, G)); os.replace(p + ".tmp.png", p)
    with ThreadPoolExecutor(3) as ex: list(ex.map(un, range(F0, F1 + 1)))
    print("TERMINE %d-%d" % (F0, F1))
