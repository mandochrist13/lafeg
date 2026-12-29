import sys, os
import cv2, numpy as np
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


def fini(E, cam, f, d):
    w = E["rgb"].shape[1]; im = ecran_net(E, cam, f, d, "tel", page(f), force(f), w, lambda x: bloom(x, .075, (3, 9, 28, 80), 30)); return to_display(vignette(im, .22), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.6")))
