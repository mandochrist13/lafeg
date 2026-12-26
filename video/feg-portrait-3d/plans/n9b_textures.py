"""n9b_textures.py : l'impression des pages, en noir (0 = papier, 255 = encre). Police de la charte (Hyundai Sans Head Office, dépôt du client), chiffres de même largeur : d'une page à l'autre, les deux premiers chiffres restent en place et le dernier tourne comme un compteur.
Lancement : venv/bin/python plans/n9b_textures.py → lib/n9b/page258.png (couleur), planche_a.png (dernières feuilles), planche_b.png (les autres), papier.png (épair et fibres), toile.png (couverture), bois_col.jpg et bois_fin.jpg (extraits de lib/p5)."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H0); import n9b_commun as K
LIB = os.path.join(H0, "..", "lib", "n9b"); FP = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/public/Police Feg/Police Feg/HyundaiSansHeadOffice-%s.ttf"); LOGO = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..") + "/video/feg-portrait-kit/assets/img/feg-logo.png")
# --- mise en page, en millimètres depuis le coin haut gauche de la page (240 x 160)
X1, LARG = 216., 138.                                                 # bord droit de la composition, largeur commune de « 258 » et de « RECOMMANDATIONS »
X0 = X1 - LARG; HAUT = 27.                                            # haut des chiffres
def police(w, taille): return ImageFont.truetype(FP % w, taille)
def bbox(f, t): b = f.getbbox(t); return b
def ligne(d, x, base, txt, f, e, espace=0., encre=255):
    """écrit une ligne lettre à lettre avec un espacement (pixels), ligne de base en y ; renvoie l'abscisse de fin"""
    for i, c in enumerate(txt): d.text((x, base), c, font=f, fill=encre, anchor="ls"); x += (f.getlength(txt[i:i + 2]) - f.getlength(txt[i + 1:i + 2]) if i + 1 < len(txt) else f.getlength(c)) + espace
    return x - espace
def chiffres(d, e, n):
    """le grand numéro : trois cases égales ; la largeur imprimée de « 258 » vaut LARG, bord à bord avec le mot qui suit"""
    f0 = police("Bold", 2000); g0 = f0.getbbox("2", anchor="ls")[0]; k = LARG / (2 * f0.getlength("0") + f0.getbbox("8", anchor="ls")[2] - g0); t = 2000 * k * e; f = police("Bold", int(round(t))); pas = f0.getlength("0") * k * e; x = X0 * e - g0 * k * e; base = HAUT * e - f0.getbbox("2", anchor="ls")[1] * k * e
    for i, c in enumerate("%03d" % n): d.text((x + i * pas, base), c, font=f, fill=255, anchor="ls")
    return base / e
def page(e, n, rng, final=False):
    """e : pixels par millimètre"""
    L = (int(round(240 * e)), int(round(160 * e))); im = Image.new("L", L, 0); d = ImageDraw.Draw(im); base = chiffres(d, e, n)
    if final:
        f = police("Medium", 1000); t = "RECOMMANDATIONS"; taille = 13.2; f = police("Medium", int(round(taille * e))); w = f.getbbox(t); esp = (LARG * e - (w[2] - w[0])) / (len(t) - 1); ligne(d, X0 * e - f.getbbox("R", anchor="ls")[0], (base + 18.2) * e, t, f, e, esp)
        y = base + 26.4; d.rectangle([X0 * e, y * e, X1 * e, (y + .35) * e], fill=205); f = police("Regular", int(round(13.6 * e))); ligne(d, X0 * e - f.getbbox("2", anchor="ls")[0], (y + 17.6) * e, "2026", f, e, .03 * 13.6 * e)
    else:                                                             # lignes grises : petits traits sans signification
        y = base + 14.
        for li in range(5):
            x = X0; fin = X1 - (0 if li < 4 else LARG * rng.uniform(.25, .6))
            while x < fin - 3:
                m = min(rng.uniform(4, 17), fin - x)
                for q in np.arange(x, x + m - .8, 1.55): h = rng.choice([1.9, 1.9, 1.9, 2.7]); d.rectangle([q * e, (y - h) * e, (q + .95) * e, y * e], fill=int(rng.uniform(95, 135)))
                x += m + 1.7
            y += 6.2
    return np.asarray(im), base
if __name__ == "__main__":
    os.makedirs(LIB, exist_ok=True); rng = np.random.default_rng(258)
    # ---- page 258, 16 pixels par millimètre : encre et petit logo en couleurs
    e = 16; m, base = page(e, K.NB, rng, True); encre = np.array([.015, .0128, .0105]) ** (1 / 2.2) * 255; a = m[..., None].astype(np.float32) / 255; rgb = 255 * (1 - a) + encre * a
    lg = Image.open(LOGO).convert("RGBA"); lg = lg.crop((0, 0, lg.width, 752)); wl = int(17.2 * e); hl = int(round(wl * lg.height / lg.width)); lg = np.asarray(lg.resize((wl, hl), Image.LANCZOS), np.float32); y0, x0 = int((base + 26.4 + 17.6) * e) - int(hl * 739 / 752), int(X1 * e) - wl; al = lg[..., 3:4] / 255; q = rgb[y0:y0 + hl, x0:x0 + wl]; rgb[y0:y0 + hl, x0:x0 + wl] = q * (1 - al) + lg[..., :3] * al
    Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).save(os.path.join(LIB, "page258.png")); print("page 258", rgb.shape, "base des chiffres à %.1f mm, bas du logo à %.1f mm" % (base, (y0 + hl) / e))
    # ---- planche A : 12 dernières feuilles à 6,4 px/mm ; planche B : les autres à 2,7 px/mm
    for nom, nums, cols, e in (("planche_a", range(K.NB - 12, K.NB), 4, 6.4), ("planche_b", range(K.K0, K.NB - 12), 13, 2.7)):
        P = [page(e, n, rng)[0] for n in nums]; P += [np.zeros_like(P[0])] * (-len(P) % cols); A = np.vstack([np.hstack(P[i:i + cols]) for i in range(0, len(P), cols)]); cv2.imwrite(os.path.join(LIB, nom + ".png"), A); print(nom, A.shape, "lignes", len(P) // cols)
    # ---- papier : épair (nuages de fibres, 1 à 6 mm) et grain, répétable, 2048 px = 120 mm
    n = 2048; f = np.fft.fft2(rng.normal(size=(n, n))); k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; bande = lambda k0, w: np.exp(-.5 * (np.log(np.maximum(k, .5) / k0) / w) ** 2); g = lambda q: (lambda z: z / z.std())(np.fft.ifft2(f * q).real)
    epair, grain = g(bande(34, .55) / np.maximum(k, 1) ** .5), g(bande(300, .5)); fib = np.zeros((n, n), np.uint8)
    for _ in range(26000):
        x, y, t, l, c = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, np.pi), rng.uniform(14, 60), rng.uniform(-.02, .02); p = np.stack([x + np.cos(t + c * np.linspace(0, l, 6)) * np.linspace(0, l, 6), y + np.sin(t + c * np.linspace(0, l, 6)) * np.linspace(0, l, 6)], -1); cv2.polylines(fib, [np.round(p * 8).astype(np.int32)], False, int(rng.uniform(60, 200)), 1, cv2.LINE_AA, 3)
    fi = cv2.GaussianBlur(fib.astype(np.float32), (0, 0), .8); fi = (fi - fi.mean()) / fi.std(); out = np.stack([.5 + .16 * epair, .5 + .16 * (.6 * grain + .7 * fi), .5 + .16 * grain], -1); cv2.imwrite(os.path.join(LIB, "papier.png"), (out.clip(0, 1) * 255).astype(np.uint8)[..., ::-1])
    # ---- toile de reliure : armure simple, 1024 px = 24 mm (0,5 mm par fil), fils irréguliers
    n = 1024; N = 48; y, x = np.mgrid[0:n, 0:n] / n * N; jx = cv2.resize(rng.normal(0, .10, (N, 8)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); jy = cv2.resize(rng.normal(0, .10, (8, N)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); u, v = x + jy.T.T * 1., y + jx; fx, fy = np.floor(u), np.floor(v); du, dv = u - fx - .5, v - fy - .5; sur = ((fx + fy) % 2) > 0
    trame, chaine = np.sqrt(np.clip(1 - (dv * 2.1) ** 2, 0, 1)) * (.62 + .38 * np.cos(du * np.pi)), np.sqrt(np.clip(1 - (du * 2.1) ** 2, 0, 1)) * (.62 + .38 * np.cos(dv * np.pi)); h = np.where(sur, np.maximum(trame, .45 * chaine), np.maximum(chaine, .45 * trame)) + rng.normal(0, .03, (n, n)); h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.2, borderType=cv2.BORDER_REFLECT); cv2.imwrite(os.path.join(LIB, "toile.png"), ((h - h.min()) / (h.max() - h.min()) * 255).astype(np.uint8))
    # ---- bois : la partie utile des textures du plan p5 (okoumé), pour ne pas charger 12288 pixels de large
    for nom in ("bois_col", "bois_fin"):
        q = os.path.join(LIB, "..", "p5", nom + ".jpg")
        if os.path.exists(q): a = cv2.imread(q, cv2.IMREAD_COLOR if nom == "bois_col" else 0); h, w = a.shape[:2]; cv2.imwrite(os.path.join(LIB, nom + ".jpg"), a[int(.57 * h):int(.97 * h), int(.18 * w):int(.56 * w)], [cv2.IMWRITE_JPEG_QUALITY, 95])
    # ---- la salle : position des micros de n9a, pour les bulles ambre du fond (le fichier existant est gardé si n9a_commun.py n'est pas lisible)
    try: import n9a_commun as C; np.savez(os.path.join(LIB, "micros.npz"), P=C.ANNEAUX[~C.P_["vide"]].astype(np.float32))
    except Exception as x: print("micros de n9a non relus :", x)
