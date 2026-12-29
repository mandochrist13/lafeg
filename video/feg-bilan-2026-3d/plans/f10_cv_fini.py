import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
from f09_ecran import *
GRAIN = .012; P_ = encre(gras(lire_page(FILM + "cv.png")), 1.8)
recompose = liseres                                                          # images sautées : bords francs autour du téléphone et des copeaux (f09_ecran.py)


def page(f):
    """sur « à l'ingénieur » (image 82), la ligne « Ingénierie & Maintenance industrielle » s'éclaire, comme touchée du doigt"""
    k = float(np.interp(f, (80, 87), (0, 1))); k = k * k * (3 - 2 * k)
    if k <= 0: return P_
    p = P_.copy(); m = np.zeros(p.shape[:2], np.uint8); y0, y1, x0, x1, r = 786, 1160, 60, 2340, 34; cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for x in (x0 + r, x1 - r):
        for y in (y0 + r, y1 - r): cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    return p * (1 - (m.astype(np.float32) / 255)[..., None] * k * (1 - lin(np.array([.835, .945, .885], np.float32))))


def fini(E, cam, f, d):
    w = E["rgb"].shape[1]; im = ecran_net(E, cam, f, d, "tab", page(f), .95, w, lambda x: bloom(x, .075, (3, 9, 28, 80), 30), cale=False); return to_display(vignette(im, .22), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.6")))
