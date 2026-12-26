"""reproj.py : recalage exact entre images d'un décor fixe, à partir de la passe Position et des caméras (cams.json).

  sky(...)      ciel HDRI calculé sans bruit pour une caméra (même convention que Cycles)
  accum(...)    moyenne d'une image et de ses voisines recalées : moins de bruit et de grouillement, sans traînée
  middle(...)   image intermédiaire entre deux images calculées (caméra connue à l'instant voulu)
  motion_blur() flou de mouvement de caméra (obturateur 180°), exact pour un décor fixe
"""
import math
import numpy as np, cv2
from finish import cam_rays

_hdr = {}


def sky(cam, h, w, path, rot=0.0, strength=1.0, tint=(1, 1, 1)):
    if path not in _hdr:
        _hdr[path] = np.maximum(cv2.imread(path, cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(np.float32), 0)
    im = _hdr[path]
    H, W = im.shape[:2]
    d, _ = cam_rays(cam, h, w)
    a = math.radians(rot)
    c, s = math.cos(a), math.sin(a)
    x, y, z = d[..., 0] * c - d[..., 1] * s, d[..., 0] * s + d[..., 1] * c, d[..., 2]
    u = (-np.arctan2(y, x) / (2 * math.pi) + 0.5) * W - 0.5
    v = (0.5 - np.arctan2(z, np.hypot(x, y)) / math.pi) * H - 0.5
    pad = 4
    ext = np.concatenate([im[:, -pad:], im, im[:, :pad]], 1)
    out = cv2.remap(ext, (u + pad).astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out * strength * np.asarray(tint, np.float32)


def project(P, cam, h, w):
    """positions monde → coordonnées pixel (x, y) et profondeur."""
    M = np.asarray(cam["matrix"], np.float32)
    q = (P - M[:3, 3]) @ M[:3, :3]
    z = np.maximum(-q[..., 2], 1e-4)
    sx, sy = cam.get("shift", (0, 0))
    x = (q[..., 0] / z * cam["fx"] - sx + 0.5) * w - 0.5
    y = h / 2 - (q[..., 1] / z * cam["fx"] - sy) * w - 0.5
    return x.astype(np.float32), y.astype(np.float32), z.astype(np.float32)


def clean_pos(E, cam, far=4000.0):
    """position corrigée de la couverture (alpha) ; le ciel est mis très loin, dans la direction du rayon."""
    h, w = E["rgb"].shape[:2]
    a = E.get("alpha")
    a = np.ones((h, w), np.float32) if a is None else a
    P = E["pos"] / np.maximum(a, 1e-3)[..., None]
    d, o = cam_rays(cam, h, w)
    miss = (a < 0.04) | (np.abs(E["pos"]).sum(-1) < 1e-4)
    return np.where(miss[..., None], o + d * far, P).astype(np.float32), miss


def grid(h, w):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y


def inverse_map(Pt, cam_s, h, w):
    """pour chaque pixel de l'image visée (positions Pt connues), où regarder dans l'image source."""
    return project(Pt, cam_s, h, w)


def warp(im, x, y, cubic=True):
    if not cubic:
        return cv2.remap(im, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    k = np.ones((3, 3), np.uint8)
    n = lambda q: cv2.remap(q, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(cv2.remap(im, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), n(cv2.erode(im, k)), n(cv2.dilate(im, k)))


def fill_pos(E, cam=None):
    """positions de l'avant-plan prolongées dans le ciel (plus proche voisin) : le bord d'un objet suit l'objet, le ciel est ajouté après.
    La passe Position n'est sûre que dans un pixel entièrement couvert par une seule surface : les pixels de bord prennent la position
    du pixel plein le plus proche, et ceux qui mélangent deux profondeurs celle de la surface la plus proche de la caméra."""
    h, w = E["rgb"].shape[:2]
    a = E.get("alpha")
    a = np.ones((h, w), np.float32) if a is None else a
    void = np.abs(E["pos"]).sum(-1) < 1e-4
    miss = (a < 0.04) | void
    bad = (a < 0.985) | void
    P = (E["pos"] / np.maximum(a, 1e-3)[..., None]).astype(np.float32)
    if cam is not None:
        z = np.linalg.norm(P - np.asarray(cam["matrix"], np.float32)[:3, 3], axis=-1).astype(np.float32)
        k = np.ones((3, 3), np.uint8)
        lo, hi = cv2.erode(np.where(bad, np.float32(1e9), z), k), cv2.dilate(np.where(bad, np.float32(0), z), k)
        mix = ~bad & (z - lo > 0.012 * lo) & (hi - z > 0.012 * hi)
        best, src = np.where(bad | mix, np.float32(1e9), z), np.arange(h * w).reshape(h, w)
        zz, ss = best.copy(), src.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = np.roll(zz, (dy, dx), (0, 1))
                if dy: q[0 if dy > 0 else -1] = 1e9      # np.roll enroule : la première ligne ne doit pas lire la dernière (sinon un objet du bas de l'image laisse une tache au ras du haut)
                if dx: q[:, 0 if dx > 0 else -1] = 1e9
                m = mix & (q < best)
                best[m] = q[m]
                src[m] = np.roll(ss, (dy, dx), (0, 1))[m]
        ok = mix & (best < 1e8)
        P[ok] = P.reshape(-1, 3)[src[ok]]
        bad |= mix & ~ok
    if bad.any() and not bad.all():
        _, lab = cv2.distanceTransformWithLabels(bad.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        val = np.flatnonzero(~bad.ravel())
        idx = np.zeros(lab.max() + 1, np.int64)
        idx[lab.ravel()[val]] = val
        P = P.reshape(-1, 3)[idx[lab.ravel()]].reshape(h, w, 3)
    return P, miss


def lum(x):
    return np.log1p(np.maximum(x @ np.array([0.2126, 0.7152, 0.0722], np.float32), 0) * 10)


def motion(P, cam_from, cam_to, h, w):
    """déplacement en pixels, d'une caméra à l'autre, du point vu à chaque pixel."""
    x0, y0, _ = project(P, cam_from, h, w)
    x1, y1, z = project(P, cam_to, h, w)
    return x1 - x0, y1 - y0, z


def accum(items, i, r=2, sig=0.16, ztol=0.02, masque=None):
    """items : liste de {'rgba': (h, w, 4) prémultiplié, SANS le ciel, 'P': fill_pos, 'miss', 'cam'} ou None ; i : image visée."""
    T = items[i]
    h, w = T["rgba"].shape[:2]
    gx, gy = grid(h, w)
    acc, wt = T["rgba"].copy(), np.ones((h, w, 1), np.float32)
    key = lambda q: cv2.GaussianBlur(lum(q[..., :3]) + q[..., 3], (0, 0), 1.2)
    lt = key(T["rgba"])
    for d in range(-r, r + 1):
        j = i + d
        if d == 0 or j < 0 or j >= len(items) or items[j] is None:
            continue
        S = items[j]
        mx, my, z = motion(T["P"], T["cam"], S["cam"], h, w)
        x, y = gx + mx, gy + my
        im = warp(S["rgba"], x, y)
        err = np.linalg.norm(warp(S["P"], x, y, False) - T["P"], axis=-1) / np.maximum(z, 1e-3)
        near = np.where(T["miss"], 1.0, np.exp(-(err / ztol) ** 2))
        inside = (x > -0.5) & (y > -0.5) & (x < w - 0.5) & (y < h - 0.5)
        k = np.exp(-(np.abs(key(im) - lt) / sig) ** 2) * near * inside * (0.95 ** abs(d))
        if masque is not None: k = k * np.exp(-((masque(T["P"], S["f"]) - masque(T["P"], T["f"])) / .04) ** 2)      # le soleil n'éclairait pas ce point de la même façon : on ne mélange pas
        acc += im * k[..., None]
        wt += k[..., None]
    return acc / wt


SIG_R = .35


def middle(A, B, cam_t, h, w, t=0.5, it=8, masque=None):
    """image à l'instant t entre A et B (décor fixe, ciel ajouté après) : point fixe par pixel depuis trois départs (sur place, voisin le plus proche, voisin le plus lointain), contrôle, puis mélange."""
    gx, gy = grid(h, w); K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))

    def extreme(m, near):
        """mouvement du voisin le plus proche (ou le plus lointain) de la caméra dans un disque de 9 px"""
        z = m[..., 2]; e = (cv2.erode if near else cv2.dilate)(z, K); out = m[..., :2].copy(); best = np.full(z.shape, 1e9, np.float32)
        for dy in range(-4, 5, 2):
            for dx in range(-4, 5, 2):
                if dx * dx + dy * dy > 20: continue
                T = np.float32([[1, 0, dx], [0, 1, dy]]); q = cv2.warpAffine(m, T, (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); d = np.abs(q[..., 2] - e); k = d < best; best[k] = d[k]; out[k] = q[..., :2][k]
        return out

    def fetch(S):
        mx, my, z = motion(S["P"], S["cam"], cam_t, h, w)
        m = np.stack([mx, my, z], -1).astype(np.float32); bx = by = bz = br = bc = None
        q = np.stack([z, np.roll(z, -1, 0), np.roll(z, -1, 1), np.roll(z, (-1, -1), (0, 1))]); saut = (q.max(0) - q.min(0)) > .012 * q.min(0)      # case à cheval sur deux surfaces : la valeur interpolée n'existe pas
        for v0 in (m[..., :2], extreme(m, True), extreme(m, False)):
            x, y = gx - v0[..., 0], gy - v0[..., 1]
            for _ in range(it):
                v = warp(m, x, y, False)
                x, y = gx - v[..., 0], gy - v[..., 1]
            v = warp(m, x, y, False)
            r = np.hypot(x + v[..., 0] - gx, y + v[..., 1] - gy); zz = v[..., 2]; cc = saut[np.clip(np.floor(y), 0, h - 1).astype(int), np.clip(np.floor(x), 0, w - 1).astype(int)]
            if br is None: bx, by, bz, br, bc = x.astype(np.float32), y.astype(np.float32), zz, r, cc; continue
            ok_n, ok_b = (r < .4) & ~cc, (br < .4) & ~bc                                # deux surfaces valables : la plus proche cache l'autre ; sinon la moins fausse
            k = np.where(ok_n & ok_b, zz < bz * .995, np.where(ok_n != ok_b, ok_n, r < br)); bx[k], by[k], bz[k], br[k], bc[k] = x[k], y[k], zz[k], r[k], cc[k]
        x, y = bx, by
        ok = np.exp(-(br / SIG_R) ** 2) * ((x > -0.5) & (y > -0.5) & (x < w - 0.5) & (y < h - 0.5))
        return warp(S["rgba"], x, y), cv2.remap(S["P"], x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE), bz, ok, bc
    a, Pa, za, ka, ca = fetch(A)
    b, Pb, zb, kb, cb = fetch(B)
    near = np.clip((zb - za) / np.maximum(0.03 * np.minimum(za, zb), 1e-4), -1, 1) * np.minimum(1, 4 * np.minimum(ka, kb))      # désaccord : l'objet le plus proche l'emporte, si les deux sont fiables
    near = np.where(ca != cb, 0, near); wa = (ka * np.where(ca & ~cb, .02, 1) + 1e-3) * (1 - t) * (1 + 0.95 * near)
    wb = (kb * np.where(cb & ~ca, .02, 1) + 1e-3) * t * (1 - 0.95 * near)
    if masque is not None:                                                 # une limite d'ombre se déplace : on dose A et B selon l'éclairement réel du point, pas selon le temps
        g_, f0, f1, ft = masque; P = np.where((wa >= wb)[..., None], Pa, Pb); m0, m1, mt = g_(P, f0), g_(P, f1), g_(P, ft); d = m1 - m0
        lam = np.clip((mt - m0) / np.where(np.abs(d) < 1e-3, 1, d), 0, 1); bouge = np.clip((np.abs(d) - .01) / .03, 0, 1); lam = lam * bouge + t * (1 - bouge); sa, sb = wa / max(1 - t, 1e-6), wb / max(t, 1e-6)
        wa, wb = sa * (1 - lam) + 1e-6, sb * lam + 1e-6
    s = (wa + wb)[..., None]; rgba = (a * wa[..., None] + b * wb[..., None]) / s
    c = np.clip(np.maximum(ka, kb) * 2 - .1, 0, 1).astype(np.float32)      # aucun des deux n'est fiable : moyenne des voisins fiables
    if (c < .5).any():
        g = lambda q: cv2.GaussianBlur(q, (0, 0), 1.1); f = g(rgba.astype(np.float32) * c[..., None]) / np.maximum(g(c), 1e-3)[..., None]; rgba = rgba * c[..., None] + f * (1 - c[..., None])
    return {"rgba": rgba, "P": np.where((wa >= wb)[..., None], Pa, Pb), "cam": cam_t}


def lerp_cam(ca, cb, t=0.5):
    """caméra intermédiaire (petite rotation : interpolation directe puis réorthonormalisation)."""
    A, B = np.asarray(ca["matrix"], np.float64), np.asarray(cb["matrix"], np.float64)
    M = A * (1 - t) + B * t
    u, _, v = np.linalg.svd(M[:3, :3])
    M[:3, :3] = u @ v
    return {"matrix": M.tolist(), "fx": ca["fx"] * (1 - t) + cb["fx"] * t, "shift": [ca["shift"][k] * (1 - t) + cb["shift"][k] * t for k in (0, 1)], "res": ca["res"]}


def motion_blur(rgb, P, cam_a, cam_b, shutter=0.5, taps=9, maxlen=60, dilate=9):
    """cam_a, cam_b : caméras de l'image précédente et de la suivante (écart de 2 images)."""
    h, w = rgb.shape[:2]
    xa, ya, _ = project(P, cam_a, h, w)
    xb, yb, _ = project(P, cam_b, h, w)
    vx, vy = (xb - xa) * 0.5 * shutter, (yb - ya) * 0.5 * shutter
    n = np.hypot(vx, vy)
    k = np.minimum(1, maxlen / np.maximum(n, 1e-3))
    vx, vy, n = vx * k, vy * k, n * k
    if n.max() < 0.4:
        return rgb
    if dilate > 1:  # l'objet rapide déborde sur le fond
        s = max(1, dilate // 3)
        sm = cv2.resize(n, (w // s, h // s), interpolation=cv2.INTER_AREA)
        yy, xx = np.mgrid[0:h // s, 0:w // s]
        best, bi = sm.copy(), np.stack([yy, xx], -1)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = np.roll(sm, (dy, dx), (0, 1))
                m = q > best * 1.15
                best[m] = q[m]
                bi[m] = np.stack([np.clip(yy - dy, 0, h // s - 1), np.clip(xx - dx, 0, w // s - 1)], -1)[m]
        svx, svy = cv2.resize(vx, (w // s, h // s), interpolation=cv2.INTER_AREA), cv2.resize(vy, (w // s, h // s), interpolation=cv2.INTER_AREA)
        vx = cv2.resize(svx[bi[..., 0], bi[..., 1]], (w, h), interpolation=cv2.INTER_LINEAR)
        vy = cv2.resize(svy[bi[..., 0], bi[..., 1]], (w, h), interpolation=cv2.INTER_LINEAR)
    gx, gy = grid(h, w)
    acc = np.zeros_like(rgb)
    for i in range(taps):
        u = (i + 0.5) / taps - 0.5
        acc += cv2.remap(rgb, gx + vx * u, gy + vy * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return acc / taps
