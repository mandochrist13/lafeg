"""f03_air.py : finition commune aux plans de la salle (lot D). air(...) : soleil des fenêtres dans la poussière (marche dans la carte du soleil, sans points parasites au bord des flous) ; halo_vert(...) : lueur des voyants."""
import os, json
from finish import *
_c = {}
def carte(d, biais=.03):
    if d not in _c: D = read_exr(d + "/carte.exr"); S = json.load(open(d + "/carte.json")); _c[d] = {"depth": D["depth"], "m": np.asarray(S["matrix"], np.float32), "bias": biais}
    return _c[d]
def au_soleil(q, C):
    u = q @ C["m"][:3, :3].T + C["m"][:3, 3]; D = C["depth"]; k = D.shape[0]; i, j = (u[..., 0] * k).astype(np.int32), (u[..., 1] * k).astype(np.int32); d = (i >= 0) & (i < k) & (j >= 0) & (j < k); return np.where(d, u[..., 2] <= D[np.clip(j, 0, k - 1), np.clip(i, 0, k - 1)] + C["bias"], True)
def air(im, E, cam, f, C, densite=.03, amb=(.10, .095, .085), soleil=(1.6, 1.28, .90), sd=(-.9, .2, .33), g=.45, loin=11., pas=52, grain=(1.6, .45), vent=(.002, .004, .001), ech=2, gain=None):
    """gain(q) : facteur facultatif du soleil au point q"""
    H, W = im.shape[:2]; h, w = H // ech, W // ech; rays, o = cam_rays(cam, h, w); pos = E["pos"]; hit = np.abs(pos).sum(-1) > 1e-6
    if "alpha" in E: hit &= E["alpha"] > .5
    D = np.where(hit, np.linalg.norm(pos - o, axis=-1), loin).clip(0, loin).astype(np.float32); D = cv2.medianBlur(D, 5); D = cv2.GaussianBlur(D, (0, 0), 1.6); D = cv2.resize(D, (w, h), interpolation=cv2.INTER_AREA); rng = np.random.default_rng(1000 + f); jit = rng.random((h, w), dtype=np.float32); T = np.ones((h, w), np.float32); L = np.zeros((h, w, 3), np.float32); amb, sc = np.asarray(amb, np.float32), np.asarray(soleil, np.float32); sd = np.asarray(sd, np.float32); sd = sd / np.linalg.norm(sd); mu = (rays @ sd).clip(-1, 1); ph = (1 - g * g) / np.power(1 + g * g - 2 * g * mu, 1.5); vol = noise3(1)
    for i in range(pas):
        a, b = (i / pas) ** 1.6, ((i + 1) / pas) ** 1.6; q = o + rays * (D * (a + (b - a) * jit))[..., None]; rho = densite * (1 - grain[1] + grain[1] * 2 * sample3(vol, (q + np.asarray(vent, np.float32) * f) / grain[0] * np.array([1, 1, 1.6], np.float32))); tr = np.exp(-rho * D * (b - a)); v = au_soleil(q, C).astype(np.float32)
        if gain is not None: v = v * gain(q)
        L += (T * (1 - tr))[..., None] * (amb + sc * (ph * v)[..., None]); T *= tr
    L = cv2.GaussianBlur(cv2.medianBlur(L, 5), (0, 0), 2.4); T = cv2.GaussianBlur(T, (0, 0), 1.6); return im * cv2.resize(T, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] + cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC).clip(0)
def halo_vert(im, force=1., coul=(.10, 1., .34)):
    """autour de ce qui brille en vert : un cœur, une lueur, un voile (largeurs en fraction de l'image)"""
    W = im.shape[1]; m = np.clip(im[..., 1] - 1.7 * np.maximum(im[..., 0], im[..., 2] * .8) - .15, 0, 60).astype(np.float32); s = W / 1600; return im + ((.30 * cv2.GaussianBlur(m, (0, 0), 4. * s) + .34 * cv2.GaussianBlur(m, (0, 0), 12 * s) + .30 * cv2.GaussianBlur(m, (0, 0), 42 * s)) * force)[..., None] * np.asarray(coul, np.float32)

def etalonne(d, sat=1.08, chaud=.02, noir=.0, pied=.0):
    """image d'affichage (0..1) : un peu de couleur en plus dans les tons moyens, hautes lumières chaudes, ombres à peine bleues"""
    d = np.clip(d, 0, 1); l = d @ np.array([.2126, .7152, .0722], np.float32); k = 1 + (sat - 1) * (1 - np.abs(2 * l - 1) ** 2); o = l[..., None] + (d - l[..., None]) * k[..., None]; h, b = np.clip((l - .45) / .5, 0, 1)[..., None], np.clip((.40 - l) / .4, 0, 1)[..., None]
    o = o * (1 + chaud * h * np.array([1., .25, -1.6], np.float32)) + chaud * .5 * b * np.array([-.35, .0, .55], np.float32) * l[..., None]; return np.clip((o - noir) / (1 - noir), 0, 1).astype(np.float32)
