"""Finition du plan n1 : la lumière du soleil (passe <dossier>/soleil/) est posée sur la passe du ciel par une limite d'ombre calculée dans le décor, puis air, optique, étalonnage de p1."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import n1_commun as G, reproj as RP
GRAIN = .009; LUM = np.array([.2126, .7152, .0722], np.float32); f32 = np.float32
P_ = lambda n, v: float(os.environ.get(n, v))
doux = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


# ================================================================ la marche du soleil
def ombre(P):
    """point P du décor → (u, v) : l'endroit de la muraille où passe le même rayon de soleil"""
    S = G.SOLEIL.astype(f32); t = (G.YW - P[..., 1]) / S[1]; return P[..., 0] + S[0] * t, P[..., 2] + S[2] * t


# hauteur de la limite d'ombre sur la muraille : elle descend sur COLAS GABON (0,30 → 0,95 s), attend entre les deux lignes, découvre GROUPE BOUYGUES (3,05 → 3,45 s), puis s'arrête sous la pierre
im = lambda s_: 1 + 24 * s_
NIVEAU = [(1, 9.42), (im(.30), 8.74), (im(.95), 7.875), (im(1.4), 7.835), (im(2.95), 7.800), (im(3.45), 7.30), (im(3.75), 6.50), (im(3.95), 6.20)]
MARCHES = np.array([(-9, .02), (-6.9, -.05), (-5.1, .035), (-3.55, -.035), (-2.35, .045), (-.55, -.02), (.65, .04), (2.45, -.045), (3.6, .025), (5.3, -.05), (6.8, .04), (8.6, -.02), (11, .03)], f32)
def marches(u):
    """profil des créneaux usés, hors champ, qui portent cette ombre : des marches basses, un peu floues"""
    h = np.full(u.shape, MARCHES[0, 1], f32)
    for k in range(1, len(MARCHES)): h = h + (MARCHES[k, 1] - MARCHES[k - 1, 1]) * doux((u - MARCHES[k, 0]) / .09 + .5)
    return h + .012 * np.sin(u * 2.3 + .4)


def masque(P, f):
    """part du soleil (0..1) reçue au point P à l'image f (muraille, pierre gravée, contreforts, sol)"""
    u, v = ombre(np.asarray(P, f32)); return doux((v - G.pchip(NIVEAU, f) - marches(u - .010 * (f - 40))) / .085 + .5)


def fond_de_porte(P, f):
    """dans l'ébrasement, il n'arrive que la lumière renvoyée par le piédroit droit : douce, elle suit la limite d'ombre sans la dessiner"""
    return doux((P[..., 2] - G.pchip(NIVEAU, f)) / 2.4 + .75) * doux((G.ZA + .25 - G.pchip(NIVEAU, f)) / .7)


# la lame : le dernier trait de soleil, sur le joint des deux vantaux ; sa pointe descend du sommet de l'arche au seuil (3,40 → 3,90 s)
POINTE = [(im(3.36), 7.35), (im(3.55), 5.6), (im(3.78), 1.6), (im(3.90), .15)]
def lame(P, f, px=.013):
    x, z = P[..., 0] + .006, P[..., 2]; b = G.pchip(POINTE, f)
    if f < POINTE[0][0]: return np.zeros(x.shape, f32)
    l = .026 + .020 * np.clip((z - b) / 3.5, 0, 1); return (doux((l - np.abs(x)) / (2 * px) + .5) * doux((z - b) / .30)).astype(f32)


def passe_soleil(E, cam, f, d):
    return read_exr("%s/soleil/%04d.exr" % (d, f))["rgb"]


# ================================================================ finition
def fini(E, cam, f, d):
    ciel, soleil, P = E["rgb"], passe_soleil(E, cam, f, d), E["pos"]; vue = os.environ.get("VUE", "")
    m = np.ones(P.shape[:2], f32) if vue == "plein" else masque(P, f); dedans = doux((P[..., 1] - G.YW - .16) / .12); m = m * (1 - dedans) + fond_de_porte(P, f) * dedans if vue != "plein" else m; r = ciel * P_("KC", 1) + soleil * m[..., None] * P_("KS", 1)
    if vue == "ciel": r = ciel
    if "cams" in E: r = RP.motion_blur(r, P, *E["cams"])
    r = bloom(r, .08); r = aberration(vignette(r, .24), .5); t = np.clip((np.log2(r @ LUM + 1e-4) - np.log2(.18)) / 3 + .5, 0, 1)[..., None]
    r = r * ((1 - t) * np.array([.90, 1., 1.14], f32) + t * np.array([1.10, 1., .86], f32)); im = to_display(r, "AgX - High Contrast", exposure=P_("EXPO", .70)); g = (im @ LUM)[..., None]; return (g + (im - g) * 1.12).clip(0, 1)
