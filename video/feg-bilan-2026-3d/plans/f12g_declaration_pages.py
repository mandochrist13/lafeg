"""f12g_declaration_pages.py : pose l'impression NETTE des pages sur le papier calculé (finition de f12g). Dans la scène, chaque page porte une version très adoucie de son impression ; ici, on multiplie l'image par (impression nette / impression adoucie),
au point exact que voit chaque pixel : la lumière, l'ombre, le galbe et le grain du papier restent ceux du calcul, et le texte ne tremble pas d'une image à l'autre."""
import os, numpy as np, cv2
from f12g_declaration_commun import *
P_ = "/tmp/claude-0/s/484716051818/scratchpad/feg26/v4/papiers/"; TX_L = 1300      # largeur de travail des pages (px) : un peu plus de deux points par pixel de l'image
GAM = 2.4; ENCRE = .022                                                                       # une encre n'est jamais tout à fait noire
def lin(x): x = np.asarray(x, np.float32); return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
_T = {}


def adoucie(nom):
    """impression adoucie (4,5 mm), en lumière linéaire, 420 px de large : la même que dans la matière de la scène"""
    a = lin(cv2.imread(P_ + nom + ".png", cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255); a = cv2.resize(a, (420, 594), interpolation=cv2.INTER_AREA); return cv2.GaussianBlur(a, (0, 0), 9., borderType=cv2.BORDER_REPLICATE)


def rapport_net(nom):
    """impression nette / impression adoucie"""
    if nom not in _T:
        a = cv2.imread(P_ + nom + ".png", cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255; a = lin(np.clip(cv2.resize(a, (TX_L, int(round(TX_L * HA / WA))), interpolation=cv2.INTER_AREA), 0, 1)); d = cv2.resize(adoucie(nom), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC); _T[nom] = ((ENCRE + (1 - ENCRE) * a) / np.maximum(d, .01)) ** (1 / GAM)      # réduite comme l'oeil la voit (et non en lumière) : les traits fins restent noirs
    return _T[nom]


def rayons(cam, X, Y, w, h):
    """pixels (colonne, ligne, au format w x h) → origine et directions des rayons"""
    M = np.asarray(cam["matrix"], np.float64); d = np.stack([((X + .5) / w - .5 + cam["shift"][0]) / cam["fx"], (-((Y + .5) - h / 2) / w + cam["shift"][1]) / cam["fx"], -np.ones_like(X)], -1) @ M[:3, :3].T; return M[:3, 3], d


def lieu(cam, pose, haut, w, h, pas=8):
    """→ carte (x, y) de la feuille, en mètres, aux noeuds d'une grille d'un point tous les « pas » pixels (débord d'un pas)"""
    X, Y = np.meshgrid(np.arange(-pas, w + 2 * pas, pas, dtype=np.float64), np.arange(-pas, h + 2 * pas, pas, dtype=np.float64)); o, d = rayons(cam, X, Y, w, h); o = o - np.array([OX, OY, TABLE_Z]); x0, y0, a = pose[:3]; k = pose[3] if len(pose) > 3 else 1.; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); z = np.zeros_like(X)
    for _ in range(6): t = (z - o[2]) / d[..., 2]; px, py = o[0] + t * d[..., 0] - x0, o[1] + t * d[..., 1] - y0; x, y = c * px + s * py, -s * px + c * py; z = haut(np.clip(x, -WA / 2, WA / 2), np.clip(y, -HA / 2, HA / 2)) * k
    return np.stack([x, y], -1).astype(np.float32), pas


def pose_page(G, cam, pose, haut, nom, w, h, S=2, cache=None, flou=None):
    """multiplie G (h, w, 3) par l'impression nette de la page ; cache : ce qui passe devant (0..1, w x h) ; flou : fonction de la ligne → écart-type en pixels. → part de la page visible"""
    T = rapport_net(nom); th, tw = T.shape[:2]; m, pas = lieu(cam, pose, haut, w, h); W, H = w * S, h * S; k = 1. / (pas * S); A = np.float32([[1. / k, 0, 0], [0, 1. / k, 0]])
    gx, gy = np.meshgrid((np.arange(W, dtype=np.float32) + .5) / S - .5, (np.arange(H, dtype=np.float32) + .5) / S - .5); q = cv2.remap(m, gx / pas + 1., gy / pas + 1., cv2.INTER_CUBIC); u, v = q[..., 0] / WA + .5, .5 - q[..., 1] / HA
    ys, xs = np.nonzero((u > -.02) & (u < 1.02) & (v > -.02) & (v < 1.02))
    if not len(ys): return np.zeros((h, w), np.float32)
    y0, y1, x0, x1 = ys.min() // S, ys.max() // S + 1, xs.min() // S, xs.max() // S + 1; sl = np.s_[y0 * S:y1 * S, x0 * S:x1 * S]; u, v = u[sl], v[sl]; r = cv2.remap(T, u * tw - .5, v * th - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); e = lambda q, n: np.clip(np.minimum(q, 1 - q) * n + .5, 0, 1); al = e(u, tw / 2.) * e(v, th / 2.); sz = (x1 - x0, y1 - y0)
    al = al.astype(np.float32); r = cv2.resize(r * al[..., None], sz, interpolation=cv2.INTER_AREA); al = cv2.resize(al, sz, interpolation=cv2.INTER_AREA); return (y0, y1, x0, x1), np.maximum(r / np.maximum(al, 1e-3)[..., None], 0) ** GAM * al[..., None], al


def nappe(cam, f, w, h, flou=None, bouge=.5):
    """→ facteur (h, w, 3) à appliquer à l'image calculée. bouge : ouverture de l'obturateur (en images), la même que dans la scène"""
    G = np.ones((h, w, 3), np.float32); b = pose_page(None, cam, RAPPORT, hg, "rapport_gef", w, h); devant = np.zeros((h, w), np.float32)
    # ---- ce que cache le rapport : son dessus et ses tranches, vus de la caméra
    from finish import cam_rays      # noqa : même module que la finition
    P = []; c, s = math.cos(math.radians(RAPPORT[2])), math.sin(math.radians(RAPPORT[2]))
    for x, y in ((-WA / 2, -HA / 2), (WA / 2, -HA / 2), (WA / 2, HA / 2), (-WA / 2, HA / 2)):
        for z in (0., float(hg(np.float64(x), np.float64(y)))): P.append((RAPPORT[0] + c * x - s * y + OX, RAPPORT[1] + s * x + c * y + OY, z + TABLE_Z))
    from ecrans import vers_image
    q, _ = vers_image(cam, np.array(P), h, w); hu = cv2.convexHull(q.astype(np.float32))[:, 0]; k = 8; cv2.fillConvexPoly(devant, np.round((hu + 0.) * k).astype(np.int32), 1., cv2.LINE_AA, 3); devant = np.clip(devant, 0, 1)
    # ---- la Déclaration, moyennée sur la durée de pose quand elle glisse
    v = (part(f + .5 * bouge) - part(f - .5 * bouge)) * WA / .68 * w; n = int(min(33, math.ceil(v / 1.1))); I = [f] if n < 2 else [f + bouge * ((i + .5) / n - .5) for i in range(n)]; som = np.zeros((h, w, 3), np.float32); sa = np.zeros((h, w), np.float32)
    for t in I:
        q = pose_page(None, cam, decl(t), h1, "declaration_p1", w, h, 2 if len(I) == 1 else 1)
        if isinstance(q, tuple): (y0, y1, x0, x1), r, al = q; som[y0:y1, x0:x1] += r / len(I); sa[y0:y1, x0:x1] += al / len(I)
    vis = (1 - devant)[..., None]; G = 1 + vis * (som - sa[..., None])
    if isinstance(b, tuple): (y0, y1, x0, x1), r, al = b; G[y0:y1, x0:x1] = G[y0:y1, x0:x1] * (1 - al[..., None]) + r
    if flou is not None:      # le bas de l'image est un peu plus près que le point : les lettres s'y adoucissent avec le reste
        F = [G] + [cv2.GaussianBlur(G, (0, 0), s_) for s_ in (.7, 1.4, 2.4)]; N = np.array([0., .7, 1.4, 2.4]); s_ = np.clip(flou, 0, 2.39); out = np.zeros_like(G)
        for i in range(4): p = np.clip(1 - np.abs(np.interp(s_, N, np.arange(4)) - i), 0, 1).astype(np.float32); out += F[i] * (p[..., None] if p.ndim == 2 else p[:, None, None])
        G = out
    return G


def prepare():
    """écrit les impressions adoucies que porte la matière de la scène (PNG 16 bits) : à lancer une fois → feg26/v4/papiers/doux_*.png"""
    for n in ("rapport_gef", "declaration_p1"): a = adoucie(n); s = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055); cv2.imwrite(P_ + "doux_" + n + ".png", (np.clip(s, 0, 1)[:, :, ::-1] * 65535 + .5).astype(np.uint16))
if __name__ == "__main__": prepare()
