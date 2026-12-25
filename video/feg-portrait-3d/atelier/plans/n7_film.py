"""n7_film.py <a-b[:pas]> <dossier des vues> <dossier de sortie> [--jobs N] [--force] : tire les images du film des sept vues fixes (201 à 207) et de la dernière vue animée (400 + f).
L'hélicoptère est immobile et l'on regarde un sol plat, exactement d'en haut : zoomer, c'est agrandir. Chaque image est un recadrage exact de la vue la plus serrée qui la contient
(échantillonnage double puis moyenne de surface), avec un fondu de quelques images au changement de vue ; le retour du soleil est le mélange des deux couches."""
import sys, os, time, argparse; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]; sys.dont_write_bytecode = True
import numpy as np, cv2; from concurrent.futures import ProcessPoolExecutor
import n7_commun as K, n7_fini as M; from finish import read_exr, frame_1080, save_png
W, Hh = 1920, 804; FONDU = 5; _v = {}


def contient(k, f):
    """le cadre du film à l'image f tient-il dans la vue k ?"""
    x, y, w, r = K.cadre(f); X, Y, V, R = K.vue(k); c, s = np.cos(r), np.sin(r); C, S = np.cos(R), np.sin(R); h = w * Hh / W; e = .004 * V
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, py = x + a * w / 2 * c - b * h / 2 * s - X, y + a * w / 2 * s + b * h / 2 * c - Y
        if abs(px * C + py * S) > V / 2 - e or abs(-px * S + py * C) > V * Hh / W / 2 - e: return False
    return True


CH = {f: max([k for k in range(len(K.PALIERS)) if contient(k, f)], default=0) for f in range(1, K.LAST + 1)}


def fenetre(h, w):
    """1 dans la fenêtre des gestes, 0 dehors, montée douce sur 2 % de la largeur"""
    x, y, V, _ = K.vue(len(K.PALIERS) - 1); a, b, e, g = K.FENETRE; X, Y = (np.arange(w) + .5) / w * V - V / 2 + x, (h / 2 - np.arange(h) - .5) / w * V + y; r = lambda q, u, v: np.clip(np.minimum(q - u, v - q) / (.02 * V) - .15, 0, 1); m = r(Y, e, g)[:, None] * r(X, a, b)[None]; return (m * m * (3 - 2 * m)).astype(np.float32)


def vue(n, d):
    """vue n° n (201… ou 400 + f) : ciel, soleil (ou None), hauteur des points"""
    if n not in _v:
        F_ = vue(207, d) if n > 400 else None                                                                # d'abord la vue 207 : la charger après viderait la mémoire de la vue n
        q = "%s/%04d.exr" % (d, n); E = read_exr(q if n < 400 or os.path.exists(q) else "%s/0207.exr" % d); p = "%s/couches/%04d.exr" % (d, n); _v[n] = (E["rgb"].astype(np.float32), read_exr(p)["rgb"].astype(np.float32) if os.path.exists(p) else None, E["pos"][..., 2].clip(-.2, 20).astype(np.float32))
        if n > 400:                                                                                         # fenêtre des gestes posée sur la dernière vue, bord fondu
            m = fenetre(*E["rgb"].shape[:2]); _v[n] = tuple(None if a is None else a * (1 - (m if a.ndim == 2 else m[..., None])) + b * (m if a.ndim == 2 else m[..., None]) for a, b in zip(F_, _v[n]))
        for q in [q for q in _v if q != n and (q > 400 or abs(q - n) > 1) and not (n > 400 and q == 207)]: del _v[q]
    return _v[n]


def recadrer(im, k, f, haut=.18):
    """cadre du film à l'image f, pris dans la vue k"""
    h, w = im.shape[:2]; x, y, l, r = K.cadre(f); X, Y, V, R = K.vue(k); c, s = np.cos(r - R), np.sin(r - R); C, S = np.cos(R), np.sin(R); dx, dy = x - X, y - Y; cx, cy = (dx * C + dy * S) / V * w + w / 2 - .5, h / 2 - .5 - (-dx * S + dy * C) / V * w; e = l / V * w / (2 * W)      # e : pixels de vue par pixel de sortie (sortie double)
    A = np.float32([[e * c, e * s, 0], [-e * s, e * c, 0]]); o = np.float32([W - .5, Hh - .5]); A[:, 2] = np.float32([cx, cy]) - A[:, :2] @ o
    b = cv2.warpAffine(im, A, (2 * W, 2 * Hh), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); b = cv2.resize(b, (W, Hh), interpolation=cv2.INTER_AREA)
    if haut and b.ndim == 3: b = b + haut * (b - cv2.GaussianBlur(b, (0, 0), 1.0))                          # un objectif de cette longueur, bien au point, est très piqué
    return np.maximum(b, 0) if b.ndim == 3 else b


def une(f, d, o):
    t0 = time.time(); k = CH[f]; f0 = min(q for q in CH if CH[q] == k); n = K.VUES[k]; a = min(1., (f - f0 + 1) / FONDU) if k else 1.
    if k == len(K.PALIERS) - 1 and f >= K.GESTES:                                                                # la dernière vue avec les gestes ; à l'essai, s'il en manque, la plus proche avant ; couche du ciel absente : celle de la vue 207
        V = [q for q in range(K.VIVES + K.GESTES, K.VIVES + f + 1) if os.path.exists("%s/couches/%04d.exr" % (d, q))]
        if V: n = V[-1]
        if n != K.VIVES + f: print("ATTENTION : vue %d absente, remplacée par %d" % (K.VIVES + f, n), flush=True)
    P = [(k, n, a)] + ([(k - 1, K.VUES[k - 1], 1 - a)] if a < 1 else []); L = [(q, [recadrer(x, i, f) if x is not None else None for x in vue(m, d)]) for i, m, q in P]
    ciel = sum(q * x[0] for q, x in L); Z = L[0][1][2]; so = None
    if any(x[1] is not None for _, x in L): so = L[0][1][1] if L[0][1][1] is not None else L[1][1][1]
    if len(L) > 1 and L[0][1][1] is not None and L[1][1][1] is not None: so = sum(q * x[1] for q, x in L)
    X, Y = M.sol(K.cadre(f), Hh, W); im = M.assembler(ciel, so, X, Y, Z, f); save_png("%s/fini_%04d.png" % (o, f), frame_1080(im, f, M.GRAIN), int(os.environ.get("BITS", 8))); print("FILM n7 %d (vue %d) %.1f s" % (f, n, time.time() - t0), flush=True)


def bloc(j):
    cv2.setNumThreads(1)
    for f in j[0]: une(f, *j[1:])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("images"); ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--force", action="store_true"); A = ap.parse_args(); os.makedirs(A.dst, exist_ok=True)
    r, _, p = A.images.partition(":"); a, _, b = r.partition("-"); L = [int(q) for q in r.split(",")] if "," in r else list(range(int(a), int(b or a) + 1, int(p or 1))); L = [f for f in L if A.force or not os.path.exists("%s/fini_%04d.png" % (A.dst, f))]
    n = max(1, len(L) // A.jobs + 1); J = [(L[i:i + n], A.src, A.dst) for i in range(0, len(L), n)]
    if A.jobs > 1 and len(L) > 3:
        with ProcessPoolExecutor(A.jobs) as ex: list(ex.map(bloc, J))
    else: [bloc(j) for j in J]
    print("FILM TERMINE", len(L))
