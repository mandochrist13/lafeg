"""Cartes des plaques gravées du plan A07 (à lancer une fois : venv/bin/python plans/bf_a07_prep.py) → lib/bf/a07_<plaque>_h.png et _u.png
_h (16 bits) : relief, 1 = surface, 0 = fond de gravure ; _u : rouge = fond noirci, vert = crasse des creux, bleu = taches et passages du chiffon.
« plaque » porte les deux lignes ; « numero » est une petite plaque à part : on peut l'enlever sans toucher à la première."""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); O = R + "/lib/bf/"; f4 = np.float32; POL = R + "/lib/bl/polices/Lato-700.ttf"
def bruit(h, w, ey, ex, g): a = g.standard_normal((max(4, int(h / ey) + 4), max(4, int(w / ex) + 4))).astype(f4); return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
def fbm(h, w, ey, ex, g, n=4, p=.5): return sum(p ** k * bruit(h, w, max(1.01, ey / 2 ** k), max(1.01, ex / 2 ** k), g) for k in range(n)) / sum(p ** k for k in range(n))
def plaque(nom, LM, HM, lignes, vis, PX, filet=5.0, pente=.75, graine=5):
    """LM, HM : millimètres ; lignes : [(texte, corps en mm, ligne de base depuis le haut en mm, espacement en mm)] ; vis : [(x, y, rayon)] en mm"""
    g = np.random.default_rng(graine); W, H, S = LM * PX, HM * PX, 2; im = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(im)
    for mot, corps, base, inter in lignes:
        f = ImageFont.truetype(POL, int(round(corps * PX * S))); ks = [f.getlength(mot[:i + 1]) - f.getlength(mot[i]) if i else 0 for i in range(len(mot))]; xs = [k + i * inter * PX * S for i, k in enumerate(ks)]; deb, fin = f.getbbox(mot[0])[0], xs[-1] + f.getbbox(mot[-1])[2]; x0 = (W * S - (fin - deb)) / 2 - deb
        for x, c in zip(xs, mot): d.text((x0 + x, base * PX * S), c, font=f, fill=255, anchor="ls")
        print("%s : %.0f mm de large, capitales %.1f mm" % (mot, (fin - deb) / PX / S, .723 * corps)); assert (fin - deb) / PX / S < LM - 2 * filet - 6, "texte trop large"
    M = np.asarray(im.resize((W, H), Image.LANCZOS), f4) / 255; big = np.asarray(im) > 127; dis = lambda m: cv2.resize(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5), (W, H), interpolation=cv2.INTER_AREA) / (PX * S); di, do = dis(big), dis(~big)
    Y, X = np.mgrid[0:H, 0:W].astype(f4); xm, ym = X / PX, Y / PX; dx, dy = np.minimum(xm, LM - xm), np.minimum(ym, HM - ym); e = np.minimum(dx, dy); rc = 3.4; co = (dx < filet + rc) & (dy < filet + rc); ef = np.where(co, filet + rc - np.hypot(filet + rc - dx, filet + rc - dy), e)      # filet à coins ronds
    h = 1 - np.clip(di / pente, 0, 1) ** .85 * .92; fil = np.exp(-((ef - filet) / .42) ** 2) if filet else np.zeros((H, W), f4); h = np.minimum(h - .50 * fil, 1.) - .035 * np.exp(-(do / .5) ** 2) * (1 - M); ray = np.zeros((H, W), f4)
    for _ in range(int(260 * LM * HM / 56000)): x, y, a, l = g.uniform(0, W), g.uniform(0, H), g.normal(0, .8), g.uniform(20, 520); cv2.line(ray, (int(x), int(y)), (int(x + math.cos(a) * l), int(y + math.sin(a) * l)), float(g.uniform(.2, 1)), 1, cv2.LINE_AA)
    br = bruit(H, W, 1.5, 460, g) * .6 + bruit(H, W, 3.0, 190, g) * .4; h = h + (.010 * br - .05 * cv2.GaussianBlur(ray, (0, 0), .7)) * (1 - .7 * M); h = np.clip(h, 0, 1.06) / 1.06                              # brossage horizontal, rayures fines
    fond = np.clip(di / .32, 0, 1); cr = np.clip(1.1 * np.exp(-(do / .60) ** 2) * (1 - M) + .8 * np.exp(-((ef - filet) / .7) ** 2) * (filet > 0) + .75 * np.exp(-(e / 1.9) ** 2), 0, 1); tache = np.clip((fbm(H, W, 150, 210, g, 5) - .22) * 2.0, 0, 1); g2 = fbm(H, W, 40, 40, g, 4)
    for sx, sy, r in vis: q = np.hypot(xm - sx, ym - sy); cr = np.maximum(cr, .9 * np.exp(-((q - r - .5) / 1.3) ** 2)); h = np.where(q < r + .3, np.minimum(h, .78), h)
    u = np.stack([fond, np.clip(cr * (.75 + .5 * g2), 0, 1), np.clip(tache * .8 + .10 * np.clip(br, 0, 2), 0, 1)], -1); cv2.imwrite(O + "a07_%s_h.png" % nom, (np.clip(h, 0, 1) * 65535).astype(np.uint16)); cv2.imwrite(O + "a07_%s_u.png" % nom, (u[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 6]); return h
if __name__ == "__main__":
    a = plaque("plaque", 440, 115, [("Agréée par la COSUMAF", 34.7, 42.5, .30), ("depuis 2006", 43.9, 88.0, .45)], [(x, y, 3.9) for x in (12, 428) for y in (12, 103)], 9)
    b = plaque("numero", 250, 38, [("BGFIBourse", 31.0, 30.2, .45)], [(x, 19.0, 2.6) for x in (9, 241)], 12, filet=0, pente=.45, graine=8)      # le nom, à la place du numéro d'agrément (illisible sur un téléphone, il reste sur la page de fin)
    s = lambda m, w: cv2.resize((np.clip(m, 0, 1) * 255).astype(np.uint8), (w, int(m.shape[0] * w / m.shape[1])), interpolation=cv2.INTER_AREA); A, B_ = s(a, 1400), s(b, 1400); cv2.imwrite(R + "/epreuves/bf_passe_travail/a07_cartes.png", np.concatenate([A, B_], 0))
