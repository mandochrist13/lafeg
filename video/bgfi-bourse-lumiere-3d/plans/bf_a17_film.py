"""A17, toute la suite. Dans l'ordre, depuis $B (voir bf_a17.md) :
    venv/bin/python plans/bf_a17_film.py cles                          la liste des images à calculer (toutes : le bastingage, fin et blanc devant la mer, disparaît des images refaites et clignoterait)
    venv/bin/python plans/bf_a17_film.py range 1-72 [--part k/n]       pendant le calcul : nettoie chaque image dès qu'elle arrive dans final/bf_a17/, range ses trois lumières (final/bf_a17_c/%04d.npz), vide l'image brute
    venv/bin/python plans/bf_a17_film.py film 1-72 [--part k/n]        fini/bf_a17/fini_%04d.png (avec --cles, les images absentes de la liste sont refaites à partir de leurs voisines : pour un essai seulement)
--dossier, --sortie : autres dossiers (essais) ; --cles 1,5,9 : autres images de départ ; --garde : ne vide pas les images brutes ; --taille 960 : largeur de travail plus petite (essai)."""
import sys, os, time, argparse
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import numpy as np
from finish import read_exr, frame_1080, save_png, cam_rays
import milieu as MI, bf_a17_commun as C, bf_a17_fini as F
from bf_debruit import groupes
R = os.path.normpath(os.path.join(H, "..")); f2, f4 = np.float16, np.float32; CLE = list(range(1, 73)); CH = (("ciel", 3), ("lampes", 3), ("est", 3), ("albedo", 3), ("normal", 3), ("alpha", 1))
def pile(E): return np.concatenate([E[k] if n == 3 else E[k][..., None] for k, n in CH], -1).astype(f4), list(CH)
MI._pile = pile
def allege(v, b=3): return ((np.minimum(np.maximum(v, 0), 6e4).astype(f2).view(np.uint16).astype(np.uint32) + (1 << b >> 1) >> b << b).astype(np.uint16)).view(f2)      # demi-précision arrondie à 0,4 % près : fichier rangé plus léger, image finie identique à un niveau près sur 255
def range_(p, f):
    E = read_exr(p); h, w = E["alpha"].shape; G = groupes(p, F.GROUPES, True); o = np.array(C.position(f)); X = E["pos"].astype(np.float64); q = np.where(np.abs(X).sum(-1) < 1e-6, 0, np.linalg.norm(X / np.maximum(E["alpha"], 1e-3)[..., None] - o, axis=-1)).astype(f4)
    return dict(ciel=allege(G["ciel"]), lampes=allege(G["lampes"]), est=allege(G["est"]) if "est" in G else np.zeros_like(G["ciel"], f2), albedo=(np.clip(G["albedo"], 0, 1) ** .5 * 255 + .5).astype(np.uint8), normal=np.clip(np.round(G["normal"] * 127), -127, 127).astype(np.int8), alpha=(np.clip(E["alpha"], 0, 1) * 255 + .5).astype(np.uint8), dist=(q.view(np.uint32) + 128 >> 8 << 8).view(f4))
def relit(p, f):
    Z = np.load(p); h, w = Z["dist"].shape; cam = C.cam(f, w, h); d = cam_rays(cam, h, w)[0].astype(np.float64); d /= np.linalg.norm(d, axis=-1, keepdims=True); q = Z["dist"][..., None]; E = dict(ciel=Z["ciel"].astype(f4), lampes=Z["lampes"].astype(f4), est=Z["est"].astype(f4), albedo=(Z["albedo"].astype(f4) / 255) ** 2, normal=Z["normal"].astype(f4) / 127, alpha=Z["alpha"].astype(f4) / 255); E["pos"] = np.where(q > 0, C.position(f) + d * q, 0).astype(f4); return E, cam
def image(D, f, cle):
    if f in cle: E, cam = relit("%s/%04d.npz" % (D, f), f); E["pos"] = E["pos"] * E["alpha"][..., None]
    else:
        u, v = max(q for q in cle if q < f), min(q for q in cle if q > f); (Eu, cu), (Ev, cv) = relit("%s/%04d.npz" % (D, u), u), relit("%s/%04d.npz" % (D, v), v); h, w = Eu["alpha"].shape; cam = C.cam(f, w, h); E = MI.milieu(Eu, cu, Ev, cv, cam, (f - u) / (v - u)); E["pos"] = E["pos"] * np.clip(E["alpha"], 0, 1)[..., None]
    E["G"] = {k: np.maximum(E[k], 0) if k != "normal" else E[k] for k in ("ciel", "lampes", "est", "albedo", "normal")}; E["rgb"] = E["ciel"]; return E, cam
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("quoi"); ap.add_argument("images", nargs="?", default="1-72"); ap.add_argument("--part", default="0/1"); ap.add_argument("--dossier", default=R + "/final/bf_a17"); ap.add_argument("--sortie", default=R + "/fini/bf_a17"); ap.add_argument("--cles"); ap.add_argument("--garde", action="store_true"); A = ap.parse_args(); D, S, O = A.dossier, A.dossier + "_c", A.sortie; k, n = (int(x) for x in A.part.split("/")); cle = sorted(int(x) for x in A.cles.split(",")) if A.cles else CLE
    if A.quoi == "cles": print(",".join(str(f) for f in cle)); sys.exit()
    os.makedirs(S, exist_ok=True); os.makedirs(O, exist_ok=True); I = [int(x) for x in A.images.split(",")] if "," in A.images or "-" not in A.images else list(range(int(A.images.split("-")[0]), int(A.images.split("-")[1]) + 1))
    if A.quoi == "range":
        L = [f for i, f in enumerate(x for x in I if x in cle) if i % n == k]; t0 = time.time()
        while L:
            fait = 0
            for f in list(L):
                p, q = "%s/%04d.exr" % (D, f), "%s/%04d.npz" % (S, f)
                if os.path.exists(q): L.remove(f); continue
                if not os.path.exists(p) or os.path.getsize(p) < 1000 or time.time() - os.path.getmtime(p) < 4: continue
                t = time.time(); np.savez_compressed(q + ".tmp.npz", **range_(p, f)); os.replace(q + ".tmp.npz", q); L.remove(f); fait = 1; t0 = time.time()
                if not A.garde: os.truncate(p, 0)
                print("RANGE", f, "%.1f s" % (time.time() - t), flush=True)
            if not fait:
                if time.time() - t0 > 5400: print("ARRET, manquent", L[:20]); sys.exit(3)
                time.sleep(4)
    else:
        for f in [x for i, x in enumerate(I) if i % n == k]:
            t = time.time(); E, cam = image(S, f, cle); im = F.fini(E, cam, f, D); p = "%s/fini_%04d.png" % (O, f); save_png(p + ".tmp.png", frame_1080(im, f, F.GRAIN)); os.replace(p + ".tmp.png", p); print("FINI bf_a17", f, "%.1f s" % (time.time() - t), flush=True)
    print("TERMINE", flush=True)
