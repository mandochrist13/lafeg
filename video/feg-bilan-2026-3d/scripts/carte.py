"""carte.py <sortie.jpg> : la carte de vœux fixe : l'image 490 de la scène des vœux (version 4 : le film finit sur le président ; à cette image, tout est écrit et le dernier bouquet est grand ouvert), avec son « merci » écrit sur le mur, tirée de l'image finie (avant toute compression vidéo). 1920 x 804 : les bandes noires, vides, sont coupées."""
import os, sys, cv2
F = "/tmp/claude-0/s/484716051818/scratchpad/feg26"; sys.path.insert(0, F + "/montage"); from edl import debuts
D, _ = debuts(); d, n = D["f21_voeux"]; i = 490; assert i <= round(n * 24); im = cv2.imread("%s/../b3d/fini/f21_voeux/fini_%04d.png" % (F, i)); assert im.shape == (1080, 1920, 3)
cv2.imwrite(sys.argv[1], im[138:942], [1, 95, cv2.IMWRITE_JPEG_OPTIMIZE, 1]); print("image", i, "du plan des vœux →", sys.argv[1], os.path.getsize(sys.argv[1]) // 1024, "Ko")
