"""pur.py <plan> <images 1,2,…|a-b[:pas]> <LxH> <dossier de sortie> [processus] : plan calculé sans Blender. plans/<plan>_fini.py doit avoir pur(f, W, H) → image d'affichage (0..1).
Écrit fini_%04d.png en 1920 x 1080 ; ne refait pas une image déjà là, sauf si REFAIRE=1."""
import sys, os, time, importlib.util
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "plans"))
def liste(a):
    if "-" in a: r, _, p = a.partition(":"); x, y = r.split("-"); return list(range(int(x), int(y) + 1, int(p or 1)))
    return [int(x) for x in a.split(",")]
def travail(q):
    import cv2; cv2.setNumThreads(1); from finish import frame_1080, save_png
    plan, fr, W, h, o = q; sp = importlib.util.spec_from_file_location("fini_" + plan, os.path.join(H, "..", "plans", plan + "_fini.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    for f in fr:
        p = "%s/fini_%04d.png" % (o, f)
        if os.path.exists(p) and not os.environ.get("REFAIRE"): continue
        t = time.time(); im = m.pur(f, W, h); save_png(p + ".tmp.png", im if im.shape[0] == 1080 else frame_1080(im, f, getattr(m, "GRAIN", .010))); os.replace(p + ".tmp.png", p); print("FINI", plan, f, "%.1f s" % (time.time() - t), flush=True)
if __name__ == "__main__":
    plan, fr, res, o = sys.argv[1], liste(sys.argv[2]), sys.argv[3], sys.argv[4]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 1; W, h = map(int, res.split("x")); os.makedirs(o, exist_ok=True)
    if n == 1: travail((plan, fr, W, h, o))
    else:
        import multiprocessing as mp
        with mp.get_context("spawn").Pool(n) as P: P.map(travail, [(plan, fr[i::n], W, h, o) for i in range(n)], chunksize=1)
    print("TERMINE", flush=True)
