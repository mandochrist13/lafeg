"""flou_copeau.py [--ecrit] : f12e_bateau, images 29, 30 et 33 : un éclat de bois clair, bousculé par la coque, surgissait net en une seule image. On lui donne le flou de bougé vertical qu'il aurait eu devant une caméra (dans un masque doux qui le suit). Original gardé dans fini/f12e_bateau_avant_eclats/. Une seule fois."""
import os, sys, shutil, numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); O = R + "/fini/f12e_bateau"; V = O + "_avant_eclats"; L = []; g = np.random.default_rng(7)
POLY = {29: (23, [(420, 692), (428, 664), (470, 658), (560, 676), (602, 690), (585, 706), (540, 703), (480, 699), (440, 702)]), 30: (9, [(410, 690), (418, 666), (440, 662), (520, 672), (580, 684), (570, 700), (500, 696), (430, 696)]), 33: (9, [(368, 688), (376, 668), (420, 666), (500, 676), (525, 684), (510, 696), (450, 694), (380, 694)])}
for i in (28, 29, 30, 31, 33, 34):
    n = "fini_%04d.png" % i; q = "%s/%s" % (V, n); im = cv2.imread(q if os.path.exists(q) else "%s/%s" % (O, n)); av = im[640:740, 380:640].copy()
    if i in POLY:
        k, p = POLY[i]; m = np.zeros(im.shape[:2], np.float32); cv2.fillPoly(m, [np.int32(p)], 1.); m = cv2.GaussianBlur(m, (0, 0), 3.5)[..., None]; f = im.astype(np.float32); noy = np.ones((k, 1), np.float32) / k; b = cv2.filter2D(f, -1, noy, borderType=cv2.BORDER_REFLECT); b += cv2.GaussianBlur(g.normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), .7)[..., None] * 3.5; im = np.clip(f * (1 - m) + b * m + .5, 0, 255).astype(np.uint8)
        if "--ecrit" in sys.argv:
            if not os.path.exists(q): shutil.copy2("%s/%s" % (O, n), q)
            t = "%s/%s" % (O, n); cv2.imwrite(t + ".e.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace(t + ".e.png", t)
    z = np.hstack([av, im[640:740, 380:640]]); z = cv2.resize(z, None, fx=1.8, fy=1.8, interpolation=cv2.INTER_CUBIC); cv2.putText(z, str(i), (8, 28), 0, .9, (0, 255, 255), 2); L.append(z)
cv2.imwrite("/tmp/claude-0/s/484716051818/scratchpad/feg26/v2/vues/copeau2.jpg", np.vstack([np.hstack(L[k:k + 2]) for k in range(0, 6, 2)]), [1, 91])
