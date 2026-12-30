"""finition f12g : l'impression nette des pages, puis l'étalonnage de f12c (la même table, le même jour)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
from f12g_declaration_pages import nappe
from f12g_declaration_commun import part
GRAIN = .011
W_, H_ = 1920, 804


def _relit(p, cam):
    """copie légère rangée par tools/suivi.py → couleur, opacité, position, normales"""
    from finish import cam_rays
    Z = np.load(p); h, w = Z["dist"].shape; o = np.asarray(cam["matrix"], float)[:3, 3]; r = cam_rays(cam, h, w)[0]; r = r / np.linalg.norm(r, axis=-1, keepdims=True); q = Z["dist"][..., None]; E = dict(rgb=Z["rgb"].astype(np.float32), alpha=Z["alpha"].astype(np.float32) / 255, pos=np.where(q > 0, o + r * q, 0).astype(np.float32))
    if "normal" in Z: E["normal"] = Z["normal"].astype(np.float32) / 127
    return E


def complete(E, cam, f, d, u=5, v=28):
    """images 6 à 27 : seule la bande où passe la feuille est calculée (BORD=.26,0,.68,1) ; le reste, où rien ne bouge que la caméra, vient des images 5 et 28, raccordé en douceur"""
    im = E["rgb"]; w = im.shape[1]; c = np.nonzero(im.max((0, 2)) > 0)[0]; a, b = int(c[0]), int(c[-1]) + 1; P = [d + "_c/%04d.npz" % q for q in (u, v)]
    if b - a > .9 * w or not all(os.path.exists(p) for p in P): return im
    from finish import load_cam; from milieu_flou import milieu
    cu, cv = (load_cam(d + "/cams.json", q) for q in (u, v)); S = milieu(_relit(P[0], cu), cu, _relit(P[1], cv), cv, cam, (f - u) / float(v - u))["rgb"]; x = np.arange(w, dtype=np.float32); r = 36. * w / 1600; m = np.clip((x - a - 3) / r, 0, 1) * np.clip((b - 4 - x) / r, 0, 1); m = (m * m * (3 - 2 * m))[None, :, None]; return im * m + S * (1 - m)


def fini(E, cam, f, d):
    e = lambda k, v: float(os.environ.get(k, v)); im = np.clip(complete(E, cam, f, d), 0, e("PLAFOND", 2.2)).astype(np.float32); h, w = im.shape[:2]      # plafond : la bille du stylo ne fait pas une étincelle
    if w < W_: im = cv2.resize(im, (W_, H_), interpolation=cv2.INTER_CUBIC if w > 1200 else cv2.INTER_LINEAR); im = np.maximum(im, 0)      # à la taille finale : les lettres sont posées point par point
    y = (np.arange(H_) + .5) / H_; flou = e("FLOU_BAS", 1.0) * np.clip((y - .42) / .58, 0, 1) ** 1.2      # le bas de la page, plus près que le point
    im = im * nappe(cam, f, W_, H_, flou, bouge=.5)
    im = bloom(im, .05, (3, 9, 28, 80), 30); o = etalonne(to_display(vignette(im, .22), "AgX - Medium High Contrast", e("EXPO", .14)), e("SAT", 1.14), .03)
    return np.clip(o + .22 * (o - cv2.GaussianBlur(o, (0, 0), 1.1)), 0, 1)
