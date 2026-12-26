"""Finition de la suite bf_a18, images sautées comprises. Blender n'a calculé qu'une image sur N, en deux couches (ciel, soleil) ; les autres sont recalées exactement par la position dans l'espace (reproj.py), couche par couche, puis finies.

    venv/bin/python plans/bf_a18_film.py film   1-90   final/bf_a18 final/bf_a18_v [--jobs 2] [--pas 1] [--force]      # fini_%04d.png, 1920 x 1080
    venv/bin/python plans/bf_a18_film.py photos 85-114 final/bf_a18                                                       # lib/bf_a18/photos : ce que bf_a19 fait glisser dans les pavés"""
import sys, os, time, json, argparse
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import numpy as np, cv2, finish as F, reproj as R, bf_a18_fini as M, bf_a18_commun as K, bf_a19 as A19
f4 = np.float32; ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("images"); ap.add_argument("src"); ap.add_argument("dst", nargs="?", default=""); ap.add_argument("--jobs", type=int, default=1); ap.add_argument("--pas", type=int, default=1); ap.add_argument("--force", action="store_true"); A = ap.parse_args()
SRC = A.src if os.path.isabs(A.src) else os.path.join(K.RACINE, A.src); HAVE = sorted(int(x[:4]) for x in os.listdir(SRC) if x[4:] == ".exr" and x[:4].isdigit()); _it = {}
def item(f):
    if f not in _it:
        E = F.read_exr("%s/%04d.exr" % (SRC, f)); h, w = E["rgb"].shape[:2]; cam = K.cam(f, w, h); P, miss = R.fill_pos(E, cam); al = E["alpha"].astype(f4); p = "%s/couches/%04d.exr" % (SRC, f); s = F.read_exr(p)["rgb"] if os.path.exists(p) else np.zeros_like(E["rgb"]); P = np.where((al < .04)[..., None], sol(cam, h, w), P).astype(f4); _it[f] = {"rgba": np.concatenate([E["rgb"], al[..., None]], -1).astype(f4), "sol": np.concatenate([s, al[..., None]], -1).astype(f4), "P": P, "miss": miss, "cam": cam, "f": f}
        for q in [q for q in _it if abs(HAVE.index(q) - HAVE.index(f)) > 2]: del _it[q]
    return _it[f]
def sol(cam, h, w): d, o = F.cam_rays(cam, h, w); return (o + d * (-(o[2] + 1.0) / d[..., 2])[..., None]).astype(f4)       # là où Blender n'a rien vu : le fond de l'eau
def boucher(f, a, b, rgb, so, al, P):
    """on monte et on avance en même temps : les deux coins du bas de l'image f n'ont parfois été vus ni par a ni par b ; ils sont repris en miroir dans la forêt (ou le béton) juste à côté"""
    h, w = al.shape; c = K.position(f); m = (c[2] - 8.0) * 1.5; gx, gy = np.meshgrid(np.arange(w), np.arange(h)); x, y = c[0] + ((gx + .5) / w - .5) * m, c[1] - ((gy + .5) - h / 2) / w * m
    def vu(g): q = K.position(g); n = (q[2] - 8.0) * 1.5; e = .3 * n / w; return (np.abs(x - q[0]) < n / 2 - e) & (np.abs(y - q[1]) < n * h / w / 2 - e)
    t = ~vu(a) & ~vu(b); t &= (t.mean(1) < .25)[:, None]; t = cv2.dilate(t.astype(np.uint8), np.ones((3, 5), np.uint8)) > 0 if t.any() else t      # seulement les coins
    if not t.any(): return rgb, so, al, P
    d, g = t[:, w // 2:].sum(1)[:, None], t[:, :w // 2].sum(1)[:, None]; ix = np.where(t & (gx >= w - d), 2 * (w - d) - 3 - gx, np.where(t & (gx < g), 2 * g + 2 - gx, gx)); ix = np.clip(ix, 0, w - 1); pr = lambda q: np.take_along_axis(q, ix[..., None] if q.ndim == 3 else ix, 1); P2 = pr(P); P2 = np.where(t[..., None], np.stack([x, y, P2[..., 2]], -1), P); return pr(rgb), pr(so), pr(al), P2.astype(f4)
def image(f):
    """E de l'image f, calculée ou recalée entre ses deux voisines"""
    if f in HAVE: T = item(f); h, w = T["rgba"].shape[:2]; rgb, so, al, P = T["rgba"][..., :3], T["sol"][..., :3], T["rgba"][..., 3], T["P"]
    else:
        a = max([x for x in HAVE if x < f], default=HAVE[0]); b = min([x for x in HAVE if x > f], default=HAVE[-1]); X, Y = item(a), item(b); h, w = X["rgba"].shape[:2]; u = 0.0 if a == b else (f - a) / (b - a); cam = K.cam(f, w, h)
        T = R.middle(X, Y, cam, h, w, u); S = R.middle({**X, "rgba": X["sol"]}, {**Y, "rgba": Y["sol"]}, cam, h, w, u); rgb, so, al, P = T["rgba"][..., :3], S["rgba"][..., :3], T["rgba"][..., 3], T["P"]; net = lambda q: np.maximum(q + .14 * (q - cv2.GaussianBlur(q, (0, 0), .8)), 0); rgb, so = net(rgb), net(so); rgb, so, al, P = boucher(f, a, b, rgb, so, al, P)
    return {"rgb": np.maximum(rgb, 0).astype(f4), "sol": np.maximum(so, 0).astype(f4), "alpha": np.clip(al, 0, 1).astype(f4), "pos": P.astype(f4), "suite": True}, K.cam(f, w, h)
def png16(p, y): h, w = y.shape[:2]; y = y if w == 1920 else F.frame_1080(y, 0, 0.0)[F.BAR:1080 - F.BAR]; y = y.astype(f4) / 255 if y.dtype == np.uint8 else y; cv2.imwrite(p, (np.clip(y, 0, 1)[..., ::-1] * 65535 + .5).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 1])
def un(f):
    t0 = time.time(); E, cam = image(f)
    if A.mode == "photos": r = {}; e = M.photo(E, cam, f, SRC, True, r); png16("%s/%04d.png" % (A19.PHOTOS, f), r["sans"]); png16("%s/e%04d.png" % (A19.PHOTOS, f), e)
    else: F.save_png("%s/fini_%04d.png" % (A.dst, f), F.frame_1080(M.fini(E, cam, f, SRC), f, M.GRAIN))
    print("FILM bf_a18 %s %d %.1f s" % (A.mode, f, time.time() - t0), flush=True)
def lot(L): cv2.setNumThreads(1 if A.jobs > 1 else 0); [un(f) for f in L]
if __name__ == "__main__":
    os.makedirs(A.dst or A19.PHOTOS, exist_ok=True); os.makedirs(A19.PHOTOS, exist_ok=True); a, b = (int(x) for x in A.images.split("-")); L = [f for f in range(a, b + 1, A.pas) if A.force or A.mode == "photos" or not os.path.exists("%s/fini_%04d.png" % (A.dst, f))]; n = max(1, -(-len(L) // max(1, A.jobs)))
    if A.jobs <= 1: lot(L)
    else:
        with ProcessPoolExecutor(A.jobs) as ex: list(ex.map(lot, [L[i:i + n] for i in range(0, len(L), n)]))
    print("FILM TERMINE bf_a18", A.mode, len(L), flush=True)
