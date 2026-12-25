"""retouche_p3b.py <dossier> <sortie> — raccord p2→p3 : l'avancée de p2 s'arrêtait net, l'image restait figée cinq images, puis reculait. Un zoom centré prolonge l'avancée sur les images 2 à 13 (0,52 % au plus) et se referme de 14 à 45, pendant le recul. Une seule fois."""
import sys, os, numpy as np, cv2; cv2.setNumThreads(1); E, S = sys.argv[1:3]; assert os.path.realpath(E) != os.path.realpath(S); os.makedirs(S, exist_ok=True); Z = {1: 1.0}
for i in range(2, 14): Z[i] = Z[i - 1] + .00149 * (max(0, 13 - i) / 12) ** 2
top = Z[13] - 1; li = lambda t: t * t * t * (t * (6 * t - 15) + 10)
for i in range(14, 46): Z[i] = 1 + top * (1 - li(min(1, (i - 13) / 32)))
for f in range(2, 46):
    z = Z[f]; im = cv2.imread("%s/fini_%04d.png" % (E, f)); im[138:942] = cv2.warpAffine(im[138:942], np.float32([[z, 0, (1 - z) * 959.5], [0, z, (1 - z) * 401.5]]), (1920, 804), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE); cv2.imwrite("%s/fini_%04d.png" % (S, f), im)
print("zoom maximal %.2f %%" % (100 * top))
