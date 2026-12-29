"""bords.py <plan> [images a-b] : images dont seule la zone qui bouge a été calculée (final/<plan>_b/, b3d.run avec MOBILES) : complète chacune avec les deux images entières voisines et range le tout dans final/<plan>_c/, comme une image entière.
Les images entières doivent être déjà rangées. Refaire ensuite la finition avec suivi.py --refait --dispo."""
import sys, os, json, glob; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); P = sys.argv[1]; I = [int(q) for q in sys.argv[2].split("-")] if len(sys.argv) > 2 else [1, 99999]; R = os.path.join(H, ".."); D = "%s/final/%s" % (R, P); sys.argv = ["x"]
import numpy as np, cv2, importlib.util
from finish import read_exr, load_cam, cam_rays
from milieu import milieu
f2 = np.float16; src = open(H + "/suivi.py").read(); exec(src[src.index("def range_"):src.index("def finit")])
sp = importlib.util.spec_from_file_location("fini_" + P, "%s/plans/%s_fini.py" % (R, P)); sys.path.insert(0, R + "/plans"); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
Z = {}; [Z.update(json.load(open(q))) for q in sorted(glob.glob(D + "_b/bords_*.json"), key=os.path.getmtime)]
faites = {int(os.path.basename(q)[:4]) for q in glob.glob(D + "_b/[0-9]*.exr") if os.path.getsize(q) > 1000}; entieres = json.load(open(D + "_b/entieres.json")) if os.path.exists(D + "_b/entieres.json") else sorted(int(os.path.basename(q)[:4]) for q in glob.glob(D + "_c/[0-9]*.npz") if int(os.path.basename(q)[:4]) not in faites)
json.dump(entieres, open(D + "_b/entieres.json", "w")); lit = lambda q: (lambda c: (relit(D + "_c/%04d.npz" % q, c), c))(load_cam(D + "/cams.json", q)); n = 0; cache = {}
def une(q):
    if q not in cache:
        if len(cache) > 2: cache.pop(min(cache))
        cache[q] = lit(q)
    return cache[q]
def poids(z, h, w, bord=22):
    """1 dans la zone calculée, fondu vers 0 à son bord (sauf au bord de l'image)"""
    x0, x1, y0, y1 = int(np.ceil(z[0] * w)) + 1, int(z[2] * w) - 1, int(np.ceil(z[1] * h)) + 1, int(z[3] * h) - 1; b = bord * w / 1600; x, y = np.arange(w), np.arange(h); r = lambda t, a, c, n: np.clip((t - a) / b, 0, 1) if a > 2 else np.ones(n)
    gx = np.where((x >= x0) & (x <= x1), np.minimum(np.clip((x - x0) / b, 0, 1) if z[0] > .004 else 1, np.clip((x1 - x) / b, 0, 1) if z[2] < .996 else 1), 0) if True else 0; gy = np.where((y >= y0) & (y <= y1), np.minimum(np.clip((y - y0) / b, 0, 1) if z[1] > .004 else 1, np.clip((y1 - y) / b, 0, 1) if z[3] < .996 else 1), 0)
    if z[0] <= .004: gx[:x0 + 1] = gx[x0 + 1]
    if z[2] >= .996: gx[x1:] = gx[x1 - 1]
    if z[1] <= .004: gy[:y0 + 1] = gy[y0 + 1]
    if z[3] >= .996: gy[y1:] = gy[y1 - 1]
    g = np.minimum(gy[:, None], gx[None]); return (g * g * (3 - 2 * g)).astype(np.float32)
def complete(f):
    u, v = max(q for q in entieres if q < f), min(q for q in entieres if q > f); (Eu, cu), (Ev, cv) = une(u), une(v); ct = load_cam(D + "/cams.json", f); t = (f - u) / (v - u); E = milieu(Eu, cu, Ev, cv, ct, t)
    if hasattr(M, "recompose"): E = M.recompose(E, ((u, Eu, cu), (v, Ev, cv), ct), f, lit)
    B = read_exr(D + "_b/%04d.exr" % f); h, w = E["rgb"].shape[:2]; g = poids(Z[str(f)], h, w); dedans = g > .5
    for k in list(E):
        if k not in B or B[k] is None: continue
        if k == "pos": E[k] = np.where(dedans[..., None], B[k], E[k]).astype(np.float32); continue
        q = g if E[k].ndim == 2 else g[..., None]; E[k] = (E[k] * (1 - q) + B[k] * q).astype(np.float32)
    return E, ct
if __name__ == "__main__":
    for f in sorted(faites):
        if not I[0] <= f <= I[1] or os.path.exists(D + "_c/%04d.npz" % f) and os.path.getmtime(D + "_c/%04d.npz" % f) > os.path.getmtime(D + "_b/%04d.exr" % f): continue
        E, ct = complete(f); range_(D + "_c/%04d.npz" % f, E, ct); n += 1; print("COMPLETE", P, f, flush=True)
    print("TERMINE", n)
