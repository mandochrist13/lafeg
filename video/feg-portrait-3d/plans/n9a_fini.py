"""Finition du plan n9a. Ordre : salle + lumière des anneaux, dosée place par place selon l'instant → mise au point de la salle → anneaux en bulles → air et poursuite → orateur → optique.
Suite (tools/suite.py --mode fixe) : la salle et la lumière des anneaux, immobiles, sont recalées d'une image à l'autre ; l'orateur est calculé à toutes les images (homme/)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np, cv2, n9a_commun as C, reproj as RP
GRAIN = .012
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
        g = np.hypot(X - x[k], Y - y[k]); bd = max(1.0, 2.4 * q); m = np.clip((r - g) / bd + .5, 0, 1) * np.clip((1.16 * r - np.hypot(X - x[k] - dx * r * .72, Y - y[k] - dy * r * .72)) / bd + .5, 0, 1); m = m * (.78 + .30 * np.clip(g / r, 0, 1) ** 5)
        t = LAIT * (1 - .30 * b[2]) + np.array([.92, 1.0, .86], np.float32) * .30 * b[2]; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); out[Y[ok], X[ok]] += (m[ok] * (E_("ECLAT", .62) * vu * a))[:, None] * t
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
    if not _lg: a = cv2.imread("/home/user/lafeg/video/feg-portrait-kit/assets/img/feg-logo-white.png", -1)[:752, :, 3].astype(np.float32) / 255; _lg["a"] = cv2.copyMakeBorder(a, 24, 24, 24, 24, cv2.BORDER_CONSTANT)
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
    rgb = rgb * E_("SALLE", 1.0); A = passe_anneaux(E, d, f, cam)
    if A is not None: rgb = rgb + A * (allumage(P, f) * E_("LUEUR", 1.0))[..., None]
    rgb = flou(vie(rgb, cam, f, dist, foc), cercle_salle(prof, foc, W)); G = anneaux((H, W), cam, f, dist, foc); rgb = rgb + G + halo(G, W) * E_("HALO", 1.0) + logo((H, W), cam, f, dist)
    k = 1 - np.exp(-prof * .0125); rgb = rgb * (1 - k[..., None]) + k[..., None] * np.array([.024, .040, .080], np.float32) * E_("AIR", 1.0)
    F = poursuite(cam, dist, f, d) * E_("FAISCEAU", 1.0) * .014; F = F[..., None] if F.ndim == 2 else F; rgb = rgb + F * np.array([1, .77, .50], np.float32)
    rgb = rgb + eclat((H, W), cam, dist, foc) + poussieres((H, W), cam, f, dist, foc); Ho = lire(d, "homme", f)
    if Ho is not None:
        a = np.clip(Ho["alpha"], 0, 1)[..., None]; q = np.concatenate([Ho["rgb"], a], -1).astype(np.float32); Ph = Ho["pos"] / np.maximum(a, 1e-3); loin = (Ph[..., 1] > .28) & (a[..., 0] > .02); zp, zh = max(.5, float(-((np.array([.25, .6, 1.4]) - o) @ M[:3, :3])[2])), max(.5, float(-((np.array([.03, .03, 1.6]) - o) @ M[:3, :3])[2]))
        for m, z in ((loin, zp), (~loin, zh)):                                # le pupitre et ses micros, puis l'homme devant
            c = float(cercle(z, foc, W)); x = q * m[..., None]; x = cv2.filter2D(x, -1, disque(c), borderType=cv2.BORDER_REPLICATE) if c > 1.05 else x; rgb = rgb * (1 - x[..., 3:]) + x[..., :3]
        rgb = rgb + F * .16 * a * np.array([1, .77, .50], np.float32)
    g = C.mon_micro(f)
    if g > .002:                                                              # la lueur de son anneau, dorée, devant tout le reste
        x, y, z = (float(v[0]) for v in RP.project(np.array([C.MICRO], np.float32), cam, H, W)); q = W / 1600; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); R = np.hypot(X - x, Y - y) / q; L = .55 * np.exp(-(R / 17) ** 2) + .20 / (1 + (R / 30) ** 2) ** 1.5 + .055 / (1 + (R / 110) ** 2) ** 1.5; rgb = rgb + (L * g * E_("SIEN", 1.0))[..., None] * np.array([1, .62, .20], np.float32)
    rgb = bloom(rgb, .12, (3, 10, 34, 110)); return to_display(aberration(vignette(rgb, .25), .5), exposure=E_("EXPO", 1.0))
