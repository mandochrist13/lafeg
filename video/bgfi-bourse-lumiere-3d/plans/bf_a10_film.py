"""bf_a10_film.py <a-b> [--part k/n] [--entier dossier] [--optique dossier] [--sortie dossier] : la suite du plan A10 à partir de ses deux couches.
  entier  (final/bf_a10)          : images entières, une sur quatre (1, 5, 9 … et 108)
  optique (final/bf_a10_lentille) : la fenêtre de la lentille, toutes les autres images
Image sautée : la pièce est recalée à partir des deux images entières voisines (tools/milieu.py), puis la fenêtre de la lentille, calculée à cet instant, est posée dessus (bord fondu sur douze pixels). Puis fini() du plan."""
import sys, os, argparse, importlib.util, json, time
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, ".."); sys.path.insert(0, R + "/tools"); sys.path.insert(0, H)
import numpy as np, cv2
from finish import read_exr, load_cam, frame_1080, save_png
from milieu import milieu
import bf_a10_fini as F
ap = argparse.ArgumentParser(); ap.add_argument("images"); ap.add_argument("--part", default="0/1"); ap.add_argument("--entier", default=R + "/final/bf_a10"); ap.add_argument("--optique", default=R + "/final/bf_a10_lentille"); ap.add_argument("--sortie", default=R + "/fini/bf_a10"); ap.add_argument("--fenetre", default=".305,0,.695,.825"); ap.add_argument("--force", action="store_true"); ap.add_argument("--attente", type=float, default=0, help="secondes à attendre une image qui n'est pas encore calculée"); A = ap.parse_args()
a, b = (int(x) for x in A.images.split("-")); k, n = (int(x) for x in A.part.split("/")); os.makedirs(A.sortie, exist_ok=True); X0, Y0, X1, Y1 = (float(v) for v in A.fenetre.split(","))
la = lambda d, f: os.path.exists("%s/%04d.exr" % (d, f)) and os.path.getsize("%s/%04d.exr" % (d, f)) > 1000
def lire(d, f): return read_exr("%s/%04d.exr" % (d, f)), load_cam(d + "/cams.json", f)
_mem = {}
def entier(f):
    if f not in _mem:
        if len(_mem) > 2: _mem.pop(min(_mem))
        _mem[f] = lire(A.entier, f)
    return _mem[f]
def masque(h, w, bord=12):
    """1 dans la fenêtre, fondu vers 0 à ses bords (sauf en haut, où elle touche le bord de l'image)"""
    y, x = np.mgrid[:h, :w].astype(np.float32); m = np.minimum(np.minimum(x + .5 - round(X0 * w), round(X1 * w) - x - .5), round(Y1 * h) - y - .5); m = np.clip((m - 1.5) / bord, 0, 1); return m * m * (3 - 2 * m)
def egalise(Ea, Eb, t):
    """pendant l'éclat, la pièce s'éclaire vite : les deux images voisines sont d'abord amenées à la même clarté (celle de l'instant voulu), sinon ce que l'une seule voit ferait un liseré clair autour des silhouettes"""
    h, w = Ea["rgb"].shape[:2]; dedans = lambda E: ((np.abs(E["pos"]).sum(-1) > 1e-4) & (masque(h, w) < .5)).astype(np.float32); ma, mb = dedans(Ea), dedans(Eb); s_ = .016 * w; G = lambda q: cv2.GaussianBlur(q, (0, 0), s_); L = lambda E, m: (lambda n: G(E["rgb"] * m[..., None]) / np.maximum(n, 1e-4)[..., None])(G(m)); a, b = L(Ea, ma), L(Eb, mb); M = (1 - t) * a + t * b
    def gain(x, m): g = np.clip((M + 2e-4) / (x + 2e-4), .3, 3.3); return np.where((m > .5)[..., None], g, 1).astype(np.float32)
    return dict(Ea, rgb=Ea["rgb"] * gain(a, ma)), dict(Eb, rgb=Eb["rgb"] * gain(b, mb))
def lisse(E, cam, sig=float(os.environ.get("LISSE", .65))):
    """le recalage rend des contours francs, en escalier ; une image calculée les a fondus sur un pixel. On refait ce fondu, seulement sur les contours (là où la profondeur saute)"""
    P = E["pos"]; D = np.linalg.norm(P - np.asarray(cam["matrix"], float)[:3, 3], axis=-1); L = np.where(np.abs(P).sum(-1) < 1e-4, 5., np.log(np.maximum(D, .1))).astype(np.float32); K3 = np.ones((3, 3), np.uint8); e = ((cv2.dilate(L, K3) - cv2.erode(L, K3)) > .05).astype(np.float32)
    w = np.clip(cv2.GaussianBlur(e, (0, 0), .8) * 1.35, 0, 1)[..., None]; return dict(E, rgb=E["rgb"] * (1 - w) + cv2.GaussianBlur(E["rgb"], (0, 0), sig) * w)
def image(f):
    if la(A.entier, f): return entier(f)
    E2, ct = lire(A.optique, f); cl = [q for q in range(1, 200) if la(A.entier, q)]; u, v = max(q for q in cl if q < f), min(q for q in cl if q > f); (Ea, ca), (Eb, cb) = entier(u), entier(v); Ea, Eb = egalise(Ea, Eb, (f - u) / (v - u)); E = milieu(Ea, ca, Eb, cb, ct, (f - u) / (v - u)); E = lisse(E, ct); h, w = E["rgb"].shape[:2]; m = masque(h, w); E["rgb"] = E["rgb"] * (1 - m[..., None]) + E2["rgb"] * m[..., None]; E["pos"] = np.where((m > .5)[..., None], E2["pos"], E["pos"]); return E, ct
for f in [f for f in range(a, b + 1) if (f - a) * n // (b - a + 1) == k]:
    p = "%s/fini_%04d.png" % (A.sortie, f)
    if os.path.exists(p) and not A.force: continue
    t0 = time.time()
    while True:
        try: E, cam = image(f); break
        except (ValueError, FileNotFoundError, OSError, KeyError, json.JSONDecodeError) as e:
            if time.time() - t0 > A.attente: print("MANQUE", f, repr(e)[:120], flush=True); E = None; break
            time.sleep(5)
    if E is None: continue
    t = time.time(); im = F.fini(E, cam, f, A.entier); save_png(p + ".tmp.png", frame_1080(im, f, F.GRAIN)); os.replace(p + ".tmp.png", p); print("FINI bf_a10", f, "%.1f s" % (time.time() - t), flush=True)
print("TERMINE", flush=True)
