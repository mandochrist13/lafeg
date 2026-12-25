"""Finition du plan n9b : la salle derrière le pupitre (pénombre bleue, micros ambre en bulles de flou), halo, vignette, étalonnage."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import n9b_commun as K, reproj as RP
GRAIN = .012
MIC = np.load(os.path.join(HERE, "..", "lib", "n9b", "micros.npz"))["P"]
def salle(cam, h, w, f):
    """fond : dégradé de nuit et anneaux des micros (positions de n9a), en disques de flou"""
    e = w / 1600; y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; im = np.broadcast_to(np.array([.0065, .0105, .021], np.float32) * (1.15 - .5 * y), (h, w, 3)).copy(); a = math.radians(-15.); P = MIC - np.array([0, .5, 1.6], np.float32); P = np.stack([P[:, 0], P[:, 1] * math.cos(a) - P[:, 2] * math.sin(a), P[:, 1] * math.sin(a) + P[:, 2] * math.cos(a)], -1) + np.array([0, .5, 1.6], np.float32)
    x, v, z = RP.project(P.astype(np.float32), cam, h, w); r = np.random.default_rng(5); al = r.uniform(.55, 1.35, len(P)); ok = z > .5; acc = np.zeros((h, w), np.float32)
    for q, t, g in zip(x[ok], v[ok], al[ok]):
        R = 31 * e
        if not (-R < q < w + R and -R < t < h + R): continue
        x0, x1, y0, y1 = int(max(0, q - R - 3)), int(min(w, q + R + 4)), int(max(0, t - R - 3)), int(min(h, t + R + 4)); gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.hypot(gx - q, gy - t); acc[y0:y1, x0:x1] += g * np.clip((R - d) / (1.6 * e) + .5, 0, 1) * (.82 + .28 * (d / R) ** 3)
    return im + acc[..., None] * np.array([.55, .235, .055], np.float32)
def fini(E, cam, f, d):
    r = E["rgb"]; h, w = r.shape[:2]; a = np.clip(E.get("alpha", np.ones((h, w), np.float32)), 0, 1)[..., None]; r = r + (1 - a) * salle(cam, h, w, f)
    r = bloom(r, .05); r = aberration(vignette(r, .22), .5); return to_display(r, exposure=float(os.environ.get("EXPO", 0)))
