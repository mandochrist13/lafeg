"""Finition de A02 : ciel de nuit, étoile et son reflet (flous comme l'arrière-plan), halo, courbe."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *; import bf_commun as K; from bf_etoile import *; from bf_reflets import *
GRAIN = .010; EXPO = float(os.environ.get("EXPO", ".35")); AZ, EL, DE = math.radians(-11.5), math.radians(1.55), 2600.            # l'étoile : cap (0 = +Y, vers la droite), hauteur, distance


# ---------------------------------------------------------------- recalage des images sautées (tools/suite.py --mode fixe)
import reproj as _R
def eau_vue(P, a, cam):
    """pixels de mer. bf_reflets.masque_eau n'accepte que 2 cm d'écart d'altitude : les copies légères de tools/suivi.py, qui ne gardent que la distance, la perdent, et le reflet s'éteindrait une image sur deux. Ici : loin, sous l'horizon, à gauche de la maison, à peu près au niveau de l'eau."""
    h, w = a.shape[:2]; R, o = cam_rays(cam, h, w); o = np.asarray(o, np.float32); X = o[0] + R[..., 0] / np.maximum(R[..., 1], .2) * (12.2 - o[1]); m = (a > .5) & (np.abs(P).sum(-1) > 1e-6) & (R[..., 2] < -1e-3) & (np.abs(P[..., 2]) < .25 * o[2]) & (np.linalg.norm(P - o, axis=-1) > 5) & (X < .25); return cv2.medianBlur(m.astype(np.uint8), int(9 * w / 640) | 1) > 0
_plein = _R.fill_pos.__globals__.setdefault("_fill_pos_commun", _R.fill_pos)
def _positions(E, cam=None):
    """positions propres pour le recalage. L'arrière-plan est flou, sa passe Position est du bruit : on la remplace par des plans lisses (l'eau à z = 0, sinon la façade). Au bord d'un objet proche, la position mélange l'objet et le lointain (un fil de la grille devant la mer se retrouve à 50 m) : le bord suit l'objet."""
    P, miss = _plein(E, cam); h, w = miss.shape; d, o = cam_rays(cam, h, w); o = np.asarray(o, np.float32); brut = E["pos"] / np.maximum(E["alpha"], 1e-3)[..., None]; vide = (E["alpha"] < .04) | (np.abs(E["pos"]).sum(-1) < 1e-4)
    eau = eau_vue(brut, E["alpha"], cam); t = np.where(eau, -o[2] / np.minimum(d[..., 2], -1e-4), 12.2 / np.maximum(d[..., 1], .2)); tb = np.where(vide, 1e6, np.linalg.norm(brut - o, axis=-1) / np.linalg.norm(d, axis=-1)).astype(np.float32); n = np.linalg.norm(d, axis=-1)
    pres = tb * n < 5; k = np.ones((5, 5), np.uint8); tn = cv2.erode(np.where(pres, tb, np.float32(1e6)), k); mix = ~pres & (tn < 1e5) & (tb < .9 * t); bord_ = pres & (cv2.dilate((~pres).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
    return (o + d * np.where(mix | bord_, tn, np.where(pres, tb, t))[..., None]).astype(np.float32), miss
_R.fill_pos = _positions
import milieu as _MI                                                                               # même chose pour tools/suivi.py, qui recale avec milieu.py
_MI._pos = lambda E, cam: (_positions(E, cam)[0], np.abs(E["pos"]).sum(-1) < 1e-6)
def masque(P, f):
    """éclairement de l'étoile (0 à 1), le même partout : deux images ne se mélangent que selon la force réelle de l'éclat à cet instant"""
    fo, fa = K.eclat(K.temps("a02", f)); return np.full(P.shape[:2], fo + .42 * fa, np.float32)


def disque(im, d):
    """flou d'objectif : disque de diamètre d pixels"""
    n = int(d) + 3 | 1; Y, X = np.mgrid[:n, :n] - n // 2; k = np.clip(d / 2 + .5 - np.hypot(X, Y), 0, 1).astype(np.float32); return cv2.filter2D(im, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)


def coiffure(im, cam, cf):
    """l'enfant assis entre ses parents : coiffure ronde. Floues, les deux couettes du modèle dessinaient deux oreilles sur une tête étroite. Deux ellipses posées sur la vraie tête (repère du banc), teinte prise au même instant sur la tête du père, flou de l'arrière-plan."""
    H, W = im.shape[:2]; YM, PL = 12.2, .90; c, s = math.cos(-.06), math.sin(-.06); Y, X = np.mgrid[:H, :W].astype(np.float32)
    def ellipse(q, rx, rz): x, y, z = bord(cam, (1.94 + c * q[0] - s * q[1], YM - .30 + s * q[0] + c * q[1], PL + q[2]), H, W); k = cam["fx"] * W / z; return np.clip((1 - np.sqrt(((X - x) / (rx * k)) ** 2 + ((Y - y) / (rz * k)) ** 2)) * min(rx, rz) * k + .5, 0, 1).astype(np.float32)
    m = disque(np.maximum(ellipse((.075, -.09, .598), .128, .128), ellipse((.086, -.10, .510), .078, .100)), cf)[..., None]; px, py, _ = bord(cam, (1.462, YM - .30, PL + .718), H, W); return im * (1 - m) + im[int(py) - 4:int(py) + 5, int(px) - 3:int(px) + 4].reshape(-1, 3).mean(0) * m


def fini(E, cam, f, d):
    f = f % 1000; im = E["rgb"].copy(); H, W = im.shape[:2]; a = E["alpha"]; a = a if a.ndim == 3 else a[..., None]; t = K.temps("a02", f); fo, fa = K.eclat(t); D = distance(E, cam); cf = 36.8 * W / 1920; loin = np.clip((D - 5) / 2, 0, 1); loin = cv2.GaussianBlur(np.where(np.isfinite(loin), loin, 1).astype(np.float32), (0, 0), .8 * W / 1600)[..., None]
    im = coiffure(im, cam, .86 * cf)
    a = a * (1 - loin) + cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2.6 * W / 1600).reshape(H, W, 1) * loin                       # bords flous : la couverture, elle, n'est pas débruitée
    R, o = cam_rays(cam, H, W); el = R[..., 2] / np.hypot(R[..., 0], R[..., 1]); az = np.arctan2(R[..., 0], R[..., 1]); g = np.clip(el / .16, 0, 1)[..., None]; ciel = (1 - g) * np.array((.0125, .0215, .0420), np.float32) + g * np.array((.0030, .0062, .0165), np.float32)
    rng = np.random.default_rng(12); st = np.zeros((H, W, 3), np.float32)
    for k in range(70): x, y, m = rng.uniform(0, W), rng.uniform(0, H * .52), 10 ** rng.uniform(-1.5, .25); st[int(y), int(x)] += m * 46 * (W / 1600) ** 2 * np.array(((1, .86, .7), (.8, .9, 1), (1, 1, 1))[k % 3])
    ciel = ciel + disque(st, cf) * np.clip((el - .01) / .05, 0, 1)[..., None] * .022; im = im + ciel * (1 - a)
    c = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)]) * DE; x, y, z = bord(cam, c + [0, 0, 0], H, W); w_ = W / 1600; e = .30 + 1.0 * fo + .45 * fa
    et = etoile(H, W, x, y, 112 * w_, 1.45 * e, net=1.25) + faisceaux(cam, H, W, tuple(c), K.angle(t) + math.pi + AZ, None, force=.9) * .6; ref = np.zeros_like(im); eau = eau_vue(E["pos"], a[..., 0], cam).astype(np.float32)
    q = Eau(cam, H, W, t, eau, force=.6, vent=.6); ref = q.lampes([tuple(c)], [1.7e4 * e ** .75 * np.array(K.BLANC)], gros=.6); py = (np.arange(H, dtype=np.float32) - y) / H; ref = ref * (np.clip((py - .11) / .30, 0, 1) ** 1.3 * (1 - .45 * np.clip((py - .42) / .3, 0, 1)))[:, None, None]      # la colonne naît doucement sous l'horizon et s'éteint vers nous
    im = im + (disque(et.astype(np.float32), cf) + disque(ref.astype(np.float32), cf * .40)) * loin
    im = bloom(im, .13, (2, 7, 24, 90), 40); return to_display(vignette(im, .28), "AgX - Medium High Contrast", EXPO)
