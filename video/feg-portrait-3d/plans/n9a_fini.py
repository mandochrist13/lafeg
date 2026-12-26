"""Finition du plan n9a. Ordre : salle + lumière des anneaux, dosée place par place selon l'instant → mise au point de la salle → anneaux en bulles → air et poursuite → orateur → optique.
Suite (tools/suite.py --mode fixe) : la salle et la lumière des anneaux, immobiles, sont recalées d'une image à l'autre ; l'orateur est calculé à toutes les images (homme/)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np, cv2, n9a_commun as C, reproj as RP
GRAIN = .0096
E_ = lambda k, d: float(os.environ.get(k, d))
LAIT = np.array([.40, 1.0, .50], np.float32); FLOU = E_("FLOU", 23.)          # vert clair laiteux ; diamètre du flou de la salle, en pixels pour 1600 de large, le même du début à la fin; LUM = np.array([.2126, .7152, .0722], np.float32)
A0 = np.array(C.POURSUITE, np.float32); AX = np.array(C.VISE, np.float32) - A0; L0 = float(np.linalg.norm(AX)); AX /= L0; DEMI = math.tan(math.radians(3.25))
doux = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


# ------------------------------------------------------------------ mise au point
def disque(d):
    """noyau rond adouci de diamètre d (pixels)"""
    r = d / 2; n = int(math.ceil(r + 1)); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); k = np.clip(r + .5 - np.hypot(x, y), 0, 1); return k / k.sum()


def cercle(z, foc, W):
    """cercle de confusion (pixels) de ce qui est près de lui : le pupitre, la poussière. Optique de l'image 1 gardée jusqu'au bout : l'ouverture suit le recul de la caméra"""
    return 17.5 * W / 1600 * np.abs(z - foc) / z


def cercle_salle(z, foc, W):
    """la salle : même flou du premier au dernier rang et de la première à la dernière image, à peu de chose près"""
    return FLOU * W / 1600 * np.clip(1 - foc / np.maximum(z, foc + .5), .2, 1) ** .30


def flou(rgb, c):
    """quelques disques de tailles croissantes, mélangés selon le cercle de confusion de chaque pixel"""
    lo, hi = max(.8, float(np.percentile(c, .5))), max(.9, float(np.percentile(c, 99.5))); n = max(2, int(math.ceil(math.log(hi / lo) / math.log(1.35))) + 1) if hi / lo > 1.05 else 1; D = np.geomspace(lo, hi, n) if n > 1 else np.array([hi]); out = np.zeros_like(rgb)
    k = np.clip(np.log(np.clip(c, lo, hi) / lo) / math.log(hi / lo) * (n - 1), 0, n - 1) if n > 1 else np.zeros(c.shape, np.float32)
    for i, d in enumerate(D):
        w = np.clip(1 - np.abs(k - i), 0, 1).astype(np.float32)
        if w.max() > 0: out += (rgb if d < 1.05 else cv2.filter2D(rgb, -1, disque(d), borderType=cv2.BORDER_REPLICATE)) * w[..., None]
    return out


# ------------------------------------------------------------------ lecture des passes
_it, _ac = {}, {}
def lire(d, nom, f):
    p = "%s/%s/%04d.exr" % (d, nom, f); return read_exr(p) if os.path.exists(p) else None


_ho = {}
def orateur(d, f):
    """l'orateur, apaisé dans le temps : ses cheveux et sa laine sont moyennés avec les deux images voisines de chaque côté, recalées ; le bord de la silhouette reste celui de l'image"""
    for q in [q for q in _ho if q[0] != d or abs(q[1] - f) > 3]: del _ho[q]
    def une(k):
        if (d, k) not in _ho: _ho[(d, k)] = lire(d, "homme", k)
        return _ho[(d, k)]
    X = une(f)
    if X is None or E_("APAISE", 1) == 0: return X
    V = [une(k) for k in range(f - 2, f + 3)]
    if sum(v is not None for v in V) < 2: return X
    k = (cv2.erode(np.clip(X["alpha"], 0, 1).astype(np.float32), np.ones((3, 3), np.uint8)) > .995)[..., None]; return {**X, "rgb": np.where(k, temporal([None if v is None else v["rgb"].astype(np.float32) for v in V], 2, 2, .16), X["rgb"])}


def passe_anneaux(E, d, f, cam):
    """lumière des anneaux, tous allumés ; pour une image sautée, recalée depuis ses deux voisines comme la salle"""
    T = E["rgb"].shape[:2]; taille = lambda A: A if A.shape[:2] == T else cv2.resize(A, (T[1], T[0]), interpolation=cv2.INTER_LINEAR)      # cette passe est calculée en demi-définition au réglage final
    if "suite" not in E:
        A = lire(d, "anneaux", f)
        if A is not None: return taille(A["rgb"].astype(np.float32))
        if not os.path.isdir(d + "/anneaux"): return None
    have = sorted(int(x[:4]) for x in os.listdir(d + "/anneaux") if x[4:] == ".exr" and x[:4].isdigit()); cams = _it.setdefault("cams", json.load(open(d + "/cams.json")))
    def item(k):
        if k < 0 or k >= len(have): return None
        if k not in _it:
            Q = lire(d, "anneaux", have[k]); c = cams[str(have[k])]; P, miss = RP.fill_pos(Q, c); _it[k] = {"rgba": np.concatenate([Q["rgb"], np.ones(Q["rgb"].shape[:2] + (1,), np.float32)], -1).astype(np.float32), "P": P, "miss": miss, "cam": c, "f": have[k]}
            for q in [q for q in _it if isinstance(q, int) and abs(q - k) > 6]: del _it[q]
        return _it[k]
    def acc(k):
        if k not in _ac:
            L = [item(q) for q in range(k - 2, k + 3)]; _ac[k] = {**L[2], "rgba": RP.accum(L, 2, 2, .16)}
            for q in [q for q in _ac if abs(q - k) > 2]: del _ac[q]
        return _ac[k]
    a = max([k for k, x in enumerate(have) if x <= f], default=0); b = min([k for k, x in enumerate(have) if x >= f], default=len(have) - 1)
    if a == b: return taille(acc(a)["rgba"][..., :3])
    X, Y = acc(a), acc(b); h, w = X["rgba"].shape[:2]; return taille(np.maximum(RP.middle(X, Y, cam, h, w, (f - have[a]) / (have[b] - have[a]))["rgba"][..., :3], 0).astype(np.float32))


# ------------------------------------------------------------------ anneaux
def allumage(P, f):
    """éclat de l'anneau le plus proche, pour chaque point de la salle : la lueur suit son micro, place par place"""
    x, y = P[..., 0], P[..., 1] - C.YC; R = np.hypot(x, y); a = np.arctan2(x, y); i = np.clip(np.round((R - C.R0 - .12) / C.PAS), 0, C.N - 1).astype(np.int32); out = np.zeros(R.shape, np.float32)
    for r in range(C.N):
        k = C.P_["rang"] == r; m = i == r
        if m.any(): out[m] = np.interp(a[m], C.P_["a"][k], C.allume(f, C.P_["f"][k]) * (.30 + .95 * C.P_["force"][k]))
    return out


def anneaux(shape, cam, f, dist, foc):
    """chaque anneau : un grand disque laiteux, de taille et de force inégales, coupé en amande vers les bords, caché par ce qui passe devant"""
    H, W = shape; Q = C.P_; e = C.allume(f, Q["f"]) * (~Q["vide"]) * Q["force"]; x, y, d = RP.project(C.BULLES, cam, H, W); out = np.zeros((H, W, 3), np.float32); q = W / 1600; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; D = np.linalg.norm(C.BULLES - o, axis=1); m_ = 45 * q
    for k in np.flatnonzero((e > .004) & (x > -m_) & (x < W + m_) & (y > -m_) & (y < H + m_)):
        i, j = int(np.clip(round(float(x[k])), 0, W - 1)), int(np.clip(round(float(y[k])), 0, H - 1)); n = max(1, round(3 * q)); w = dist[max(0, j - n):j + n + 1, max(0, i - n):i + n + 1]; vu = float(np.mean(w > D[k] - .30))
        if vu <= .02: continue
        a, b = float(e[k]), Q["alea"][k]; r = Q["taille"][k] * q / 2; n = int(math.ceil(r + 2)); X, Y = np.meshgrid(np.arange(int(x[k]) - n, int(x[k]) + n + 2), np.arange(int(y[k]) - n, int(y[k]) + n + 2)); dx, dy = (W / 2 - x[k]) / (W / 2), (H / 2 - y[k]) / (W / 2)
        g = np.hypot(X - x[k], Y - y[k]); bd = max(1.0, 4.2 * q); m = np.clip((r - g) / bd + .5, 0, 1) * np.clip((1.16 * r - np.hypot(X - x[k] - dx * r * .72, Y - y[k] - dy * r * .72)) / bd + .5, 0, 1); u = np.clip(g / r, 0, 1); w_ = X * .10 / q + 40 * b[4], Y * .10 / q + 40 * b[5]; m = m * (1.06 - .34 * u ** 2 + .16 * u ** 6) * (1 + .03 * np.cos(u * 15 + 6 * b[0]) + .07 * np.sin(w_[0] + 2.1 * np.sin(w_[1])) * np.cos(w_[1] * 1.3 + b[1] * 6))      # plus claire au cœur, un léger voile de grain et d'anneaux, comme un vrai objectif
        t = LAIT * (1 - .30 * b[2]) + np.array([.92, 1.0, .86], np.float32) * .30 * b[2]; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); fort = float(np.clip((a - .45) / .75, 0, 1)); k_ = (fort * .75 * np.exp(-(u / .62) ** 2))[ok][:, None]; out[Y[ok], X[ok]] += (m[ok] * (E_("ECLAT", .66) * vu * a ** 1.22))[:, None] * (t * (1 - k_) + np.array([1.05, 1.18, 1.0], np.float32) * k_)
    return out


def halo(G, W):
    """lueur pâle autour de chaque groupe : diffusion dans l'air et dans l'objectif"""
    q = W / 1600; out = np.zeros_like(G)
    for r, a in ((12, .16), (34, .16), (95, .16)):
        s = max(1, int(r * q // 3)); b = cv2.GaussianBlur(cv2.resize(G, (G.shape[1] // s, G.shape[0] // s), interpolation=cv2.INTER_AREA), (0, 0), max(.6, r * q / s), borderType=cv2.BORDER_REPLICATE); out += a * cv2.resize(b, (G.shape[1], G.shape[0]), interpolation=cv2.INTER_LINEAR)
    return out


# ------------------------------------------------------------------ le logo de la FEG, au fond
_lg = {}
def logo(shape, cam, f, dist):
    """le logo officiel (sans sa ligne de texte), en lettres lumineuses au mur du fond : posé en perspective, un peu flou mais lisible, et sa lueur sur les lames de bois"""
    H, W = shape; q = W / 1600
    if not _lg: a = cv2.imread((os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-kit/assets/img/feg-logo-white.png"), -1)[:752, :, 3].astype(np.float32) / 255; _lg["a"] = cv2.copyMakeBorder(a, 24, 24, 24, 24, cv2.BORDER_CONSTANT)
    a = _lg["a"]; h, w = a.shape; e = C.LOGO_H / 752; an = C.LOGO_A; c, s = math.cos(an), math.sin(an); R0 = C.RF - .10; coin = [(-w / 2 * e, h / 2 * e), (w / 2 * e, h / 2 * e), (w / 2 * e, -h / 2 * e), (-w / 2 * e, -h / 2 * e)]; P = np.array([(R0 * s + u * c, C.YC + R0 * c - u * s, C.LOGO_Z + v) for u, v in coin], np.float32)
    x, y, z = RP.project(P, cam, H, W); ss = 3; M = cv2.getPerspectiveTransform(np.array([(0, 0), (w, 0), (w, h), (0, h)], np.float32), np.stack([x * ss, y * ss], 1).astype(np.float32)); m = cv2.warpPerspective(a, M, (W * ss, H * ss), flags=cv2.INTER_AREA); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)
    n = cv2.filter2D(m, -1, disque(max(1.2, E_("FLOU_LOGO", 6.0) * q)), borderType=cv2.BORDER_REPLICATE); L = sum(k * cv2.GaussianBlur(m, (0, 0), r * q) for r, k in ((9, .16), (28, .15), (80, .11)))
    return (n * E_("LOGO", 1.25) + L)[..., None] * np.array([.86, 1.0, .84], np.float32) * C.logo(f)


def vie(rgb, cam, f, dist, foc):
    """le public respire : chaque tête, chaque buste glisse d'un ou deux centimètres, à son rythme ; quelques-uns se redressent quand leur micro s'allume"""
    H, W = rgb.shape[:2]; Q = C.P_; k = np.flatnonzero(~Q["vide"]); al = Q["alea"][k]; R = C.rayon(Q["rang"][k]) + C.TETE_R; T = C.monde(R, Q["a"][k], C.gradin(Q["rang"][k]) + 1.13); x, y, z = RP.project(T.astype(np.float32), cam, H, W); t = f / 24; e = C.allume(f, Q["f"][k])
    dx = (.012 * np.sin(t * (1.1 + 1.3 * al[:, 0]) + 6.28 * al[:, 1]) + .008 * np.sin(t * (2.6 + 1.9 * al[:, 2]) + 6.28 * al[:, 3])) / z * cam["fx"] * W; dy = (-.010 * np.clip(e, 0, 1) * (al[:, 5] > .4) + .006 * np.sin(t * (1.5 + al[:, 4]) + 6.28 * al[:, 5])) / z * cam["fx"] * W; r = .21 / z * cam["fx"] * W; s = 4; h, w = H // s, W // s; F = np.zeros((h, w, 2), np.float32); S = np.full((h, w), .35, np.float32)
    ok = (x > -80) & (x < W + 80) & (y > -80) & (y < H + 80)
    for X, Y, a, b, q in zip(x[ok] / s, y[ok] / s, dx[ok], dy[ok], np.maximum(r[ok] / s, .8)):
        n = int(math.ceil(2.4 * q)); x0, x1, y0, y1 = max(0, int(X) - n), min(w, int(X) + n + 1), max(0, int(Y) - n), min(h, int(Y) + n + 1)
        if x1 <= x0 or y1 <= y0: continue
        g = np.exp(-(((np.arange(x0, x1) - X) / q) ** 2)[None] - (((np.arange(y0, y1) - Y) / (1.5 * q)) ** 2)[:, None]).astype(np.float32); F[y0:y1, x0:x1] += g[..., None] * np.array([a, b], np.float32); S[y0:y1, x0:x1] += g
    F /= np.maximum(S, 1)[..., None]; F = cv2.resize(F, (W, H), interpolation=cv2.INTER_LINEAR); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); return cv2.remap(rgb, X - F[..., 0], Y - F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# ------------------------------------------------------------------ le public, relevé avant le flou
LUM = np.array([.2126, .7152, .0722], np.float32)
rampe = lambda x, a, b: doux((x - a) / (b - a))


def normales(P):
    """orientation de chaque point, tirée des positions voisines ; sans valeur sur les contours"""
    dx, dy = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(dy, dx); return (N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)).astype(np.float32)


def public(rgb, P, o):
    """la salle est pleine : plateaux des tables éteints, épaules et têtes relevées, une part différente à chaque place, et un liseré froid venu du fond sur le haut des corps. Puis la porte entrouverte, moins vive, et la lumière qu'elle pose sur les marches"""
    x, y, z = P[..., 0], P[..., 1] - C.YC, P[..., 2]; R = np.hypot(x, y); a = np.arctan2(x, y); i = np.clip(np.round((R - C.R0 - .26) / C.PAS), 0, C.N - 1).astype(np.int32); r = R - C.rayon(i); h = z - C.gradin(i); dans = (R < C.RF - .25) & (np.abs(a) < C.OUV + .1)
    table = rampe(h, .690, .706) * (1 - rampe(h, .772, .790)) * (r < .27) * dans; gens = rampe(h, .775, .830) * (1 - rampe(h, 1.55, 1.70)) * (r > -.30) * dans; part = np.zeros(R.shape, np.float32)
    for k in range(C.N):
        q = np.flatnonzero(C.P_["rang"] == k); m = i == k
        if not m.any(): continue
        A = C.P_["a"][q]; t = np.argsort(A); q, A = q[t], A[t]; j = np.searchsorted((A[1:] + A[:-1]) / 2, a[m]); al = C.P_["alea"][q]; part[m] = np.where(C.P_["vide"][q], .18, .60 + .85 * al[:, 5] ** 1.4)[j]
    N = normales(P); vers = o - P; N = np.where((N * vers).sum(-1, keepdims=True) < 0, -N, N); s, c = np.sin(a), np.cos(a); haut = np.clip(.92 * N[..., 2] + .30 * (N[..., 0] * s + N[..., 1] * c), 0, 1) ** 1.6
    g = 1 - table * (1 - E_("TABLES", .32)) - (h < .69) * dans * (1 - E_("FACADES", .72)); rgb = rgb * g[..., None]
    m = (gens * dans).astype(np.float32); q = rgb.shape[1] / 1600; b = rgb + (m * E_("MASSE", .008) * (1 - rampe(rgb @ LUM, .003, .018)))[..., None] * np.array([.80, .86, 1.0], np.float32); w = rampe(C.RF - R, 5, 9); M = sum(cv2.GaussianBlur(b * m[..., None], (0, 0), t * q) / (cv2.GaussianBlur(m, (0, 0), t * q)[..., None] + .02) * v[..., None] for t, v in ((4, 1 - w), (8, w)))
    rgb = rgb + ((b + (M - b) * E_("RONDEUR", .60)) * (part * E_("GENS", 1.6))[..., None] + (part * haut * E_("LISERE", .034))[..., None] * np.array([.70, .82, 1.0], np.float32) + (part * rampe(h, 1.03, 1.12) * E_("TETES", .014))[..., None] * np.array([1.0, .74, .60], np.float32)) * m[..., None]      # des corps pleins et arrondis : visages et vestes sombres ne creusent plus d'anneaux
    L = rgb @ LUM; porte = (R > C.RF - .45) & (np.abs(a + C.ALLEE) * R < 1.3) & (z > C.ZF - .1) & (z < C.ZF + 2.4); foyer = porte * rampe(L, .12, .40); rgb = rgb * (1 - foyer * (1 - E_("PORTE", .26) * (1.7 - 1.25 * rampe(z - C.ZF, .35, 2.15))))[..., None]      # plus claire près du sol, éteinte vers le linteau
    e = (a + C.ALLEE) * R; n = np.exp(-((e - .05) / .42) ** 2) * np.exp(-np.maximum(C.RF - R, 0) / 1.9) * (h < .45) * (np.clip(N[..., 2], 0, 1) + .35 * np.clip(-(N[..., 0] * s + N[..., 1] * c), 0, 1)); return rgb + (n * E_("NAPPE", .75))[..., None] * np.array([1, .66, .36], np.float32), foyer


# ------------------------------------------------------------------ reprises sur l'orateur et son pupitre
PX, PY, PZ, PA = .045, .285, 1.085, math.radians(11)      # le plateau du pupitre (n9a_pupitre.py)
LT, LV = np.array([.352, .605, 1.468]), np.array([PX + .10, PY + .10 * math.cos(PA) - .015 * math.sin(PA), PZ + .10 * math.sin(PA) + .015 * math.cos(PA)])      # la lampe de lecture : ouverture de la cloche, point éclairé
_bo = {}
def veine(x, u):
    """le fil du bois, repris sur la photographie de l'okoumé : rapport à la teinte moyenne"""
    if not _bo:
        t = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib/texture/okoume_veneer/okoume_veneer_diff_4k.jpg")).astype(np.float32).mean(-1); t = cv2.resize(t, (512, 512), interpolation=cv2.INTER_AREA); t = np.tile(t, (2, 2)); _bo["t"] = np.clip(t / cv2.GaussianBlur(t, (0, 0), 40), .5, 1.6)
    k = 512 / .95; return cv2.remap(_bo["t"], (np.mod(u + .13, .95) * k).astype(np.float32), (np.mod(x + .62, .95) * k).astype(np.float32), cv2.INTER_LINEAR)


def plein(P, a):
    """positions sûres : chaque point du contour, ou hors de l'orateur, prend celle du point plein le plus proche (sur le contour, la position calculée est un mélange et trouait les masques)"""
    m = a > .996
    if not m.any(): return P
    d, lab = cv2.distanceTransformWithLabels((~m).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); j, i = np.nonzero(m); T = np.zeros((lab.max() + 1, 3), np.float32); T[lab[j, i]] = P[j, i]; return np.where((m | ((d > 2.4) & (a > .02)))[..., None], P, T[lab])      # une tige plus fine qu'un pixel garde sa propre position


def segment(P, a, b):
    """distance de chaque point au segment a-b, et position le long de lui (0..1)"""
    d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1), t


BONNETTES = [(lambda q, x: (q - x * .037, q + x * .029))(np.array(q), np.array(x) / np.linalg.norm(x)) for q, x in (((.150, .470, 1.512), (-.35, -.86, .36)), ((.222, .520, 1.470), (-.50, -.80, .30)))]


_gr = {}
def grain_cheveux(Ph, f):
    """grain fin des cheveux ras (mèches de 3 à 6 mm, un peu couchées), accroché au crâne et suivant ses petits mouvements : bruit lisse, centré sur 0"""
    if not _gr: v = np.random.default_rng(31).normal(size=(48, 48, 48)).astype(np.float32); _gr["v"] = v / v.std()
    v, t = _gr["v"], f / 24; c, s = math.cos(-math.radians(.9 * math.sin(t * .9 + 2.2))), math.sin(-math.radians(.9 * math.sin(t * .9 + 2.2))); x, y = Ph[:, 0] - .004 * math.sin(t * .83 + .4), Ph[:, 1] - .003 * math.sin(t * 1.1); p = np.stack([x * c - y * s, x * s + y * c, Ph[:, 2]], -1); out = 0
    for e, k in ((.0030, .75), (.0058, .55)):
        u = p / np.array([e, e, e * 1.5]) + 100; i = np.floor(u).astype(int); w = u - i; w = w * w * (3 - 2 * w)
        for b in range(8): o = np.array([b & 1, b >> 1 & 1, b >> 2]); j = (i + o) % 48; out = out + k * np.prod(np.where(o, w, 1 - w), -1) * v[j[:, 0], j[:, 1], j[:, 2]]
    return out


def reprises(Q, Ph, a, W, g, f):
    """bois sombre et veiné sous un vernis moins luisant, lampe de lecture baissée, bonnettes de mousse noire, col adouci, manche bleu nuit. Q : couleur de l'orateur ; → couleur, masques des deux bonnettes"""
    q = W / 1600; x, y, z = Ph[..., 0], Ph[..., 1], Ph[..., 2]; ok = a > .02; L = Q @ LUM
    # --- pupitre
    c, s = math.cos(PA), math.sin(PA); u, h, l = (y - PY) * c + (z - PZ) * s, -(y - PY) * s + (z - PZ) * c, np.abs(x - PX); loin = ok & (y > .26)
    bord = (l > .458) | (u > .497); m = (loin & (h > -.05) & (h < np.where(bord, .022, .0028)) & (u > .008) & (l < .50) & (u < .54)).astype(np.float32); laiton = (Q[..., 2] < .30 * Q[..., 0]) & (l > .415) & ~bord; m = cv2.GaussianBlur(m * ~laiton, (0, 0), .7 * q)
    v = np.where(bord, 1.0, veine(x - PX, u)) ** E_("VEINE", 3.4); Lb = E_("BOIS", .046) * (np.maximum(L, 1e-4) / .22) ** .62 * v; B = Lb[..., None] * np.array([1.80, .84, .43], np.float32) / 1.015; Q = Q * (1 - m[..., None]) + B * a[..., None] * m[..., None]
    doc = loin & (h > .0025) & (h < .045) & (u > 0) & (u < .20) & (x > PX - .28) & (x < PX + .24); Q = Q * (1 - doc * .84)[..., None]
    # --- lampe de lecture
    d, _ = segment(Ph, LT, LT + (LT - LV) / np.linalg.norm(LT - LV) * .05); k = (loin & (d < .055)) * rampe(L, .35, 1.6); Q = Q * (1 - k[..., None] * (1 - E_("LAMPE", .28) * np.array([1.0, .84, .62], np.float32)))
    # --- mousse des micros
    M = []; ax = (BONNETTES[0][1] - BONNETTES[0][0]); ax = ax / np.linalg.norm(ax); v_ = Ph - np.array(C.MICRO); t_ = -(v_ @ ax); rr = np.linalg.norm(v_ + t_[..., None] * ax, axis=-1); an = (loin & (np.abs(t_) < .0046) & (rr > .0092) & (rr < .0175)).astype(np.float32); an = cv2.GaussianBlur(an, (0, 0), .7 * q)      # l'anneau calculé, au col de la première bonnette : un croissant net que la mousse ne doit pas éteindre
    for A, D in BONNETTES: d, _ = segment(Ph, A, D); m = (loin & (d < .0225)).astype(np.float32); M.append(m); Q = Q * (1 - m * (1 - E_("MOUSSE", .42) / (1 + 1.6 * np.maximum(L, 0)) * (1 - .62 * min(g, 1))))[..., None]      # sa mousse reste noire quand il s'allume
    Q = Q * (1 - an * min(g, 1))[..., None] + (an * np.clip(a, 0, 1) * g * E_("ANNEAU", 5.0))[..., None] * np.array([1, .80, .50], np.float32)
    # --- col de chemise
    t = 6 * q * 1.75 / max(.6, float(_dc[0])); L = Q @ LUM; m = ok & (y < .075) & (x < .125) & (z > 1.500) & (z < 1.592) & (Q[..., 2] > .80 * Q[..., 0]); m = cv2.GaussianBlur(m * rampe(L, .045, .095), (0, 0), .8 * q); b = cv2.GaussianBlur(m, (0, 0), t); pli = 1 + .09 * np.sin(x * 118 + z * 210) + .07 * np.sin(x * 47 - z * 130 + 1.1)
    Q = Q * (1 - m[..., None] * (1 - (E_("COL", .52) * (.42 + .70 * np.clip((b - .35) / .5, 0, 1)) * pli)[..., None] * np.array([1.10, 1.0, .86], np.float32)))
    # --- cheveux : la bande que la poursuite éclaire paraît lisse dès que la caméra s'éloigne ; un grain fin l'y rompt
    k = ok & (z > 1.662) & (y < .12); k[k] = L[k] > .06; e = E_("GRAIN_CHEVEUX", .24) * float(rampe(_dc[0], 1.5, 2.3))
    if e > 0 and k.any(): n = np.zeros_like(L); n[k] = np.clip(grain_cheveux(Ph[k], f), -2.2, 1.8) * rampe(L[k], .06, .20); Q = Q * np.exp(e * n)[..., None]
    # --- veston : la lumière de la poursuite reste celle d'un drap bleu nuit, à bord doux, et s'éteint vers le coude
    L = Q @ LUM; ve = (ok & (y < .27)).astype(np.float32) * np.maximum(1 - rampe(z, 1.492, 1.508), (z < 1.60) * rampe(np.abs(x - .03), .092, .118) * (1 - rampe(y, .050, .070))).astype(np.float32) * (1 - m); w = cv2.GaussianBlur(ve, (0, 0), 1.3 * t) + 1e-3; D = cv2.GaussianBlur(Q * ve[..., None], (0, 0), 1.3 * t) / w[..., None]; Ld = D @ LUM; wc = cv2.GaussianBlur(ve, (0, 0), 3.2 * t) + 1e-3; bas = (ve * (1 - rampe(z, 1.38, 1.47)))[..., None]; D = D * (1 - bas) + cv2.GaussianBlur(Q * ve[..., None], (0, 0), 3.2 * t) / wc[..., None] * bas; Ld = D @ LUM; k = ve * np.maximum(rampe(Ld, .018, .070), rampe(L, .018, .050)); k = np.maximum(k, ve * bas[..., 0] * rampe(x, .215, .262)); bas2 = 1 - bas[..., 0] * (1 - rampe(y, -.014, .024)); dt = (.35 - .20 * bas); Q2 = Q * dt + D * (1 - dt) * a[..., None]; L2 = np.maximum(Q2 @ LUM, 1e-5)
    n = E_("MANCHE", 1.3) * (.42 + .58 * rampe(z, 1.22, 1.47)) * bas2 * L2 / (1 + 1.2 * L2); T = Q2 / L2[..., None] * .40 + np.array([.86, 1.0, 1.42], np.float32) * .60; Q = Q * (1 - k[..., None]) + T * n[..., None] * k[..., None]
    return np.maximum(Q, 0).astype(np.float32), M + [cv2.dilate(an, np.ones((3, 3), np.uint8))]


def couches(q, loin, W):
    """le pupitre, puis l'homme : la limite entre les deux, franche au pixel près dans la passe, est lissée sur un pixel et demi (la manche ne fait plus de marches contre le bois)"""
    g = lambda x: cv2.GaussianBlur(x, (0, 0), .9 * W / 1600); occ = (q[..., 3] > .02).astype(np.float32); h, p = (~loin).astype(np.float32) * occ, loin.astype(np.float32) * occ; s = np.where(occ > 0, g(h) / np.maximum(g(occ), 1e-3), 0)[..., None]; ext = lambda m: np.where(m[..., None] > 0, q, g(q * m[..., None]) / np.maximum(g(m), 1e-3)[..., None] * (g(m) > .02)[..., None]); return ext(p) * np.maximum(loin[..., None], (s < .985) * occ[..., None]), ext(h) * s


_dc = [1.4]
# ------------------------------------------------------------------ air et poursuite
_om = {}
def ombre(d):
    """silhouette de l'orateur et du pupitre, vue du projecteur (plan y = .05), de plus en plus floue"""
    if d not in _om:
        p = d + "/homme_ombre.npz"
        if not os.path.exists(p): _om[d] = None
        else: z = np.load(p); m = z["m"].astype(np.float32); _om[d] = (np.stack([cv2.GaussianBlur(m, (0, 0), s) for s in (.6, 1.5, 3, 6, 12)]), float(z["p"]), float(z["x0"]), float(z["z0"]))
    return _om[d]


def poursuite(cam, dist, f, d, n=64, sc=4):
    """lumière de la poursuite diffusée par l'air, le long de chaque rayon : cône doux, volutes lentes, ombre portée de l'orateur"""
    H, W = dist.shape; h, w = H // sc, W // sc; R, o = cam_rays(cam, h, w); R = R.astype(np.float32); D = np.minimum(cv2.resize(dist, (w, h), interpolation=cv2.INTER_NEAREST), 26.0); jit = np.random.default_rng(50 + f).random((h, w), np.float32); L = np.zeros((h, w), np.float32); vol = noise3(4); S = ombre(d); mu = np.clip(-(R @ AX), -1, 1); g = .72; ph = .18 + .82 * (1 - g * g) / np.power(1 + g * g - 2 * g * mu, 1.5) / 6.0
    for i in range(n):
        a, b = (i / n) ** 1.8, ((i + 1) / n) ** 1.8; s = D * (a + (b - a) * jit); ds = D * (b - a); q = o + R * s[..., None]; v = q - A0; t = v @ AX; rho = np.sqrt(np.maximum((v * v).sum(-1) - t * t, 0)); te = np.maximum(t, 0) + 1.9; k = doux((1 - rho / (te * DEMI)) / .55) * (t > 0) * (L0 / te) ** 2
        fum = sample3(vol, (q + np.array([.010, .003, -.006], np.float32) * f) / 3.4 * 64) * .6 + sample3(vol, (q * 2.9 + np.array([.016, -.006, -.014], np.float32) * f) / 3.4 * 64 + 17) * .4; k = k * (.35 + 1.3 * fum)
        if S is not None:
            P, p, x0, z0 = S; m = q[..., 1] < .05; c = np.where(m, (.05 - A0[1]) / np.minimum(v[..., 1], -1e-3), 1.0); X, Z = A0[0] + v[..., 0] * c, A0[2] + v[..., 2] * c; u = np.clip((X - x0) / p, 0, P.shape[2] - 1).astype(np.int32); j = np.clip((Z - z0) / p, 0, P.shape[1] - 1).astype(np.int32); niv = np.clip((.05 - q[..., 1]) * 1.6, 0, 4).astype(np.int32); k = k * (1 - np.where(m, P[niv, j, u], 0))
        L += k * ds
    L = L * ph; ld = np.log1p(D); L = joint_blur(L[..., None], ld, 4, .25); return cv2.resize(cv2.GaussianBlur(L, (0, 0), 1.0), (W, H), interpolation=cv2.INTER_CUBIC)


def poussieres(shape, cam, f, dist, foc, n=420):
    """grains de poussière qui dérivent dans le cône, entre l'orateur et le milieu de la salle : visibles seulement dans la lumière, en petites bulles pâles"""
    H, W = shape; q = W / 1600; g = np.random.default_rng(77); t = L0 - .4 - 9.5 * g.random(n) ** .8; u = np.cross(AX, (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(u, AX); r, a = 1.25 * np.sqrt(g.random(n)), math.tau * g.random(n); P = A0 + t[:, None] * AX + (r * np.cos(a))[:, None] * u + (r * np.sin(a))[:, None] * v; s = f / 24; h1, h2, h3 = math.tau * g.random((3, n))
    P = P + np.stack([.030 * s + .05 * np.sin(s * .7 + h1), -.022 * s + .04 * np.sin(s * .5 + h2), .016 * s + .04 * np.sin(s * .8 + h3)], 1) * (.5 + g.random(n))[:, None]; V = P - A0; t = V @ AX; rho = np.sqrt(np.maximum((V * V).sum(1) - t * t, 0)); k = doux((1 - rho / ((t + 1.9) * DEMI)) / .55) * (.25 + g.random(n) ** 3 * 1.6); x, y, z = RP.project(P.astype(np.float32), cam, H, W); G = np.zeros((H, W, 3), np.float32)
    for i in np.flatnonzero((k > .02) & (z > .9) & (x > 0) & (x < W - 1) & (y > 0) & (y < H - 1)):
        if dist[int(y[i]), int(x[i])] < z[i]: continue
        R = min(math.hypot(float(cercle(z[i], foc, W)) / 2, 1.1 * q), 15 * q); m = int(math.ceil(R + 1.5)); X, Y = np.meshgrid(np.arange(int(x[i]) - m, int(x[i]) + m + 2), np.arange(int(y[i]) - m, int(y[i]) + m + 2)); c = np.clip(R + .5 - np.hypot(X - x[i], Y - y[i]), 0, 1); ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); G[Y[ok], X[ok]] += (c[ok] * min(k[i] * 20 * q * q / z[i] ** 2 / max(c.sum(), 1), .10))[:, None] * np.array([1, .84, .62], np.float32)
    return G * E_("POUSSIERE", 1.0)


def eclat(shape, cam, dist, foc):
    """la lentille du projecteur, vue de face : un disque chaud et sa diffusion dans l'objectif"""
    H, W = shape; q = W / 1600; x, y, z = (float(v[0]) for v in RP.project(A0[None], cam, H, W)); G = np.zeros((H, W, 3), np.float32)
    if not (-60 * q < x < W + 60 * q and -60 * q < y < H + 60 * q): return G
    r = math.hypot(float(cercle_salle(z, foc, W)) / 2, .13 / z * cam["fx"] * W); X, Y = np.meshgrid(np.arange(W), np.arange(H)); g = np.hypot(X - x, Y - y); m = np.clip(r + .5 - g, 0, 1).astype(np.float32); L = np.zeros((H, W), np.float32)
    for s, a in ((9, .35), (28, .10), (90, .030), (260, .012)): L += a / (1 + (g / (s * q)) ** 2) ** 1.5
    for t in np.radians((17, 77, 137)):                                      # fines aigrettes du diaphragme
        u, v = (X - x) * math.cos(t) + (Y - y) * math.sin(t), -(X - x) * math.sin(t) + (Y - y) * math.cos(t); L += .045 * np.exp(-np.abs(v) / (1.8 * q)) / (1 + (u / (20 * q)) ** 2)
    return (m * 3.2 + L * 2.2)[..., None] * np.array([1, .84, .62], np.float32) * E_("LENTILLE", 1.0)


def fini(E, cam, f, d):
    rgb, P = E["rgb"].astype(np.float32), E["pos"].astype(np.float32); H, W = rgb.shape[:2]; M = np.asarray(cam["matrix"], np.float32); o = M[:3, 3]; dist = np.linalg.norm(P - o, axis=-1).astype(np.float32); prof = np.maximum(-((P - o) @ M[:3, :3])[..., 2], 1.0); foc = C.chemin(f)[2]
    rgb, foyer = public(rgb * E_("SALLE", 1.0), P, o); A = passe_anneaux(E, d, f, cam)
    if A is not None: rgb = rgb + A * (allumage(P, f) * (1 - foyer) * E_("LUEUR", .75))[..., None]      # la porte garde le même éclat du début à la fin
    rgb = flou(vie(rgb, cam, f, dist, foc), cercle_salle(prof, foc, W)); G = anneaux((H, W), cam, f, dist, foc); rgb = rgb + G + halo(G, W) * E_("HALO", .80) + logo((H, W), cam, f, dist)
    k = 1 - np.exp(-prof * .0125); rgb = rgb * (1 - k[..., None]) + k[..., None] * np.array([.024, .040, .080], np.float32) * E_("AIR", 1.0)
    F = poursuite(cam, dist, f, d) * E_("FAISCEAU", 1.0) * .014; F = F[..., None] if F.ndim == 2 else F; rgb = rgb + F * np.array([1, .77, .50], np.float32)
    rgb = rgb + eclat((H, W), cam, dist, foc) + poussieres((H, W), cam, f, dist, foc); Ho = orateur(d, f)
    if Ho is not None:
        a = np.clip(Ho["alpha"], 0, 1)[..., None]; Ph = plein((Ho["pos"] / np.maximum(a, 1e-3)).astype(np.float32), a[..., 0]); _dc[0] = float(np.linalg.norm(np.array([.03, .03, 1.55]) - o)); Qh, bonnette = reprises(Ho["rgb"].astype(np.float32), Ph, a[..., 0], W, C.mon_micro(f), f); q = np.concatenate([Qh, a], -1).astype(np.float32); loin = (Ph[..., 1] > .28) & (a[..., 0] > .02); zp, zh = max(.5, float(-((np.array([.25, .6, 1.4]) - o) @ M[:3, :3])[2])), max(.5, float(-((np.array([.03, .03, 1.6]) - o) @ M[:3, :3])[2]))
        for x, z in zip(couches(q, loin, W), (zp, zh)):                       # le pupitre et ses micros, puis l'homme devant
            c = float(cercle(z, foc, W)); x = cv2.filter2D(x, -1, disque(c), borderType=cv2.BORDER_REPLICATE) if c > 1.05 else x; rgb = rgb * (1 - x[..., 3:]) + x[..., :3]
        g = C.mon_micro(f)
        if g > .002:                                                          # quand son micro s'ouvre, un filet doré le borde du côté du micro : large et doux sur la joue, le cou et l'épaule droite, presque rien à gauche
            q = W / 1600; A_ = a[..., 0].astype(np.float32); m = cv2.GaussianBlur((~loin).astype(np.float32), (0, 0), 1.2 * q) * A_; G4 = cv2.GaussianBlur(A_, (0, 0), 4 * q, borderType=cv2.BORDER_REPLICATE); gx, gy = cv2.Sobel(G4, cv2.CV_32F, 1, 0), cv2.Sobel(G4, cv2.CV_32F, 0, 1); n = np.maximum(np.hypot(gx, gy), 1e-4); vx, vy = -gx / n, -gy / n; xm, ym, _ = (float(v[0]) for v in RP.project(np.array([C.MICRO], np.float32), cam, H, W)); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); dx, dy = xm - X, ym - 60 * q - Y; dm = np.hypot(dx, dy) + 1
            cote = np.clip((vx * dx + vy * dy) / dm * .75 + .25, 0, 1) ** 1.4 / (1 + (dm / (150 * q)) ** 2); fin, large = (1 - cv2.GaussianBlur(A_, (0, 0), s * q, borderType=cv2.BORDER_REPLICATE) for s in (1.7, 4.5)); bord = np.clip(fin * 2, 0, 1) ** 1.6 * .55 + np.clip(large * 2, 0, 1) ** 2.2 * .75
            bord = bord * (1 - .92 * cv2.GaussianBlur(((Ph[..., 0] < .0) & (Ph[..., 2] > 1.505) & (Ph[..., 2] < 1.600)).astype(np.float32), (0, 0), 3 * q))      # la pointe gauche du col, loin du micro, ne prend pas de flamme
            rgb = rgb + (cv2.GaussianBlur(bord * m * cote, (0, 0), 1.4 * q) * g * E_("CERNE", 2.4))[..., None] * np.array([1, .62, .26], np.float32)
        rgb = rgb + F * .16 * a * np.array([1, .77, .50], np.float32)
    g = C.mon_micro(f)
    if g > .002:                                                              # la lueur de son anneau, dorée, devant tout le reste : un éclat à l'allumage, puis elle tient ; sa mousse reste noire, bordée d'or
        g *= 1 + E_("ECLAT_SIEN", .45) * math.exp(-((f - C.F_MICRO - 1.6) / 1.7) ** 2)
        x, y, z = (float(v[0]) for v in RP.project(np.array([C.MICRO], np.float32), cam, H, W)); q = W / 1600; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); R = np.hypot(X - x, Y - y) / q; co = .95 * np.exp(-(R / 5.5) ** 2); L = .42 * np.exp(-(R / 15) ** 2) + .30 / (1 + (R / 30) ** 2) ** 1.5 + .055 / (1 + (R / 110) ** 2) ** 1.5; b, b2, anneau = bonnette if Ho is not None else [np.zeros((H, W), np.float32)] * 3; bb = cv2.GaussianBlur(b, (0, 0), 1.0 * q); lis = np.clip((1 - cv2.GaussianBlur(b, (0, 0), 2.2 * q)) * 2, 0, 1) ** 1.5 * bb * (.22 + 1.0 / (1 + (R / 13) ** 2)); bb2 = cv2.GaussianBlur(b2, (0, 0), 1.0 * q); lis += np.clip((1 - cv2.GaussianBlur(b2, (0, 0), 2.2 * q)) * 2, 0, 1) ** 1.5 * bb2 * .8 / (1 + (R / 26) ** 2) ** 1.5
        lui = cv2.GaussianBlur(((~loin) * a[..., 0]).astype(np.float32), (0, 0), 1.2 * q) if Ho is not None else 0 * b
        rgb = rgb + ((L * (1 - .95 * bb) * (1 - .78 * lui) * (1 - .90 * bb2) + co * (1 - .97 * bb) + lis) * g * E_("SIEN", 1.8))[..., None] * np.array([1, .53, .11], np.float32)
    rgb = bloom(rgb, .12, (3, 10, 34, 110))
    if g > .002 and Ho is not None: rgb = rgb * (1 - min(g, 1) * E_("NOIR_MOUSSE", .45) * cv2.GaussianBlur(np.clip(cv2.erode(np.maximum(b, b2), np.ones((3, 3), np.uint8)) - anneau, 0, 1), (0, 0), 1.0 * W / 1600))[..., None]      # le cœur des deux mousses reste noir sous la diffusion de l'objectif
    v = E_("NOIRS", .006) * float(rampe(f, 66, 95))                             # la salle allumée ne voile pas les noirs : pied de courbe qui suit l'onde, sans effet sur les bulles, le logo ni le doré
    if v > 0: L_ = cv2.GaussianBlur(np.maximum(rgb @ LUM, 0), (0, 0), 1.0 * W / 1600); lui = 0 if Ho is None else a[..., 0]; rgb = rgb * (L_ / (L_ + v * (1 - .5 * lui) + 1e-6))[..., None]
    return to_display(aberration(vignette(rgb, .25), .5), exposure=E_("EXPO", 1.0))
