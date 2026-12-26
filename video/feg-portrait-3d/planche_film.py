"""planche_film.py <sortie.jpg> [plan:image …] : planche des 16 plans (image finie si elle existe, sinon l'épreuve la plus proche), avec le temps et la phrase dite."""
import sys, json, os, re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(B + "/son-complet/montage.json"))["plans"]; CH = dict(a.split(":") for a in sys.argv[2:] if ":" in a); IM = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)      # plan:image ou plan=/chemin.png
TXT = {"p1": "Il y a des forteresses que l’on croit imprenables.", "n1": "Colas Gabon, filiale du puissant groupe français Bouygues.", "p2": "Un homme en a pris le contrôle.", "p3": "Cet homme, c’est Alain-Claude Kouakoua. Le patron des patrons.", "n2": "Pour le comprendre, il faut remonter le temps. Il y a quelques années,", "n3": "il débute modestement, avec Mika Transports : produits pétroliers et gaz.", "n4": "Puis Mika Services : hydrocarbures et BTP.", "n5": "En 2009, à Lambaréné, le pays découvre son savoir-faire.", "n6": "Trois ans plus tard, il réunit ses sociétés sous une seule bannière : la Holding ACK.", "n7": "Près de mille salariés. Et, derrière eux, des milliers de familles gabonaises.", "n8": "Carrefour Acaé, échangeur du Camp de Gaulle, front de mer :", "p4": "chantier après chantier, le nouveau visage de la capitale se dessine.", "n9a": "À la tête de la Fédération des Entreprises du Gabon, il porte la voix des entreprises :", "n9c": "258 recommandations en 2026.", "n9b": "258 recommandations en 2026.", "n10b": "Colas Gabon. Bien plus qu’une opération financière : un acte de souveraineté économique.", "n10": "Colas Gabon. Bien plus qu’une opération financière : un acte de souveraineté économique.", "p5": "Alain-Claude Kouakoua. Un nom qui se suffit à lui-même."}
MIL = {"p1": 60, "n1": 82, "p2": 64, "p3": 100, "n2": 100, "n3": 70, "n4": 20, "n5": 110, "n6": 140, "n7": 150, "n8": 60, "p4": 100, "n9a": 100, "n9b": 60, "n9c": 66, "n10b": 150, "n10": 130, "p5": 120}
W, H, M, T = 640, 268, 14, 66; F = lambda s, g=False: ImageFont.truetype(B + "/son/police/HyundaiSansHeadOffice-%s.ttf" % ("Bold" if g else "Medium"), s)
S = Image.new("RGB", (4 * (W + M) + M, 4 * (H + T + M) + M), (18, 20, 24)); d = ImageDraw.Draw(S); s = 0.0
for i, (p, k) in enumerate(P):
    f = int(CH.get(p, MIL[p])); q = "%s/fini/%s/fini_%04d.png" % (B, p, f)
    if not os.path.exists(q):
        e = B + "/epreuves/" + p; L = sorted(int(m.group(1)) for x in (os.listdir(e) if os.path.isdir(e) else []) if (m := re.fullmatch(r"fini_(\d{4})\.png", x))); q = "%s/fini_%04d.png" % (e, min(L, key=lambda x: abs(x - f))) if L else None
    q = IM.get(p, q); x, y = M + (i % 4) * (W + M), M + (i // 4) * (H + T + M); im = cv2.imread(q) if q else None
    if im is not None: S.paste(Image.fromarray(cv2.cvtColor(cv2.resize(im[138:942], (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (x, y))
    else: d.rectangle((x, y, x + W, y + H), fill=(34, 38, 44))
    d.text((x, y + H + 6), "%d:%02d" % (s // 60, s % 60), font=F(19, True), fill=(240, 196, 60)); mots, l, L_ = TXT[p].split(), "", []
    for m in mots:
        if d.textlength(l + " " + m, font=F(19)) > W - 62: L_.append(l); l = m
        else: l = (l + " " + m).strip()
    for j, l in enumerate(L_ + [l]): d.text((x + 56, y + H + 6 + 25 * j), l, font=F(19), fill=(214, 218, 224))
    s += k / 24
S.save(sys.argv[1], quality=90); print(S.size)
