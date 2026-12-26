"""Plan bf_a19 « Le logo » (86,00 → 96,00 s, 240 images) : finition pure (numpy, cv2, Pillow), 1920 x 1080. La brume du matin blanchit tout sauf deux rectangles, les deux pavés du logo ; ils glissent et prennent exactement la place du logo officiel, posé tel quel.

    venv/bin/python plans/bf_a19.py 1-240 [dossier de sortie] [--sans-mentions]      # fini_%04d.png ; --sans-mentions : la page sans les trois lignes du règlement
    page(t, mentions=True)      : la page seule (logo, deux lignes, trois lignes) à l'instant t du film ; indépendante de tout le reste
    voile(im, t, …)             : la brume et les deux pavés ; sert aussi aux dernières images de bf_a18 (même calcul, donc même image de part et d'autre de la coupe)
Image de départ : lib/bf_a18/photos/%04d.png (le plan A18 sans étoile, images 85 à 114, écrites par bf_a18_film.py photos)."""
import math, os, sys, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as C, bl_commun as BL
f4 = np.float32; W, H, BAR = 1920, 1080, 138; LOGO = "/home/user/lafeg/video/bgfi-bourse-lumiere/assets/img/bgfibourse-logo-officiel.jpg"
_c = {}
def fichier():
    """le fichier officiel, tel quel (0..1), et la couleur exacte de son fond"""
    if "f" not in _c: a = np.asarray(Image.open(LOGO).convert("RGB")); u, n = np.unique(a[::4, ::4].reshape(-1, 3), axis=0, return_counts=True); _c["f"], _c["fond"] = a.astype(f4) / 255, u[n.argmax()].astype(f4) / 255
    return _c["f"], _c["fond"]
def fond(): return fichier()[1]
def pas_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def doux(t, a, b): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * u * (u * (6 * u - 15) + 10)


# ------------------------------------------------------------------ mise en page (pixels, image 1920 x 1080)
ECH, X_LOGO, Y_LOGO = .60, 361, 134                                    # taille du fichier dans la page, coin haut gauche ; le logo visible fait 1168 px de large, centré
ETO = (1828.0, 154.0)                                                  # centre de l'étoile dans le fichier
BLEU, ARDOISE, GRIS = (0, 84, 146), (58, 72, 84), (74, 86, 96)
DEVISE = ("Votre partenaire pour l’avenir", C.TENOR, 67, BLEU, 597, 86.40)            # texte, police, corps, couleur, ligne de base, instant
LIGNE = ("La société de bourse du groupe BGFIBank", C.LATO, 41, ARDOISE, 673, 87.00)
# La phrase sur le risque : règle de la COSUMAF (instruction 02-23, article 2) : une taille au moins égale à celle du texte courant, et mise en évidence. Elle est donc plus grande que les autres lignes, et que les sous-titres ; aucune ligne n'est plus petite que les noms de la carte. La page tient 10 s : les trente mots du règlement restent 7,6 s au moins.
MENTIONS = [("Un investissement financier comporte des risques :", 778, 63, ARDOISE), ("la valeur des titres peut monter comme baisser.", 850, 63, ARDOISE), ("BGFIBourse, société de bourse agréée par la COSUMAF sous le n° MFAC-SB-002/2006", 932, 45, GRIS), ("Communication à caractère promotionnel", 990, 45, GRIS)]      # texte, ligne de base, corps, couleur
T_MENTIONS = 87.40
def decal(mentions): return 0 if mentions else 70                      # sans les trois lignes, le bloc redescend au centre de la page
def texte(txt, police, corps, coul, base, cx=W / 2, S=4):
    """couche (alpha) d'une ligne centrée, dessinée quatre fois plus grande puis réduite : pas de crénelage, approches justes"""
    k = (txt, police, corps, base)
    if k not in _c:
        fo = ImageFont.truetype(police, corps * S); l = fo.getlength(txt); im = Image.new("L", (W * S, int(corps * 1.9) * S), 0); y0 = int(corps * 1.35); ImageDraw.Draw(im).text((cx * S - l / 2, y0 * S), txt, font=fo, fill=255, anchor="ls"); a = cv2.resize(np.asarray(im), (W, im.height // S), interpolation=cv2.INTER_AREA).astype(f4) / 255; _c[k] = (a, base - y0, l / S)
    return _c[k]
def ecrire(im, ligne, op, monte=0.0, dy=0):
    txt, police, corps, coul, base = ligne[:5]; a, y, _ = texte(txt, police, corps, coul, base); y = y + dy
    if op <= 0: return
    if monte: a = cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, monte]]), (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR)
    a = (a * op)[..., None]; im[y:y + a.shape[0]] = im[y:y + a.shape[0]] * (1 - a) + np.asarray(coul, f4) / 255 * a
def logo_pose():
    """le fichier entier réduit à la taille de la page, sans autre retouche"""
    if "pose" not in _c: a, _ = fichier(); _c["pose"] = cv2.resize(a, (int(round(a.shape[1] * ECH)), int(round(a.shape[0] * ECH))), interpolation=cv2.INTER_AREA)
    return _c["pose"]
def lignes(im, t, mentions=True):
    dy = decal(mentions)
    for l in (DEVISE, LIGNE): k = doux(t, l[5], l[5] + .55); ecrire(im, l, k, 9 * (1 - k), dy)
    if mentions:
        for i, (txt, base, corps, coul) in enumerate(MENTIONS): i = max(0, i - 1); k = doux(t, T_MENTIONS + .22 * i, T_MENTIONS + .22 * i + .60); ecrire(im, (txt, C.LATO, corps, coul, base), k)
    return im
def page(t, mentions=True):
    """la dernière page, à l'instant t du film (secondes) : fond exact du fichier, logo officiel, lignes"""
    im = np.empty((H, W, 3), f4); im[:] = fond(); L = logo_pose(); y = Y_LOGO + decal(mentions); im[y:y + L.shape[0], X_LOGO:X_LOGO + L.shape[1]] = L; return lignes(im, t, mentions)


# ------------------------------------------------------------------ la brume et les deux pavés
S0 = 286.0 / 110.0                                                     # au départ : 286 px pour la grande branche, la taille de l'étoile à la fin de bf_a18
T_VOILE, T_BLANC, T_PART, T_POSE = 85.20, 86.12, 85.96, 86.80          # la brume monte ; tout est blanc autour ; les pavés partent ; ils sont en place
def trajet(t, mentions=True):
    """centre de l'étoile (px) et échelle (px par pixel du fichier)"""
    u = min(1.0, max(0.0, (t - T_PART) / (T_POSE - T_PART))); k = u * u * u * (u * (6 * u - 15) + 10); k = .55 * k + .45 * (1 - (1 - u) ** 3 * (1 + 3 * u)); s = S0 * (ECH / S0) ** k; xa, ya = X_LOGO + ETO[0] * ECH, Y_LOGO + decal(mentions) + ETO[1] * ECH; g = (S0 - s) / (S0 - ECH); return W / 2 + (xa - W / 2) * g, H / 2 + (ya - H / 2) * g, s, k
def pave(X, Y, cx, cy, s, P, e):
    """masque d'un pavé, bord flou de e px"""
    x0, x1, y0, y1 = cx + P["x0"] * s, cx + P["x1"] * s, cy - P["z1"] * s, cy - P["z0"] * s; qx, qy = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2; d = np.minimum(np.maximum(qx, qy), 0) + np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)); return np.clip(.5 - d / e, 0, 1) if e <= 1.5 else pas_(-d, -e * .5, e * .5)
def masque_etoile(h, w, cx, cy, R):
    S = 8; P = C.ETOILE * R; r = int(R) + 4; x0, y0 = int(cx) - r, int(cy) - r; m = np.zeros((2 * r * S, 2 * r * S), np.uint8); p = np.stack([(cx - x0 + P[:, 0]) * S - .5, (cy - y0 - P[:, 1]) * S - .5], -1); cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, shift=4); m = cv2.resize(m, (2 * r, 2 * r), interpolation=cv2.INTER_AREA).astype(f4) / 255; out = np.zeros((h, w), f4); a0, b0, a1, b1 = max(0, x0), max(0, y0), min(w, x0 + 2 * r), min(h, y0 + 2 * r); out[b0:b1, a0:a1] = m[b0 - y0:b1 - y0, a0 - x0:a1 - x0]; return out
def bruit(h, w, g=3):
    if ("b", h, w) not in _c: r = np.random.default_rng(g); _c["b", h, w] = sum((lambda q: (q - q.mean()) / q.std())(cv2.resize(r.normal(size=(int(3 * 2 ** k) + 3, int(5 * 2 ** k) + 3)).astype(f4), (w, h), interpolation=cv2.INTER_CUBIC)) * .55 ** k for k in range(4)) * .45
    return _c["b", h, w]
def voile(photo, t, k=1.0, bandes=True, mentions=True, etoile=None):
    """photo : image d'affichage (h, w, 3), dont le centre est celui de l'écran ; k : pixels par pixel d'écran 1920 ; etoile : la même image avec l'étoile d'optique, ou None.
    Rend l'image voilée : blanche autour des deux pavés, qui restent clairs dedans."""
    h, w = photo.shape[:2]; bg = fond(); cx, cy, s, av = trajet(t, mentions); cx, cy, s = w / 2 + (cx - W / 2) * k, h / 2 + (cy - H / 2) * k, s * k; Y, X = np.mgrid[0:h, 0:w].astype(f4); X += .5; Y += .5
    q = min(1.0, max(0.0, (t - T_VOILE) / (T_BLANC - T_VOILE))); e = max(1.0, 150 * k * (1 - q) ** 2.2); mb, ms = pave(X, Y, cx, cy, s, BL.PX_BLEUE, e), pave(X, Y, cx, cy, s, BL.PX_SAUGE, e); m = np.maximum(mb, ms)
    # contenu des pavés : la photo, qui rétrécit avec eux
    src = photo if etoile is None else etoile
    if s < S0 * k * .9999: f = s / (S0 * k); A = np.float32([[f, 0, cx - f * w / 2], [0, f, cy - f * h / 2]]); fl = max(0.0, .45 * (1 / f - 1)); src = cv2.warpAffine(cv2.GaussianBlur(src, (0, 0), fl) if fl > .25 else src, A, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # la brume est irrégulière tant qu'elle monte ; elle finit unie
    a = 1.0 * q ** 1.25; br = bruit(h, w); dehors = np.clip(pas_(a * 1.62 + .20 * br * (1 - q) - .31 * (1 - q), 0.0, 1.0), 0, 1); dedans = .16 * math.sin(math.pi * min(1, q)) ** 1.0; V = (dehors * (1 - m) + dedans * m)[..., None]; im = src * (1 - V) + bg * V
    # pavé officiel : le dégradé du fichier remplace la photo pendant le trajet, sans couture
    o = doux(t, T_PART + .10, T_POSE - .10)
    if o > 0:
        a_, _ = fichier(); S = 3; M_ = np.float32([[s * S, 0, (cx - ETO[0] * s) * S + s * S / 2 - .5], [0, s * S, (cy - ETO[1] * s) * S + s * S / 2 - .5]]); x0, x1, y0, y1 = (int(v) for v in (cx - 156 * s, cx + 148 * s, cy - 150 * s, cy + 141 * s)); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1 + 2), min(h, y1 + 2); M_[:, 2] -= np.float32((x0 * S, y0 * S)); marque = cv2.resize(cv2.warpAffine(a_, M_, ((x1 - x0) * S, (y1 - y0) * S), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(float(v) for v in bg)), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - o) + np.clip(marque, 0, 1) * o
    # étoile : l'éclat d'optique laisse la place à la silhouette nette
    n = doux(t, 85.55, 86.10) * (1 - o)
    if n > 0: im = im * (1 - (masque_etoile(h, w, cx, cy, 110 * s) * n)[..., None]) + bg * (masque_etoile(h, w, cx, cy, 110 * s) * n)[..., None]
    return np.clip(im, 0, 1).astype(f4)


# ------------------------------------------------------------------ les images du plan
PHOTOS = C.RACINE + "/lib/bf_a18/photos"
def lire(f, nom=""):
    L = sorted(glob.glob(PHOTOS + "/" + nom + "[0-9][0-9][0-9][0-9].png")); n = [int(os.path.basename(p)[-8:-4]) for p in L]; i = int(np.argmin([abs(q - f) for q in n])); return cv2.imread(L[i], cv2.IMREAD_UNCHANGED)[..., ::-1].astype(f4) / 65535
def grand(im):
    """image utile 1920 x 804 → 1920 x 1080, bords prolongés (sous la brume)"""
    return cv2.copyMakeBorder(im, BAR, BAR, 0, 0, cv2.BORDER_REFLECT_101)
def image(f, mentions=True):
    t = C.temps("a19", f)
    if t < T_POSE + .13:
        ph = 90 + f; im = voile(grand(lire(ph)), t, 1.0, True, mentions, grand(lire(ph, "e")))
        o = doux(t, 86.40, T_POSE + .06)                                 # le nom sort de la brume, de gauche à droite, pendant que les pavés se posent
        if o > 0: L = logo_pose(); y = Y_LOGO + decal(mentions); x = np.linspace(0, 1, L.shape[1], dtype=f4); r = pas_(o * 1.55 - x, 0, .55)[None, :, None]; marque = np.zeros((L.shape[0], L.shape[1], 1), f4); xm = int(1655 * ECH); fin = f4(doux(t, T_POSE - .06, T_POSE + .06)); lettres = np.concatenate([np.ones(xm, f4), np.zeros(L.shape[1] - xm, f4)])[None, :, None]; a = r * lettres; bas = np.arange(L.shape[0])[:, None, None] > 291 * ECH + 1; a = np.maximum(a, r * bas); a = np.maximum(a, fin); z = im[y:y + L.shape[0], X_LOGO:X_LOGO + L.shape[1]]; z[:] = np.where(a > 0, z * (1 - a) + L * a, z)
        b = BAR * (1 - doux(t, 85.98, 86.30)); n = int(math.floor(b)); im = lignes(im, t, mentions)
        if b > 0:                                                         # les bandes noires s'ouvrent dans le blanc
            for i in range(n + 1): k = min(1.0, b - i); im[i] *= 1 - k; im[H - 1 - i] *= 1 - k
        return im
    return page(t, mentions)
def ecrire_png(p, im, bruit_=0.0): cv2.imwrite(p, (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 3])
if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if not a.startswith("--")]; mentions = "--sans-mentions" not in sys.argv and not os.environ.get("SANS_MENTIONS"); r = A[0] if A else "1-240"; F = [int(x) for x in r.split(",")] if "-" not in r else list(range(int(r.split("-")[0]), int(r.split("-")[1]) + 1)); out = A[1] if len(A) > 1 else C.RACINE + "/epreuves/bf_a19" + ("" if mentions else "_sans"); os.makedirs(out, exist_ok=True); prec, cle = None, None
    for f in F:
        t = C.temps("a19", f); stable = t > T_MENTIONS + 1.6
        if stable and prec is not None: im = prec
        else: im = image(f, mentions)
        if stable: prec = im
        ecrire_png("%s/fini_%04d.png" % (out, f), im)
    print("FINI bf_a19", r, "mentions" if mentions else "sans mentions", out)
