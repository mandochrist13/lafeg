"""Finition du plan A07 : la passe (bf_a07_fond) floue derrière la vitre, chaque lampe en rond de lumière ; à la fin la mise au point s'en va et les trois feux verts deviennent un seul grand rond, à la place du cadran de A08."""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *; import bf_commun as K, bf_passe as B, bf_a07_commun as C, bf_a05_fini as P5; from bf_reflets import distance; P5._MI.POIDS = None      # la bande de vitres de A05 n'est pas ici
GRAIN = .010; f4 = np.float32; EXPO = float(os.environ.get("EXPO", ".3")); X_FEUX = float(os.environ.get("X_FEUX", ".66")); R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def disque(im, d):
    """flou d'objectif : disque de diamètre d pixels ; les grands disques sont calculés en petit"""
    if d < .8: return im
    H, W = im.shape[:2]; k = max(1, int(d // 36)); q = im
    if k > 1: q = cv2.resize(im, (max(8, W // k), max(8, H // k)), interpolation=cv2.INTER_AREA)
    e = d * q.shape[1] / W; m = int(e / 2) + 2; q = cv2.copyMakeBorder(q, m, m, m, m, cv2.BORDER_REPLICATE); Y, X = np.mgrid[-m:m + 1, -m:m + 1]; n = np.clip(e / 2 + .5 - np.hypot(X, Y), 0, 1).astype(f4); q = cv2.filter2D(q, -1, n / n.sum(), borderType=cv2.BORDER_REPLICATE)[m:-m, m:-m]
    return q if k == 1 else cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
_x = {}
def _poussieres():
    """ce que le verre de l'objectif dessine dans un rond : une texture à peine visible, la même pour tous"""
    if "p" not in _x: q = cv2.GaussianBlur(np.random.default_rng(3).random((512, 512)).astype(f4), (0, 0), 5); _x["p"] = (q - q.mean()) / q.std()
    return _x["p"]
def ronds(cam, H, W, P, L, d, chat=.55):
    """lampes lointaines hors du point : un disque de diamètre d (pixels) et de clarté L (n, 3) chacune, comme un vrai objectif les fait : bord adouci sur un dixième du rayon, plus vif que le centre, liseré de couleur d'un pour cent, poussières, mangé vers les coins de l'image. Un bord net donne des pastilles collées"""
    S = np.zeros((H, W, 3), f4); e = C.ecran(dict(cam, res=[W, H]), P); r = float(d) / 2; b = max(1.6 * W / 1600, .10 * r); k = r * 1.02 + b + 2; T_ = _poussieres() * f4(.05 * min(1.0, 90 * W / 1600 / r) ** .8)
    for (x, y, z), l in zip(e, L):
        if z < 1 or l.max() < 1e-4: continue
        x, y = float(x * W - .5), float(y * H - .5); x0, x1, y0, y1 = max(0, int(x - k)), min(W, int(x + k) + 1), max(0, int(y - k)), min(H, int(y + k) + 1)
        if x0 >= x1 or y0 >= y1: continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(f4); q0 = np.hypot(X - x, Y - y); g = 1 + cv2.remap(T_, (X - x) / r * 200 + 256, (Y - y) / r * 200 + 256, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if chat: dx, dy = (x - W / 2) / W, (y - H / 2) / W; g = g * np.clip((r * 1.10 + b / 2 - np.hypot(X - x + dx * 2 * chat * r, Y - y + dy * 2 * chat * r)) / b, 0, 1)
        for c, a in enumerate((1.012, 1.0, .988)): q = q0 / a; m = np.clip((r + b / 2 - q) / b, 0, 1); S[y0:y1, x0:x1, c] += m * m * (3 - 2 * m) * (.74 + .42 * np.clip(q / r, 0, 1) ** 5) * g * f4(l[c])
    return S
def lueur(s, W):
    """un rond clair déborde un peu dans l'air humide"""
    return cv2.GaussianBlur(s, (0, 0), 10 * W / 1600) * .075 + cv2.GaussianBlur(s, (0, 0), 34 * W / 1600) * .045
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
    im = im * nuit(t); g = float(C.pas(fin, 3, 14)); S_ = B.SIGNAUX - (0, .3, 0); S_ = S_ + (S_.mean(0) - S_) * g                   # les trois ronds verts se rejoignent en grandissant : un seul bord net devient le cadran de A08
    q = [(B.REVERBERES[:, :3], K.CHAUD * .33, 1.9), (B.P_PANNEAU(P5.C.N_P), K.CHAUD * .045, 1.9), (B.P_FACADE(P5.C.N_FA), K.CHAUD * .075, 1.9), (B.FEU["g"], B.ROUGE * .30, 1.9), (B.FEU["d"], B.VERT * .18, 1.9), (B.LANTERNES(t, o)[1::2], B.ROUGE * .51, 1.9), (S_, B.feu(v, 1.28, .69), X_FEUX)]     # une lanterne sur deux : dix ronds se fondaient en une barre rouge qui bouchait la passe. Façade et panneau en retrait : ce sont les trois feux, puis le passage, qu'on regarde
    for P, c, x in q:                                                                    # de la lumière, qui s'ajoute ; ce qu'il y a dessous s'efface un peu pour qu'un rouge ne vire pas au rose sur la façade
        P = np.atleast_2d(P); c = np.asarray(c) * fin ** -x
        if c.max() < 1e-4: continue
        s = ronds(cam, H, W, P, np.broadcast_to(c, (len(P), 3)), d * W); m = s.max(-1, keepdims=True); im = im * (1 - np.clip(np.maximum(.8 * m, .45 * np.clip(m / c.max(), 0, 1) if x == X_FEUX else 0), 0, .75)) + s + lueur(s, W)
    return im
def fini(E, cam, f, d):
    t = C.T(f); H, W = E["rgb"].shape[:2]; al = np.clip(E["alpha"], 0, 1)[..., None].astype(f4); fg = np.concatenate([E["rgb"], al], -1).astype(f4); fb = C.flou_bord(t) * W
    M_ = np.asarray(cam["matrix"], float); av = ((E["pos"] - M_[:3, 3]) @ -M_[:3, 2]) if E.get("pos") is not None else np.zeros((H, W)); loin = cv2.GaussianBlur(cv2.dilate(((av > 1.72) | (np.abs(E["pos"]).sum(-1) < 1e-6)).astype(f4), np.ones((5, 5), np.uint8)), (0, 0), 1.6 * W / 1600)[..., None]
    fg[..., 3:] = fg[..., 3:] * (1 - loin) + cv2.GaussianBlur(fg[..., 3], (0, 0), 2.4 * W / 1600)[..., None] * loin                     # la couverture n'est pas débruitée : on la lisse là où l'objectif est flou
    if fb > .8: fg = np.concatenate([disque(fg[..., :3], fb), disque(fg[..., 3:], fb).reshape(H, W, 1)], -1)
    im = fg[..., :3] * nuit(t) + dehors(f, H, W) * (1 - fg[..., 3:]); im = im + np.array((.0016, .0027, .0052), f4); im = bloom(im.astype(f4), .12, (2, 6, 20, 70), 40); return to_display(vignette(im, .2), "AgX - Medium High Contrast", EXPO)
