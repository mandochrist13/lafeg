"""f02_fini_commun.py : l'air de l'atelier, ajouté en finition (il n'y a aucun volume dans Cycles). Commun à f02_nuit, f02b_perce, f08_mur, f14_lampe.
  air(E, cam)                              → rayons, origine, distance du décor le long de chaque rayon
  halo(E, cam, f, lampes, …)               lumière diffusée par l'air autour de chaque lampe ; exacte pour une source ponctuelle, arrêtée par les objets, modulée par des volutes
  poussieres(E, cam, f, lampes, …)         grains de poussière en suspension, flous selon la mise au point, cachés par les objets, éclairés par les lampes
lampes : liste de (position, couleur linéaire (r, v, b), force)"""
from finish import *


def air(E, cam, loin=60.):
    h, w = E["rgb"].shape[:2]; rays, o = cam_rays(cam, h, w); t = np.where(E["alpha"] > .5, np.linalg.norm(E["pos"] - o, axis=-1), loin).astype(np.float32)
    return rays, o, 1. / cv2.GaussianBlur(cv2.medianBlur(1. / np.maximum(t, 1e-3), 5), (0, 0), max(.8, w / 640))      # la passe Position est bruitée dans le flou : on la lisse


def halo(E, cam, f, lampes, volutes=.45, ech=.10, vent=(.0006, .0003, .0009), n=10, graine=2, r0=.0, A=None):
    rays, o, t = A or air(E, cam); h, w = t.shape; out = np.zeros((h, w, 3), np.float32); vol = noise3(graine); s = max(1, w // 320); hs, ws = h // s, w // s; rs = cv2.resize(rays, (ws, hs), interpolation=cv2.INTER_AREA); ts = cv2.resize(t, (ws, hs), interpolation=cv2.INTER_AREA)
    for L, c, k in lampes:
        d = np.asarray(L, np.float32) - o; b = rays @ d; c2 = np.sqrt(np.maximum(float(d @ d) - b * b, r0 * r0 + 1e-8)); a0, a1 = np.arctan(-b / c2), np.arctan((t - b) / c2); I = (a1 - a0) / c2
        if volutes:
            bs, cs = cv2.resize(b, (ws, hs)), cv2.resize(c2, (ws, hs)); x0, x1 = np.arctan(-bs / cs), np.arctan((ts - bs) / cs); m = np.zeros((hs, ws), np.float32)
            for i in range(n): q = o + rs * (bs + cs * np.tan(x0 + (x1 - x0) * (i + .5) / n))[..., None]; m += sample3(vol, (q + np.asarray(vent, np.float32) * f) / ech * 8.)
            m = cv2.GaussianBlur(m / n, (0, 0), 3.0); I = I * (1 - volutes + 2 * volutes * cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC))
        out += I[..., None] * np.asarray(c, np.float32) * k
    return out


VERRE = np.array([(.0532, .0194), (.0505, .0211), (.0462, .0219), (.0397, .0238), (.0336, .0266), (.0213, .0336), (.0144, .0374), (.0067, .0397), (-.0011, .0405), (-.0085, .0398), (-.0154, .0379), (-.0213, .0351), (-.0262, .0319), (-.0297, .0286), (-.0324, .0258), (-.0357, .0212), (-.0377, .0176), (-.0403, .0090), (-.0416, 0.)])      # profil du verre de lightbulb_01 à l'échelle 1,35 : (hauteur par rapport à la lampe, rayon)


def boule(im, cam, P, force, coeur=.0205, voile=.024, haut=.002):
    """la lueur dans le verre de l'ampoule, la même à chaque image (l'image calculée ne la contient pas : sans_boule() de f02_decor.py) : un coeur autour du filament, un voile dans tout le verre, arrêtés au contour du verre. P : place de la lampe ; force : (r, v, b) au coeur"""
    h, w = im.shape[:2]; M = np.linalg.inv(np.asarray(cam["matrix"], float)); P = np.asarray(P, float)
    def pr(z): v = M @ np.r_[P + (0, 0, z), 1]; return np.array([(v[0] / -v[2] * cam["fx"] + .5) * w, (.5 * h / w - v[1] / -v[2] * cam["fx"]) * w, cam["fx"] * w / -v[2]])
    if (M @ np.r_[P, 1])[2] > -.05: return im
    x, y, k = pr(haut); n = int(.062 * k) + 3; a, b, c, d = max(0, int(y) - n), min(h, int(y) + n + 1), max(0, int(x) - n), min(w, int(x) + n + 1)
    if a >= b or c >= d: return im
    Q = np.array([pr(z) for z, _ in VERRE]); r = VERRE[:, 1] * Q[:, 2]; S = 8; C = np.concatenate([np.stack([Q[:, 0] - r, Q[:, 1]], 1), np.stack([Q[:, 0] + r, Q[:, 1]], 1)[::-1]]); m = np.zeros(((b - a) * S, (d - c) * S), np.uint8)
    cv2.fillPoly(m, [np.round((C - (c, a)) * S * 16 - 8).astype(np.int32)], 255, shift=4); m = cv2.GaussianBlur(cv2.resize(m.astype(np.float32) / 255, (d - c, b - a), interpolation=cv2.INTER_AREA), (0, 0), max(.5, w / 2400))
    yy, xx = np.mgrid[a:b, c:d]; q = np.hypot(xx + .5 - x, yy + .5 - y) / k; g = m * (np.exp(-(q / coeur) ** 2) + voile * np.exp(-(q / .055) ** 2)); out = im.copy(); out[a:b, c:d] += (g[..., None] * np.asarray(force, float)).astype(np.float32); return out


def _disque(r):                                                          # tache floue : plate, bord un peu plus clair, adouci sur un pixel
    n = int(math.ceil(r + 1.5)); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); return n, x, y


def poussieres(E, cam, f, lampes, boite, n=400, net=(0, 0, 0), ouv=4., taille=.00006, force=1., graine=5, derive=(.0002, 0, -.0001), tourb=.004, reste=.0, A=None, rmax=.06, eclaire=None):
    """boite : ((x0, y0, z0), (x1, y1, z1)) ; net : point de mise au point ; ouv : ouverture ; taille : rayon d'un grain (m) ; reste : éclairage d'ambiance, en plus des lampes ; eclaire(p) : 0 si le grain est dans l'ombre"""
    rays, o, t = A or air(E, cam); h, w = t.shape; g = np.random.default_rng(graine); lo, hi = np.asarray(boite[0], float), np.asarray(boite[1], float); u = g.random((n, 3)); ph, om = g.uniform(0, math.tau, (n, 3)), g.uniform(.010, .035, (n, 3)); sz = g.lognormal(0, .55, n); br = g.lognormal(0, .5, n)
    q = (u + np.asarray(derive) * f * g.uniform(.4, 1.6, (n, 1)) / (hi - lo)) % 1.; bord = np.clip(np.min(np.minimum(q, 1 - q), 1) / .06, 0, 1); p = lo + q * (hi - lo) + tourb * np.sin(om * f + ph); M = np.asarray(cam["matrix"], float); fx = cam["fx"]; F = fx * 36e-3; c = (p - M[:3, 3]) @ M[:3, :3]; z = -c[:, 2]; s = max(.02, float(-((np.asarray(net, float) - M[:3, 3]) @ M[:3, 2]))); out = np.zeros((h, w, 3), np.float32); sc = 1 + .5 * np.sin(om[:, 0] * 5 * f + ph[:, 1])
    for i in np.nonzero(z > .02)[0]:
        x, y = c[i, 0] / z[i] * fx * w + w / 2, -c[i, 1] / z[i] * fx * w + h / 2; r = min(rmax * w, .5 * w * F * F / (ouv * (s - F)) * abs(z[i] - s) / z[i] / 36e-3); r0 = taille * sz[i] / z[i] * fx * w; R = max(.75, math.hypot(r, r0)); a = int(math.ceil(R + 1.5)); xi, yi = int(x), int(y)
        if not (-a < xi < w + a and -a < yi < h + a): continue
        y0, y1, x0, x1 = max(0, yi - a), min(h, yi + a + 1), max(0, xi - a), min(w, xi + a + 1)
        if y1 <= y0 or x1 <= x0: continue
        I = np.full(3, reste)
        if eclaire is not None and eclaire(p[i]) <= 0: continue
        for L, co, k in lampes: d = np.asarray(L, float) - p[i]; I = I + np.asarray(co, float) * k / float(d @ d + 1e-4)
        yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(xx + .5 - x, yy + .5 - y); e = max(1., .22 * R); m = np.clip((R + .5 * e - d) / e, 0, 1); m = m * m * (3 - 2 * m) * (1 + .25 * np.clip(d / R, 0, 1) ** 4) / (math.pi * R * R + .8); m = m * (np.linalg.norm(p[i] - o) < t[y0:y1, x0:x1]); out[y0:y1, x0:x1] += (m[..., None] * I * (r0 * r0 * math.pi) * br[i] * sc[i] * bord[i] * force).astype(np.float32)
    return out


def faisceau(E, cam, f, sens, fen, coul, force=1., n=36, vol=.6, ech=.30, vent=(.0008, .0004, .0006), meneau=.030, homme=None, graine=4, A=None, bord=.012, loin=5.):
    """rayon de lune entrant par une fenêtre rectangulaire du plan x = fen[0] (y0, y1, z0, z1) : on additionne le long de chaque rayon de caméra les points d'air éclairés. sens : direction où va la lumière ; homme : (x, y, rayon), colonne qui fait de l'ombre"""
    rays, o, t = A or air(E, cam); h, w = t.shape; s = max(1, w // 480); hs, ws = h // s, w // s; rs = cv2.resize(rays, (ws, hs), interpolation=cv2.INTER_AREA); ts = np.minimum(cv2.resize(t, (ws, hs), interpolation=cv2.INTER_NEAREST), loin); d = np.asarray(sens, np.float32); d = d / np.linalg.norm(d); bruit = noise3(graine); g = np.random.default_rng(7); j = g.random((hs, ws)).astype(np.float32); acc = np.zeros((hs, ws), np.float32); x0, y0, y1, z0, z1 = fen; ym = (y0 + y1) / 2
    for i in range(n):
        r = ts * (i + j) / n; p = o + rs * r[..., None]; k = (p[..., 0] - x0) / d[0]; q = p - d * k[..., None]; e = bord + .008 * np.maximum(k, 0); m = np.clip(.5 + (np.minimum(q[..., 1] - y0, y1 - q[..., 1])) / (2 * e), 0, 1) * np.clip(.5 + (np.minimum(q[..., 2] - z0, z1 - q[..., 2])) / (2 * e), 0, 1) * np.clip(.5 + (np.abs(q[..., 1] - ym) - meneau) / (2 * e), 0, 1) * (k > 0)
        if homme is not None: vx, vy = homme[0] - p[..., 0], homme[1] - p[..., 1]; a = -(vx * d[0] + vy * d[1]) / math.hypot(d[0], d[1]); b = np.abs(vx * d[1] - vy * d[0]) / math.hypot(d[0], d[1]); m = m * (1 - np.clip(.5 + (homme[2] - b) / .05, 0, 1) * (a > 0))
        acc += m * (1 - vol + 2 * vol * sample3(bruit, (p + np.asarray(vent, np.float32) * f) / ech * 8.)) * ts / n
    acc = cv2.bilateralFilter(cv2.GaussianBlur(acc, (0, 0), 1.6), 7, .25, 4.); return cv2.resize(acc, (w, h), interpolation=cv2.INTER_CUBIC)[..., None].clip(0) * np.asarray(coul, np.float32) * force
