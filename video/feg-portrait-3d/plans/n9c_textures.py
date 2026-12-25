"""n9c_textures.py : l'impression. Police de la charte (Hyundai Sans Head Office, dépôt du client), d'après n9b_textures.py.
venv/bin/python plans/n9c_textures.py → lib/n9c/page.png (A4 à l'italienne : 258 / RECOMMANDATIONS / 2026, petit logo), lignes.png (6 feuilles à la française : lignes grises sans texte). Le grain du papier est celui de n9b (copié dans lib/n9c)."""
import os, sys, shutil, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H0 = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H0, "..", "lib", "n9c"); os.makedirs(D, exist_ok=True)
FP = "/home/user/lafeg/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"; LOGO = "/home/user/lafeg/video/feg-portrait-kit/assets/img/feg-logo.png"
police = lambda w, t: ImageFont.truetype(FP % w, t)


def ligne(d, x, base, txt, f, espace=0., encre=255):
    for i, c in enumerate(txt): d.text((x, base), c, font=f, fill=encre, anchor="ls"); x += (f.getlength(txt[i:i + 2]) - f.getlength(txt[i + 1:i + 2]) if i + 1 < len(txt) else f.getlength(c)) + espace
    return x - espace


def page(e=9, W=297., H=210., LARG=204., HAUT=29.):
    """W x H en mm ; LARG : largeur commune du nombre et du mot ; HAUT : haut des chiffres"""
    X0 = (W - LARG) / 2; X1 = X0 + LARG; im = Image.new("L", (int(W * e), int(H * e)), 0); d = ImageDraw.Draw(im)
    f0 = police("Bold", 2000); g0 = f0.getbbox("2", anchor="ls")[0]; k = LARG / (2 * f0.getlength("0") + f0.getbbox("8", anchor="ls")[2] - g0); f = police("Bold", int(round(2000 * k * e))); pas = f0.getlength("0") * k * e; x = X0 * e - g0 * k * e; base = HAUT * e - f0.getbbox("2", anchor="ls")[1] * k * e
    for i, c in enumerate("258"): d.text((x + i * pas, base), c, font=f, fill=255, anchor="ls")
    base /= e; r = LARG / 138.; f = police("Medium", int(round(13.4 * r * e))); t = "RECOMMANDATIONS"; w = f.getbbox(t); esp = (LARG * e - (w[2] - w[0])) / (len(t) - 1); ligne(d, X0 * e - f.getbbox("R", anchor="ls")[0], (base + 17.6 * r) * e, t, f, esp)
    y = base + 24.6 * r; d.rectangle([X0 * e, y * e, X1 * e, (y + .5) * e], fill=205); f = police("Regular", int(round(14.4 * r * e))); ligne(d, X0 * e - f.getbbox("2", anchor="ls")[0], (y + 16.6 * r) * e, "2026", f, .03 * 14 * r * e)
    a = np.asarray(im, np.float32)[..., None] / 255; encre = np.array([.021, .018, .015]) ** (1 / 2.2) * 255; rgb = 255 * (1 - a) + encre * a
    lg = Image.open(LOGO).convert("RGBA"); lg = lg.crop((0, 0, lg.width, 752)); wl = int(17.2 * r * e); hl = int(round(wl * lg.height / lg.width)); lg = np.asarray(lg.resize((wl, hl), Image.LANCZOS), np.float32); y0, x0 = int((y + 16.6 * r) * e) - int(hl * 739 / 752), int(X1 * e) - wl; al = lg[..., 3:4] / 255; q = rgb[y0:y0 + hl, x0:x0 + wl]; rgb[y0:y0 + hl, x0:x0 + wl] = q * (1 - al) + lg[..., :3] * al
    print("page", rgb.shape, "bas du bloc à %.0f mm sur %.0f" % (y + 16.6 * r, H)); return rgb.clip(0, 255).astype(np.uint8)


def lignes(rng, e=2.6, W=210., H=297.):
    """une page courante : titre, paragraphes, numéro ; tout est illisible, ce sont des traits"""
    im = np.zeros((int(H * e), int(W * e)), np.float32); X0, X1 = 24., 186.
    def trait(x, y, l, h, v): im[int((y - h) * e):max(int((y - h) * e) + 1, int(y * e)), int(x * e):max(int(x * e) + 1, int((x + l) * e))] = v
    y = rng.uniform(26, 34); trait(X0, y, rng.uniform(40, 95), 4.2, .85); y += 5; trait(X0, y, X1 - X0, .5, .5); y += 11
    while y < 262:
        for li in range(int(rng.integers(3, 8))):
            x = X0; fin = X1 if li else X1
            if y > 262: break
            der = rng.random() < .22; fin = X0 + (X1 - X0) * (rng.uniform(.3, .75) if der else 1.)
            while x < fin - 3: m = min(rng.uniform(4, 16), fin - x); trait(x, y, m, 1.9, rng.uniform(.42, .60)); x += m + 1.9
            y += 5.4
            if der: break
        y += 6.5
        if rng.random() < .25 and y < 250: trait(X0, y, rng.uniform(30, 70), 2.8, .8); y += 9
    trait(100., 280., 10., 3.4, .75); return cv2.GaussianBlur(im, (0, 0), .45)


if __name__ == "__main__":
    rng = np.random.default_rng(43); Image.fromarray(page()).save(D + "/page.png")
    A = [lignes(rng) for _ in range(6)]; P = np.vstack([np.hstack(A[:3]), np.hstack(A[3:])]); cv2.imwrite(D + "/lignes.png", (P * 255).astype(np.uint8)); print("lignes", P.shape, "part d'encre %.3f" % P.mean())
    im = cv2.imread(os.path.join(H0, "..", "lib", "n9b", "papier.png")); cv2.imwrite(D + "/papier.png", cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA))
