"""greffe.py : pose dans des EXR déjà calculés les fenêtres refaites par greffe_fenetres.py. N'écrit jamais dans le dossier d'origine.
  venv/bin/python plans/greffe.py exr   <dossier d'origine> <dossier des fenêtres> <fenetres.json> <sortie> [--jobs 2]
      Si <dossier des fenêtres>/<nom>_masque/%04d.png existe, la greffe est limitée à ce masque (déjà fondu).
      → <sortie>/%04d.exr : couleur (bord fondu sur 12 pixels), transparence et position ; images sans fenêtre et cams.json : liens durs.
        La couche « Noisy Image » (avant débruitage, jamais lue par la finition) n'est pas recopiée dans les images greffées : moitié moins de disque.
  venv/bin/python plans/greffe.py suite <dossier d'origine> <dossier des fenêtres> <fenetres.json> -- <arguments de tools/suite.py>
      → lance la finition en posant les fenêtres à la lecture, sans écrire d'EXR (dossier d'origine : celui que reçoit suite.py)."""
import os, sys, json, runpy
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "tools"))
import numpy as np, cv2, OpenEXR
BORD, RENTRE = 12, 4


def poids(q, h, w):
    """1 dans la fenêtre, fondu vers ses bords, sauf là où elle touche le bord de l'image ; les 4 derniers pixels du calcul, mal débruités, sont laissés"""
    def r(n, a, b): i = np.arange(n) + .5; return np.minimum(i - a - RENTRE if a > 0 else 1e6, b - i - RENTRE if b < n else 1e6) * np.ones(n)
    t = np.clip(np.minimum(r(w, q[0], q[2])[None], r(h, q[1], q[3])[:, None]) / BORD, 0, 1); return (t * t * (3 - 2 * t)).astype(np.float32)


def parts(p):
    f = OpenEXR.File(p); return f, {k.split(".", 1)[1]: v.pixels for q in f.parts for k, v in q.channels.items()}


def fenetres(J, f, sous=""):
    for nom, F in J.items():
        q = F.get(str(f))
        if q: yield nom + sous, q


def poser(C, P, dep, J, f, sous=""):
    """C : couleur et transparence (h, w, 4) ; P : position, liste de trois plans ; modifiés sur place"""
    for nom, q in fenetres(J, f, sous):
        N = parts("%s/%s/%04d.exr" % (dep, nom, f))[1]; w = poids(q, *C.shape[:2]); g = "%s/%s_masque/%04d.png" % (dep, nom.split("/")[0], f)
        if os.path.exists(g): w = w * (cv2.imread(g, 0).astype(np.float32) / 255)                       # greffe plus serrée que la fenêtre calculée
        d = w > 0; k = w[d][:, None]; C[d] = C[d] * (1 - k) + N["Combined"][d] * k
        for i, c in enumerate("XYZ"): P[i][d] = N["Position." + c][d]                                   # une position ne se mélange pas ; hors des objets retirés, l'ancienne et la nouvelle sont égales


def une(a):
    src, dep, J, dst, f = a; f_, A = parts("%s/%04d.exr" % (src, f)); C, P = np.array(A["Combined"]), [np.array(A["Position." + c]) for c in "XYZ"]; poser(C, P, dep, J, f); S = []
    for p in f_.parts:
        n = p.name()
        if n.endswith("Noisy Image"): continue
        h = {k: v for k, v in p.header.items() if k not in ("channels", "chunkCount")}; h["compression"] = OpenEXR.PIZ_COMPRESSION
        S.append(OpenEXR.Part(h, {n: C} if n.endswith("Combined") else {n + "." + c: P[i] for i, c in enumerate("XYZ")}, n))
    t = "%s/%04d.part" % (dst, f); OpenEXR.File(S).write(t); os.replace(t, "%s/%04d.exr" % (dst, f)); print("GREFFE", f, flush=True)


if __name__ == "__main__":
    mode, src, dep, J = sys.argv[1], sys.argv[2], sys.argv[3], json.load(open(sys.argv[4]))
    if mode == "exr":
        from concurrent.futures import ProcessPoolExecutor
        dst = sys.argv[5]; n = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 1; os.makedirs(dst, exist_ok=True); T = []
        assert os.path.realpath(dst) != os.path.realpath(src)
        for x in sorted(os.listdir(src)):
            f = int(x[:4]) if x[4:] == ".exr" else None; o = dst + "/" + x
            if os.path.isdir(src + "/" + x) or os.path.exists(o): continue
            if f is not None and list(fenetres(J, f)): T.append((src, dep, J, dst, f))
            else: os.link(src + "/" + x, o)
        with ProcessPoolExecutor(n) as ex: list(ex.map(une, T))
        print("GREFFE TERMINEE", len(T))
    else:
        import finish; lire = finish.read_exr; racine = os.path.realpath(src)
        def read_exr(p):
            E = lire(p); d = os.path.realpath(os.path.dirname(p)); sous = d[len(racine):]; f = int(os.path.basename(p)[:4])
            if d.startswith(racine) and list(fenetres(J, f, sous)):
                C = np.concatenate([E["rgb"], E["alpha"][..., None]], -1); P = [E["pos"][..., i].copy() for i in range(3)]; poser(C, P, dep, J, f, sous); E["rgb"], E["alpha"], E["pos"] = C[..., :3], C[..., 3], np.stack(P, -1)
            return E
        finish.read_exr = read_exr; s = os.path.join(H, "..", "tools", "suite.py"); sys.argv = [s] + sys.argv[sys.argv.index("--") + 1:]; runpy.run_path(s, run_name="__main__")
