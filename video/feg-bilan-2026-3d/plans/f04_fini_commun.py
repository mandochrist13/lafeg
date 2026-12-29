"""f04_fini_commun.py : finition partagée des plans jumeaux (établi / table).
  poussieres(rgb, E, cam, f, O, boite, …)  grains de poussière qui flottent dans la lumière, avec leur flou d'objectif (rien dans Cycles)
  etal(rgb, …)                             halo, vignette, tons → image d'affichage"""
import os, json
from finish import *


def poussieres(rgb, E, cam, f, O, boite, n=140, source=(.42, .36, .34), force=.05, coul=(1., .72, .42), lens=27., nombre_f=5.6, point=.26, vitesse=.012, graine=5, portee=.45, bouffees=()):
    """boite : ((x0, x1), (y0, y1), (z0, z1)) autour de l'ancre O ; source : lampe ; portee : distance (m) où la lumière a baissé de moitié ; bouffees : [(image, x, y, z, nombre, force)…] poussière soulevée par un choc"""
    H, W = rgb.shape[:2]; g = np.random.default_rng(graine); O = np.asarray(O, float); B = np.array(boite, float); L = B[:, 1] - B[:, 0]; t = f / 24.; M = np.asarray(cam["matrix"], float); R, C = M[:3, :3], M[:3, 3]
    P0 = g.random((n, 3)); ph = g.uniform(0, 6.28, (n, 3)); v = g.normal(0, 1, (n, 3)) * vitesse + np.array([-.25, .1, .30]) * vitesse; p = (P0 * L + v * t + .006 * np.sin(ph + t * g.uniform(.4, 1.3, (n, 3)))) % L + B[:, 0]; bord = np.clip(np.minimum((p - B[:, 0]) / L, (B[:, 1] - p) / L).min(1) / .12, 0, 1); e = g.lognormal(0, .7, n) * bord
    for f0, x, y, z, m, k in bouffees:
        if f < f0: continue
        h = (f - f0) / 24.; g2 = np.random.default_rng(int(f0) * 7 + 1); a = g2.uniform(0, 6.28, m); r = g2.gamma(2., .5, m); d = np.stack([np.cos(a) * r * .10, np.sin(a) * r * .06, .035 + .10 * g2.random(m) * r], 1); q = np.array([x, y, z]) + g2.normal(0, 1, (m, 3)) * [.030, .015, .002]; q = q + d * (1 - np.exp(-4.5 * h)) / 4.5 - np.array([0, 0, .010]) * h; p = np.concatenate([p, q]); e = np.r_[e, k * g2.lognormal(0, .6, m) * np.exp(-h / 1.4) * min(1., h * 24 / 2.)]
    d = np.linalg.norm(p - np.array(source), axis=1); lum = e / (1 + (d / portee) ** 2); q = (p + O - C) @ R; z = -q[:, 2]; ok = z > .06; fx = cam["fx"]; u = (.5 + fx * q[:, 0] / np.maximum(z, 1e-3)) * W; w = H / 2 - fx * q[:, 1] / np.maximum(z, 1e-3) * W; coc = (lens / nombre_f * 1e-3) * lens * np.abs(1 / point - 1 / np.maximum(z, 1e-3)) / 36. * W; add = np.zeros((H, W), np.float32); pos = E.get("pos"); D = None if pos is None else -((pos - C) @ R)[..., 2]
    for i in np.flatnonzero(ok):
        r = max(.75 * W / 1600 * 1.2, coc[i] / 2); x0, y0 = int(u[i] - r - 2), int(w[i] - r - 2); x1, y1 = int(u[i] + r + 3), int(w[i] + r + 3)
        if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H: continue
        cx, cy = int(np.clip(u[i], 0, W - 1)), int(np.clip(w[i], 0, H - 1))
        if D is not None and 0 < D[cy, cx] < z[i] - .004: continue
        a, b = np.mgrid[max(0, y0):min(H, y1), max(0, x0):min(W, x1)]; rr = np.hypot(b + .5 - u[i], a + .5 - w[i]); add[max(0, y0):min(H, y1), max(0, x0):min(W, x1)] += (np.clip(r - rr + .5, 0, 1) * (.75 + .25 * np.clip(rr / r, 0, 1) ** 4) * lum[i] / max(1., (r / (1.6 * W / 1600)) ** 2 * .55 + .45)).astype(np.float32)
    return rgb + add[..., None] * np.asarray(coul, np.float32) * force


def etal(rgb, halo=.07, vig=.24, expo=.6, contraste="AgX - Medium High Contrast"):
    im = bloom(rgb, halo, (3, 9, 28, 80), 24.); return to_display(vignette(im, vig), contraste, float(os.environ.get("EXPO", expo)))


def jour(rgb, expo=.42, sat=1.08, halo=.07, vig=.22):
    """même étalonnage que les plans de la salle (f03_air.etalonne), pour que la table soit la même d'un lot à l'autre"""
    from f03_air import etalonne
    e = lambda k, v: float(os.environ.get(k, v)); return etalonne(to_display(vignette(bloom(rgb, halo, (3, 9, 28, 80), 30.), vig), "AgX - Medium High Contrast", e("EXPO", expo)), e("SAT", sat), .03)


def _projette(P, cam, W, H):
    M = np.asarray(cam["matrix"], np.float32); q = (P - M[:3, 3]) @ M[:3, :3]; z = np.maximum(-q[..., 2], 1e-3); return np.stack([(.5 + cam["fx"] * q[..., 0] / z) * W, H / 2 - cam["fx"] * q[..., 1] / z * W], -1).astype(np.float32), z.astype(np.float32)


def flou_camera(rgb, E, d, f, obt=.5, prises=15, maxi=.12):
    """flou de bougé dû au seul déplacement de la caméra (décor immobile) : chaque point est projeté par la caméra de l'image d'avant et par celle d'après (cams.json, écrit en entier quand on calcule une suite d'images) ;
    étalement le long du mouvement, bords compris (vitesse dominante du voisinage, profondeur comparée). obt : part de l'image pendant laquelle l'obturateur est ouvert"""
    C = json.load(open(d + "/cams.json")); c = C.get(str(f)); ia = next((k for k in (1, 2, 3, 4) if str(f - k) in C), None); ib = next((k for k in (1, 2, 3, 4) if str(f + k) in C), None)      # images calculées de deux en deux ou de trois en trois : on prend les plus proches
    if c is None or ia is None or ib is None: return rgb
    a, b = C[str(f - ia)], C[str(f + ib)]
    H, W = rgb.shape[:2]; rays, o = cam_rays(c, H, W); pos = E["pos"]; loin = np.abs(pos).sum(-1) < 1e-6; P = np.where(loin[..., None], o + rays * 4000., pos).astype(np.float32); ua, _ = _projette(P, a, W, H); ub, _ = _projette(P, b, W, H); _, Z = _projette(P, c, W, H); v = (ub - ua) / (ia + ib) * obt; n = np.linalg.norm(v, axis=-1); k = np.minimum(1., maxi * W / np.maximum(n, 1e-6)); v = v * k[..., None]; n = n * k
    if np.percentile(n, 98) < .6: return rgb
    t = 16; h, w = (H + t - 1) // t, (W + t - 1) // t; n_ = np.pad(n, ((0, h * t - H), (0, w * t - W)), "edge"); v_ = np.pad(v, ((0, h * t - H), (0, w * t - W), (0, 0)), "edge"); B = n_.reshape(h, t, w, t).swapaxes(1, 2).reshape(h, w, -1); i = B.argmax(-1); V = v_.reshape(h, t, w, t, 2).swapaxes(1, 2).reshape(h, w, -1, 2); vm = np.take_along_axis(V, i[..., None, None], 2)[:, :, 0]; r = int(np.ceil(n.max() / 2 / t))
    for _ in range(max(1, r)):                                           # la vitesse la plus forte gagne ses voisines
        p = np.pad(vm, ((1, 1), (1, 1), (0, 0)), "edge"); S = np.stack([p[1 + y:h + 1 + y, 1 + x:w + 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)], 2); i = np.linalg.norm(S, axis=-1).argmax(-1); vm = np.take_along_axis(S, i[..., None, None], 2)[:, :, 0]
    VM = cv2.resize(cv2.GaussianBlur(vm, (0, 0), .8), (w * t, h * t), interpolation=cv2.INTER_LINEAR)[:H, :W]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.random.default_rng(f).random((H, W)).astype(np.float32) - .5; tot = rgb.astype(np.float32) * .02; poids = np.full((H, W), .02, np.float32); mou = lambda a, b: np.clip(1 - (a - b) / (.04 * np.minimum(a, b) + 1e-3), 0, 1); cone = lambda e, m: np.clip(1 - e / np.maximum(m, .5), 0, 1); cyl = lambda e, m: 1 - np.clip((e - .95 * np.maximum(m, .5)) / (.10 * np.maximum(m, .5)), 0, 1); demi = n / 2
    for j in range(prises):
        s = (j + .5 + .7 * g) / prises - .5; X, Y = xx + VM[..., 0] * s, yy + VM[..., 1] * s; q = lambda im: cv2.remap(im, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); zs, ns, e = q(Z), q(demi), np.linalg.norm(VM, axis=-1) * np.abs(s); al = mou(zs, Z) * cone(e, ns) + mou(Z, zs) * cone(e, demi) + 2 * cyl(e, ns) * cyl(e, demi); tot += q(rgb.astype(np.float32)) * al[..., None]; poids += al
    return tot / poids[..., None]
