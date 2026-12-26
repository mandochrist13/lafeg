"""A12, toute la suite. Dans l'ordre, depuis $B (voir bf_a12.md) :
    venv/bin/python plans/bf_a12_film.py range 1-150 [--part k/n]     pendant le calcul : nettoie chaque image dès qu'elle arrive dans final/bf_a12/, range ses cinq lumières (final/bf_a12_c/%04d.npz), vide l'image brute
    venv/bin/python plans/bf_a12_film.py film 1-150 [--part k/n]      fini/bf_a12/fini_%04d.png : images calculées, et images sautées refaites à partir de leurs voisines (l'appareil ET la charge, corps solide, sont recalés)
Une image calculée sur 2 jusqu'à 75, sur 3 ensuite (la charge monte jusqu'à la coupe), et six de plus : CLE."""
import sys, os, time, math, argparse
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import numpy as np, cv2
from finish import read_exr, load_cam, frame_1080, save_png, cam_rays
import milieu as MI, bf_a12_commun as P, bf_a12_fini as F
from reproj import project
R = os.path.normpath(os.path.join(H, "..")); f2, f4 = np.float16, np.float32; COUCHES = F.COUCHES
CLE = sorted(set(range(1, 76, 2)) | set(range(78, 151, 3)) | {14, 16, 26, 76, 79, 82})                       # six de plus : l'entrée des deux casques dans le cadre (14, 16, 26), le coin du panier (76, 79, 82)
def motion(X, a, b, h, w): x0, y0, _ = project(X, a, h, w); x1, y1, z = project(P.bouge_charge(X, a["t"], b["t"]), b, h, w); return x1 - x0, y1 - y0, z
def pile(E): return np.concatenate([E[k] for k in COUCHES] + [E["alpha"][..., None], E["alb"][..., None]], -1).astype(f4), [(k, 3) for k in COUCHES] + [("alpha", 1), ("alb", 1)]
MI.motion, MI._pile = motion, pile
def camera(D, f): c = dict(load_cam(D + "/cams.json", f)); c["t"] = P.T(f); return c
def range_(p, D, f, cam):
    E = read_exr(p); G = F.couches(f, D); o = np.asarray(cam["matrix"], float)[:3, 3]; X = E["pos"]; fond = np.abs(X).sum(-1) < 1e-6; q = np.where(fond, 0, np.sqrt(((X - o) ** 2).sum(-1))).astype(f4); Z = {k: np.minimum(G[k], 6e4).astype(f2) for k in COUCHES}; return dict(Z, dist=q, part=(np.clip(F.part(E, fond), 0, 1) * 255 + .5).astype(np.uint8), alb=(np.clip(G["albedo"].mean(-1), 0, 1) ** .5 * 255 + .5).astype(np.uint8))
def net(q):
    """le bord d'un objet est un dégradé d'un ou deux pixels, moitié objet moitié fond : tout le dégradé est donné à l'objet (sa distance déborde d'un pixel), il le suit quand il bouge et le bord refait reste lisse"""
    s = np.where(q > 0, q, 900.).astype(f4); a = cv2.erode(s, np.ones((3, 3), np.uint8)); s = np.where(s - a > .05 * a, a, s); return np.where(s > 800, 0, s).astype(f4)
def relit(p, cam, refait=False):
    Z = np.load(p); h, w = Z["dist"].shape; o = np.asarray(cam["matrix"], float)[:3, 3]; d = cam_rays(cam, h, w)[0]; d = d / np.linalg.norm(d, axis=-1, keepdims=True); q = (net(Z["dist"]) if refait else Z["dist"])[..., None]; E = {k: Z[k].astype(f4) for k in COUCHES}; E.update(pos=np.where(q > 0, o + d * q, 0).astype(f4), alb=(Z["alb"].astype(f4) / 255) ** 2, alpha=Z["part"].astype(f4) / 255 if "part" in Z else (Z["dist"] > 0).astype(f4)); E["rgb"] = E["chaud"]
    if "part" not in Z:                                                               # anciens calculs, sans transparence : le ciel de Blender est encore dans les lumières, on l'ôte (sinon un liseré bleu clair en haut du mur)
        for k in COUCHES: E[k] = E[k] * E["alpha"][..., None]
    return E
def lisse(E, px=1e9, n=None):
    """ce qui reste d'irrégulier au bord des objets refaits est lissé le long du bord seulement, jamais en travers. Pas sur les deux ouvriers quand ils sont petits dans l'image : un casque de quinze pixels s'allongerait en pointe une image sur deux. px : largeur en pixels d'un mètre vu à un mètre"""
    X = E["pos"]; n = n or max(2, int(round(X.shape[1] / 400))); q = np.where(np.abs(X).sum(-1) < 1e-6, 900., np.linalg.norm(X - E["o"], axis=-1)).astype(f4); K_ = np.ones((3, 3), np.uint8); a, b = cv2.erode(q, K_), cv2.dilate(q, K_); m = cv2.GaussianBlur(cv2.dilate((b - a > .10 * a).astype(f4), K_), (0, 0), .8); h, w = q.shape; gens = np.zeros((h, w), f4)
    for _, x, y, _, _ in P.OUVRIERS: casque = .28 * px / np.linalg.norm(np.array([x, y, 1.7]) - E["o"]); gens = np.maximum(gens, float(1 - F.sm(casque, 5. * n, 10. * n)) * ((np.abs(X[..., 0] - x) < .8) & (np.abs(X[..., 1] - y) < .8) & (X[..., 2] > .05) & (q < 800)).astype(f4))
    m = m * (1 - cv2.GaussianBlur(cv2.dilate(gens, np.ones((2 * n + 5, 2 * n + 5), np.uint8)), (0, 0), 1.))
    l = np.log(sum(E[k] for k in COUCHES).mean(-1) + .02).astype(f4); gx, gy = cv2.Scharr(cv2.GaussianBlur(l, (0, 0), 1.2), cv2.CV_32F, 1, 0), cv2.Scharr(cv2.GaussianBlur(l, (0, 0), 1.2), cv2.CV_32F, 0, 1); u = lambda v: cv2.GaussianBlur(v, (0, 0), 2.6); xx, yy, xy = u(gx * gx), u(gy * gy), u(gx * gy); an = .5 * np.arctan2(2 * xy, xx - yy) + math.pi / 2; coh = np.sqrt((xx - yy) ** 2 + 4 * xy ** 2) / (xx + yy + 1e-6); tx, ty = np.cos(an).astype(f4), np.sin(an).astype(f4); m = (m * np.clip((coh - .45) / .35, 0, 1))[..., None].astype(f4); ix, iy = np.meshgrid(np.arange(w, dtype=f4), np.arange(h, dtype=f4)); p = np.exp(-.5 * (np.arange(-n, n + 1) / (n * .55)) ** 2); p /= p.sum()
    for k in COUCHES + ("alpha",): s = sum(float(c) * cv2.remap(E[k], ix + tx * j, iy + ty * j, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for c, j in zip(p, range(-n, n + 1))); q = m if E[k].ndim == 3 else m[..., 0]; E[k] = E[k] * (1 - q) + s * q
    return E
def image(D, C, f):
    ct = camera(D, f)
    if f in CLE: E = relit("%s/%04d.npz" % (C, f), ct)
    else:
        u, v = max(q for q in CLE if q < f), min(q for q in CLE if q > f); cu, cv = camera(D, u), camera(D, v); E = MI.milieu(relit("%s/%04d.npz" % (C, u), cu, True), cu, relit("%s/%04d.npz" % (C, v), cv, True), cv, ct, (f - u) / (v - u)); E["o"] = np.asarray(ct["matrix"], f4)[:3, 3]
        E = lisse(E, ct["fx"] * E["pos"].shape[1])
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
