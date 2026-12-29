"""f12f_feuille_image.py : les trois formulaires de f12f_feuille (encre seule, blanc sur noir) : de vrais traits, de vraies cases, et du texte d'imprimerie trop petit et trop doux pour être lu.
Les lettres sont tirées au hasard : aucun mot, aucun logo, aucun tampon. (Relecture du 29 décembre : les faux caractères inventés d'avant, grands et nets, faisaient penser à un alphabet étranger.)
Lancer : venv/bin/python plans/f12f_feuille_image.py → lib/f12f/form0.png, form1.png, form2.png (125 x 177 mm, 14 points par mm ; rouge = encre imprimée, vert = fond de case grisé, bleu = stylo)"""
import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
K = 14; L, HT = 125., 177.; W, H = int(L * K), int(HT * K); S = 4
POL = "/usr/share/fonts/opentype/inter/Inter-%s.otf"; MAIN = "/tmp/claude-0/s/484716051818/scratchpad/feg26/polices/Caveat.ttf"
LETTRES, POIDS = "nrustmlciovpdqbgfh", np.array([9, 9, 7, 8, 7, 5, 6, 5, 7, 6, 3, 4, 4, 2, 2, 2, 2, 2], float)      # presque pas de voyelles : aucun mot ne peut sortir du tirage
X = lambda mm: (mm + L / 2) * K
Y = lambda mm: (HT / 2 - mm) * K
def pt(x, y): return int(round(x * (1 << S))), int(round(y * (1 << S)))
def police(ch, em, _c={}): k = (ch, int(round(em * K))); return _c.setdefault(k, ImageFont.truetype(ch, k[1]))


class Feuille:
    def __init__(s, graine): s.g = np.random.default_rng(graine); s.e, s.f, s.p, s.t, s.q = (np.zeros((H, W), np.uint8) for _ in range(5))
    def mot(s, n): return "".join(s.g.choice(list(LETTRES), n, p=POIDS / POIDS.sum()))
    def texte(s, x0, x1, y, h=1.5, gr=.22):
        """ligne imprimée, de x0 à x1 (mm), pied en y ; h : force du corps (1.5 : petit texte ; 3 : titre) ; lettres au hasard, adoucies par ecrit()"""
        titre = h > 2.4; em = min(.78 + .46 * h, 2.15); F = police(POL % ("Bold" if titre else "SemiBold" if gr >= .24 else "Medium"), em); x, fin = X(x0), X(x1); im = Image.fromarray(s.q if titre else s.t); d = ImageDraw.Draw(im); premier = True
        while True:
            m = s.mot(int(np.clip(round(s.g.gamma(3.4, 1.7)), 2, 11))); m = m.upper() if titre else m.capitalize() if premier else m; l = d.textlength(m, F)
            if x + l > fin and not premier: break
            d.text((x, Y(y)), m, 255 if gr >= .24 else 215, F, "ls"); x += l + em * K * .30; premier = False
        if titre: s.q = np.array(im)
        else: s.t = np.array(im)
    def chiffres(s, x, y, n, pas, em=3.3):
        """au stylo, un chiffre par case (n cases), jamais le même numéro lisible : ils sont adoucis par ecrit()"""
        im = Image.fromarray(s.p); d = ImageDraw.Draw(im)
        for i in range(n): d.text((X(x + pas * (i + .5) + s.g.normal(0, .15)), Y(y + s.g.normal(0, .15))), str(s.g.integers(0, 10)), 235, police(MAIN, em * s.g.uniform(.93, 1.07)), "ms")
        s.p = np.array(im)
    def trait(s, x0, y0, x1, y1, e=.30): cv2.line(s.e, pt(X(x0), Y(y0)), pt(X(x1), Y(y1)), 255, max(1, int(round(e * GRAS * K))), cv2.LINE_AA, S)
    def case(s, x0, y0, l, h, e=.30, gris=0):
        """case de coin haut gauche (x0, y0)"""
        if gris: cv2.rectangle(s.f, pt(X(x0), Y(y0)), pt(X(x0 + l), Y(y0 - h)), gris, -1, cv2.LINE_AA, S)
        for a in ((x0, y0, x0 + l, y0), (x0 + l, y0, x0 + l, y0 - h), (x0 + l, y0 - h, x0, y0 - h), (x0, y0 - h, x0, y0)): s.trait(*a, e)
    def tableau(s, x0, y0, cols, rang, n, tete=0):
        l = sum(cols); s.case(x0, y0, l, rang * n, .42)
        if tete: s.case(x0, y0, l, rang, .30, tete)
        for i in range(1, n): s.trait(x0, y0 - i * rang, x0 + l, y0 - i * rang, .22)
        x = x0
        for c in cols[:-1]: x += c; s.trait(x, y0, x, y0 - rang * n, .22)
    def peigne(s, x0, y0, n, l=5.0, h=6.0):
        for i in range(n): s.case(x0 + i * l, y0, l, h, .24)
    def coche(s, x, y, h=3.4):
        """coche au stylo, un peu trop grande"""
        P = [(x + .4, y - 1.6), (x + 1.3, y - 3.0), (x + 4.6, y + 1.5)]
        for a, b in zip(P, P[1:]): cv2.line(s.p, pt(X(a[0]), Y(a[1])), pt(X(b[0]), Y(b[1])), 255, int(.95 * K), cv2.LINE_AA, S)
    def plume(s, x0, x1, y, h=3.0, n=None):
        """gribouillis de stylo dans une case : une vague serrée, pas une lettre"""
        t = np.linspace(0, 1, 160); f = (x1 - x0) / 2.6; a = h / 2 * (.55 + .45 * np.sin(t * 9 + s.g.uniform(0, 6))) * (1 - .4 * t); x = x0 + (x1 - x0) * t + .55 * np.cos(TAU * f * t); q = y + h * .42 + a * np.sin(TAU * f * t + 1.1 * np.sin(t * 13 + s.g.uniform(0, 6))); P = [pt(X(u), Y(v)) for u, v in zip(x, q)]
        cv2.polylines(s.p, [np.array(P, np.int32)], False, 255, int(.62 * K), cv2.LINE_AA, S)
    def ecrit(s, chemin):
        g = s.g; n = cv2.resize(g.random((H // 5, W // 5)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); flou = lambda a, sg, k: cv2.GaussianBlur(a, (0, 0), sg).astype(np.float32) * k; e = np.maximum(np.maximum(flou(s.e, 1.4, 1.0), flou(s.t, 2.4, 1.6)), flou(s.q, 4.6, 1.45)); q = [np.clip(a * (.84 + .30 * n), 0, 255).astype(np.uint8) for a in (e, flou(s.f, 2., 1.), flou(s.p, 1.6, 1.08))]; cv2.imwrite(chemin, np.stack([q[2], q[1], q[0]], -1)); print("ECRIT", chemin)
TAU = 2 * np.pi
GRAS = 1.35                                                              # épaisseur des traits : à 5 points par mm, plus fin se noie dans le papier


def grille():
    """formulaire 1 : champs en longues cases, puis un grand tableau"""
    s = Feuille(5); s.case(-52, 78, 70, 11, .40, 205); s.texte(-49, 14, 70.6, 3.2, .52); s.case(27, 78, 25, 11, .30); s.texte(29, 49, 74.4, 1.2, .18); s.plume(30, 48, 68.2, 2.6)
    for i, y in enumerate((60, 49, 38)):
        s.texte(-52, -26, y - 4.6, 1.55, .24); s.case(-24, y, 76, 7.6, .28)
        if i < 2: s.plume(-21, 10 + 14 * i, y - 6., 3.4)
    s.tableau(-52, 25, (34, 14, 14, 14, 28), 8.0, 9, 215)
    for i in range(9):
        y = 25 - 8 * i - 5.2
        if i == 0:
            for a, b in ((-50, -22), (-16, -7), (-2, 7), (12, 21), (26, 46)): s.texte(a, b, y, 1.5, .26)
        else: s.texte(-50, -50 + s.g.uniform(16, 29), y, 1.45, .20); [s.plume(a, a + 8, y - .6, 2.6) for a in (-16, -2, 12) if s.g.random() < .55]
    s.texte(-52, 0, -56, 1.3, .18); s.texte(-52, -8, -60, 1.3, .18); s.case(10, -52, 42, 24, .34); s.texte(12, 34, -55.6, 1.2, .18); s.plume(18, 44, -69, 7.5); s.trait(-52, -80, 52, -80, .22); return s


def cases():
    """formulaire 2 : peignes de petites cases à remplir et cases à cocher"""
    s = Feuille(11); s.texte(-36, 34, 73.5, 3.4, .55); s.trait(-52, 69, 52, 69, .55); s.trait(-52, 67.6, 52, 67.6, .22)
    for y, n in ((58, 20), (43, 14), (28, 20)):
        s.texte(-52, -52 + s.g.uniform(26, 44), y + 1.6, 1.5, .24); s.peigne(-52, y, n, 5.2, 6.6)
        s.chiffres(-52, y - 5.1, n - int(s.g.integers(0, 5)), 5.2)
    s.case(-52, 14, 104, 47, .40)
    for i in range(6):
        for j, x in enumerate((-48, 4)):
            y = 10 - 7.1 * i; s.case(x, y, 3.6, 3.6, .30); s.texte(x + 6, x + s.g.uniform(26, 43), y - 2.8, 1.5, .22)
            if (i, j) in ((0, 0), (2, 0), (3, 1), (5, 0)): s.coche(x, y - 1.2)
    s.tableau(-52, -40, (52, 26, 26), 7.4, 5, 210)
    for i in range(5): s.texte(-50, -50 + s.g.uniform(22, 44), -40 - 7.4 * i - 5., 1.5, .22 if i else .28); s.texte(3, 20, -40 - 7.4 * i - 5., 1.5, .22 if i else .28) if i in (0, 2, 3) else None
    return s


def colonnes():
    """formulaire 3 : deux colonnes, lignes à remplir, une colonne de chiffres et un total"""
    s = Feuille(23); s.case(-52, 78, 104, 9, .30, 235); s.texte(-49, 6, 71.6, 2.9, .48); s.texte(30, 49, 71.8, 1.4, .22)
    for x in (-52, 3):
        s.texte(x, x + 30, 62, 1.9, .32)
        for i in range(6): y = 54 - 7.6 * i; s.texte(x, x + 15, y + .4, 1.35, .20); s.trait(x + 17, y - .4, x + 49, y - .4, .22); s.plume(x + 19, x + s.g.uniform(30, 46), y + .1, 3.0) if s.g.random() < .75 else None
    s.tableau(-52, 4, (66, 38), 7.2, 8, 0); s.case(14, 4, 38, 7.2 * 8, .30, 120)
    for i in range(8): y = 4 - 7.2 * i - 4.8; s.texte(-50, -50 + s.g.uniform(28, 58), y, 1.45, .20); s.plume(26, 46, y - .8, 3.0) if i not in (3, 6) else None
    s.case(14, -56.5, 38, 9.5, .62); s.plume(20, 47, -63.6, 4.0); s.texte(-20, 10, -62.4, 2.0, .34); s.texte(-52, 44, -74, 1.3, .18); s.texte(-52, 20, -78, 1.3, .18); return s


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "f12f"); os.makedirs(d, exist_ok=True)
    for i, f in enumerate((grille, cases, colonnes)): f().ecrit(d + "/form%d.png" % i)
