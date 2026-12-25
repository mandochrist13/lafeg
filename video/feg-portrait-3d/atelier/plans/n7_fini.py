"""Finition du plan 7 « Derrière eux » : assemble les deux couches (ciel couvert, soleil), fait passer le bord du nuage au sol pendant « derrière eux », adapte l'exposition,
léger flou du zoom, halo, étalonnage (ombres bleutées, latérite dorée). Le film se tire des vues fixes par n7_film.py, qui appelle assembler() ; fini() sert aux épreuves (tools/fini.py)."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; import n7_commun as K
GRAIN = .011; LUM = np.array([.2126, .7152, .0722], np.float32); E_ = lambda n, v: float(os.environ.get(n, v)); COT = math.cos(K.EL) / math.sin(K.EL)
sstep = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
_n = np.random.default_rng(9).random((64, 64)).astype(np.float32); _n = cv2.copyMakeBorder(_n, 2, 2, 2, 2, cv2.BORDER_WRAP)
def bruit(X, Y, m, dec=0.):
    """bruit doux 0..1 ; m : taille des taches en mètres"""
    return cv2.remap(_n, ((X / m + dec) % 64).astype(np.float32) + 1.5, ((Y / m + dec * 1.7) % 64).astype(np.float32) + 1.5, cv2.INTER_CUBIC)


def sol(cadre, h, w):
    """point du sol (x, y) vu par chaque pixel d'un cadre (x, y, largeur, rotation)"""
    cx, cy, W, r = cadre; X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + .5) / w - .5, (h / 2 - np.arange(h, dtype=np.float32) - .5) / w); X, Y = X * W, Y * W; c, s = math.cos(r), math.sin(r); return cx + X * c - Y * s, cy + X * s + Y * c


def masque(X, Y, Z, f):
    """part du soleil qui atteint le point à l'image f : bord du nuage qui file de gauche à droite, un peu en biais, irrégulier"""
    Y = Y + Z * COT                                                                                       # le rayon qui passe par ce point est suivi jusqu'au sol : l'ombre d'une tête s'éclaire avec son ombre
    b = K.bord(f); u = (b + .30 * Y - X) / K.PENOMBRE; v = X - .55 * b; n = .62 * bruit(v, Y, 5.2, 3.1) + .38 * bruit(v, Y, 2.1, 7.7) - .5; amp = 1.9 * np.exp(-((u + .9) / 2.0) ** 2); return sstep(u + amp * n + .5).astype(np.float32)


def voile(X, Y, t):
    """un reste de nuage léger glisse encore devant le soleil : la lumière respire, l'image tenue n'est jamais une photo fixe"""
    a = .20 * float(sstep((t - 3.2) / .8)); return 1 - a * sstep(bruit(X - 1.9 * t, Y - .5 * t, 7.5, 21.) * 1.5 - .45).astype(np.float32)


def expo(f):
    """le diaphragme : ouvert sous les nuages, il se referme un peu après le passage du soleil"""
    t = (f - 1) / K.IPS; return E_("EXPO0", 1.62) + (E_("EXPO1", .90) - E_("EXPO0", 1.62)) * float(sstep((t - 2.64) / E_("FERME", 1.7)))


def soir(f):
    """les vingt dernières images : la lumière baisse et se réchauffe, les bords s'assombrissent ; le plan suivant est une maquette sous une lampe"""
    return float(sstep((f - 133) / 19.)) * E_("SOIR", 1.)


def flou_zoom(r, f):
    """flou du zoom : chaque point file vers le centre du cadre ; nul à l'image 1 (la foule doit être nette), court ensuite"""
    t = (f - 1) / K.IPS; a = math.log(K.largeur(max(1, f - .5)) / K.largeur(f + .5)) * .30 * float(sstep((t - .3) / 1.4)); h, w = r.shape[:2]
    if a * w / 2 < .6: return r
    n = 7; o = np.zeros_like(r)
    for i in range(n): s = 1 + a * (i / (n - 1) - .5); o += cv2.warpAffine(r, np.float32([[s, 0, (1 - s) * w / 2], [0, s, (1 - s) * h / 2]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o / n


def assembler(ciel, soleil, X, Y, Z, f, flou=True):
    """couches linéaires (ciel couvert ; soleil seul ou None) et position au sol de chaque pixel → image d'affichage à l'instant f"""
    t = (f - 1) / K.IPS; s = float(sstep((t - K.T_SOLEIL) / (K.T_PLEIN - K.T_SOLEIL)))
    v = bruit(X, Y, 34., 5.3) * .6 + bruit(X, Y, 13., 11.) * .4 - .5; r = ciel * (E_("KC", 1.) * (1 + (E_("KCS", 1.45) - 1) * s) * (1 + .26 * v))[..., None]                                      # nuages : la lumière plate n'est jamais tout à fait égale
    if soleil is not None: r = r + soleil * (E_("KS", 1.) * masque(X, Y, Z, f) * voile(X, Y, t))[..., None]
    if flou: r = flou_zoom(r, f)
    k = .034 * (1 - .5 * s); r = r * (1 - k) + k * (np.array([.30, .34, .40], np.float32) * (1 - s) + np.array([1.0, .72, .46], np.float32) * s)                             # air : voile gris sous les nuages, poussière dorée ensuite
    so_ = soir(f); r = bloom(r, .04); r = aberration(vignette(r, .30 + .24 * so_), .3); r = r * (np.array([1.05, 1., .88], np.float32) ** so_) * (1 - .22 * so_)
    # FROID, KCS : ombres à peine bleutées et claires, on doit y voir la terre
    y = np.maximum(r @ LUM, 1e-4) * 2 ** expo(f); q = np.clip((np.log2(y) - np.log2(.18)) / 3.0 + .5, 0, 1)[..., None]; froid, chaud = np.array([.60, .97, 1.80], np.float32) ** E_("FROID", .45), np.array([1.07, 1., .85], np.float32); neutre = np.array([.97, 1., 1.05], np.float32)
    g = (1 - q) * froid + q * chaud; r = r * (neutre * (1 - s) + g * s)
    im = to_display(r, "AgX - Medium High Contrast", exposure=expo(f)); g = (im @ LUM)[..., None]; return (g + (im - g) * (1.32 * (1 - s) + E_("SAT", 1.02) * s)).clip(0, 1)


def fini(E, cam, f, d):
    """épreuve d'une image calculée telle quelle ; une vue fixe (201…) est montrée à l'instant où le film l'atteint, la dernière en plein soleil"""
    h, w = E["rgb"].shape[:2]; X, Y = sol(K.camera(f), h, w); p = d + "/couches/%04d.exr" % f; so = read_exr(p)["rgb"] if os.path.exists(p) else None; q = f if f < 200 else f - K.VIVES if f >= K.VIVES else {0: 1, 1: 25, 2: 40, 3: 53, 4: 64, 5: 74, 6: 120}[f - 201]
    return assembler(E["rgb"], so, X, Y, E["pos"][..., 2].clip(-.2, 20), q, flou=False)
