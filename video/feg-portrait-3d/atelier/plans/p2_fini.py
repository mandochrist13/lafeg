"""Finition du plan 2 : l'air de la salle (faisceaux coupés par les vantaux, la muraille et l'homme), poussière, dehors surexposé, éblouissement.
L'ouverture change à chaque image : le soleil dans l'air est calculé analytiquement (p2_commun.soleil_porte), sans carte d'ombre."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import p2_commun as G, reproj as RP

GRAIN = .010
FIN = G.LAST                                                # dernière image montée : la montée vers le blanc se cale dessus (à changer si le plan est coupé plus tôt)
SOL = np.array([1.0, .70, .43], np.float32)                 # couleur du soleil
AIR = np.array([1.0, .77, .54], np.float32)                 # le même, diffusé par la poussière
ESOL = 11.0                                                 # éclairement du soleil (p2.py)
EXPO = .9; LUM = np.array([.2126, .7152, .0722], np.float32)


def clef(f, *k): return G.pchip(k, f)


# ------------------------------------------------------------------ ombre de l'homme dans l'air
_omb = {}
def ombre_homme(d):
    """pile de silhouettes de plus en plus floues (écarts types 0,5 à 32 pixels de 5 mm)"""
    if d not in _omb:
        z = np.load(d + "/homme_ombre.npz"); m = np.pad(z["m"].astype(np.float32), 160); _omb[d] = ([cv2.GaussianBlur(m, (0, 0), s) for s in (.5, 1, 2, 4, 8, 16, 32)], float(z["p"]), float(z["x0"]) - 160 * float(z["p"]), -160 * float(z["p"]))
    return _omb[d]


def sans_homme(x, y, z, d, flou=0.0):
    """part du soleil que l'homme laisse passer au point (x, y, z)"""
    P, p, x0, z0 = ombre_homme(d); t = (G.HOMME[1] - y) / G._CA; i = (x + t * G._SA - x0) / p; j = (z + t * G._TE - z0) / p
    s = np.clip(np.log2(np.maximum((np.maximum(t, 0) * G.DISQUE * .28 + flou * .5) / p, .5)) + 1, 0, 5.999); k = s.astype(np.int32); a = s - k
    h, w = P[0].shape; ok = (t > 0) & (i > 0) & (i < w - 1) & (j > 0) & (j < h - 1); ii = np.clip(i, 0, w - 1).astype(np.int32); jj = np.clip(j, 0, h - 1).astype(np.int32); S = np.stack(P)
    return 1 - np.where(ok, S[k, jj, ii] * (1 - a) + S[k + 1, jj, ii] * a, 0)


def phase(mu, g=.56, iso=.14):
    return iso + (1 - iso) * (1 - g * g) / np.power(1 + g * g - 2 * g * mu, 1.5)          # moyenne 1 sur la sphère


# ------------------------------------------------------------------ air
def _marche(R, o, dist, f, d, n):
    """rayons quelconques (..., 3) : lumière du soleil diffusée, lumière d'ambiance, transparence"""
    ang = G.angles(f); vol = noise3(5); T = np.ones(dist.shape, np.float32); Ls = np.zeros_like(T); La = np.zeros_like(T); dens = DENS * clef(f, (12, 2.4), (40, 2.1), (62, 1.0), (102, .72)); vent = min(1, max(0, (f - 13) / 30))
    dq = np.abs(R[..., 0] * G._CA - R[..., 1] * G._SA); dt = -(R[..., 0] * G._SA + R[..., 1] * G._CA); dh = np.abs(R[..., 2] + G._TE * dt)
    for i in range(n):
        a, b = (i / n) ** 1.15, ((i + 1) / n) ** 1.15; s = dist * (a + b) / 2; ds = dist * (b - a); q = o + R * s[..., None]; x, y, z = q[..., 0], q[..., 1], q[..., 2]
        nz = sample3(vol, (q + np.array([.004, .010, -.003], np.float32) * f) / 5.2 * 64) * .65 + sample3(vol, (q * 2.7 + np.array([-.006, .016, -.006], np.float32) * f) / 5.2 * 64 + 31) * .35
        rho = dens * (.35 + 1.3 * nz) * (.22 + .78 * G.doux(y + 9.0, 5.0)) * (1 - .45 * G.doux(y + 2.8, 2.6)) * (1 + 1.3 * vent * np.exp(-np.maximum(z, 0) / .8) * np.exp(-np.maximum(-y - 1.5, 0) / 3.5))          # plus d'air éclairé derrière l'homme que devant lui
        tr = np.exp(-rho * ds); v = G.soleil_porte(x, y, z, f, ang, dq * ds * .5, dh * ds * .5) * sans_homme(x, y, z, d, (dq + dh) * ds * .25)
        Ls += T * (1 - tr) * v; La += T * (1 - tr) * np.clip(1.15 + y / 26, .3, 1.2); T *= tr
    return np.stack([Ls, La, T], -1)


def air(rgb, pos, hit, cam, f, d, sc=2, n=84):
    """air de la salle : calcul à demi-résolution, repris en pleine résolution au bord des objets (silhouettes lisses)"""
    H, W = rgb.shape[:2]; h, w = H // sc, W // sc; R, o = cam_rays(cam, h, w); RR, _ = cam_rays(cam, H, W); RR = RR.astype(np.float32)
    sortie = lambda R_: np.where(R_[..., 1] > .05, (G.Y1 + 1.0 - o[1]) / np.maximum(R_[..., 1], .05), 40.0)
    dd = np.minimum(np.where(hit, np.linalg.norm(pos - o, axis=-1), 40.0), sortie(RR)).astype(np.float32); dist = np.minimum(cv2.resize(dd, (w, h), interpolation=cv2.INTER_NEAREST), sortie(R)).astype(np.float32)
    ld, lh = np.log1p(dist), np.log1p(dd); X = joint_up(joint_blur(_marche(R, o, dist, f, d, n), ld, 3, .10), ld, lh)
    k = np.ones((5, 5), np.uint8); bord = (cv2.dilate(lh, k) - cv2.erode(lh, k)) > .045; X[bord] = _marche(RR[bord], o, dd[bord], f, d, n)
    PH = phase((RR @ G.SOLEIL.astype(np.float32)).clip(-1, 1))[..., None]; ang = G.angles(f); ouv = (ang[0] + ang[1]) / 2 / math.radians(80)
    amb = np.array([.030, .040, .055], np.float32) * (.55 + 1.5 * ouv) + np.array([.20, .15, .10], np.float32) * ouv ** 1.3
    L = X[..., :1] * PH * AIR * ESOL / (4 * math.pi) + X[..., 1:2] * amb; k = cv2.GaussianBlur(bord.astype(np.float32), (0, 0), 1.0)[..., None]; L = L * (1 - k) + cv2.GaussianBlur(L, (0, 0), .75) * k              # bord des silhouettes adouci (la passe Position ne l'est pas)
    return rgb * X[..., 2:3] + L


DENS = .0024


# ------------------------------------------------------------------ dehors : ciel d'aube et cime de la forêt dans la brume
_rid = []
def rideaux():
    """silhouettes d'arbres (p2_foret.py) : 18 degrés de large, centrées sur l'élévation 3 degrés"""
    if not _rid:
        for k in (1, 2, 3): a = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "p2_foret", "rideau_%d.png" % k), cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255; _rid.append(np.maximum(cv2.GaussianBlur(a, (0, 0), .8), 0))
    return _rid
def dehors(cam, H, W, f):
    R, o = cam_rays(cam, H, W); R = R.astype(np.float32); el = np.degrees(np.arcsin(R[..., 2])); mu = (R @ G.SOLEIL.astype(np.float32)).clip(-1, 1); th = np.degrees(np.arccos(mu))
    k = np.clip(el / 30, 0, 1)[..., None]; c = np.array([2.3, 1.80, 1.32], np.float32) * (1 - k) + np.array([1.0, 1.15, 1.35], np.float32) * k
    c = c * (1 + 1.2 * np.exp(-(th / 7.0) ** 2))[..., None] + (SOL * 9)[None, None] * np.exp(-(th / 1.6) ** 1.3)[..., None]
    A = rideaux(); h, w = A[0].shape; fx = w / 2 / math.tan(math.radians(9)); u = R[..., 0] / np.maximum(R[..., 1], .1); v = R[..., 2] / np.maximum(R[..., 1], .1); t0 = math.tan(math.radians(3)); px = (w / 2 + fx * u).astype(np.float32); py = (h / 2 - fx * (v - t0)).astype(np.float32)
    bande = np.exp(-(np.maximum(el, 0) / 1.6) ** 2)[..., None]                                                            # nappe de brume au ras des cimes
    for i, (tr, coul) in enumerate(((.78, (1.30, 1.10, .86)), (.56, (.86, .75, .60)), (.26, (.34, .33, .26)))):
        a = cv2.remap(A[2 - i], px, py, cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]; b = np.clip(tr + (1 - tr) * .75 * bande, 0, 1); c = c * (1 - a * (1 - b)) + np.array(coul, np.float32) * a * (1 - b)
    bas = np.clip((.2 - el) / 1.4, 0, 1)[..., None] * .7; return c * (1 - bas) + np.array([1.5, 1.24, .95], np.float32) * bas


# ------------------------------------------------------------------ grains de poussière
def poussiere(rgb, pos, hit, cam, f, d, n=9000):
    H, W = rgb.shape[:2]; r = np.random.default_rng(77); M = np.asarray(cam["matrix"], float); o = M[:3, 3]; fx = cam["fx"] * W; out = np.zeros((H, W), np.float32); dep = np.where(hit, np.linalg.norm(pos - o, axis=-1), 1e3)
    lo, hi = np.array([-3.6, -21.5, .02]), np.array([2.8, -.3, 6.4]); base = r.random((n, 3)); v = r.normal(0, 1, (n, 3)) * [.0020, .0022, .0016] + [0, -.0045 * clef(f, (12, .2), (40, 1.0), (102, .8)), -.0008]; ph = r.random((n, 3)) * 6.28
    am = np.exp(r.normal(-1.55, 1.05, n)); amas = sample3(noise3(9), (base * (hi - lo)).astype(np.float32) / 4.0 * 64)[..., None][:, 0]; am *= np.clip((amas - .38) * 3.2, .04, 1.6)          # tailles très inégales, par nuages
    ch = (np.array([G.HOMME[0], G.HOMME[1], .95]) - o) @ M[:3, :3]; uh, vh = W / 2 - ch[0] / ch[2] * fx, H / 2 + ch[1] / ch[2] * fx                       # l'homme à l'image : presque pas de grain devant lui
    for sub in (-.17, .0, .17):
        g = f + sub; q = lo + ((base * (hi - lo) + v * g + .022 * np.sin(g * .06 * (1 + base) + ph)) % (hi - lo)); c = (q - o) @ M[:3, :3]; z = -c[:, 2]; ok = z > 2.4; u, w_ = W / 2 + c[:, 0] / np.maximum(z, .1) * fx, H / 2 - c[:, 1] / np.maximum(z, .1) * fx; ok &= (u > 2) & (u < W - 3) & (w_ > 2) & (w_ < H - 3)
        L = np.linalg.norm(q - o, axis=1); vis = G.soleil_porte(q[:, 0], q[:, 1], q[:, 2], f, None, 0, 0) * sans_homme(q[:, 0], q[:, 1], q[:, 2], d); mu = ((q - o) / L[:, None]) @ G.SOLEIL; e = vis * phase(mu, .80, .10) * am * .42 * np.where(q[:, 1] < G.HOMME[1], np.clip(np.hypot(u - uh, (w_ - vh) * .36) / (.030 * W) - .9, 0, 1), 1) / np.maximum(z, 1.2) ** 1.7 * (W / 1600) ** 2
        for i in np.nonzero(ok & (e > .0012 * (W / 1600) ** 2))[0]:
            if dep[int(w_[i]), int(u[i])] < L[i]: continue
            s = max(.50, 2.6e-4 * abs(1 / z[i] - 1 / 11) / .036 * W * .38); k = int(s * 2.6) + 1; x0, y0 = int(u[i]), int(w_[i])
            if x0 - k < 0 or y0 - k < 0 or x0 + k >= W or y0 + k >= H: continue
            yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; rr = ((xx + x0 + .5 - u[i]) ** 2 + (yy + y0 + .5 - w_[i]) ** 2) / s ** 2; out[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1] += e[i] / 3 / s ** 2 * np.exp(-.5 * rr ** (1.0 if s < 1.2 else 2.0))
    return rgb + out[..., None] * AIR * PSS


PSS = .5                                                    # force des grains de poussière


def eblouissement(rgb, cam, f):
    """soleil vu de la caméra : voile d'objectif, en proportion de la part visible du disque"""
    H, W = rgb.shape[:2]; R, o = cam_rays(cam, H, W); p = np.arange(-2, 3) * .004; vis = float(G.soleil_porte(np.array([o[0]]), np.array([o[1]]), np.array([o[2]]), f, None, 0, 0)[0]); th = np.degrees(np.arccos((R @ G.SOLEIL.astype(np.float32)).clip(-1, 1)))
    voile = 1.9 / (th ** 2 + 1.1) + .16 / (th + 1.2); k = vis * clef(f, (60, .6), (FIN - 14, .75), (FIN, 1.7)); return rgb + (voile * k)[..., None] * SOL ** .55 * .8


def masque(P, f):
    """part du soleil reçue par chaque point du décor (porte et muraille) : tools/reproj.py s'en sert pour ne pas mélanger ombre et lumière"""
    return cv2.medianBlur(np.asarray(G.soleil_porte(P[..., 0], P[..., 1], P[..., 2], f), np.float32), 5)                    # médiane : au fond d'un joint, la position saute d'un pixel à l'autre


def lisser(t, m, r):
    """transparence moyennée le long du bord (jamais en travers) : 12 tirages par pixel laissent des crans sur un fil de lumière. m : homme, à ne pas mélanger avec la porte"""
    t = t.astype(np.float32); h, w = t.shape; g = cv2.GaussianBlur(t, (0, 0), .9); a, b = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); q = lambda k: cv2.GaussianBlur(k, (0, 0), 2.2); th = .5 * np.arctan2(2 * q(a * b), q(a * a) - q(b * b))
    ux, uy = -np.sin(th).astype(np.float32), np.cos(th).astype(np.float32); X, Y = RP.grid(h, w); S, N = t.copy(), np.ones_like(t)
    for k in range(1, int(r * 2) + 1):
        for s_ in (-1, 1):
            x, y = X + ux * k * s_, Y + uy * k * s_; n = math.exp(-.5 * (k / r) ** 2) * (1 - np.abs(cv2.remap(m, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE) - m)); S += n * cv2.remap(t, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); N += n
    return S / N


def fond(E, cam, f, d):
    """image de Cycles (fond transparent) posée sur le dehors. Au ras des silhouettes le ciel est plafonné : le bord reste lisse malgré l'écart de lumière."""
    E = {**E, "rgb": E["rgb"].astype(np.float32)}; H, W = E["rgb"].shape[:2]; P = E["pos"] if "suite" in E else RP.clean_pos(E, cam)[0]; t = lisser(1 - np.clip(E["alpha"], 0, 1), devant(P, np.linalg.norm(P - np.asarray(cam["matrix"], np.float32)[:3, 3], axis=-1) < 600).astype(np.float32), clef(f, (17, 6.0), (27, 2.0)) * W / 1600); C = dehors(cam, H, W, f)
    k = cv2.GaussianBlur(cv2.erode(t, np.ones((3, 3), np.uint8)), (0, 0), .8 * W / 1600 + .3)[..., None]; L = C.max(-1, keepdims=True); B = C * np.minimum(1, clef(f, (17, 9.0), (29, .50)) / L); S = t[..., None] * (B + (C - B) * k ** 1.5)
    fil = clef(f, (20, 1), (30, 0))                                                                                           # porte à peine ouverte : un fil d'un pixel, étalé comme par un objectif
    if fil > 0:                                                                                                               # le jour entre deux vieux vantaux n'est pas régulier : il se pince par endroits
        R, o = cam_rays(cam, H, W); z = o[2] - R[..., 2] / np.maximum(R[..., 1], .1) * o[1]; v = np.random.default_rng(12).random(64); u = np.clip(z, 0, 9) * 3.1; i = u.astype(int); a = u - i; a = a * a * (3 - 2 * a); q = v[i] * (1 - a) + v[i + 1] * a; S = S * (1 - fil * (1 - np.clip(.10 + 1.7 * q, 0, 1.25)))[..., None]
    return E["rgb"] + (S * (1 - fil) + cv2.GaussianBlur(S, (0, 0), .75 * W / 1600 + .05) * fil if fil > 0 else S)


def devant(P, hit):
    """pixels de l'homme (d'après leur position dans la salle), semelles comprises"""
    return hit & (np.abs(P[..., 0] - G.HOMME[0]) < .46) & (np.abs(P[..., 1] - G.HOMME[1]) < .42) & (P[..., 2] > .001)


def chants(rgb, P, hit, f):
    """tranches des dalles hors du soleil : porte ouverte, le jour les prend de face et elles ressortaient en tirets blancs. Tout détail clair plus fin que 7 pixels est ramené près du ton du sol voisin."""
    e = P.shape[1] / 1600; q = np.maximum(clef(f, (40, 0), (56, 1)), clef(f, (14, 0), (28, 1)) * np.clip((np.abs(P[..., 0]) - .55) / .3, 0, 1)).astype(np.float32)      # d'abord hors de l'axe : le reflet du jour dans l'eau est fin, on le garde
    if q.max() <= 0: return rgb
    sol = hit & (np.abs(P[..., 2]) < .035) & (P[..., 1] < G.YM - .05) & (cv2.dilate(devant(P, hit).astype(np.uint8), np.ones((9, 9), np.uint8)) == 0)
    m = cv2.GaussianBlur(sol.astype(np.float32), (0, 0), .8 * e + .2) * (1 - masque(P, f)) * q; L = (rgb @ LUM).astype(np.float32); r = 2 * max(1, round(3 * e)) + 1
    o = cv2.GaussianBlur(cv2.morphologyEx(L, cv2.MORPH_OPEN, np.ones((r, r), np.uint8)), (0, 0), 1.5 * e + .3); k = np.minimum(1, (1.12 * o + 1e-4) / np.maximum(L, 1e-4)); return rgb * (1 - m * (1 - k))[..., None]


def homme(P, hit):
    """masque adouci de l'homme"""
    return cv2.GaussianBlur(devant(P, hit).astype(np.float32), (0, 0), .9 * P.shape[1] / 1600 + .2)


LUEUR = float(os.environ.get("LUEUR", 1.5))
def lueur(r, P, hit, f, o):
    """porte à peine ouverte : le jour qui filtre entre les vantaux accroche le bois tout autour de la tête de l'homme, qui s'y découpe. L'homme, plus près de nous, n'est pas touché."""
    k = clef(f, (1, 1), (30, 1), (50, 0)) * LUEUR
    if k <= 0: return r
    e = (-.1 - o[1]) / (G.HOMME[1] - o[1]); x, z = o[0] + (G.HOMME[0] - o[0]) * e, o[2] + (1.66 - o[2]) * e                      # le point de la porte caché par la tête
    bois = hit & ~devant(P, hit) & (P[..., 1] > -1.6) & (P[..., 2] > .05); g = np.exp(-((P[..., 0] - x) / .85) ** 2 - ((P[..., 2] - z) / .75) ** 2) * bois
    return r * (1 + k * cv2.GaussianBlur(g.astype(np.float32), (0, 0), .6 * P.shape[1] / 1600))[..., None]


def fini(E, cam, f, d):
    if "suite" not in E: E = {**E, "rgb": fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    P = E["pos"]; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; hit = np.linalg.norm(P - o, axis=-1) < 600
    r = air(lueur(chants(E["rgb"], P, hit, f), P, hit, f, o), P, hit, cam, f, d); r = poussiere(r, P, hit, cam, f, d); net = r; r = eblouissement(r, cam, f)
    if "cams" in E: r = RP.motion_blur(r, P, *E["cams"])
    r = bloom(r, clef(f, (1, .04), (64, .055), (FIN - 14, .075), (FIN, .20)), (3, 10, 32, 110))
    h = homme(P, hit)[..., None] * clef(f, (60, 0), (FIN - 22, .60), (FIN, .78)); r = r * (1 - h) + net * h                             # l'éblouissement mord moins sur l'homme : la silhouette reste lisible
    r = aberration(vignette(r, .24), .15)
    t = np.clip((np.log2(np.maximum(r @ LUM, 0) + 1e-4) - np.log2(.18)) / 3.4 + .5, 0, 1)[..., None]; r = r * ((1 - t) * np.array([.93, 1.0, 1.12], np.float32) + t * np.array([1.05, 1.0, .90], np.float32))     # ombres plus froides, lumières plus chaudes
    return to_display(r, exposure=EXPO + clef(f, (FIN - 18, .0), (FIN - 9, .22), (FIN, .85)))


# ------------------------------------------------------------------ recalage (tools/suite.py --mode fixe) : les vantaux tournent, il faut suivre le bois
_proj, _dates = RP.project, {}
def _image(cam):
    """numéro d'image d'une caméra (elle avance sans cesse : une seule position par image)"""
    if not _dates:
        for q in range(1, 2 * G.LAST + 2): p = G.chemin(q / 2)[0]; _dates[q / 2] = p[1]
    y = cam["matrix"][1][3]; return min(_dates, key=lambda q: abs(_dates[q] - y))
def _suivre(P, fa, fb):
    """positions des points des vantaux à l'image fb, d'après leurs positions à l'image fa"""
    if abs(fa - fb) < .25: return P
    Q = P.copy(); a, b = G.angles(fa), G.angles(fb)
    for c, t0, t1 in ((1, a[0], b[0]), (-1, a[1], b[1])):
        (ax, ay), (ux, uy), (nx, ny) = G.plan_vantail(t0, c); dx, dy = P[..., 0] - ax, P[..., 1] - ay; u, n = dx * ux + dy * uy, dx * nx + dy * ny + G.AXE[1]
        m = (u > -.08) & (u < G.LARG + .03) & (n > -.32) & (n < G.EP + .06) & (P[..., 2] > G.BAS - .02) & (P[..., 2] < G.ZS + G.RV + .05); _, (vx, vy), (wx, wy) = G.plan_vantail(t1, c); k = n - G.AXE[1]
        Q[..., 0] = np.where(m, ax + vx * u + wx * k, Q[..., 0]); Q[..., 1] = np.where(m, ay + vy * u + wy * k, Q[..., 1])
    return Q
def _motion(P, ca, cb, h, w):
    x0, y0, _ = _proj(P, ca, h, w); x1, y1, z = _proj(_suivre(P, _image(ca), _image(cb)), cb, h, w); return x1 - x0, y1 - y0, z
RP.motion = _motion
