"""Finition du plan 7 « Mille » : air doré de fin d'après-midi (plus présent quand la caméra monte), flou de mouvement de la montée, halo, étalonnage or et bleu."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; import n7_carte_commun as K, reproj as RP
GRAIN = .011; LUM = np.array([.2126, .7152, .0722], np.float32)


def cam_de(f, modele):
    """caméra exacte à l'image f (même formule que dans n7.py)"""
    x, y, z, c, r, t = K.camera(f); R = lambda a, i, j: (lambda m: (m.__setitem__((i, i), math.cos(a)), m.__setitem__((j, j), math.cos(a)), m.__setitem__((i, j), -math.sin(a)), m.__setitem__((j, i), math.sin(a)), m)[-1])(np.eye(4))
    M = R(c, 0, 1) @ R(t, 1, 2) @ R(r, 2, 0); M[:3, 3] = (x, y, z); return {"matrix": M.tolist(), "fx": modele["fx"], "shift": modele.get("shift", [0, 0]), "res": modele["res"]}


_n = np.random.default_rng(9).random((64, 64)).astype(np.float32)
def nuages(X, Y, m, dec=0.):
    """ombre de nuages très douce, attachée au sol (m : taille en mètres) → 0..1"""
    u, v = (X / m + dec) % 64, (Y / m + dec * 1.7) % 64; a = cv2.copyMakeBorder(_n, 2, 2, 2, 2, cv2.BORDER_WRAP); return cv2.remap(a, u.astype(np.float32) + 2, v.astype(np.float32) + 2, cv2.INTER_CUBIC)


def fini(E, cam, f, d):
    r = E["rgb"]; h, w = r.shape[:2]; P = RP.clean_pos(E, cam)[0]; c = np.asarray(cam["matrix"], np.float32)[:3, 3]; u = K.montee(f)
    v = nuages(P[..., 0], P[..., 1], 34., 5.3) * .7 + nuages(P[..., 0], P[..., 1], 13., 11.) * .3; r = r * (1 + (.30 * (v - .52)) * u)[..., None]                                # voiles de lumière sur la plateforme
    r = RP.motion_blur(r, P, cam_de(max(.5, f - 1), cam), cam_de(f + 1, cam), shutter=.36, maxlen=40 * w / 1600)
    z = np.linalg.norm(P - c, axis=-1); x = np.linspace(-.5, .5, w, dtype=np.float32)[None]; k = (1 - np.exp(-np.maximum(z - 6, 0) / 1500. * (1 - .7 * x)))[..., None]; r = r * (1 - k) + k * np.array([1.10, .76, .46], np.float32)       # poussière dorée en suspension, plus lumineuse du côté du soleil
    r = bloom(r, .06); r = aberration(vignette(r, .34), .5)
    t = np.clip((np.log2(np.maximum(r @ LUM, 1e-4)) - np.log2(.18)) / 3.2 + .5, 0, 1)[..., None]; r = r * ((1 - t) * np.array([.88, 1., 1.20], np.float32) + t * np.array([1.05, 1., .90], np.float32))                                # ombres bleutées, lumières chaudes
    im = to_display(r, "AgX - Medium High Contrast", exposure=float(os.environ.get("EXPO", .42))); g = (im @ LUM)[..., None]; return (g + (im - g) * (1.10 + .10 * u)).clip(0, 1)
