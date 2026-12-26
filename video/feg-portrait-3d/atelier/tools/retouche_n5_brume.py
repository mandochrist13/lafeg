"""retouche_n5_brume.py <dossier d'entrée> <dossier de sortie> : images 1 à 5 de n5. À la coupe venant du rouleau, les cimes apparaissaient d'une image à l'autre ;
elles sortent maintenant de la brume en cinq images : chaque image part de sa propre version très floue (celle que n4_blanc.py donne à la fin de n4) et retrouve peu à peu son dessin."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
import numpy as np, cv2
from finish import frame_1080, save_png
FLOU, GRAIN, PART = 80., .008, {1: .26, 2: .48, 3: .68, 4: .85, 5: .96}      # écart type en pixels ; grain du plan ; part du dessin retrouvée
E, S = sys.argv[1:3]; os.makedirs(S, exist_ok=True)
for f, k in PART.items():
    i = cv2.imread("%s/fini_%04d.png" % (E, f)); assert i is not None and i.shape == (1080, 1920, 3), "image %d absente" % f
    im = i[138:942, :, ::-1].astype(np.float32)/255; g = cv2.GaussianBlur(im, (0, 0), FLOU, borderType=cv2.BORDER_REPLICATE); im = g+k*(im-g)
    save_png("%s/fini_%04d.png" % (S, f), frame_1080(im, f, GRAIN*float(np.sqrt(1-k*k))), 8); print("BRUME", f, "part %.2f" % k, flush=True)
