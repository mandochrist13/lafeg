"""etiquettes.py : les repères écrits du film (date · rendez-vous), dans la bande noire du haut, police de la FEG. ETI = (plan, début, fin (s depuis le début du plan, None = fin du plan ; peut déborder sur les suivants), date (et qui décide) en doré ou None, texte en blanc ou None). pose(img, t) : img BGR uint8 1920x1080, t = seconde du film."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from edl import debuts
PO = "/home/user/lafeg/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"; OR, CR = (217, 172, 108), (242, 236, 224); C = 41; Y = 72
ETI = [("f01_meche", -.30, 4.60, "Vœux 2027", "Fédération des Entreprises du Gabon"),      # le film sert de vœux : on le sait dès la première image, celle que montrent les messageries
       ("f04_charniere", 2.90, 6.40, "20 janvier", "CNFE, Comité National de Facilitation des Échanges"), ("f04c_texte", .42, 11.0, "22 septembre", "Guichet unique du commerce extérieur, au siège de la FEG"),
       ("f05b_table", .20, None, "7 octobre", "réunion sur la réforme de la SEEG"), ("f06b_table", .20, None, "21 août", "BEAC", "7 octobre", "Banque mondiale"),
       ("f07_points", 6.60, 9.95, "15 au 17 décembre", "Journées de l’économie circulaire"), ("f07_points", 10.20, 12.45, "décembre 2025", "Forum des créateurs d’avenir"), ("f07_points", 12.65, None, "27 octobre", "14 start-up récompensées, avec l’État"),
       ("f08_mur", 2.95, 18.3, None, "platform.lafeg.ga"), ("f12_juin", 1.60, 5.20, "4 au 11 juin", "travaux du Haut Conseil pour l’Investissement"), ("f12_juin", 5.37, 10.05, "22 juin", "rapport remis par la FEG", "25 juin", "feuille de route approuvée"), ("f12_juin", 10.35, None, "27 juin", "Gabon Economic Forum : 40 recommandations"),
       ("f12d_route", .90, None, "18 septembre, Conseil des ministres", "projets de loi : CNT ; fer à béton de Nkok, droit réduit à 2 %"),      # le fer à béton : troisième recommandation du Haut Conseil reprise en Conseil (projet de budget 2027)
       ("f12e_bateau", .10, 95 / 24 + 1.80, "25 juin, Conseil des ministres", "projet de loi régularisant la CNNII ; brigades mixtes de contrôle"),      # une seule étiquette pour deux plans : elle passe la coupe
       ("f12f_feuille", 1.95, None, "22 octobre, Gouvernement", "Déclaration unique des salaires, avec la FEG"),
       ("f13_dernier", .60, 7.20, None, "accord-cadre pour le Plan national de croissance et de développement 2026-2030"), ("f17_table", 4.45, None, None, "Plus de mille entreprises membres de la FEG"),
       ("f21_voeux", 10.90, None, "À nos membres, à nos partenaires : merci.", None)]      # le merci de la version 1 ; il reste jusqu’à la dernière image, celle qui tient lieu de carte de vœux
_c = {}


def image(mots):
    if mots in _c: return _c[mots]
    fo, fm = ImageFont.truetype(PO % "Medium", C), ImageFont.truetype(PO % "Regular", C); L, x = [], 0
    for i in range(0, len(mots), 2):
        if i: x += 90
        for m, f, c in ((mots[i], fo, OR), (mots[i + 1], fm, CR)):
            if m: L.append((x, m, f, c)); x += f.getlength(m) + 26
    x -= 26; im = Image.new("RGBA", (int(x) + 8, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a, m, f, c in L: d.text((a + 4, 40), m, font=f, fill=c + (255,), anchor="lm")
    assert x < 1800, (mots, x); A = np.asarray(im).astype(np.float32); _c[mots] = (A[..., 2::-1], A[..., 3:] / 255); return _c[mots]


def actives(t):
    D, _ = debuts(); o = []
    for p, a, b, *m in ETI:
        d, n = D[p]; a, coupe = d + a, b is None; b = d + n if coupe else d + b
        if a <= t < b - .001: s = lambda x: max(0., min(1., x)) ** 2 * (3 - 2 * max(0., min(1., x))); o.append((tuple(m), s((t - a) / .30) * (1. if coupe else s((b - t) / .25))))
    return o


def pose(img, t):
    for m, k in actives(t):
        rgb, al = image(m); h, w = al.shape[:2]; x, y = (1920 - w) // 2, Y - h // 2; r = img[y:y + h, x:x + w].astype(np.float32); al = al * k; img[y:y + h, x:x + w] = (r * (1 - al) + rgb * al + .5).astype(np.uint8)
    return img
if __name__ == "__main__":
    import cv2; o = np.zeros((90 * len(ETI), 1920, 3), np.uint8); D, _ = debuts()
    for i, (p, a, b, *m) in enumerate(ETI): f = np.zeros((1080, 1920, 3), np.uint8); d, n = D[p]; pose(f, d + ((a + (b or n)) / 2)); o[90 * i:90 * i + 90] = f[27:117]; print("%-12s %.2f s à l'image" % (p, (b or n) - a), " ".join(x for x in m if x))
    cv2.imwrite("/tmp/claude-0/s/484716051818/scratchpad/feg26/_etiquettes.jpg", o)
