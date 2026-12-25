"""comparaison.py <dossier des plans finis> <sortie.jpg> : le même portrait, en dessin (films déjà livrés) puis en 3D réaliste. Cinq moments, deux colonnes."""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
R = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/"); PF = R + "public/Police Feg/Police Feg/"; COURT, LONG = R + "video/feg-portrait-court/renders/FEG-portrait-Kouakoua-court.mp4", R + "video/feg-portrait-long/renders/FEG-portrait-Kouakoua-long.mp4"
police = lambda n, s: ImageFont.truetype(PF + n, s)
B = next(f for f in os.listdir(PF) if "Head" in f and "Bold" in f); M = next(f for f in os.listdir(PF) if "Head" in f and "Medium" in f)
def image(film, t):
    p = tempfile.mktemp(".png"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", film, "-frames:v", "1", "-vf", "format=rgb24", p], check=True); im = Image.open(p).convert("RGB"); im.load(); os.remove(p); return im
def cadre(im, cx=.5, cy=.5, z=1.0):
    """recadre en 2,39:1 autour de (cx, cy), agrandi z fois"""
    W, H = im.size; w = W / z; h = w / 2.388; x = min(max(0, cx * W - w / 2), W - w); y = min(max(0, cy * H - h / 2), H - h); return im.crop((int(x), int(y), int(x + w), int(y + h)))
F = sys.argv[1]
L = [("La forteresse", cadre(image(COURT, 1.0), .5, .62), "p1", 104), ("L’homme et la porte", cadre(image(COURT, 10.0), .42, .74, 1.7), "p2", 52), ("Le président", cadre(image(COURT, 13.0), .5, .55), "p3", 108),
     ("Libreville", cadre(image(LONG, 161.3), .5, .5), "p4", 92), ("Le nom", cadre(image(COURT, 63.6), .5, .585), "p5", 132)]
CW, CH, G, MG, TT = 900, 377, 14, 46, 132; W = MG * 2 + CW * 2 + G; HH = TT + len(L) * (CH + G + 40) + 30
im = Image.new("RGB", (W, HH), (12, 16, 24)); d = ImageDraw.Draw(im)
d.text((MG, 34), "Le même portrait, dessiné puis en 3D réaliste", font=police(B, 44), fill=(244, 240, 230))
d.text((MG, 92), "Films déjà livrés", font=police(M, 25), fill=(150, 164, 186)); d.text((MG + CW + G, 92), "Extrait 3D", font=police(M, 25), fill=(226, 178, 84))
y = TT
for nom, a, p, f in L:
    c = "%s/%s/fini_%04d.png" % (F, p, f); d.text((MG, y), nom, font=police(M, 25), fill=(214, 220, 230)); y += 36
    im.paste(a.resize((CW, CH), Image.LANCZOS), (MG, y))
    if os.path.exists(c): im.paste(Image.open(c).convert("RGB").crop((0, 138, 1920, 942)).resize((CW, CH), Image.LANCZOS), (MG + CW + G, y))
    y += CH + G + 4
im.crop((0, 0, W, y + 26)).save(sys.argv[2], quality=93)
