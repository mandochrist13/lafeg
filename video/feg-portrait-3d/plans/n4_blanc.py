"""Images 75 à 77, sans rendu : du blanc de l'image 74, la lumière glisse vers la première image de n5, si floue qu'aucun arbre ne s'y devine ; à la coupe elle ne saute pas.
venv/bin/python plans/n4_blanc.py <dossier de sortie, fini/n4 par défaut> [première image de n5, fini/n5/fini_0001.png par défaut] → fini_0075.png à fini_0077.png"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/../tools", H]
import numpy as np, cv2, n4_fini as Z
from finish import frame_1080, save_png
FLOU = 80.; PART = {75: .28, 76: .64, 77: 1.}                              # écart type en pixels (cadre de 1920) ; part de n5 dans chaque image
def cible(p):
    i = cv2.imread(p); assert i is not None and i.shape == (1080, 1920, 3), "première image de n5 absente : "+p
    return cv2.GaussianBlur(i[138:942, :, ::-1].astype(np.float32)/255, (0, 0), FLOU, borderType=cv2.BORDER_REPLICATE)
if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else H+"/../fini/n4"; os.makedirs(d, exist_ok=True); C = cible(sys.argv[2] if len(sys.argv) > 2 else H+"/../fini/n5/fini_0001.png")
    for f, p in PART.items():
        im = (Z.BLANC*(1-p)+C*p).astype(np.float32); save_png("%s/fini_%04d.png" % (d, f), frame_1080(im, f, Z.GRAIN), int(os.environ.get("BITS", 8))); print("BLANC", f, (im.mean((0, 1))*255).round(1), "écart type %.2f" % (im.std()*255))
