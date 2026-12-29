"""couverture.py <sortie.jpg> [image finie de f01] : l'affiche du film (1920 x 1080), lisible en vignette de téléphone.
Le premier rayon de lumière dans la planche (vraie image du plan f01) et la question du voisin : la carte et la chaise, qui sont les surprises de la fin, n'y sont pas. Aucune retouche de l'image, sauf la lumière."""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/"; P = "/home/user/lafeg/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"; src = sys.argv[2] if len(sys.argv) > 2 else B + "fini/f01_meche/fini_0104.png"
im = cv2.imread(src).astype(np.float32) / 255; h, w = im.shape[:2]
if h == 1080 and im[:130].max() < .05: im = im[138:942]; h = 804                                         # image du film : on retire les bandes noires
l = int(round(h * 16 / 9)); x0 = int(np.clip(1222 / 1920 * w - .665 * l, 0, w - l)); c = cv2.resize(im[:, x0:x0 + l], (1920, 1080), interpolation=cv2.INTER_LANCZOS4); c = np.clip(c, 0, 1)
y = c ** 2.2 * 2 ** .55; y = y / (1 + y * .10) * 1.10; c = np.clip(y, 0, 1) ** (1 / 2.2)                  # un peu plus de lumière : une vignette est petite
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); s = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1)); c *= (1 - .55 * s((yy - 640) / 300))[..., None]      # le bas s'assombrit : le titre s'y lit
im = Image.fromarray((c[..., ::-1] * 255 + np.random.default_rng(1).uniform(0, 1, c.shape)).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); ivoire = (250, 242, 226); vert = (163, 178, 74); X = 104
f1 = ImageFont.truetype(P % "Bold", 142); f2 = ImageFont.truetype(P % "Medium", 60); f3 = ImageFont.truetype(P % "Medium", 52)
d.rectangle((X + 4, 96, X + 104, 103), fill=vert)
for i, t in enumerate(("Joyeuses fêtes, et rendez-vous en 2027 !", "La Fédération des Entreprises du Gabon")): d.text((X, 124 + i * 74), t, font=(f2, f3)[i], fill=ivoire)
for i, t in enumerate(("Mais qu’est-ce", "qu’il fabrique\u00a0?")): d.text((X - 6, 852 + i * 152), t, font=f1, fill=ivoire, anchor="ls")
im.save(sys.argv[1], quality=93, subsampling=0); print("écrit", sys.argv[1], im.size, "depuis", src)
