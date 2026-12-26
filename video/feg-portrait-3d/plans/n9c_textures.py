"""n9c_textures.py : l'impression. Police de la charte (Hyundai Sans Head Office, dépôt du client), d'après n9b_textures.py.
venv/bin/python plans/n9c_textures.py → lib/n9c/page.png (A4 à l'italienne : 258 / RECOMMANDATIONS / 2026, petit logo), lignes.png (6 feuilles à la française : lignes grises, simples traits qui ont l'air de lettres sans en être),
numeros.png (les 258 numéros, un par case, dans l'ordre), papier.png (épair et grain, repris de n9b)."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H0 = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H0, "..", "lib", "n9c"); os.makedirs(D, exist_ok=True)
FP = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"); LOGO = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-kit/assets/img/feg-logo.png")
police = lambda w, t: ImageFont.truetype(FP % w, t)


def ligne(d, x, base, txt, f, espace=0., encre=255):
    for i, c in enumerate(txt): d.text((x, base), c, font=f, fill=encre, anchor="ls"); x += (f.getlength(txt[i:i + 2]) - f.getlength(txt[i + 1:i + 2]) if i + 1 < len(txt) else f.getlength(c)) + espace
    return x - espace


def page(e=9, W=297., H=210., LARG=204., HAUT=29., origine=False):
    """W x H en mm ; LARG : largeur commune du nombre et du mot ; HAUT : haut des chiffres"""
    X0 = (W - LARG) / 2; X1 = X0 + LARG; im = Image.new("L", (int(W * e), int(H * e)), 0); d = ImageDraw.Draw(im)
    f0 = police("Bold", 2000); g0 = f0.getbbox("2", anchor="ls")[0]; k = LARG / (2 * f0.getlength("0") + f0.getbbox("8", anchor="ls")[2] - g0); f = police("Bold", int(round(2000 * k * e))); pas = f0.getlength("0") * k * e; x = X0 * e - g0 * k * e; base = HAUT * e - f0.getbbox("2", anchor="ls")[1] * k * e
    for i, c in enumerate("258"): d.text((x + i * pas, base), c, font=f, fill=255, anchor="ls")
    base /= e; r = LARG / 138.; f = police("Medium", int(round(13.4 * r * e))); t = "RECOMMANDATIONS"; w = f.getbbox(t); esp = (LARG * e - (w[2] - w[0])) / (len(t) - 1); ligne(d, X0 * e - f.getbbox("R", anchor="ls")[0], (base + 17.6 * r) * e, t, f, esp)
    y = base + 24.6 * r; d.rectangle([X0 * e, y * e, X1 * e, (y + .5) * e], fill=205); f = police("Regular", int(round(14.4 * r * e))); ligne(d, X0 * e - f.getbbox("2", anchor="ls")[0], (y + 16.6 * r) * e, "2026", f, .03 * 14 * r * e)
    a = np.asarray(im, np.float32)[..., None] / 255; encre = np.array([.021, .018, .015]) ** (1 / 2.2) * 255; rgb = 255 * (1 - a) + encre * a
    lg = Image.open(LOGO).convert("RGBA"); lg = lg.crop((0, 0, lg.width, 752)); wl = int(17.2 * r * e); hl = int(round(wl * lg.height / lg.width)); lg = np.asarray(lg.resize((wl, hl), Image.LANCZOS), np.float32); y0, x0 = int((y + 16.6 * r) * e) - int(hl * 739 / 752), int(X1 * e) - wl; al = lg[..., 3:4] / 255; q = rgb[y0:y0 + hl, x0:x0 + wl]; rgb[y0:y0 + hl, x0:x0 + wl] = q * (1 - al) + lg[..., :3] * al
    if origine:                                                        # d'où viennent les 258 : deux lignes, chiffres alignés à droite sous « 2026 »
        im = Image.new("L", (int(W * e), int(H * e)), 0); d = ImageDraw.Draw(im); fg, fr = police("Bold", int(round(8.6 * e))), police("Regular", int(round(8.6 * e))); xc = X0 * e + fg.getlength("218"); yb = y + 16.6 * r + 15.
        for n_, t_ in (("218", "Haut Conseil pour l’Investissement"), ("40", "Gabon Economic Forum")): d.text((xc, yb * e), n_, font=fg, fill=255, anchor="rs"); d.text((xc + 4.6 * e, yb * e), t_, font=fr, fill=235, anchor="ls"); yb += 11.4
        a = np.asarray(im, np.float32)[..., None] / 255; rgb = rgb * (1 - a) + encre * a; print("lignes d'origine : dernière base à %.0f mm" % (yb - 11.4))
    print("page", rgb.shape, "bas du bloc à %.0f mm sur %.0f" % (y + 16.6 * r, H)); return rgb.clip(0, 255).astype(np.uint8)


E_ = 4.0                                                             # pixels par millimètre des pages courantes
def mot(im, rng, x, y, n, h, v):
    """n signes abstraits de hauteur h (mm), ligne de base y : jambages et arrondis tirés au hasard, aucun n'est une vraie lettre"""
    s = 8; ep = max(1, int(round(h * .17 * E_)))                       # tracé au 1/8 de pixel
    P = lambda a, b: (int(round((x + a) * E_ * s)), int(round((y - b) * E_ * s))); L = lambda *p: cv2.polylines(im, [np.array([P(*q) for q in p], np.int32)], False, float(v), ep, cv2.LINE_AA, 3)
    for _ in range(n):
        l = h * rng.uniform(.42, .60); t = rng.integers(0, 6); H = h * (1.42 if rng.random() < .22 else 1.)
        if t in (0, 1): L((0, 0), (0, H)); L((0, h * .9), (l * .55, h), (l, h * .75), (l, 0))
        elif t == 2: L((l, h * .85), (l * .4, h), (0, h * .5), (l * .4, 0), (l, h * .15))
        elif t == 3: L((0, h * .5), (l * .5, h), (l, h * .5), (l * .5, 0), (0, h * .5)); L((l, H), (l, 0))
        elif t == 4: L((l * .3, H), (l * .3, 0)); l *= .6
        else: L((0, h), (0, h * .2), (l * .5, 0), (l, h * .25)); L((l, h), (l, 0))
        x += l + h * .24
    return x


def lignes(rng, W=210., H=297.):
    """une feuille = une recommandation : un titre d'une ou deux lignes, un filet, deux ou trois paragraphes courts en gros corps ; de loin, du texte ; de près, des signes sans sens"""
    im = np.zeros((int(H * E_), int(W * E_)), np.float32); ti = np.zeros_like(im); X0, X1 = 24., 186.; y = rng.uniform(36, 42)
    for li in range(int(rng.integers(1, 3))):
        x = X0; fin = X0 + (X1 - X0) * rng.uniform(.5, .95)
        while x < fin - 12: x = mot(ti, rng, x, y, int(rng.integers(3, 9)), 7.0, 1.) + 3.6
        y += 13.5
    cv2.rectangle(im, (int(X0 * E_), int(y * E_)), (int(X1 * E_), int((y + .9) * E_)), .8, -1); y += 17
    for _ in range(3):
        n = int(rng.integers(3, 7))
        for li in range(n):
            if y > 250: break
            fin = X1 if li < n - 1 else X0 + (X1 - X0) * rng.uniform(.25, .8); x = X0
            while x < fin - 9: x = mot(im, rng, x, y, min(int(rng.integers(2, 10)), int((fin - x) / 2.8) + 1), 3.8, .92) + 2.2
            y += 9.6
        y += 9.
    return cv2.GaussianBlur(np.maximum(im, ti), (0, 0), 1.1) * 1.05


NC, NL, CW, CH = 16, 17, 96, 48                                      # cases des numéros : 14 x 7 mm chacune
def numeros(n=258):
    im = Image.new("L", (NC * CW, NL * CH), 0); d = ImageDraw.Draw(im); f = police("Medium", 40)
    for k in range(n): d.text(((k % NC + .5) * CW, (k // NC + .5) * CH), str(k + 1), font=f, fill=240, anchor="mm")
    return np.asarray(im)


if __name__ == "__main__":
    rng = np.random.default_rng(43); Image.fromarray(page()).save(D + "/page.png"); Image.fromarray(page(HAUT=22., origine=True)).save(D + "/page2.png")      # page2 : celle du film
    A = [lignes(rng) for _ in range(6)]; P = np.vstack([np.hstack(A[:3]), np.hstack(A[3:])]); cv2.imwrite(D + "/lignes.png", (P.clip(0, 1) * 255).astype(np.uint8)); print("lignes", P.shape, "part d'encre %.3f" % P.mean())
    N = numeros(); cv2.imwrite(D + "/numeros.png", N); print("numéros", N.shape)
    im = cv2.imread(os.path.join(H0, "..", "lib", "n9b", "papier.png")); cv2.imwrite(D + "/papier.png", cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA))
