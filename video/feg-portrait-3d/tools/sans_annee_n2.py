"""sans_annee_n2.py <images 16 bits de n2> <sortie> : la montre ne s'arrête plus sur une année.
De l'image 68 à la fin du plan, les quatre tambours se mettent à filer l'un après l'autre et ne se figent jamais : plus d'année lisible après « 198. ».
Retouche sur les images du film fini (les images 3D d'origine ne sont pas dans le dépôt). La fenêtre est suivie d'une image à l'autre par rapport à la dernière (113), les tambours
sont dessinés là avec les chiffres d'origine (police Gloock), filés sur le cylindre, puis éclairés avec le noir et la crème mesurés dans chaque image."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
N, X0, Y0, W, H = 113, 680, 430, 560, 220                                  # dernière image ; zone de travail autour de la fenêtre, en pixels de l'image 113
CASES = [(703, 824), (835, 954), (966, 1086), (1098, 1213)]; HAUT, BAS = 456, 623; CX = [763, 895, 1026.5, 1158]; CY, HC, RT = 539.5, 139, 266
DEPART = [73, 71, 69, 68]; VIT = [1.37, 1.61, 1.93, 2.47]; OBT = .92        # première image touchée, chiffres par image, durée d'ouverture (milliers → unités)
lire = lambda f: cv2.imread("%s/%04d.png" % (E, f), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
lin = lambda x: np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4).astype(np.float32); cod = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)

# ---------------------------------------------------------------- suivi : SIFT sur le cadran et la bague (jamais dans la fenêtre), homographie 113 → f
sift = cv2.SIFT_create(6000, contrastThreshold=.01)
def traits(f):
    g = cv2.createCLAHE(4, (12, 6)).apply((lire(f)[..., 1] * 255).astype(np.uint8)); m = np.zeros_like(g); m[145:935] = 255; return sift.detectAndCompute(g, m)
REFK, REFD = traits(N); _p = np.float32([k.pt for k in REFK]); _g = ~((_p[:, 0] > 695) & (_p[:, 0] < 1222) & (_p[:, 1] > 450) & (_p[:, 1] < 630)) & (_p[:, 0] < 1290) & (_p[:, 1] > 330); REFP, REFD = _p[_g], REFD[_g]      # sans la fenêtre, ni la trotteuse (en haut à droite)
def suivi(f):
    if f == N: return np.eye(3), 999, 0.
    k, d = traits(f); M = [a for a, b in cv2.BFMatcher().knnMatch(REFD, d, k=2) if a.distance < .75 * b.distance]; P, Q = REFP[[a.queryIdx for a in M]], np.float32([k[a.trainIdx].pt for a in M]); h, i = cv2.findHomography(P, Q, cv2.USAC_MAGSAC, 1.5, maxIters=20000, confidence=.9999); i = i.ravel() > 0
    e = np.linalg.norm(cv2.perspectiveTransform(P[None], h)[0] - Q, axis=1)[i]; return h, int(i.sum()), float(np.median(e))

# ---------------------------------------------------------------- un tambour déroulé, 0 à 9
SS = 2; PAS = 1.2 * HC; em = HC / .764; _w = 122
_im = Image.new("L", (_w * SS, round(10 * PAS * SS)), 0); _d = ImageDraw.Draw(_im); _f = ImageFont.truetype(B + "/donnees/polices/Gloock-Regular.ttf", em * SS)
for c in range(10): x0, _, x1, _ = _f.getbbox(str(c), anchor="ls"); _d.text(((_w * SS - x1 - x0) / 2, (c + .5) * PAS * SS + HC * SS / 2), str(c), font=_f, fill=255, anchor="ls")
BANDE = np.asarray(_im, np.float32).reshape(-1, _w, SS).mean(2) / 255; nb = len(BANDE)
RAY = 10 * PAS / (2 * np.pi); dy = np.arange(Y0, Y0 + H) + .5 - CY; ANG = np.arcsin(np.clip(dy / RAY, -1, 1)) * RAY / PAS      # ordonnée → chiffres le long du tambour
def file(k, f):
    """couverture (H, _w) du tambour k à l'image f, moyenne sur l'ouverture"""
    p = [1.3, 4.7, 7.1, 2.9][k] + VIT[k] * (f - DEPART[k]); s = np.zeros((H, _w), np.float32); n = 240
    for i in range(n): s += BANDE[np.floor(((ANG + p + VIT[k] * OBT * (i + .5) / n + .5) % 10) / 10 * nb).astype(int) % nb]
    return s / n

yy = np.arange(Y0, Y0 + H)[:, None] + .5; xx = np.arange(X0, X0 + W)[None] + .5; bord = lambda z, a, b, d: np.clip((z - a) / d, 0, 1) * np.clip((b - z) / d, 0, 1)
def image(f):
    im = lire(f)
    if f < min(DEPART): return f, 0, 0.
    h, n, e = SUIVI[f]; T = np.float32([[1, 0, X0], [0, 1, Y0], [0, 0, 1]]); M = h @ T; L = lin(im); z = cv2.warpPerspective(L, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP); neuf = z.copy(); lum = z @ np.float32([.2126, .7152, .0722]); creme = []
    for k, (a, b) in enumerate(CASES):
        q = (slice(HAUT + 8 - Y0, BAS - 8 - Y0), slice(a + 3 - X0, b - 3 - X0)); v = lum[q]; t = np.percentile(v, 96); creme.append(z[q][v >= t].mean(0))
    for k, (a, b) in enumerate(CASES):
        al = min(1., (f - DEPART[k] + 1) / 4)
        if al <= 0: continue
        c = creme[k] if creme[k].sum() > .8 * creme[1].sum() else .85 * creme[1]
        q = (slice(HAUT + 3 - Y0, BAS - 3 - Y0), slice(a - X0, b - X0)); D = np.percentile(z[q], 12, axis=0); D = np.minimum(D, np.median(D, 0) * 1.7); D = cv2.GaussianBlur(D[None], (0, 0), 1.6, borderType=cv2.BORDER_REPLICATE)      # noir du tambour, filé dans le sens de la rotation
        s = np.zeros((H, W), np.float32); u = round(CX[k] - _w / 2) - X0; s[:, u:u + _w] = file(k, f); s = s[:, a - X0:b - X0, None]; omb = (np.clip(1 - (np.abs(yy - CY) / 105) ** 4 * .35, 0, 1))[..., None].astype(np.float32)      # le tambour fuit vers le haut et le bas
        n_ = (D * (1 - s) + c * s) * omb; m = (bord(yy, HAUT, BAS, 3) * bord(xx[:, a - X0:b - X0], a, b, 3))[..., None].astype(np.float32) * al; neuf[:, a - X0:b - X0] += (n_ - z[:, a - X0:b - X0]) * m
    # l'image retouchée remplace l'ancienne dans la fenêtre (et non leur différence : elle laisserait le contour des anciens chiffres)
    A = np.zeros((H, W), np.float32)
    for k, (a, b) in enumerate(CASES): A[:, a - X0:b - X0] = bord(yy, HAUT, BAS, 3) * bord(xx[:, a - X0:b - X0], a, b, 3) * (f >= DEPART[k])
    A = cv2.warpPerspective(np.clip(A * 3, 0, 1), M, (im.shape[1], im.shape[0]))[..., None]; t = A; d = cv2.warpPerspective(neuf, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR); r = np.where(A > 0, cod(np.clip(L * (1 - A) + d * A, 0, 1)), im); g = np.random.default_rng(f).normal(0, .006, im.shape[:2] + (1,)).astype(np.float32); r = r + g * t      # même grain que l'image
    cv2.imwrite("%s/%04d.png" % (O, f), np.round(np.clip(r, 0, 1) * 65535).astype(np.uint16), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return f, n, e
F = list(range(min(DEPART), N + 1))
with ThreadPoolExecutor(4) as X: SUIVI = dict(zip(F, X.map(suivi, F)))
R = lambda h: cv2.perspectiveTransform(np.float32([[[700, 455], [1218, 455], [1218, 624], [700, 624]]]), h)[0].round(1).ravel().tolist()
for f in F: print(f, SUIVI[f][1:], R(SUIVI[f][0]))
with ThreadPoolExecutor(4) as X: list(X.map(image, F))
