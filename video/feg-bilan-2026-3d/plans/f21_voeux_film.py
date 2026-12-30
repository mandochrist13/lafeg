"""f21_voeux_film.py : assemble les couches calculées de f21_voeux et finit les images.
   venv/bin/python plans/f21_voeux_film.py <a-b[:pas] | 1,60,…> [--src final] [--out fini/f21_voeux] [--part i/n] [--refait] [--exr]
Couches (dossiers <src>/f21_voeux_<couche>/) : nuit, guirA, guirB, lampe, feu : quelques images clés (1, 95, 189, 283, 376) d'un décor immobile, recalées et mélangées entre elles (la caméra avance de 16 cm en tout) ;
voisins : la fenêtre seule (BORD), une image sur 8, et toutes les images pendant qu'elle se penche et qu'il hausse les épaules ; caméras de toutes les images dans son cams.json.
Chaque lumière est dosée par sa loi de f21_voeux_commun.py : lampe(f), souffle(f, g), feu(f). Décaler ALLUME, TEXTES, FEUX ou ACCORD ne demande donc AUCUN calcul de Blender ; décaler PENCHE, HAUSSE ou REDRESSE ne demande que la couche « voisins »."""
import sys, os, glob, json, time, argparse
H_ = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H_); sys.path[:0] = [os.path.join(B, "tools"), H_]
import numpy as np, cv2
import f21_voeux_fini as F, f21_voeux_commun as K, milieu as M
from finish import read_exr, frame_1080, save_png, cam_rays
from reproj import project, grid
DECOR = ("nuit", "guirA", "guirB", "lampe", "feu")
A = argparse.ArgumentParser(); A.add_argument("images"); A.add_argument("--src", default=os.path.join(B, "final")); A.add_argument("--out", default=os.path.join(B, "fini", "f21_voeux")); A.add_argument("--part", default="1/1"); A.add_argument("--refait", action="store_true"); A = A.parse_args()
q = A.images
if "-" in q: r, _, p = q.partition(":"); a, b = r.split("-"); fr = list(range(int(a), int(b) + 1, int(p or 1)))
else: fr = [int(x) for x in q.split(",")]
i, n = (int(x) for x in A.part.split("/")); k = -(-len(fr) // n); fr = fr[(i - 1) * k:i * k]; os.makedirs(A.out, exist_ok=True)
D = lambda c: os.path.join(A.src, "f21_voeux_" + c); num = lambda d: sorted(int(os.path.basename(x)[:4]) for x in glob.glob(d + "/[0-9][0-9][0-9][0-9].exr"))
CAMS = {}
for c in DECOR + ("voisins",): CAMS.update(json.load(open(D(c) + "/cams.json")))
CAMS.update({str(f): CAMS[str(K.LAST)] for f in range(K.LAST + 1, K.FILM + 1)})      # la caméra s'est arrêtée : même cadre jusqu'à la fin
CLES = sorted(set.intersection(*(set(num(D(c))) for c in DECOR))); VOIS = num(D("voisins")); assert CLES and VOIS, "couches manquantes"; print("images clés", CLES, "| voisins", len(VOIS), flush=True)
_k, _v = {}, {}


def pile(E): return np.concatenate([E["rgb"], E["alpha"][..., None]] + [E[c] for c in DECOR[1:]], -1).astype(np.float32), [("rgb", 3), ("alpha", 1)] + [(c, 3) for c in DECOR[1:]]
M._pile = pile
def cle(u):
    if u not in _k:
        for x in [x for x in _k if abs(x - u) > 200 or len(_k) > 2][:1]: _k.pop(x)
        E = read_exr(D("nuit") + "/%04d.exr" % u); E = {"rgb": E["rgb"], "pos": E["pos"], "alpha": E["alpha"]}
        for c in DECOR[1:]: E[c] = read_exr(D(c) + "/%04d.exr" % u)["rgb"]
        _k[u] = E
    return _k[u]
def voisins(u):
    if u not in _v:
        while len(_v) > 3: _v.pop(next(iter(_v)))
        E = read_exr(D("voisins") + "/%04d.exr" % u); _v[u] = (E["rgb"], E["pos"])
    return _v[u]
def recale(u, f):
    """image clé u de la fenêtre, vue de la caméra de l'image f (sans cela, le mélange de deux clés décalées d'un pixel ferait battre la netteté) ; plan des voisins : x = -3,40"""
    (c, P), ct = voisins(u), CAMS[str(f)]; h, w = c.shape[:2]
    if u == f: return c, P
    d, o = cam_rays(ct, h, w); t = np.where(d[..., 0] < -.05, (-3.40 - o[0]) / np.minimum(d[..., 0], -.05), 1.); Q = (o + d * t[..., None]).astype(np.float32); x0, y0, _ = project(Q, ct, h, w); x1, y1, _ = project(Q, CAMS[str(u)], h, w); gx, gy = grid(h, w)
    mx, my = (gx + x1 - x0).astype(np.float32), (gy + y1 - y0).astype(np.float32); return np.maximum(cv2.remap(c, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0), cv2.remap(P, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
def entre(L, f): u = max([x for x in L if x <= f] or [L[0]]); v = min([x for x in L if x >= f] or [L[-1]]); return u, v, (0. if u == v else (f - u) / (v - u))
def compose(n):
    """toutes les couches à l'image n du film, dosées → dictionnaire comme read_exr"""
    f, F0 = K.geste(n), max(1, K.temps(n)); ct = CAMS[str(f)]; u, v, t = entre(CLES, f)
    E = dict(cle(u)) if u == v else M.net(cle(u), CAMS[str(u)], cle(v), CAMS[str(v)], ct, t)
    rgb = E["rgb"] + E["guirA"] * K.souffle(F0, 0) + E["guirB"] * K.souffle(F0, 1); a, b, s = entre(VOIS, f); (ra, pa), (rb, pb) = recale(a, f), recale(b, f); fen = ra * (1 - s) + rb * s if a != b else ra; pf = pa if s < .5 else pb
    calc = cv2.erode((np.abs(pa).sum(-1) > 0).astype(np.uint8), np.ones((5, 5), np.uint8)); h, w = rgb.shape[:2]; r = max(3, int(w / 130)) | 1; ouv = cv2.morphologyEx((E["pos"][..., 0] < K.GAU - .175).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((r, r), np.uint8)); ouv[int(h * .8):] = 0
    m = cv2.GaussianBlur((cv2.dilate(ouv, np.ones((r, r), np.uint8)) & calc).astype(np.float32), (0, 0), w / 700.) * calc; rgb = rgb * (1 - m[..., None]) + fen * m[..., None]; P = np.where(m[..., None] > .5, pf, E["pos"])
    ciel = (P[..., 0] < -7.02).astype(np.uint8)
    f = F0      # les lumières, la poussière et les textes suivent le temps de la scène ; la caméra et les voisins, l'image calculée
    if K.nette(f) > 0:      # le petit éclat de ciel sous le toit du voisin, pris dans la couleur du toit
        nb, et, st, ce = cv2.connectedComponentsWithStats(ciel, connectivity=4)
        for q in range(1, nb):
            if st[q][4] < .0008 * h * w and .128 * w < ce[q][0] < .175 * w and ce[q][1] > .55 * h: t_ = K.nette(f) * cv2.GaussianBlur(cv2.dilate((et == q).astype(np.float32), np.ones((5, 5), np.uint8)) * (P[..., 0] < -3.2), (0, 0), .7)[..., None]; rgb = rgb * (1 - t_) + np.float32([.0035, .0045, .007]) * t_
    feu = E["feu"] * (1 - K.lisere(f) * cv2.GaussianBlur(ciel.astype(np.float32), (0, 0), .6))[..., None]      # la lueur du feu ne se pose que sur les corps : sans cela, un second liseré pointillé flottait à 3 px des silhouettes
    return {"rgb": (rgb + E["lampe"] * K.lampe(f) + feu * K.feu(f)).astype(np.float32), "pos": P.astype(np.float32), "alpha": np.maximum(E["alpha"], (m > .5).astype(np.float32))}, ct


for f in fr:
    p = "%s/fini_%04d.png" % (A.out, f)
    if os.path.exists(p) and not A.refait: continue
    t = time.time(); E, cam = compose(f); t1 = time.time(); im = F.fini(E, cam, K.temps(f), D("voisins"), g=K.geste(f)); save_png(p + ".part.png", frame_1080(im, f, F.GRAIN)); os.replace(p + ".part.png", p); print("FINI", f, "%.1f s de couches, %.1f s de finition" % (t1 - t, time.time() - t1), flush=True)
