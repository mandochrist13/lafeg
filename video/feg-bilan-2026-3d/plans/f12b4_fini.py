"""finition f12b4 : la page de garde du HCI posée nette sur la carte blanche (f12b4_page.encre), halo, étalonnage chaud (pas de rayons : le soleil bouge)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
import f12b4_page as PG
GRAIN = .011; W1, H1 = (1920, 804) if not os.environ.get("PETIT") else (960, 402); OB = .5                                   # taille finale ; obturation du calcul (images 1 à TR : flou de bougé du glissement)
def grandit(x):
    """agrandissement à la taille finale, en lumière linéaire ; netteté légère sur le logarithme (celle de finish.frame_1080, qui n'agrandit plus rien ensuite)"""
    if x.shape[1] == W1: return x
    x = np.maximum(cv2.resize(x, (W1, H1), interpolation=cv2.INTER_CUBIC), 0); l = np.log2(x + .004); return np.maximum(2. ** (l + .35 * np.clip(l - cv2.GaussianBlur(l, (0, 0), 1.1), -.5, .5)) - .004, 0).astype(np.float32)
def fini(E, cam, f, d):
    e = lambda k, v: float(os.environ.get(k, v)); im = grandit(E["rgb"].astype(np.float32)); g = f < PG.TR and e("FLOU", OB) > 0
    im = im * PG.encre(cam, f, H1, W1, ob=e("FLOU", OB) if g else 0., n=11 if g else 1); im = halo_vert(im, e("HV", 1.)); im = bloom(im, .06, (3, 9, 28, 80), 30); return etalonne(to_display(vignette(im, .24), "AgX - Medium High Contrast", e("EXPO", -.10) + PG.pose_lumiere(f)), e("SAT", 1.05), .03)
import milieu as _mil; _mil.LUMIERE = True      # trois jours passent : la lumière bascule d'une image à l'autre (tools/milieu.py)
