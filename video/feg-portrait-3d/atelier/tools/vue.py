"""vue.py <sortie.jpg> <largeur de vignette> <images finies…> : planche à deux colonnes, bandes noires coupées"""
import sys, os
from PIL import Image
o, w, L = sys.argv[1], int(sys.argv[2]), [p for p in sys.argv[3:] if os.path.exists(p)]; im = []
for p in L:
    i = Image.open(p).convert("RGB"); W, H = i.size
    if abs(W / H - 16 / 9) < .02: h = round(W / 2.388); i = i.crop((0, (H - h) // 2, W, (H + h) // 2))
    im.append(i.resize((w, round(w * i.size[1] / i.size[0])), Image.LANCZOS))
h = max(i.size[1] for i in im); r = (len(im) + 1) // 2; s = Image.new("RGB", (2 * w + 8, r * (h + 8)))
for k, i in enumerate(im): s.paste(i, ((k % 2) * (w + 8), (k // 2) * (h + 8)))
s.save(o, quality=88); print(o, s.size, " ".join(os.path.basename(p)[5:9] for p in L))
