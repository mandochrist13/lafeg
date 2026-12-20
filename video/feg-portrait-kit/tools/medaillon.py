"""Usage : python medaillon.py public/images/président.jpg video/feg-portrait-kit/assets/img/president-medaillon.png

Médaillon du carton final v2 : le cercle du visuel officiel président.jpg (photo + anneau vert),
agrandi à 236 px de rayon (Lanczos), entouré d'un filet or (#c9b47c) et d'un filet bronze (#8d7a4f)
comme le cadre du miroir du film long. PNG 500 × 500 à fond transparent."""
import sys
import cv2 as cv
import numpy as np

src, out = sys.argv[1], sys.argv[2]
CX, CY, R_SRC = 511.8, 403.5, 163.0      # bord extérieur de l'anneau vert mesuré à 163,8 px : coupe 0,8 px en dedans
N, C = 500, 249.5
R_PHOTO, R_GOLD, R_DARK = 236.0, 244.0, 247.0
s = R_PHOTO / R_SRC

im = cv.imread(src, cv.IMREAD_COLOR)
M = np.float32([[1 / s, 0, CX - C / s], [0, 1 / s, CY - C / s]])
# M envoie l'image de sortie vers la source : d'où WARP_INVERSE_MAP
photo = cv.warpAffine(im, M, (N, N), flags=cv.INTER_LANCZOS4 | cv.WARP_INVERSE_MAP, borderMode=cv.BORDER_REPLICATE)

yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
d = np.hypot(xx - C, yy - C)
def cov(r):  # couverture anticrénelée d'un disque de rayon r
    return np.clip(r - d + 0.5, 0, 1)
a_photo = cov(R_PHOTO)
a_gold = cov(R_GOLD) - a_photo
a_dark = cov(R_DARK) - cov(R_GOLD)

gold = np.array([0x7c, 0xb4, 0xc9], np.float32)   # BGR de #c9b47c
dark = np.array([0x4f, 0x7a, 0x8d], np.float32)   # BGR de #8d7a4f
rgb = photo.astype(np.float32) * a_photo[..., None] + gold * a_gold[..., None] + dark * a_dark[..., None]
alpha = a_photo + a_gold + a_dark
out_rgb = np.where(alpha[..., None] > 0, rgb / np.maximum(alpha[..., None], 1e-6), 0)
bgra = np.dstack([np.clip(out_rgb + 0.5, 0, 255).astype(np.uint8), np.clip(alpha * 255 + 0.5, 0, 255).astype(np.uint8)])
cv.imwrite(out, bgra)
print(out, bgra.shape, "échelle %.3f" % s)
