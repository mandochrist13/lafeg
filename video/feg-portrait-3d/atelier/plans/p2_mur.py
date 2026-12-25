"""p2_mur.py : copies réduites de la pierre photographiée (Poly Haven « medieval_blocks_03 », CC0) pour le plan 2 → lib/texture/p2_mur/ (à lancer une fois).
La photo d'origine en 8k prend trop de mémoire pour une salle entière ; 3072 et 2048 pixels suffisent à cette distance. Les normales sont renormées après réduction."""
import cv2, numpy as np, os
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "texture"); A = L + "/medieval_blocks_03/medieval_blocks_03_"; D = L + "/p2_mur"; os.makedirs(D, exist_ok=True)


def reduire(src, dst, n, nor=False):
    im = cv2.resize(cv2.imread(A + src, cv2.IMREAD_COLOR).astype(np.float32), (n, n), interpolation=cv2.INTER_AREA)
    if nor: v = im / 127.5 - 1; v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6); im = (v + 1) * 127.5
    cv2.imwrite(D + "/" + dst, np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


reduire("diff_8k.jpg", "p2_mur_diff_3k.jpg", 3072); reduire("nor_gl_8k.jpg", "p2_mur_nor_gl_3k.jpg", 3072, True); reduire("rough_4k.jpg", "p2_mur_rough_2k.jpg", 2048); reduire("ao_4k.jpg", "p2_mur_ao_2k.jpg", 2048)
open(D + "/SOURCE.txt", "w", encoding="utf8").write(open(L + "/medieval_blocks_03/SOURCE.txt", encoding="utf8").read() + "Copies réduites (3072 et 2048 px) pour le plan 2.\n")
