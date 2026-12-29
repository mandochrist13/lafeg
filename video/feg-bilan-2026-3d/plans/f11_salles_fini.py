import sys, os
import json, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
from f09_ecran import *
GRAIN = .012; BOUGE = True; A_ = encre(gras(lire_page(FILM + "salles.png")), 1.5); B_ = encre(gras(lire_page(FILM + "salles_presse.png")), 1.5)
recompose = liseres                                                          # images sautées : bords francs autour du téléphone et des copeaux (f09_ecran.py)


Y0, Y1 = 2259, 2811                                                         # la bande du bouton dans la page (../feg26/_lotC/montages.py : presse())


def bouton(k):
    """page où le bouton est enfoncé de k (0 à 1) : les deux états sont ramenés à la même taille avant le fondu, sinon « RÉSERVER » se lit en double"""
    w, h = A_.shape[1], Y1 - Y0; T = lambda q, d: np.array([[q, 0, w * (1 - q) / 2], [0, q, h * (1 - q) / 2 + d], [0, 0, 1.]]); M = T(1 - .045 * k, 3. * k); N = M @ np.linalg.inv(T(.955, 3.)); r = lambda p, m: cv2.warpAffine(p[Y0:Y1], np.float32(m[:2]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    p = A_.copy(); p[Y0:Y1] = np.clip(r(A_, M) * (1 - k) + r(B_, N) * k, 0, 1); return p


def page(f):
    """le bouton s'enfonce à l'image 56, se relâche à moitié"""
    k = float(np.interp(f, (54.5, 57, 61, 66), (0, 1, 1, .55))); return A_ if k <= 0 else B_ if k >= 1 else bouton(k)


def force(f):
    """l'écran baisse de lumière une fois la salle réservée"""
    return float(np.interp(f, (1, 66, 84, 96), (.95, .95, .12, .035)))


_J = {}


def lueur_suit(im, cam, f, d):
    """dans le calcul 3D, la lampe qui imite l'écran (« lueur ») garde toute sa force : la tranche de la cale, juste dessous, restait blanche sous un écran presque éteint. Ici cette lueur baisse avec force(f). Sur le dessus de la barre avant de la cale (placé par projection), on sépare la lumière chaude de l'atelier, qui reste, et la lueur blanche de l'écran, qui suit l'écran ; le grain du bois ne change pas"""
    r = force(f) / force(1)
    if r > .999: return im
    J = _J.get(d) or _J.setdefault(d, json.load(open(os.path.join(d, "ecrans.json")))["tel"]); H, W = im.shape[:2]; k = W / 1600.; c, s = np.cos(np.radians(-9.)), np.sin(np.radians(-9.)); K = np.array([[1, 0, 0, 0], [0, c, -s, -.0062], [0, s, c, .012], [0, 0, 0, 1.]]) @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, (J["h"] + .0062) / 2], [0, 0, 0, 1.]]); C = np.asarray(J["M"][str(f)]) @ np.linalg.inv(K)      # repère de la cale (même calcul que f09_ecran._cache)
    q, z = vers_image(cam, (np.array([(-.046, -.0310, .030, 1), (.046, -.0310, .030, 1), (-.046, -.0111, .030, 1), (.046, -.0111, .030, 1)]) @ C.T)[:, :3], H, W)
    if z.min() < .01: return im
    x0, y0 = np.maximum(np.floor(q.min(0) - 34 * k).astype(int), 0); x1, y1 = np.ceil(q.max(0) + 34 * k).astype(int); x1, y1 = min(x1, W), min(y1, H)
    if x1 - x0 < 8 or y1 - y0 < 8: return im                                 # la cale est sortie du cadre
    Z = im[y0:y1, x0:x1]; y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); pas = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); L = np.linalg.norm(q[1] - q[0]); e = (q[1] - q[0]) / L; u = ((x - q[0][0]) * e[0] + (y - q[0][1]) * e[1]) / L * .092 - .046      # u : place le long de la barre (m)
    bas = np.array([-e[1], e[0]]) * 6 * k; dans = np.zeros(Z.shape[:2], np.uint8); cv2.fillPoly(dans, [np.round((np.array([q[0] + bas, q[1] + bas, q[1], q[3], q[2], q[0]]) - (x0, y0) + .5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); dans = dans.astype(np.float32) / 255; m = cv2.GaussianBlur(dans, (0, 0), 1.1 * k + .3)      # le dessus de la barre et son arête avant
    if m.max() <= 0: return im
    P = np.dstack([Z, np.ones(Z.shape[:2], np.float32)]) * dans[..., None]; T = sum(cv2.warpAffine(P, np.float32([[1, 0, t * k * e[0]], [0, 1, t * k * e[1]]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR) * float(np.exp(-(t / 12.) ** 2 / 2)) for t in range(-27, 28, 3)); T = T[..., :3] / np.maximum(T[..., 3:], 1e-4)      # lumière moyenne le long de la barre
    ch, bl = np.float32([1, .455, .22]), np.float32([1, .759, .613]); g = np.maximum(((T[..., 1] - ch[1] * T[..., 0]) / (bl[1] - ch[1]) + (T[..., 2] - ch[2] * T[..., 0]) / (bl[2] - ch[2])) / 2, 0)      # part blanche
    a = np.clip(T[..., 0] - g, .12, .14 + 1.2 * pas((u + .004) / .022))[..., None] * ch; G = np.clip((a + r * np.maximum(T - a, 0)) / np.maximum(T, 1e-4), 0, 1); im = im.copy(); im[y0:y1, x0:x1] = Z * (1 - m[..., None] * (1 - G)).astype(np.float32); return im


def fini(E, cam, f, d):
    w = E["rgb"].shape[1]; E = dict(E, rgb=lueur_suit(E["rgb"], cam, f, d)); im = ecran_net(E, cam, f, d, "tel", page(f), force(f), w, lambda x: bloom(x, .075, (3, 9, 28, 80), 30)); return to_display(vignette(im, .22), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.6")))
