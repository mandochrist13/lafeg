"""Finition du plan A07 : la passe (bf_a07_fond) floue derrière la vitre, chaque lampe en rond de lumière ; à la fin la mise au point s'en va et les trois feux verts deviennent un seul grand rond, à la place du cadran de A08."""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *; import bf_commun as K, bf_passe as B, bf_a07_commun as C, bf_a05_fini as P5; from bf_reflets import distance
GRAIN = .010; f4 = np.float32; EXPO = float(os.environ.get("EXPO", ".3")); R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def disque(im, d):
    """flou d'objectif : disque de diamètre d pixels ; les grands disques sont calculés en petit"""
    if d < .8: return im
    H, W = im.shape[:2]; k = max(1, int(d // 36)); q = im
    if k > 1: q = cv2.resize(im, (max(8, W // k), max(8, H // k)), interpolation=cv2.INTER_AREA)
    e = d * q.shape[1] / W; m = int(e / 2) + 2; q = cv2.copyMakeBorder(q, m, m, m, m, cv2.BORDER_REPLICATE); Y, X = np.mgrid[-m:m + 1, -m:m + 1]; n = np.clip(e / 2 + .5 - np.hypot(X, Y), 0, 1).astype(f4); q = cv2.filter2D(q, -1, n / n.sum(), borderType=cv2.BORDER_REPLICATE)[m:-m, m:-m]
    return q if k == 1 else cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
def ronds(cam, H, W, P, L, d, chat=.55):
    """lampes lointaines hors du point : un disque de diamètre d (pixels) et de clarté L (n, 3) chacune, bord un peu plus vif, mangé par l'objectif vers les coins de l'image"""
    S = np.zeros((H, W, 3), f4); e = C.ecran(dict(cam, res=[W, H]), P); r = d / 2
    for (x, y, z), l in zip(e, L):
        if z < 1 or l.max() < 1e-4: continue
        x, y = x * W - .5, y * H - .5; x0, x1, y0, y1 = max(0, int(x - r - 2)), min(W, int(x + r + 3)), max(0, int(y - r - 2)), min(H, int(y + r + 3))
        if x0 >= x1 or y0 >= y1: continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(f4); q = np.hypot(X - x, Y - y); m = np.clip(r + .5 - q, 0, 1) * (.86 + .30 * np.clip(q / r, 0, 1) ** 7); dx, dy = (x - W / 2) / W, (y - H / 2) / W; m *= np.clip(r * 1.10 + .5 - np.hypot(X - x + dx * 2 * chat * r, Y - y + dy * 2 * chat * r), 0, 1) if chat else 1; S[y0:y1, x0:x1] += m[..., None] * l.astype(f4)
    return S
def lit_fond(f):
    """image du dehors, au même numéro, à défaut la plus proche : image brute, ou sa copie légère si suivi.py l'a déjà rangée"""
    no = lambda n: int(os.path.basename(n)[:4])
    for d in (os.environ.get("FOND", ""), "final/bf_a07_fond", "epreuves/bf_a07_fond"):
        q = ([p for p in glob.glob(os.path.join(R_, d, "[0-9]*.exr")) if os.path.getsize(p) > 1000 and "part" not in p] + glob.glob(os.path.join(R_, d + "_c", "[0-9]*.npz"))) if d else []
        if not q: continue
        p = min(sorted(q), key=lambda n: abs(no(n) - f)); g = no(p)
        if p.endswith(".exr"): return read_exr(p), g
        Z = np.load(p); h, w = Z["dist"].shape; cam = C.camera_port(C.T(g), w, h); r = cam_rays(cam, h, w)[0]; r = r / np.linalg.norm(r, axis=-1, keepdims=True); D = Z["dist"][..., None]; E = dict(rgb=Z["rgb"].astype(f4), alpha=Z["alpha"].astype(f4) / 255, pos=np.where(D > 0, np.asarray(cam["matrix"], float)[:3, 3] + r * D, 0).astype(f4))
        if "normal" in Z: E["normal"] = Z["normal"].astype(f4) / 127
        if "diffuse" in Z: E["diffuse color"] = (Z["diffuse"].astype(f4) / 255) ** 2
        return E, g
    return None, f
def nuit(t): k = float(np.clip((C.rond(t) / C.D0 - 3) / 14, 0, 1)); return np.array((1 - .58 * k, 1 - .50 * k, 1 - .36 * k), f4)      # quand tout se fond, l'image s'assombrit vers le bleu de A08 : il ne reste que le rond vert
def dehors(f, H, W):
    E, g = lit_fond(f); t = C.T(f); cam = C.camera_port(t, W, H); o, v = C.ouverture(t), C.vert(t); d = C.rond(t); fin = d / C.D0
    if E is None: im = np.zeros((H, W, 3), f4) + np.array((.012, .020, .036), f4)
    else:
        h, w = E["rgb"].shape[:2]; tg = C.T(g); im, _ = P5.decor(E, C.camera_port(tg, w, h), tg, C.ouverture(tg), C.vert(tg), petits=False, etoiles=.5); im = cv2.resize(disque(im, d * w), (W, H), interpolation=cv2.INTER_CUBIC)
    im = im * nuit(t); a, b = P5.C.lampes(t); q = [(B.SIGNAUX - (0, .3, 0), B.feu(v, .72, .40)), (B.FEU["g"][None], B.ROUGE * .50), (B.FEU["d"][None], B.VERT * .30), (B.LANTERNES(t, o), B.ROUGE * .46), (B.P_FACADE(P5.C.N_FA), K.CHAUD * .30), (B.P_PANNEAU(P5.C.N_P), K.CHAUD * .16), (B.REVERBERES[:, :3], K.CHAUD * .75)]
    for i, (P, c) in sorted(enumerate(q), key=lambda k: k[0] < 4):                      # d'abord les lampes chaudes, puis les feux de couleur, posés devant : un rouge ne vire pas au rose en passant sur une lampe
        P = np.atleast_2d(P); c = np.broadcast_to(c * fin ** (-.33 if i == 0 else -1.9), (len(P), 3))
        if i > 3: im = im + ronds(cam, H, W, P, c, d * W); continue
        n = ronds(cam, H, W, P, np.ones((len(P), 3)), d * W)[..., :1]; k = c.mean(0).astype(f4); im = im * (1 - np.clip(n, 0, 1) * (abs(2 * v - 1) if i == 0 else 1.0) * max(.85 * float(np.clip(1.6 - .6 * fin, 0, 1)), .45 if i == 0 else 0.0)) + np.where(n > 1, 1 + (n - 1) * .30, n) * k                  # n : nombre de ronds superposés
    return im
def fini(E, cam, f, d):
    t = C.T(f); H, W = E["rgb"].shape[:2]; al = np.clip(E["alpha"], 0, 1)[..., None].astype(f4); fg = np.concatenate([E["rgb"], al], -1).astype(f4); fb = C.flou_bord(t) * W
    M_ = np.asarray(cam["matrix"], float); av = ((E["pos"] - M_[:3, 3]) @ -M_[:3, 2]) if E.get("pos") is not None else np.zeros((H, W)); loin = cv2.GaussianBlur(cv2.dilate(((av > 1.72) | (np.abs(E["pos"]).sum(-1) < 1e-6)).astype(f4), np.ones((5, 5), np.uint8)), (0, 0), 1.6 * W / 1600)[..., None]
    fg[..., 3:] = fg[..., 3:] * (1 - loin) + cv2.GaussianBlur(fg[..., 3], (0, 0), 2.4 * W / 1600)[..., None] * loin                     # la couverture n'est pas débruitée : on la lisse là où l'objectif est flou
    if fb > .8: fg = np.concatenate([disque(fg[..., :3], fb), disque(fg[..., 3:], fb).reshape(H, W, 1)], -1)
    im = fg[..., :3] * nuit(t) + dehors(f, H, W) * (1 - fg[..., 3:]); im = im + np.array((.0016, .0027, .0052), f4); im = bloom(im.astype(f4), .12, (2, 6, 20, 70), 40); return to_display(vignette(im, .2), "AgX - Medium High Contrast", EXPO)
