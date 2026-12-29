import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
from f09_ecran import *
GRAIN = .012; W, H, B = 1500, 3227, 240; T_ = encre(gras(lire_page(FILM + "textes.png")), 1.8); F_ = encre(gras(lire_page(FILM + "fin.png")), 1.8); Y1 = 7690.; D1, D2 = 31., 86.                       # D1, D2 : les deux gestes du pouce (la liste file ; la page de la banque entre). Y1 : la liste s'arrête sur « La Loi de Finances 2026 »
recompose = liseres                                                          # images sautées : bords francs autour du téléphone et des copeaux (f09_ecran.py)


def descend(f):
    """coup de pouce à l'image D1 : départ net, longue décélération ; arrêté à D1 + 21, quand la voix dit « une loi »"""
    t = np.clip((f - D1) / 23., 0, 1); k = 4.6; return Y1 * (1 - np.exp(-k * t * (t ** .35))) / (1 - np.exp(-k))


def textes(f, obt=.5):
    p = np.empty((H, W, 3), np.float32); p[B:] = defile_bouge(T_, descend(f - obt / 2), descend(f + obt / 2), H - B); p[:B] = 1.; return p


def page(f):
    if f < D2 - 1: return textes(f)
    u = np.clip((f - D2) / 10., 0, 1); u = 1 - (1 - u) ** 3; x = int(round(W * (1 - u)))
    if x <= 0: return F_
    a = np.roll(textes(80), -int(.28 * u * W), 1) * (1 - .35 * u); p = a.copy(); p[:, x:] = F_[:, :W - x]
    if x > 4: o = np.exp(-np.arange(min(x, 160))[::-1] / 46.) * .35; p[:, x - len(o):x] *= (1 - o)[None, :, None]
    return p


def fini(E, cam, f, d):
    w = E["rgb"].shape[1]; im = ecran_net(E, cam, f, d, "tel", bougee(page, f) if D2 - 1 <= f <= D2 + 11 else page(f), .95, w, lambda x: bloom(x, .075, (3, 9, 28, 80), 30)); return to_display(vignette(im, .22), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.6")))
