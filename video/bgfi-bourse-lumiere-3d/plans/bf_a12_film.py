"""A12, toute la suite. Dans l'ordre, depuis $B (voir bf_a12.md) :
    venv/bin/python plans/bf_a12_film.py range 1-150 [--part k/n]     pendant le calcul : nettoie chaque image dès qu'elle arrive dans final/bf_a12/, range ses cinq lumières (final/bf_a12_c/%04d.npz), vide l'image brute
    venv/bin/python plans/bf_a12_film.py film 1-150 [--part k/n]      fini/bf_a12/fini_%04d.png : images calculées, et images sautées refaites à partir de leurs voisines (l'appareil ET la charge, corps solide, sont recalés)
Une image calculée sur 2 jusqu'à 74, sur 4 ensuite : CLE."""
import sys, os, time, argparse
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import numpy as np
from finish import read_exr, load_cam, frame_1080, save_png, cam_rays
import milieu as MI, bf_a12_commun as P, bf_a12_fini as F
from reproj import project
R = os.path.normpath(os.path.join(H, "..")); f2, f4 = np.float16, np.float32; COUCHES = F.COUCHES
CLE = sorted(set(range(1, 75, 2)) | set(range(75, 151, 4)) | {150})
def motion(X, a, b, h, w): x0, y0, _ = project(X, a, h, w); x1, y1, z = project(P.bouge_charge(X, a["t"], b["t"]), b, h, w); return x1 - x0, y1 - y0, z
def pile(E): return np.concatenate([E[k] for k in COUCHES] + [E["alpha"][..., None], E["alb"][..., None]], -1).astype(f4), [(k, 3) for k in COUCHES] + [("alpha", 1), ("alb", 1)]
MI.motion, MI._pile = motion, pile
def camera(D, f): c = dict(load_cam(D + "/cams.json", f)); c["t"] = P.T(f); return c
def range_(p, D, f, cam):
    E = read_exr(p); G = F.couches(f, D); o = np.asarray(cam["matrix"], float)[:3, 3]; X = E["pos"]; fond = np.abs(X).sum(-1) < 1e-6; q = np.where(fond, 0, np.sqrt(((X - o) ** 2).sum(-1))).astype(f4); Z = {k: np.minimum(G[k], 6e4).astype(f2) for k in COUCHES}; return dict(Z, dist=q, alb=(np.clip(G["albedo"].mean(-1), 0, 1) ** .5 * 255 + .5).astype(np.uint8))
def relit(p, cam):
    Z = np.load(p); h, w = Z["dist"].shape; o = np.asarray(cam["matrix"], float)[:3, 3]; d = cam_rays(cam, h, w)[0]; d = d / np.linalg.norm(d, axis=-1, keepdims=True); q = Z["dist"][..., None]; E = {k: Z[k].astype(f4) for k in COUCHES}; E.update(pos=np.where(q > 0, o + d * q, 0).astype(f4), alb=(Z["alb"].astype(f4) / 255) ** 2, alpha=(q[..., 0] > 0).astype(f4)); E["rgb"] = E["chaud"]; return E
def image(D, C, f):
    ct = camera(D, f)
    if f in CLE: E = relit("%s/%04d.npz" % (C, f), ct)
    else:
        u, v = max(q for q in CLE if q < f), min(q for q in CLE if q > f); cu, cv = camera(D, u), camera(D, v); E = MI.milieu(relit("%s/%04d.npz" % (C, u), cu), cu, relit("%s/%04d.npz" % (C, v), cv), cv, ct, (f - u) / (v - u))
    E["G"] = {k: np.maximum(E[k], 0) for k in COUCHES}; E["G"]["albedo"] = np.repeat(np.clip(E["alb"], 0, 1)[..., None], 3, -1); return E, ct
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("quoi"); ap.add_argument("images"); ap.add_argument("--part", default="0/1"); ap.add_argument("--dossier", default=R + "/final/bf_a12"); ap.add_argument("--sortie", default=R + "/fini/bf_a12"); ap.add_argument("--garde", action="store_true"); A = ap.parse_args(); D, C, O = A.dossier, A.dossier + "_c", A.sortie; os.makedirs(C, exist_ok=True); os.makedirs(O, exist_ok=True); k, n = (int(x) for x in A.part.split("/"))
    I = [int(x) for x in A.images.split(",")] if "," in A.images or "-" not in A.images else list(range(int(A.images.split("-")[0]), int(A.images.split("-")[1]) + 1))
    if A.quoi == "range":
        L = [f for i, f in enumerate(x for x in I if x in CLE) if i % n == k]; t0 = time.time()
        while L:
            fait = 0
            for f in list(L):
                p, q = "%s/%04d.exr" % (D, f), "%s/%04d.npz" % (C, f)
                if os.path.exists(q): L.remove(f); continue
                if not os.path.exists(p) or os.path.getsize(p) < 1000 or time.time() - os.path.getmtime(p) < 4: continue
                t = time.time(); np.savez_compressed(q + ".tmp.npz", **range_(p, D, f, camera(D, f))); os.replace(q + ".tmp.npz", q); L.remove(f); fait = 1; t0 = time.time()
                if not A.garde: os.truncate(p, 0)
                print("RANGE", f, "%.1f s" % (time.time() - t), flush=True)
            if not fait:
                if time.time() - t0 > 5400: print("ARRET, manquent", L[:20]); sys.exit(3)
                time.sleep(4)
    else:
        for f in [x for i, x in enumerate(I) if i % n == k]:
            t = time.time(); E, cam = image(D, C, f); im = F.fini(E, cam, f, D); p = "%s/fini_%04d.png" % (O, f); save_png(p + ".tmp.png", frame_1080(im, f, F.GRAIN)); os.replace(p + ".tmp.png", p); print("FINI bf_a12", f, "%.1f s" % (time.time() - t), flush=True)
    print("TERMINE", flush=True)
