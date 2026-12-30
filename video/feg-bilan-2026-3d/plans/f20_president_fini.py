import os, sys, json
from finish import *
from ecrans import vers_image, lin
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from f20_commun import *
from PIL import Image, ImageDraw, ImageFont
GRAIN = .010; PF = "/home/user/lafeg/public/Police Feg/Police Feg/HyundaiSans%sOffice-%s.ttf"; LOGO = "/home/user/lafeg/video/feg-portrait-kit/assets/img/feg-logo.png"
PH = cv2.imread("/home/user/lafeg/public/images/président2.png", cv2.IMREAD_COLOR)[:-15, 9:-10, ::-1].astype(np.float32) / 255      # un peu moins de marge en bas : le bout des doigts, coupé par le cadre, faisait deux taches claires
CH_ = float(os.environ.get("CHAUD", "1.08")); K = 3200; VERT = (0, 62, 40); SOLEIL = (.985, .945, .865)


def toile(): return Image.new("RGBA", (int((MX1 - MX0) * K), int((MZ1 - MZ0) * K)), (0, 0, 0, 0))
def px(x, z): return (x - MX0) * K, (MZ1 - z) * K


def texte(im, t, z, cap, graisse="Medium", col=VERT, fam="Head", inter=0.):
    """ligne centrée sur l'axe de la colonne ; cap : hauteur des capitales (m)"""
    f = ImageFont.truetype(PF % (fam, graisse), 1000); b = f.getbbox("H", anchor="ls"); s = cap * K / -b[1]; f = ImageFont.truetype(PF % (fam, graisse), int(round(1000 * s))); d = ImageDraw.Draw(im); x, y = px(LX, z); l = f.getlength(t) + inter * cap * K * (len(t) - 1); x -= l / 2
    for c in t: d.text((x, y), c, font=f, fill=col + (255,), anchor="ls"); x += f.getlength(c) + inter * cap * K
    return l / K


def couches():
    C = {}
    a = toile(); texte(a, "Alain-Claude Kouakoua", .008, .0245, "Bold"); texte(a, "président de la FEG", -.036, .0165); C["nom"] = a
    a = toile(); texte(a, "Gabon Economic Forum, 27 juin 2026", -.264, .0150, "Regular"); C["date1"] = a
    a = toile(); texte(a, "Aux entrepreneurs, 4 décembre 2026", -.232, .0150, "Regular"); C["date2"] = a
    a = toile(); L = Image.open(LOGO).convert("RGBA"); h = int(LH * K); L = L.resize((int(h * L.width / L.height), h), Image.LANCZOS); x, y = px(LX, LZ); a.alpha_composite(L, (int(x - L.width / 2), int(y - L.height / 2))); C["logo"] = a
    for n, t, z, cap, gr in FIN: a = toile(); l = texte(a, t, z, cap, gr); assert LX + l / 2 < MX1 and LX - l / 2 > MX0, (t, l); C[n] = a
    for i, (_, _, t, z, cap) in enumerate(MOTS): a = toile(); texte(a, t, z, cap); C["mot%d" % i] = a
    R = {}
    for k, v in C.items(): q = np.asarray(v, np.float32) / 255; q = q.copy(); q[..., :3] *= q[..., 3:]; R[k] = q
    return R
_C = {}


def warp(a, cam, P, H, W, S=2):
    """image prémultipliée a posée sur le quadrilatère P (coins haut gauche, haut droit, bas droit, bas gauche)"""
    q, _ = vers_image(cam, P, H, W); h, w = a.shape[:2]; r = np.linalg.norm(q[1] - q[0]) * S / w
    if r < .8: a = cv2.resize(a, (max(2, round(w * r * 1.1)), max(2, round(h * r * 1.1))), interpolation=cv2.INTER_AREA); h, w = a.shape[:2]
    src = np.float32([(-.5, -.5), (w - .5, -.5), (w - .5, h - .5), (-.5, h - .5)]); dst = np.float32([((u + .5) * S - .5, (v + .5) * S - .5) for u, v in q]); r = cv2.warpPerspective(a, cv2.getPerspectiveTransform(src, dst), (W * S, H * S), flags=cv2.INTER_LINEAR); return cv2.resize(r, (W, H), interpolation=cv2.INTER_AREA)


def monte(t, a, b=1e9, d=.6): return float(np.clip((t - a) / d, 0, 1) * np.clip((b - t) / .45, 0, 1))
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def aube(im, f):
    """version 4 : on vient de la nuit des vœux (f21_voeux). Le jour se lève sur le portrait en AUBE images : gain en lumière linéaire, un peu chaud au début ; ce qui est au soleil s'éclaire d'abord, l'ombre ensuite. Pas de fondu : les lettres de 2027 passeraient sur le visage"""
    if f >= AUBE: return im
    l = lin(np.clip(im, 0, 1)); y = cv2.GaussianBlur(l.mean(-1), (0, 0), im.shape[1] / 300.); u = np.clip((f - 1) / (AUBE - 1.) + .22 * (np.clip(y / .45, 0, 1) - 1) * (1 - (f - 1) / (AUBE - 1.)), 0, 1)[..., None]
    return srgb(l * 10 ** (-1.55 * (1 - u) ** 1.5) * (1 - (1 - np.float32([1.04, .84, .60])) * (1 - u) ** 1.2))


def fini(E, cam, f, d):
    if not _C: _C.update(couches())
    rgb = E["rgb"].copy(); H, W = rgb.shape[:2]; t = (f - 1) / 24.
    # l'ombre du mur était d'un gris de pierre tombale : elle prend la couleur chaude du mur au soleil (relecture du 29 décembre)
    l_ = cv2.GaussianBlur(rgb.mean(-1), (0, 0), W / 900.); w_ = np.clip((.44 - l_) / .24, 0, 1); w_ = (w_ * w_ * (3 - 2 * w_))[..., None]; cha = rgb * (1 + w_ * (np.float32([CH_ * 1.22, CH_, CH_ * .80]) - 1))
    im = to_display(vignette(bloom(cha, .035, (3, 9, 28, 80), 30), .16), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.45")))
    # ---- le vrai tirage : ses couleurs d'origine, la lumière du décor en facteur
    P = np.array([(PX - FL / 2, YP, PZ + FH / 2), (PX + FL / 2, YP, PZ + FH / 2), (PX + FL / 2, YP, PZ - FH / 2), (PX - FL / 2, YP, PZ - FH / 2)]); a = np.dstack([PH, np.ones(PH.shape[:2], np.float32)]); r = warp(a, cam, P, H, W); m = np.clip(r[..., 3:], 0, 1)
    lum = cv2.GaussianBlur(rgb.mean(-1), (0, 0), 1.2); ref = np.percentile(lum[m[..., 0] > .99], 85); k = np.clip(lum / ref, .25, 1.04); bo = cv2.GaussianBlur((m[..., 0] < .5).astype(np.float32), (0, 0), W / 260.); bo = np.clip(bo * 2.2, 0, 1); k = (k * bo + (1 - bo))[..., None]      # le bord seul prend l'ombre du cadre : rien sur le visage
    ph = srgb(lin(np.clip(r[..., :3] / np.maximum(m, 1e-3), 0, 1)) * k); im = im * (1 - m) + ph * m
    # ---- le nom et la date : écrits par le soleil, comme les points ; puis le logo et l'adresse, imprimés sur le mur au soleil
    M = np.array([(MX0, -.0003, MZ1), (MX1, -.0003, MZ1), (MX1, -.0003, MZ0), (MX0, -.0003, MZ0)]); g = np.clip(lum / .62, .55, 1.05)[..., None] ** .4545
    for n, al in (("nom", monte(t, *T["nom"])), ("date1", monte(t, *T["date1"])), ("date2", monte(t, *T["date2"]))) + tuple(("mot%d" % i, monte(t, q[0], q[1], .35)) for i, q in enumerate(MOTS)):
        if al <= 0: continue
        r = cv2.GaussianBlur(warp(_C[n], cam, M, H, W)[..., 3], (0, 0), W / 2400.)[..., None]; im = im * (1 - r * al) + np.float32(SOLEIL) * np.clip(im / np.maximum(cv2.GaussianBlur(im, (0, 0), W / 60.), .05), .9, 1.08) * r * al
    for n, al in [("logo", monte(t, T["logo"], d=.8))] + [(q[0], monte(t, T[q[0]], d=.6)) for q in FIN]:
        if al <= 0: continue
        r = warp(_C[n], cam, M, H, W); im = im * (1 - r[..., 3:] * al) + r[..., :3] * g * al
    return np.clip(aube(im, f), 0, 1)
