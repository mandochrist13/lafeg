"""Finition du plan n2.
  encre()   : les chiffres du cadran, presque effacés par le reflet de la fenêtre sur le verre (images 8 à 45), sont renforcés d'après le dessin d'origine, projeté par la caméra ; le reflet, les aiguilles et l'ordre des clartés restent.
              À la fin (dès l'image 84), le moucheté laissé par le débruiteur dans les grands chiffres est lissé, à l'intérieur de l'encre seulement.
  decale()  : même décalage de couleur que finish.aberration, en interpolation linéaire : la version cubique faisait du rouge négatif au bord des reflets très forts, donc un liseré vert."""
import os, math
from finish import *
GRAIN = .010
_H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _i, _r, _tz = math.radians(70), math.radians(-3), .0314
_R = np.array([[1, 0, 0], [0, math.cos(_i), -math.sin(_i)], [0, math.sin(_i), math.cos(_i)]]) @ np.array([[math.cos(_r), -math.sin(_r), 0], [math.sin(_r), math.cos(_r), 0], [0, 0, 1]]); _D = {}
def dessin():
    if not _D: e = cv2.resize(cv2.imread(_H + "/lib/n2/cadran.png")[..., 2], (2600, 2600), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; _D["e"] = 1 - e if e.mean() > .5 else e
    return _D["e"]
_doux = {}
def dessin_doux():
    """le dessin adouci avant d'être réduit 5 à 7 fois : sans cela, le bord des chiffres est en escalier et les filets fourmillent. Il sert à peindre, jamais à mesurer : ses filets sont trop pâles et l'anneau des minutes se romprait"""
    if 0 not in _doux: _doux[0] = cv2.GaussianBlur(dessin(), (0, 0), 2.6)
    return _doux[0]
def masque_encre(cam, h, w, doux=False):
    """couverture d'encre (0 à 1) de chaque pixel : rayon de la caméra jusqu'au plan du cadran, lecture du dessin (52 mm de côté)"""
    M = np.asarray(cam["matrix"], float); sx, sy = cam.get("shift", (0, 0)); x, y = np.meshgrid(np.arange(w, dtype=np.float64), np.arange(h, dtype=np.float64)); d = np.stack([((x + .5) / w - .5 + sx) / cam["fx"], ((h / 2 - y - .5) / w + sy) / cam["fx"], -np.ones_like(x)], -1) @ M[:3, :3].T
    o = (M[:3, 3] - np.array([0, 0, _tz])) @ _R; dl = d @ _R; t = -o[2] / dl[..., 2]; n = dessin().shape[0]; u, v = (o[0] + t * dl[..., 0]) * 1000, (o[1] + t * dl[..., 1]) * 1000
    return cv2.remap(dessin_doux() if doux else dessin(), ((u + 26) / 52 * n - .5).astype(np.float32), ((26 - v) / 52 * n - .5).astype(np.float32), cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderValue=0)
def entre(a, b, k): return {**a, "matrix": (np.asarray(a["matrix"], float) * (1 - k) + np.asarray(b["matrix"], float) * k).tolist(), "fx": a["fx"] * (1 - k) + b["fx"] * k}
def marche(x, a, b): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
def encre(im, E, cam, f):
    debut = marche(f, 7, 10.5) * (1 - marche(f, 44.5, 49)); fin = marche(f, 83, 87)
    if debut + fin <= 0: return im
    h, w = im.shape[:2]; a, b = E.get("cams", (cam, cam)); cs = [entre(cam, a, .25 * k / 5) for k in range(5, 0, -1)] + [cam] + [entre(cam, b, .25 * k / 5) for k in range(1, 6)]; m = np.mean([masque_encre(c, h, w) for c in cs], 0).astype(np.float32); L = im @ np.array([.2126, .7152, .0722], np.float32)
    if debut > 0:
        m1 = cv2.GaussianBlur(np.mean([masque_encre(q_, h, w, True) for q_ in cs], 0).astype(np.float32), (0, 0), .55 + 5 * (1 - marche(f, 7, 10.5))); r, bl = cv2.GaussianBlur(im[..., 0], (0, 0), 1), cv2.GaussianBlur(im[..., 2], (0, 0), 1); bleu = cv2.dilate(np.clip((bl - r - .035) / .07, 0, 1), np.ones((3, 3), np.uint8)); eclat = np.clip((cv2.GaussianBlur(L, (0, 0), 1.2) - .93) / .05, 0, 1); libre = (1 - bleu) * (1 - eclat)
        def dose(X, but):
            """de combien foncer : clarté de l'encre divisée par celle de l'émail voisin, mesurée autour de chaque chiffre"""
            L = X @ np.array([.2126, .7152, .0722], np.float32); s = 9.; p, q = (m > .75) * libre, (m < .02) * libre; G = lambda z: cv2.GaussianBlur(z.astype(np.float32), (0, 0), s); I, F_ = G(L * p) / (G(p) + 1e-4), G(L * q) / (G(q) + 1e-4); ok = np.clip(G(p) / .02, 0, 1); R = np.where(F_ > .02, I / np.maximum(F_, .02), 1.)
            R = np.clip(cv2.GaussianBlur((R * ok).astype(np.float32), (0, 0), s) / (cv2.GaussianBlur(ok, (0, 0), s) + 1e-3), .2, 1.3); return np.clip(1 - np.where(R > but, but + .22 * (R - but), R) / R, 0, .8) * debut
        im = im * (1 - (dose(im, .36) * m1 * libre)[..., None]); im = im * (1 - (dose(im, .50) * m1 * libre)[..., None])      # second passage : ce qui reste pâle dans le reflet le plus vif (images 38 à 41) rejoint le reste
    if fin > 0:
        w_ = (cv2.erode(m, np.ones((3, 3), np.uint8)) > .9).astype(np.float32); n = cv2.GaussianBlur(im * w_[..., None], (0, 0), 4.2) / (cv2.GaussianBlur(w_, (0, 0), 4.2)[..., None] + 1e-4); p = cv2.GaussianBlur(w_, (0, 0), .9) * w_ * fin; im = im * (1 - p[..., None]) + n * p[..., None]
    return im
def decale(rgb, px):
    H, W = rgb.shape[:2]; out = rgb.copy()
    for c, s in ((0, 1), (2, -1)): k = 1 + s * px / (W / 2); out[..., c] = cv2.warpAffine(rgb[..., c], np.float32([[k, 0, (1 - k) * W / 2], [0, k, (1 - k) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return out
def fini(E, cam, f, d):
    r = E["rgb"]; r = bloom(r, .035, (3, 10, 32, 100)); r = decale(vignette(r, .22), .5); return encre(to_display(r), E, cam, f)
