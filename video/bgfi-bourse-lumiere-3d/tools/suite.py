"""suite.py <plan> <a-b> <dossier des EXR> <dossier de sortie> [--mode fixe|flux] [--jobs N] [--part k/n] [--r 2]
Finition d'une SUITE d'images : débruitage dans le temps, images sautées recalculées, puis fini() du plan.

  fixe : décor immobile, caméra mobile. Chaque pixel est recalé d'une image à l'autre par sa position dans l'espace
         (reproj.py) : exact, sans flou. Si le rendu a un fond transparent, plans/<plan>_fini.py fournit fond(E, cam, f, d)
         → image posée sur le ciel, appelée après le recalage : les silhouettes restent nettes.
  flux : objets mobiles. Moyenne pondérée des voisines (finish.temporal), puis images sautées par flot optique
         (finish.between) après finition.
Les images déjà présentes dans le dossier de sortie sont sautées."""
import sys, os, time, argparse, importlib.util, json
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, cv2
import finish as F, reproj as R

ap = argparse.ArgumentParser()
ap.add_argument("plan"); ap.add_argument("images"); ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--mode", default="fixe"); ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--r", type=int, default=2); ap.add_argument("--sig", type=float, default=.16)
ap.add_argument("--net", type=float, default=.12); ap.add_argument("--force", action="store_true"); ap.add_argument("--pas", type=int, default=1, help="ne finir qu'une image sur N")
A = ap.parse_args()


def module():
    p = os.path.join(H, "..", "plans", A.plan + "_fini.py")
    sp = importlib.util.spec_from_file_location("fini_" + A.plan, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


M = module()
CAMS = {int(k): v for k, v in json.load(open(A.src + "/cams.json")).items()}
HAVE = sorted(int(x[:4]) for x in os.listdir(A.src) if x[4:] == ".exr" and x[:4].isdigit())
_items, _acc = {}, {}


def cam_at(f):
    if f in CAMS: return CAMS[f]
    ks = sorted(CAMS); a = max([k for k in ks if k <= f], default=ks[0]); b = min([k for k in ks if k >= f], default=ks[-1])
    return CAMS[a] if a == b else R.lerp_cam(CAMS[a], CAMS[b], (f - a) / (b - a))


def item(k):
    """image calculée n° k (rang dans HAVE) : couleur prémultipliée sans le ciel, couverture, position, caméra."""
    if k < 0 or k >= len(HAVE): return None
    if k not in _items:
        f = HAVE[k]; E = F.read_exr("%s/%04d.exr" % (A.src, f)); P, miss = R.fill_pos(E, cam_at(f))
        a = E.get("alpha", np.ones(E["rgb"].shape[:2], np.float32)); _items[k] = {"rgba": np.concatenate([E["rgb"], a[..., None]], -1).astype(np.float32), "P": P, "miss": miss, "cam": cam_at(f), "f": f}
        for q in [q for q in _items if abs(q - k) > 2 * A.r + 2]: del _items[q]
    return _items[k]


def acc(k):
    if k not in _acc:
        it = [item(q) for q in range(k - A.r, k + A.r + 1)]; T = it[A.r]
        X = R.accum(it, A.r, A.r, A.sig, masque=getattr(M, "masque", None)); s = M.seul(T, A.src) if A.r and hasattr(M, "seul") else None     # seul() : là où l'image calculée reste telle quelle, sans ses voisines
        _acc[k] = {**T, "rgba": X if s is None else X * (1 - s) + T["rgba"] * s}
        for q in [q for q in _acc if abs(q - k) > 2]: del _acc[q]
    return _acc[k]


def one_static(f):
    t0 = time.time(); a = max([k for k, x in enumerate(HAVE) if x <= f], default=0); b = min([k for k, x in enumerate(HAVE) if x >= f], default=len(HAVE) - 1); cam = cam_at(f)
    if a == b: T = acc(a)
    else:
        X, Y = acc(a), acc(b); h, w = X["rgba"].shape[:2]; T = R.middle(X, Y, cam, h, w, (f - HAVE[a]) / (HAVE[b] - HAVE[a]), masque=(M.masque, HAVE[a], HAVE[b], f) if hasattr(M, "masque") else None)
    h, w = T["rgba"].shape[:2]; al = np.clip(T["rgba"][..., 3], 0, 1); d, o = F.cam_rays(cam, h, w)
    E = {"rgb": np.maximum(T["rgba"][..., :3], 0), "alpha": al, "pos": np.where((al < .04)[..., None], o + d * 4000, T["P"]).astype(np.float32), "cams": (cam_at(max(1, f - 1)), cam_at(f + 1)), "suite": True}
    if hasattr(M, "fond"): E["rgb"] = M.fond(E, cam, f, A.src)
    im = M.fini(E, cam, f, A.src)
    if a != b: im = np.clip(im + A.net * (im - cv2.GaussianBlur(im, (0, 0), .8)), 0, 1)     # une image recalculée est un rien plus douce : même netteté que ses voisines
    F.save_png("%s/fini_%04d.png" % (A.dst, f), F.frame_1080(im, f, getattr(M, "GRAIN", .013)), int(os.environ.get("BITS", 8)))
    print("SUITE %s %d %.1f s" % (A.plan, f, time.time() - t0), flush=True)


def one_flux(f):
    t0 = time.time(); k = HAVE.index(f); fr = [F.read_exr("%s/%04d.exr" % (A.src, HAVE[q]))["rgb"] if 0 <= q < len(HAVE) else None for q in range(k - A.r, k + A.r + 1)]
    ok = [x for x in fr if x is not None]; i = sum(x is not None for x in fr[:A.r]); E = F.read_exr("%s/%04d.exr" % (A.src, f)); E["rgb"] = F.temporal(ok, i, A.r); E["cams"] = (cam_at(max(1, f - 1)), cam_at(f + 1)); E["suite"] = True
    im = M.fini(E, cam_at(f), f, A.src); np.save("%s/brut_%04d.npy" % (A.dst, f), (np.clip(im, 0, 1) * 65535).astype(np.uint16)); F.save_png("%s/fini_%04d.png" % (A.dst, f), F.frame_1080(im, f, getattr(M, "GRAIN", .013)), int(os.environ.get("BITS", 8)))
    print("SUITE %s %d %.1f s" % (A.plan, f, time.time() - t0), flush=True)


def one_mid(f):
    t0 = time.time(); a, b = max(x for x in HAVE if x < f), min(x for x in HAVE if x > f); L = lambda q: np.load("%s/brut_%04d.npy" % (A.dst, q)).astype(np.float32) / 65535
    im = F.between(L(a), L(b), (f - a) / (b - a)); F.save_png("%s/fini_%04d.png" % (A.dst, f), F.frame_1080(im, f, getattr(M, "GRAIN", .013)), int(os.environ.get("BITS", 8)))
    print("SUITE %s %d (flot) %.1f s" % (A.plan, f, time.time() - t0), flush=True)


def block(job):
    fn, L = job
    cv2.setNumThreads(1)
    for f in L: fn(f)


if __name__ == "__main__":
    os.makedirs(A.dst, exist_ok=True); a, b = (int(x) for x in A.images.split("-"))
    todo = [f for f in range(a, b + 1, A.pas) if A.force or not os.path.exists("%s/fini_%04d.png" % (A.dst, f))]
    def go(fn, L, size):
        jobs = [(fn, L[i:i + size]) for i in range(0, len(L), size)]
        if A.jobs <= 1:
            for j in jobs: block(j)
        else:
            with ProcessPoolExecutor(A.jobs) as ex: list(ex.map(block, jobs))
    if A.mode == "fixe": go(one_static, todo, max(8, len(todo) // max(1, A.jobs) + 1))
    else:
        go(one_flux, [f for f in todo if f in HAVE], 8); go(one_mid, [f for f in todo if f not in HAVE and HAVE[0] < f < HAVE[-1]], 8)
    print("SUITE TERMINEE", A.plan, len(todo), flush=True)
