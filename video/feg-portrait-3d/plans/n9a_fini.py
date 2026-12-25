"""Finition du plan n9a : salle + lumière des anneaux (rang par rang) → mise au point de la salle → anneaux en bulles → air → orateur → optique."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import numpy as np, cv2, n9a_commun as C, reproj as RP
GRAIN = .012
E_ = lambda k, d: float(os.environ.get(k, d))
AMBRE = np.array([1.0, .47, .10], np.float32)


def disque(d):
    """noyau rond adouci de diamètre d (pixels)"""
    r = d / 2; n = int(math.ceil(r + 1)); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); k = np.clip(r + .5 - np.hypot(x, y), 0, 1); return k / k.sum()


def cercle(z, foc, W, N=None):
    """diamètre du cercle de confusion en pixels, à la distance z"""
    F = C.FOCALE / 1000; N = N or C.OUVERTURE; return F * F / (N * (foc - F)) * np.abs(z - foc) / z / .036 * W


def flou(rgb, c):
    """flou de mise au point : quelques disques de tailles croissantes, mélangés selon le cercle de confusion de chaque pixel"""
    lo, hi = max(.8, float(np.percentile(c, .5))), max(.9, float(np.percentile(c, 99.5))); n = max(2, int(math.ceil(math.log(hi / lo) / math.log(1.32))) + 1) if hi / lo > 1.05 else 1; D = np.geomspace(lo, hi, n) if n > 1 else np.array([hi]); out = np.zeros_like(rgb); k = np.clip(np.log(np.clip(c, lo, hi) / lo) / max(1e-6, math.log(hi / lo)) * (n - 1), 0, n - 1) if n > 1 else np.zeros(c.shape, np.float32)
    for i, d in enumerate(D):
        w = np.clip(1 - np.abs(k - i), 0, 1).astype(np.float32)
        if w.max() <= 0: continue
        b = rgb if d < 1.0 else cv2.filter2D(rgb, -1, disque(d), borderType=cv2.BORDER_REPLICATE); out += b * w[..., None]
    return out


def lire(d, nom, f):
    p = "%s/%s/%04d.exr" % (d, nom, f); return read_exr(p) if os.path.exists(p) else None


def allumage(P, f):
    """éclat de l'anneau le plus proche, pour chaque point de la salle"""
    x, y = P[..., 0], P[..., 1] - C.YC; R = np.hypot(x, y); a = np.arctan2(x, y); i = np.clip(np.round((R - C.R0 - .12) / C.PAS), 0, C.N - 1).astype(np.int32); out = np.zeros(R.shape, np.float32)
    for r in range(C.N):
        k = C.P_["rang"] == r; m = i == r
        if not m.any(): continue
        A, e = C.P_["a"][k], C.allume(f, C.P_["f"][k]); out[m] = np.interp(a[m], A, e)
    return out


def anneaux(rgb, cam, f, z, foc):
    """chaque anneau : disque de lumière de la taille du cercle de confusion, coupé par les bords de l'objectif, caché par ce qui passe devant"""
    H, W = rgb.shape[:2]; e = C.allume(f, C.P_["f"]) * (~C.P_["vide"]); x, y, d = RP.project(C.ANNEAUX, cam, H, W); out = np.zeros_like(rgb); q = W / 1600; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; D = np.linalg.norm(C.ANNEAUX - o, axis=1)
    for k in np.flatnonzero((e > .002) & (x > -40 * q) & (x < W + 40 * q) & (y > -40 * q) & (y < H + 40 * q)):
        i, j = int(np.clip(round(float(x[k])), 0, W - 1)), int(np.clip(round(float(y[k])), 0, H - 1)); w = z[max(0, j - 1):j + 2, max(0, i - 1):i + 2]; vu = float(np.mean(w > D[k] - .10))
        if vu <= 0: continue
        c = float(cercle(d[k], foc, W)); r0 = .0115 / d[k] * cam["fx"] * W; r = math.hypot(c / 2, r0); n = int(math.ceil(r + 2)); X, Y = np.meshgrid(np.arange(int(x[k]) - n, int(x[k]) + n + 2), np.arange(int(y[k]) - n, int(y[k]) + n + 2)); g = np.hypot(X - x[k], Y - y[k]); m = np.clip(r + .5 - g, 0, 1); m = m * (.82 + .30 * np.clip(g / r, 0, 1) ** 3); m /= max(m.sum(), 1e-6)
        E = E_("ECLAT", 1.0) * 95 * e[k] * vu * (8 / d[k]) ** 2 * q * q; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H); out[Y[ok], X[ok]] += (m[ok] * E)[:, None] * AMBRE
    return rgb + out


def fini(E, cam, f, d):
    rgb, P = E["rgb"].astype(np.float32), E["pos"].astype(np.float32); H, W = rgb.shape[:2]; o = np.asarray(cam["matrix"], np.float32)[:3, 3]; M = np.asarray(cam["matrix"], np.float32); z = np.linalg.norm(P - o, axis=-1); prof = -((P - o) @ M[:3, :3])[..., 2]; prof = np.maximum(prof, 1.0); foc = C.chemin(f)[2]
    A = lire(d, "anneaux", f)
    if A is not None: rgb = rgb + A["rgb"] * (allumage(P, f) * E_("LUEUR", 1.0))[..., None]
    rgb = flou(rgb, cercle(prof, foc, W)); rgb = anneaux(rgb, cam, f, z, foc)
    k = 1 - np.exp(-prof * .012); rgb = rgb * (1 - k[..., None]) + k[..., None] * np.array([.030, .045, .085], np.float32) * E_("AIR", 1.0)
    Ho = lire(d, "homme", f)
    if Ho is not None: a = np.clip(Ho["alpha"], 0, 1)[..., None]; q = np.concatenate([Ho["rgb"], a], -1); c = float(cercle(2.6 if f > C.F_VOIX else foc, foc, W)); q = cv2.filter2D(q, -1, disque(c), borderType=cv2.BORDER_REPLICATE) if c > 1.2 else q; rgb = rgb * (1 - q[..., 3:]) + q[..., :3]
    rgb = bloom(rgb, .10); return to_display(aberration(vignette(rgb, .25), .5), exposure=E_("EXPO", 1.0))
