"""f09_ardoises.py (Python ordinaire : venv/bin/python -I plans/f09_ardoises.py) : dessins à la craie de l'ardoise de l'atelier (plans f09, f10, f11)
→ ../feg26/ardoises/<nom>.png, 2400 x 1680, blanc = craie. Mots exacts : « Guide numérique », « CVthèque », « Salles » (FINAL.md, textes à l'écran 9, 10, 11)."""
import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(ICI, "../../feg26/polices/Caveat.ttf"); O = os.path.join(ICI, "../../feg26/ardoises/"); W, H = 2400, 1680


def bruit(h, w, pas, g, n=3):
    """bruit doux à plusieurs échelles, 0..1"""
    a = np.zeros((h, w), np.float32); p = 1.
    for k in range(n): q = max(1, int(pas / 2 ** k)); b = g.random((h // q + 3, w // q + 3)).astype(np.float32); a += p * cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC); p *= .55
    a -= a.min(); return a / a.max()


def ecrire(lignes, corps, y0, inter, penche, graine, trait=9, cx=.5):
    g = np.random.default_rng(graine); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, corps)
    for i, t in enumerate(lignes): l = d.textlength(t, font=f); d.text((W * cx - l / 2 + g.uniform(-12, 12), y0 + i * inter), t, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255; a = cv2.GaussianBlur(a, (0, 0), 3); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (trait * 2 + 1, trait * 2 + 1)); a = cv2.dilate(a, k); M = cv2.getRotationMatrix2D((W / 2, H / 2), penche, 1); a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC)
    dx, dy = [(bruit(H, W, 260, g, 3) - .5) * 26 for _ in range(2)]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); return np.clip(cv2.remap(a, X + dx, Y + dy, cv2.INTER_LINEAR), 0, 1)      # main qui tremble un peu


def craie(a, graine):
    """le trait devient de la craie : grain de l'ardoise, bords mangés, pression inégale, poussière tombée dessous"""
    g = np.random.default_rng(graine); fin = g.random((H, W)).astype(np.float32); fin = cv2.GaussianBlur(fin, (0, 0), 2.1); fin = (fin - fin.min()) / (fin.max() - fin.min()); gros = bruit(H, W, 26, g, 3); pr = bruit(H, W, 420, g, 2); b = cv2.GaussianBlur(a, (0, 0), 7); seuil = .60 - .30 * b - .22 * (pr - .5)
    t = np.clip(((fin * .62 + gros * .38) - seuil + .13) / .16, 0, 1) * np.clip(b * 1.7, 0, 1); poudre = cv2.GaussianBlur(a, (0, 0), 34) * .10 * gros; ch = cv2.GaussianBlur(np.roll(a, 46, 0), (0, 0), sigmaX=16, sigmaY=44) * (fin > .70) * .20; return np.clip(t * (.74 + .26 * pr) + poudre + ch, 0, 1)


def chiffon(graine, force=.16):
    """traces d'un chiffon : grands arcs, craie d'avant à moitié effacée (illisible)"""
    g = np.random.default_rng(graine); a = np.zeros((H, W), np.float32)
    for k in range(9):
        q = np.zeros((H, W), np.float32); c = (int(g.uniform(-.2, 1.2) * W), int(g.uniform(1.1, 1.9) * H)); r = int(g.uniform(.7, 1.6) * H); e = int(g.uniform(120, 330)); cv2.ellipse(q, c, (r, int(r * .72)), g.uniform(-15, 15), 190, 350, 1., e); n = bruit(H, W, 90, g, 3); a += cv2.GaussianBlur(q, (0, 0), 26) * (.35 + .65 * n) * g.uniform(.3, 1.)
    st = cv2.GaussianBlur(g.random((H, W)).astype(np.float32), (0, 0), sigmaX=44, sigmaY=1.4); st = (st - st.min()) / (st.max() - st.min()); a = a / a.max(); return a * (.55 + .9 * (st - .4)).clip(0, 1.4) * force


def ardoise(nom, lignes, corps, y0, inter, penche, graine, souligne=None):
    a = ecrire(lignes, corps, y0, inter, penche, graine)
    if souligne: x0, x1, y = souligne; q = np.zeros((H, W), np.uint8); P = np.array([(x0 + (x1 - x0) * t, y + 26 * np.sin(2.2 * t + graine) - 20 * t) for t in np.linspace(0, 1, 40)], np.int32); cv2.polylines(q, [P], False, 255, 26, cv2.LINE_AA); a = np.maximum(a, cv2.GaussianBlur(q.astype(np.float32) / 255, (0, 0), 3))
    r = np.clip(craie(a, graine) + chiffon(graine + 50), 0, 1); cv2.imwrite(O + nom + ".png", (r * 255).astype(np.uint8)); return r


if __name__ == "__main__":
    A = ardoise("guide", ["Guide", "numérique"], 610, 130, 600, 2.2, 3); B = ardoise("cvtheque", ["CVthèque"], 640, 380, 0, 1.6, 4, (380, 2020, 1310)); C = ardoise("salles", ["Salles"], 930, 180, 0, 2.4, 5, (560, 1840, 1370))
    cv2.imwrite("/tmp/claude-0/s/484716051818/scratchpad/feg26/_lotC/v_ard.jpg", cv2.resize((np.concatenate([A, B, C], 1) * 235 + 14).astype(np.uint8), None, fx=.26, fy=.26, interpolation=cv2.INTER_AREA))
