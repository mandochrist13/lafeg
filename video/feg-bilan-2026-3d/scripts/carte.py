"""carte.py <sortie.jpg> : la carte de vœux fixe : la dernière image du film, avec son « merci », tirée de l'image finie (avant toute compression vidéo). 1920 x 942 : la bande noire du bas, vide, est coupée."""
import os, sys, cv2
F = "/tmp/claude-0/s/484716051818/scratchpad/feg26"; sys.path.insert(0, F + "/montage"); import etiquettes; from edl import debuts
D, _ = debuts(); d, n = D["f21_voeux"]; i = int(round(n * 24)); im = cv2.imread("%s/../b3d/fini/f21_voeux/fini_%04d.png" % (F, i)); assert im.shape == (1080, 1920, 3)
cv2.imwrite(sys.argv[1], etiquettes.pose(im, d + (i - 1) / 24.)[:942], [1, 95, cv2.IMWRITE_JPEG_OPTIMIZE, 1]); print("image", i, "du dernier plan →", sys.argv[1], os.path.getsize(sys.argv[1]) // 1024, "Ko")
