"""Le film de A14, A15 et A16 : toutes les images sont assemblées ici, sans Blender, à partir des couches rangées dans lib/bf_a14/1600/ (à calculer une fois : plans/bf_a14_final.sh).
    venv/bin/python plans/bf_a14_film.py a14 1-192 final/bf_a14_v [--jobs 2] [--pas 1] [--force] [--res 1600x670]        # fini_%04d.png, 1920 x 1080 (a15 : 1-66, a16 : 1-168)
S'arrête (code 3) si une couche manque : une clé absente donnerait un bord noir ou un objet en moins (--incomplet pour passer outre, essais seulement).
Une image déjà faite est refaite si elle est plus ancienne que la finition ou que les couches : deux versions ne peuvent pas se mélanger. --force refait tout."""
import sys, os, time, glob, argparse
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
ap = argparse.ArgumentParser(); ap.add_argument("plan", choices=("a14", "a15", "a16")); ap.add_argument("images"); ap.add_argument("dst"); ap.add_argument("--jobs", type=int, default=1); ap.add_argument("--pas", type=int, default=1); ap.add_argument("--force", action="store_true"); ap.add_argument("--incomplet", action="store_true"); ap.add_argument("--res", default="1600x670"); A = ap.parse_args()
JEUX = {"a14": ("salle", "navire14", "pilote"), "a15": ("a15",), "a16": ("salle", "navire16", "panier16")}[A.plan]
def manque():
    import bf_a14_ranger as G
    w = int(A.res.split("x")[0]); return ["%s %02d_%s" % (j, k, c) for j in JEUX for k in range(len(G.CLES[j])) for c in G.couches(j) if not G.existe(j, k, c, w)]
def source():
    """date de la plus récente des sources du plan : programmes de finition et couches"""
    import bf_a14_commun as C
    P = [os.path.join(H, n) for n in ("bf_a14_fini.py", "bf_a14_commun.py", "bf_a14_recale.py", "bf_volets.py") + (("bf_a15_fini.py", "bf_a15_commun.py") if A.plan == "a15" else ())]
    for j in JEUX: P += glob.glob(os.path.join(C.LIB, "1600", j, "*_*.npz"))
    return max(os.path.getmtime(p) for p in P if ".tmp" not in p)
def un(f):
    import finish as F, bf_commun as K, bf_a14_fini as M, bf_a15_fini as M5
    t0 = time.time(); w, h = (int(x) for x in A.res.split("x")); t = K.temps(A.plan, f); im = M5.developper5(M5.image(t, w, h)) if A.plan == "a15" else M.developper(M.image(A.plan, t, w, h), A.plan); F.save_png("%s/fini_%04d.png" % (A.dst, f), F.frame_1080(im, f, M.GRAIN)); print("FILM %s %d %.1f s" % (A.plan, f, time.time() - t0), flush=True)
def lot(L):
    import cv2; cv2.setNumThreads(1 if A.jobs > 1 else 2); [un(f) for f in L]
if __name__ == "__main__":
    X = manque()
    if X:
        print("COUCHES MANQUANTES (%d) : %s\nles calculer d'abord : plans/bf_a14_final.sh" % (len(X), ", ".join(X)), flush=True)
        if not A.incomplet: sys.exit(3)
    os.makedirs(A.dst, exist_ok=True); D = source(); vieux = lambda p: os.path.getmtime(p) < D
    a, _, b = A.images.partition("-"); L = [f for f in range(int(a), int(b or a) + 1, A.pas) for p in ("%s/fini_%04d.png" % (A.dst, f),) if A.force or not os.path.exists(p) or vieux(p)]; n = max(1, -(-len(L) // max(1, A.jobs)))
    if A.jobs <= 1: lot(L)
    else:
        with ProcessPoolExecutor(A.jobs) as ex: list(ex.map(lot, [L[i:i + n] for i in range(0, len(L), n)]))
    print("FILM TERMINE", A.plan, len(L), flush=True)
