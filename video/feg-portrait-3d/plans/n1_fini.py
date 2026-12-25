"""Finition du plan n1 : la lumière du soleil (passe <dossier>/soleil/) est posée sur la passe du ciel par une limite d'ombre calculée dans le décor, puis air, optique, étalonnage de p1."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n1_commun as G, reproj as RP
GRAIN = .009; LUM = np.array([.2126, .7152, .0722], np.float32); f32 = np.float32
P_ = lambda n, v: float(os.environ.get(n, v))
doux = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


# ================================================================ la marche du soleil
def ombre(P):
    """point P du décor → (u, v) : l'endroit de la muraille où passe le même rayon de soleil"""
    S = G.SOLEIL.astype(f32); t = (G.YW - P[..., 1]) / S[1]; return P[..., 0] + S[0] * t, P[..., 2] + S[2] * t


# hauteur de la limite d'ombre sur la muraille : elle descend sur COLAS GABON (0,30 → 0,95 s), attend entre les deux lignes, découvre GROUPE BOUYGUES (3,05 → 3,45 s), puis s'arrête sous la pierre
im = lambda s_: 1 + 24 * s_
NIVEAU = [(1, 9.42), (im(.30), 8.74), (im(.95), 7.875), (im(1.4), 7.835), (im(2.95), 7.800), (im(3.45), 7.30), (im(3.75), 6.50), (im(3.95), 6.20)]
MARCHES = np.array([(-9, .02), (-6.9, -.05), (-5.1, .035), (-3.55, -.035), (-2.35, .045), (-.55, -.02), (.65, .04), (2.45, -.045), (3.6, .025), (5.3, -.05), (6.8, .04), (8.6, -.02), (11, .03)], f32)
def marches(u):
    """profil des créneaux usés, hors champ, qui portent cette ombre : des marches basses, un peu floues"""
    h = np.full(u.shape, MARCHES[0, 1], f32)
    for k in range(1, len(MARCHES)): h = h + (MARCHES[k, 1] - MARCHES[k - 1, 1]) * doux((u - MARCHES[k, 0]) / .09 + .5)
    return h + .012 * np.sin(u * 2.3 + .4)


def jour(P, f):
    """part du soleil (0..1) reçue au point P à l'image f (muraille, pierre gravée, contreforts, sol)"""
    u, v = ombre(np.asarray(P, f32)); return doux((v - G.pchip(NIVEAU, f) - marches(u - .010 * (f - 40))) / .085 + .5)


def renvoi(P, f):
    """lueur chaude que le mur éclairé renvoie dans l'ébrasement et sur le haut de la porte"""
    n = G.pchip(NIVEAU, f); k = doux((G.ZA + .9 - n) / 1.6); return k * doux((P[..., 2] - n + 3.4) / 4.2) * doux((P[..., 0] + 3.2) / 5.0)


# la lame : le dernier trait de soleil, sur le joint des deux vantaux ; sa pointe descend du sommet de l'arche au seuil (3,40 → 3,90 s)
POINTE = [(im(3.36), 7.35), (im(3.55), 5.6), (im(3.78), 1.6), (im(3.90), .15)]
def lame(P, f, px=.013):
    x, z = P[..., 0] + .006, P[..., 2]; b = G.pchip(POINTE, f)
    if f < POINTE[0][0]: return np.zeros(x.shape, f32)
    l = .026 + .020 * np.clip((z - b) / 3.5, 0, 1); return (doux((l - np.abs(x)) / (2 * px) + .5) * doux((z - b) / .30)).astype(f32)


# ================================================================ la vie : air, poussière, sable, oiseaux (tout est placé dans le décor puis projeté : exact sous n'importe quelle image)
SOL_AIR = np.array([1.0, .60, .30], f32); S_ = G.SOLEIL.astype(f32)
def air(r, P, cam, f, beta=.0052):
    """brume sèche de l'aube : le soleil la rend visible au-dessus de la limite d'ombre"""
    H, W = r.shape[:2]; h, w = H // 4, W // 4; d, o = cam_rays(cam, h, w); D = np.linalg.norm(cv2.resize(P, (w, h), interpolation=cv2.INTER_NEAREST) - o, axis=-1); L = np.zeros((h, w), f32); n = 16; j = np.random.default_rng(500).random((h, w), f32)
    for k in range(n): L += jour(o + d * (D * (k + j) / n)[..., None], f)
    L = cv2.resize(cv2.GaussianBlur(L / n * D, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_LINEAR); D = np.linalg.norm(P - o, axis=-1); return r * np.exp(-beta * D)[..., None] + (beta * (L[..., None] * SOL_AIR * 1.55 + D[..., None] * np.array([.085, .105, .150], f32))).astype(f32)


def pose(A, x, y, s, v):
    """ajoute une tache gaussienne (rayon s) d'intensité v dans A"""
    H, W = A.shape; k = int(3 * s) + 1; x0, x1, y0, y1 = max(0, int(x) - k), min(W, int(x) + k + 2), max(0, int(y) - k), min(H, int(y) + k + 2)
    if x1 <= x0 or y1 <= y0: return
    gx, gy = np.arange(x0, x1) - x, np.arange(y0, y1) - y; A[y0:y1, x0:x1] += v * np.exp(-.5 * (gx[None] ** 2 + gy[:, None] ** 2) / (s * s)).astype(f32)


def poussiere(r, P, cam, f):
    """grains de poussière en suspension : on ne les voit que dans le soleil"""
    g = np.random.default_rng(91); n = 900; H, W = r.shape[:2]; k = W / 1600; p0 = np.c_[g.uniform(-7, 8, n), G.YW - .05 - g.random(n) ** 1.3 * 3.4, g.uniform(6.4, 11.5, n)]; ph = g.uniform(0, 6.28, (n, 3)); v = np.array([.009, -.004, -.0035]) + g.normal(0, .0035, (n, 3)); q = (p0 + v * f + .05 * np.sin(f * .05 + ph)).astype(f32)
    x, y, z = RP.project(q, cam, H, W); m = jour(q, f); e = np.exp(g.normal(0, .55, n)); A = np.zeros((H, W), f32); o = np.asarray(cam["matrix"], f32)[:3, 3]; dist = np.linalg.norm(P - o, axis=-1)
    for i in np.nonzero((x > 1) & (x < W - 2) & (y > 1) & (y < H - 2) & (z > .5) & (m > .03))[0]:
        if np.linalg.norm(q[i] - o) < dist[int(y[i]), int(x[i])]: s = max(.62, 2.6 / z[i]) * k; pose(A, x[i], y[i], s, .42 * e[i] * m[i] * min(1, (4.6 / z[i]) ** 1.8) * (.6 + .4 * math.sin(f * .31 + ph[i, 0])))
    return r + A[..., None] * SOL_AIR * 1.25


def sable(r, P, cam, f):
    """un filet de sable coule du joint, au-dessus du bord droit de la pierre gravée : un caillou a bougé"""
    g = np.random.default_rng(17); n = 1500; b = np.where(g.random(n) < .72, g.uniform(-6, 34, n), g.uniform(30, 58, n)); t = (f - b) / 24; ok = (t > 0) & (t < 1.6)
    if not ok.any(): return r
    H, W = r.shape[:2]; k = W / 1600; x0 = 4.47 + g.normal(0, .010, n); dx = g.normal(0, .055, n); y0 = G.YW - .045 - np.abs(g.normal(0, .012, n)); dy = np.abs(g.normal(0, .10, n)); vz = lambda t: .5 * t + 3.6 * t * t; pt = lambda t: np.stack([x0 + dx * t, y0 - dy * t, 9.235 - vz(t)], -1).astype(f32)
    a, c = pt(np.maximum(t - .5 / 24, 0)), pt(t); xa, ya, za = RP.project(a, cam, H, W); xb, yb, zb = RP.project(c, cam, H, W); m = jour(c, f); ss = 3; A = np.zeros((H, W), f32); w = g.uniform(.35, 1.0, n)
    for i in np.nonzero(ok & (xb > 2) & (xb < W - 3) & (yb > 2) & (yb < H - 3))[0]:
        L = math.hypot(xb[i] - xa[i], yb[i] - ya[i]); q = max(2, int(L / .8)); s = max(.50 * k, .0016 * 1244 * k / zb[i])
        for u in np.linspace(0, 1, q): pose(A, xa[i] + (xb[i] - xa[i]) * u, ya[i] + (yb[i] - ya[i]) * u, s, .55 * w[i] * (.10 + .90 * m[i]) / q * min(1.6, 9 / zb[i]))
    A = 1 - np.exp(-A); return r * (1 - .5 * A[..., None]) + A[..., None] * np.array([1.75, 1.10, .60], f32)


# --- deux oiseaux quittent le contrefort de droite pendant que la lumière attend
VOLS = [(45.0, [(0, (6.35, -1.62, 6.98)), (.22, (6.75, -1.95, 7.32)), (.55, (7.75, -2.7, 8.25)), (.95, (9.2, -3.9, 9.55)), (1.5, (11.2, -5.4, 11.4))], .92, .3), (49.5, [(0, (6.05, -1.50, 7.04)), (.25, (6.35, -1.95, 7.42)), (.60, (7.05, -2.9, 8.45)), (1.0, (8.0, -4.2, 9.85)), (1.5, (9.4, -5.9, 11.8))], .80, 1.9)]
def _pos(K, t): return np.array([G.pchip([(a, b[k]) for a, b in K], t) for k in range(3)])
def oiseau(i, f):
    """triangles (n, 3, 3) d'un oiseau en vol, taille réelle : corps, queue, ailes battantes"""
    f0, K, e, ph = VOLS[i]; t = (f - f0) / 24; p = _pos(K, max(t, 0)); a = _pos(K, max(t, 0) + .06) - _pos(K, max(t, 0) - .02) + np.array([1e-4, -1e-4, 0]); a = a / np.linalg.norm(a) if t > -.05 else np.array([.55, -.75, .1]); a = a / np.linalg.norm(a); b = np.cross(a, [0, 0, 1.0]); b /= np.linalg.norm(b); c = np.cross(b, a); L = lambda x, y, z: p + e * (a * x + b * y + c * z); T = []
    st = [(-.13, .012), (-.08, .034), (-.01, .046), (.06, .038), (.095, .024), (.12, .026), (.142, .016), (.165, .003)]; n = 8; R_ = [[L(x, q * math.cos(k * math.tau / n) * .9, q * math.sin(k * math.tau / n) + (.012 if x > .09 else 0)) for k in range(n)] for x, q in st]
    for u, v in zip(R_, R_[1:]):
        for k in range(n): T += [(u[k], v[k], v[(k + 1) % n]), (u[k], v[(k + 1) % n], u[(k + 1) % n])]
    T += [(L(-.11, -.02, 0), L(-.11, .02, 0), L(-.23, .042, -.004)), (L(-.11, -.02, 0), L(-.23, .042, -.004), L(-.23, -.042, -.004))]
    w = math.sin(math.tau * 6.3 * t + ph) if t > 0 else -.9; h1, h2 = .30 + .85 * w, .05 + .95 * math.sin(math.tau * 6.3 * t + ph - .9) if t > 0 else -1.3; rep = min(1, max(.12, t / .10)) if t > 0 else .12
    for s in (-1, 1):
        r0 = [L(x, s * .036, .018) for x in (.075, -.045)]; y1, z1 = .036 + .135 * math.cos(h1) * rep, .018 + .135 * math.sin(h1) * rep; r1 = [L(x, s * y1, z1) for x in (.095, -.045)]; g_ = h1 + h2 * .5; y2, z2 = y1 + .185 * math.cos(g_) * rep, z1 + .185 * math.sin(g_) * rep; r2 = [L(x, s * y2, z2) for x in (.015, -.035)]
        T += [(r0[0], r1[0], r1[1]), (r0[0], r1[1], r0[1]), (r1[0], r2[0], r2[1]), (r1[0], r2[1], r1[1])]
    return np.array(T, f32)


def _plein(T, cam, H, W, k):
    x, y, z = RP.project(T.reshape(-1, 3), cam, H, W); return np.stack([(x + .5) * k, (y + .5) * k], -1).reshape(-1, 3, 2), z.reshape(-1, 3).mean(1)


def oiseaux(r, soleil_m, cam, f):
    """→ (image, masque du soleil avec leurs ombres) ; r : fonction appelée avec le masque corrigé"""
    H, W = soleil_m.shape; act = [i for i, v in enumerate(VOLS) if f < v[0] + 36]; col = np.zeros((H, W, 3), f32); al = np.zeros((H, W), f32); omb = np.zeros((H, W), f32); sub = 5; k = 3
    if f < 34 or not act: return r(soleil_m)
    for j in range(sub):
        ff = f + (j / (sub - 1) - .5) * .5
        for i in act:
            T = oiseau(i, ff); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); o = np.asarray(cam["matrix"], f32)[:3, 3]; N *= np.sign(((o - T.mean(1)) * N).sum(1, keepdims=True)); m = jour(T.mean(1), f)
            for ombre_ in (False, True):
                Q = T + S_ * ((G.YW - .01 - T[..., 1]) / S_[1])[..., None] if ombre_ else T; q, z = _plein(Q, cam, H, W, k); lo, hi = np.floor(q.reshape(-1, 2).min(0) / k).astype(int) - 2, np.ceil(q.reshape(-1, 2).max(0) / k).astype(int) + 2; lo, hi = np.maximum(lo, 0), np.minimum(hi, (W, H))
                if (hi - lo < 1).any(): continue
                w_, h_ = hi - lo; A = np.zeros((h_ * k, w_ * k, 4), f32)
                for t in np.argsort(-z):
                    d = max(0.0, float(N[t] @ S_)); e = .11 * (21 / math.pi * m[t] * np.array([1, .57, .28]) * (d + .10) + np.array([.30, .38, .52]) * (.45 + .4 * max(0, N[t][2]))); cv2.fillConvexPoly(A, np.round((q[t] - lo * k) * 16).astype(np.int32), (*[float(v) for v in e], 1.0), shift=4)
                A = cv2.resize(A, (w_, h_), interpolation=cv2.INTER_AREA) / sub; F_ = (slice(lo[1], hi[1]), slice(lo[0], hi[0]))
                if ombre_: omb[F_] += A[..., 3]
                else: col[F_] += A[..., :3]; al[F_] += A[..., 3]
    al, omb = np.clip(al, 0, 1), cv2.GaussianBlur(np.clip(omb, 0, 1), (0, 0), 1.6 * W / 1600); return r(soleil_m * (1 - .92 * omb)) * (1 - al[..., None]) + col


_it, _ac = {}, {}
def passe_soleil(E, cam, f, d, r=2):
    """passe du soleil à l'image f ; pour une suite (tools/suite.py), même traitement que la passe du ciel : moyenne des voisines recalées, images sautées recalculées"""
    s = d + "/soleil"
    if "suite" not in E: return read_exr("%s/%04d.exr" % (s, f))["rgb"]
    ims = sorted(int(x[:4]) for x in os.listdir(s) if x[4:] == ".exr" and x[:4].isdigit()); cams = json.load(open(s + "/cams.json"))
    def item(k):
        if k < 0 or k >= len(ims): return None
        if k not in _it:
            e = read_exr("%s/%04d.exr" % (s, ims[k])); c = cams[str(ims[k])]; P, miss = RP.fill_pos(e, c); _it[k] = {"rgba": np.concatenate([e["rgb"], np.ones(P.shape[:2] + (1,), f32)], -1), "P": P, "miss": miss, "cam": c, "f": ims[k]}
            for q in [q for q in _it if abs(q - k) > 2 * r + 2]: del _it[q]
        return _it[k]
    def acc(k):
        if k not in _ac:
            _ac[k] = {**item(k), "rgba": RP.accum([item(q) for q in range(k - r, k + r + 1)], r, r, .16)}
            for q in [q for q in _ac if abs(q - k) > 2]: del _ac[q]
        return _ac[k]
    a, b = max([k for k, x in enumerate(ims) if x <= f], default=0), min([k for k, x in enumerate(ims) if x >= f], default=len(ims) - 1)
    if a == b: return np.maximum(acc(a)["rgba"][..., :3], 0)
    X, Y = acc(a), acc(b); h, w = X["rgba"].shape[:2]; return np.maximum(RP.middle(X, Y, cam, h, w, (f - ims[a]) / (ims[b] - ims[a]))["rgba"][..., :3], 0)


# ================================================================ finition
TEINTE_CIEL = np.array([.86, .97, 1.14], f32); TEINTE_SOLEIL = np.array([.97, 1.02, .96], f32)
def fini(E, cam, f, d):
    ciel, soleil, P = E["rgb"], passe_soleil(E, cam, f, d), E["pos"].astype(f32); vue = os.environ.get("VUE", "")
    porte = doux((P[..., 1] + .32) / .04) * (P[..., 2] > G.ZP + .012) * (np.hypot(P[..., 0], np.maximum(P[..., 2] - G.ZS, 0)) < G.R - .045); dedans = doux((P[..., 1] - G.YW - .05) / .12); m = np.ones(P.shape[:2], f32) if vue == "plein" else jour(P, f) * (1 - porte) + P_("K_LAME", 1.5) * lame(P, f) * porte
    ciel = ciel * TEINTE_CIEL * (1 + (dedans * renvoi(P, f))[..., None] * P_("K_RENVOI", 1.0) * np.array([1.6, .62, .06], f32)); pose_ = lambda q: ciel * P_("KC", 1) + soleil * TEINTE_SOLEIL * q[..., None] * P_("KS", 1)
    r = ciel if vue == "ciel" else oiseaux(pose_, m, cam, f)
    if not vue: r = air(poussiere(sable(r, P, cam, f), P, cam, f), P, cam, f)
    if "cams" in E: r = RP.motion_blur(r, P, *E["cams"])
    r = bloom(r, .08); r = aberration(vignette(r, .24), .5); t = np.clip((np.log2(r @ LUM + 1e-4) - np.log2(.18)) / 3 + .5, 0, 1)[..., None]
    r = r * ((1 - t) * np.array([.90, 1., 1.14], f32) + t * np.array([1.10, 1., .86], f32)); im_ = to_display(r, "AgX - High Contrast", exposure=P_("EXPO", .70)); g = (im_ @ LUM)[..., None]; return (g + (im_ - g) * 1.12).clip(0, 1)
