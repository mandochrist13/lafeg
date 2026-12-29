import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
from f09_ecran import *
from ecrans import vers_image
GRAIN = .012; W, H, B = 1500, 3227, 240; T_ = encre(gras(lire_page(FILM + "textes.png")), 1.8); F_ = encre(gras(lire_page(FILM + "fin.png")), 1.8); Y1 = 7690.; D1, D2 = 31., 86.                       # D1, D2 : les deux gestes du pouce (la liste file ; la page de la banque entre). Y1 : la liste s'arrête sur « La Loi de Finances 2026 »
AMPOULE, GLOBE, ECLAT, PENTE = (2.12, .10, 1.75), .0146, np.float32([2592, 1703, 977]), .33      # l'ampoule du fond : place (m, monde), demi-largeur de son globe (m), lumière moyenne relevée sur les 31 images calculées
def mur_net(E, cam, long=15., ecart=8., tol=.015):
    """images sautées : sur le mur lisse, juste à droite du téléphone, la recomposition laissait un trait sombre vertical (42 à 62) ou un fin arc orange près du copeau (48, 52, 56), une image sur quatre. Ils viennent des bords des images voisines, pas du calcul 3D. Fermeture puis ouverture (15 px, quatre directions) : seuls les traits plus fins que cela partent, le dégradé du mur reste intact. Le téléphone et les copeaux ne sont pas touchés."""
    im, P = E["rgb"], E["pos"]; h, w = im.shape[:2]; e = w / 1600.; D = np.linalg.norm(P - np.asarray(cam["matrix"], np.float32)[:3, 3], axis=-1); q = cv2.morphologyEx(((D < 1.6) & (np.abs(P).sum(-1) > 0)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); _, q, k, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))); pres = (k[:, 4] > 1500 * e * e)[q] & (q > 0)
    X, Y = np.arange(w)[None], np.arange(h); c = int(.70 * w); b = c + np.argmin(pres[:, c:], 1); y = np.nonzero(pres[:, c] & (b > c) & (b < w - 60 * e))[0]; b = b[y]
    if len(y) < 60 * e: return E
    a = np.polyfit(y, b, 1)                                                     # le bord droit du téléphone : une droite
    for _ in range(4):
        r = b - np.polyval(a, y); g = np.abs(r - np.median(r)) < 3 * e
        if g.sum() < 40 * e: return E
        a = np.polyfit(y[g], b[g], 1)
    bord = np.polyval(a, Y); dx = X - bord[:, None]; autre = cv2.dilate((pres & (dx > 4 * e)).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(ecart * e) + 1,) * 2)) > 0; z = (~pres & (dx > 5 * e) & ~autre & (Y[:, None] >= y.min())) * np.clip((90 * e - dx) / (15 * e), 0, 1); x0, x1 = max(0, int(bord.min()) - 20), min(w, int(bord.max() + 130 * e)); n = 2 * int(long * e / 2) + 1
    q, z = im[:, x0:x1], z[:, x0:x1].astype(np.float32); i = np.clip(np.ceil(bord + 5 * e).astype(int) - x0, 0, x1 - x0 - 1); t = cv2.copyMakeBorder(np.where((dx[:, x0:x1] < 5 * e)[..., None], q[Y, i][:, None], q).astype(np.float32), n, n, n, n, cv2.BORDER_REPLICATE); u = np.eye(int(n * .71) | 1, dtype=np.uint8); K = [np.ones((1, n), np.uint8), np.ones((n, 1), np.uint8), u, u[::-1].copy()]      # le mur est prolongé sous le téléphone et hors du cadre
    for op, mieux in ((cv2.MORPH_CLOSE, np.maximum), (cv2.MORPH_OPEN, np.minimum)): F = mieux.reduce([cv2.morphologyEx(t, op, k) for k in K]); p = np.clip((np.abs(F.sum(-1) / np.maximum(t.sum(-1), 1e-5) - 1) - tol) / .02, 0, 1); p = cv2.GaussianBlur(cv2.dilate(p.astype(np.float32), np.ones((3, 3))), (0, 0), .8)[..., None]; t = t + (cv2.GaussianBlur(F, (0, 0), 2.) - t) * p
    im = im.copy(); im[:, x0:x1] = q + (t[n:-n, n:-n] - q) * (cv2.GaussianBlur(z, (0, 0), 1.) * (z > 0))[..., None]; return dict(E, rgb=im)


def recompose(E, voisines, f, lit=None):
    """images sautées : bords francs autour du téléphone et des copeaux (liseres, dans f09_ecran.py), puis le mur débarrassé des traits laissés par les images voisines"""
    return mur_net(liseres(E, voisines, f, lit), voisines[2])


def cadre_doux(T, x0=127., x1=1372., y0=1837., y1=2032., r=27., ep=12., fondu=3., coul=(6, 58, 30)):
    """le cadre de « Plus récents » : son trait de 5 lignes fait moins d'un pixel du film ; un peu penché, il noircissait et pâlissait par segments d'une image à l'autre. Même cadre, même couleur, même force en moyenne (0,34 mesuré contre 0,33) ; le trait est plus large, à bord fondu : il varie quatre fois moins le long du cadre et d'une image à l'autre"""
    a, b = int(y0) - 24, int(y1) + 25; y, x = np.mgrid[a:b, 0:T.shape[1]].astype(np.float32); u, v = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2 + r; q = np.abs(np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0) - r); m = cv2.GaussianBlur((q < ep / 2).astype(np.float32), (0, 0), fondu)[..., None]; T[a:b] = np.where(q[..., None] < 7, 1., T[a:b]) * (1 - m) + lin(np.array(coul, np.float32) / 255) * m; return T


T_ = cadre_doux(T_); F_ = np.concatenate([F_[31:], np.repeat(F_[-1:], 31, 0)])                             # la page de la banque, remontée de 31 lignes (15 px du film) : « des PME » ne dépasse plus, coupé, en haut du cadre


def ampoule_ronde(E, cam, f, d, bande=5., n=240):
    """l'ampoule floue du fond, redessinée avant le halo. Calculée à 12 échantillons, sa tache changeait de forme toutes les quatre images (triangle, polygone, bas aplati). On efface l'ancienne en prolongeant le fond relevé sur son pourtour (solution lisse de Poisson dans le cercle), puis on ajoute un disque : place projetée d'après la caméra, rayon du flou de mise au point (point.json), bord adouci par la taille du globe, même lumière en moyenne. Profil comparé à un calcul de l'ampoule seule à 600 échantillons. Ce qui passe tout près de la caméra (moins de 1,6 m) reste devant."""
    im = E["rgb"]; h, w = im.shape[:2]; e = w / 1600.; q, z = vers_image(cam, np.float64([AMPOULE]), h, w); (x, y), z = q[0], float(z[0]); l, s, N = point(d, f); R, r = .935 * l / N * 1e-3 * abs(z - s) / (z * s) * cam["fx"] * w / 2, GLOBE / z * cam["fx"] * w; Re = R + 3.7 * r + bande * e; t = int(np.ceil(Re + bande * e)) + 2; yd, y = y, y - 1.2 * r       # le culot, au-dessus du globe, brille aussi : l'effacement monte un peu plus haut que le disque
    if x < -Re or x > w + Re or y < -Re or y > h + Re: return E
    X, Y = np.meshgrid(np.arange(int(x) - t, int(x) + t + 1), np.arange(int(y) - t, int(y) + t + 1)); ro = np.hypot(X - x, Y - y).astype(np.float32); m = cv2.GaussianBlur(np.clip(R + .5 - np.hypot(X - x, Y - yd), 0, 1).astype(np.float32), (0, 0), r); k = (slice(max(0, t - int(y)), h + t - int(y)), slice(max(0, t - int(x)), w + t - int(x))); X, Y, ro, m = X[k], Y[k], ro[k], m[k]; x0, y0 = X[0, 0], Y[0, 0]; k = (slice(y0, Y[-1, 0] + 1), slice(x0, X[0, -1] + 1)); c = im[k].astype(np.float32)
    D = np.linalg.norm(E["pos"][k] - np.asarray(cam["matrix"], np.float32)[:3, 3], axis=-1); libre = 1 - cv2.GaussianBlur(cv2.dilate(((D < 1.6) & (np.abs(E["pos"][k]).sum(-1) > 0)).astype(np.float32), np.ones((3, 3))), (0, 0), .8)
    a = np.arange(n) * 2 * np.pi / n; G, K = np.zeros((n, 3)), np.zeros(n)                            # couleurs du pourtour ; ce qui sort de l'image ou passe derrière un objet proche est déduit de ses voisins
    for t in np.linspace(Re, Re + bande * e, 6): u, v = (x + t * np.cos(a) - x0).astype(np.float32)[None], (y + t * np.sin(a) - y0).astype(np.float32)[None]; g = ((u > 0) & (v > 0) & (u < c.shape[1] - 1) & (v < c.shape[0] - 1))[0] * (cv2.remap(libre, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] > .98); G += cv2.remap(c, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] * g[:, None]; K += g
    i = np.nonzero(K > 2)[0]
    if len(i) < 12: return E
    g = G[i] / K[i][:, None]; g = np.stack([np.interp(np.arange(n), np.r_[i[-1] - n, i, i[0] + n], np.r_[g[-1, j], g[:, j], g[0, j]]) for j in range(3)], 1); t = np.minimum(np.arange(n), n - np.arange(n)) * 72. / n; t = np.exp(-.5 * t * t); g = np.real(np.fft.ifft(np.fft.fft(g, axis=0) * np.fft.fft(t / t.sum())[:, None], axis=0))
    p = np.minimum(ro / Re, .985)[..., None]; q = (1 - p ** 2) / (1 - 2 * p * np.cos(np.arctan2(Y - y, X - x)[..., None] - a) + p ** 2); F = (q @ g) / q.sum(-1, keepdims=True); o = np.clip((Re + 1 - ro) / 5., 0, 1); o = (o * o * (3 - 2 * o) * libre)[..., None]
    im = im.copy(); im[k] = c * (1 - o) + (F + m[..., None] * ECLAT * (24. / R * e) ** PENTE / (R / e) ** 2 * (5. / z) ** 2) * o; return dict(E, rgb=im)


def descend(f):
    """coup de pouce à l'image D1 : départ net, longue décélération ; arrêté à D1 + 21, quand la voix dit « une loi »"""
    t = np.clip((f - D1) / 23., 0, 1); k = 4.6; return Y1 * (1 - np.exp(-k * t * (t ** .35))) / (1 - np.exp(-k))


def textes(f, obt=.5):
    p = np.empty((H, W, 3), np.float32); p[B:] = defile_bouge(T_, descend(f - obt / 2), descend(f + obt / 2), H - B); p[:B] = 1.; return p


def page(f):
    if f < D2 - 1: return textes(f)
    u = np.clip((f - D2) / 10., 0, 1); u = 1 - (1 - u) ** 3; x = int(round(W * (1 - u)))
    if x <= 0: return F_
    a = np.roll(textes(80), -int(.28 * u * W), 1) * (1 - .35 * u); p = a.copy(); p[:, x:] = F_[:, :W - x]
    if x > 4: o = np.exp(-np.arange(min(x, 160))[::-1] / 46.) * .35; p[:, x - len(o):x] *= (1 - o)[None, :, None]
    return p


def fini(E, cam, f, d):
    E = ampoule_ronde(E, cam, f, d); w = E["rgb"].shape[1]; im = ecran_net(E, cam, f, d, "tel", bougee(page, f) if D2 - 1 <= f <= D2 + 11 else page(f), .95, w, lambda x: bloom(x, .075, (3, 9, 28, 80), 30)); return to_display(vignette(im, .22), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.6")))
