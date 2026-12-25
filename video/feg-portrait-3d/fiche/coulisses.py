"""coulisses.py <dossier des plans finis> <sortie.jpg> : l'image 120 du plan 1 en trois états (maillage, volumes éclairés, image finie), et ce qui se décide à chaque étape."""
import sys, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; sys.path[:0] = [B + "tools", B + "plans"]
import numpy as np, cv2, finish as F
from PIL import Image, ImageDraw, ImageFont
PF = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/public/Police Feg/Police Feg/"); police = lambda n, s: ImageFont.truetype(PF + "HyundaiSansHeadOffice-%s.ttf" % n, s)
W, H = 1920, 804; up = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA if a.shape[1] > W else cv2.INTER_CUBIC)
fini = cv2.imread(sys.argv[1] + "/p1/fini_0120.png")[138:942, :, ::-1].astype(np.float32) / 255
e = F.read_exr(B + "epreuves/coulisses/argile/0120.exr"); al = np.clip(e["alpha"], 0, 1); g = e["rgb"]; k = np.percentile(g[al > .9], 97)
arg = up(np.clip(np.where(al[..., None] > .01, g / k * .72, 0) + (1 - al[..., None]) * np.array([.17, .19, .22]), 0, 1) ** (1 / 2.2)); gris = np.clip(g.mean(-1) / k * 1.9, 0, 1) ** (1 / 2.2)
e = F.read_exr(B + "epreuves/coulisses/fil/0120.exr"); f = np.clip(e["rgb"], 0, 1); m = cv2.blur(f[..., 2], (31, 31)) / np.maximum(cv2.blur(np.clip(e["alpha"], 0, 1), (31, 31)), .2); t = cv2.GaussianBlur(np.clip((m - .50) / .22, 0, 1), (0, 0), 3)[..., None]
f = f ** (1 / 2.2); f = f * (1 - t) + t * (gris[..., None] * f / np.maximum(f.max(-1, keepdims=True), 1e-3) * .95 + f * .12)                      # feuillage trop dense en fil de fer : modelé des arbres, teinté
fil = np.array([10, 16, 28]) / 255 + up(f) * np.array([.80, .92, 1.0])
x1, x2, pente = 730, 1105, 60; X = np.arange(W)[None, :] + (np.arange(H)[:, None] / H - .5) * pente * 2                                                                               # deux coupes obliques
im = np.where((X < x1)[..., None], fil, np.where((X < x2)[..., None], arg, fini)); trait = np.minimum(np.abs(X - x1), np.abs(X - x2)) < 2.2; im = np.where(trait[..., None], np.array([.92, .74, .40]), im)
BAS, MG = 232, 46; S = Image.new("RGB", (W, H + BAS), (12, 16, 24)); S.paste(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), (0, 0)); d = ImageDraw.Draw(S)
for x, t, u in ((MG, "1. Le décor et le cadre", ("Ce qu’on voit, d’où on le voit,", "ce qui bouge et combien de temps.")), (x1 - 60, "2. La lumière", ("L’heure, le soleil, les ombres,", "la brume.")), (x2 - 60 + 40, "3. L’image finie", ("Les matières, les couleurs,", "le grain de l’image, le son."))):
    d.text((x, H + 30), t, font=police("Bold", 36), fill=(236, 190, 104)); [d.text((x, H + 84 + 38 * i), s, font=police("Regular", 28), fill=(222, 226, 234)) for i, s in enumerate(u)]
d.text((MG, H + BAS - 44), "Un changement coûte peu à l’étape 1, et beaucoup à l’étape 3 : le décor et le cadre se valident en premier.", font=police("Medium", 25), fill=(150, 164, 186))
S.save(sys.argv[2], quality=93)
