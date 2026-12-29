import os, math
from finish import *
from ecrans import *
GRAIN = .013; BOUGE = True; BOUGE_OPT = dict(bas=1.5, haut=4.5); page = lire_page("/tmp/claude-0/s/484716051818/scratchpad/feg26/ecrans/membre_film.png", 0, 3120)
L1 = np.array([-.004, .44, .597])                                        # la lampe du téléphone, une fois posé
def fils(m, c, n=120, s0=.10):
    """rayons entre la lampe (c, en fraction de l'image) et chaque point éclairé du mur : la tache se resserre vers la lampe, un peu plus dense près d'elle"""
    H, W = m.shape[:2]; q = 3; a = cv2.resize(m, (W // q, H // q), interpolation=cv2.INTER_AREA).astype(np.float32); h, w = a.shape[:2]; cx, cy = c[0] * w, c[1] * h; acc = np.zeros_like(a)
    for i in range(n): s = 1 - (1 - s0) * (i + .5) / n; acc += cv2.warpAffine(a, np.float32([[s, 0, cx - cx * s], [0, s, cy - cy * s]]), (w, h), flags=cv2.INTER_LINEAR) * (1 / s) ** .35
    return cv2.resize(cv2.GaussianBlur(acc / n, (0, 0), .8), (W, H), interpolation=cv2.INTER_LINEAR)


def nuit(im, f):
    """raccord avec f14_lampe, qui finit au clair de lune : même atelier, même nuit. Au début du plan, les ombres (mur, planches) tirent un peu vers ce bleu ; elles reviennent au neutre une fois la lampe allumée (images 14 à 76), avant que les points ne se multiplient. Seule la clarté de la nuit est teintée, pas la lumière de la lampe : la tache garde sa couleur, bord compris ; à partir de l'image 76, rien ne change"""
    k = 1 - LISSE((f - 14) / 62.)
    if k <= 0: return im
    Y = im @ np.float32([.2126, .7152, .0722]); w = (.018 / np.maximum(Y, .018))[..., None]; return im * (1 + k * w * (np.float32([.70, 1., 1.45]) - 1))      # w : part de la nuit dans la lumière du point (le mur seul ne dépasse guère .018) ; celle de la lampe n'est pas teintée


def fini(E, cam, f, d):
    im = E["rgb"].copy(); H, W = im.shape[:2]; pos = E["pos"]; pos = _derriere(pos, cam)
    if f > 232: im = pose_ecran(E, cam, f, d, "tel", page, .45)
    mur = (pos[..., 1] > 2.25).astype(np.float32); m = np.clip((im.max(-1) - .16) / .3, 0, 1)[..., None] * im * mur[..., None]; q, z = vers_image(cam, L1[None], H, W); c = ((q[0, 0] + .5) / W, (q[0, 1] + .5) / H)      # l'air un peu poussiéreux
    dev = np.clip((pos[..., 1] - .80) / .05, 0, 1) * np.clip((pos[..., 1] > -50), 0, 1); k = float(os.environ.get("RAIS", ".9")) * np.clip((f - 90) / 60., 0, 1); im = im + fils(m, c) * np.float32([1., .86, .66]) * k * cv2.GaussianBlur(dev.astype(np.float32), (0, 0), 1.)[..., None]
    pts = np.clip((E["rgb"].max(-1) - .16) / .3, 0, 1)[..., None] * mur[..., None]; im = im * (1 + float(os.environ.get("POINTS", ".45")) * pts)      # les points du mur : la chose la plus lumineuse du film, un peu au-dessus de ce que donne la lampe
    im = bloom(nuit(im, f), float(os.environ.get("HALO", ".11")), (3, 9, 28, 80), 30); return to_display(vignette(im, .18), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "2.0")))


# ---- images recomposées : la lampe avance, donc les taches glissent sur le mur. On déplace la lumière elle-même (rayon lampe → trou du dossier → mur), pas seulement le décor.
import json as _json
_G = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "f15_lampe.json"))); _T = np.array(_G["trous"]); _x0, _z0 = _T[:, 0].mean(), _T[:, 2].mean()
_base = lambda x, z: np.stack([np.ones_like(x), x, z, x * x, x * z, z * z], -1); _co = np.linalg.lstsq(_base(_T[:, 0] - _x0, _T[:, 2] - _z0), _T[:, 1], rcond=None)[0]; _FOND = _G["mur_y"]; _noir = {}
lampe_ = lambda f: np.array(_G["lampe"][str(int(f))], np.float64)
def glisse(W, t, u):
    """point du mur éclairé à l'image u par le rayon qui passe au même endroit du dossier que celui qui éclaire W à l'image t"""
    p, q = lampe_(t), lampe_(u); d = W - p; k = np.full(W.shape[:-1], (_T[:, 1].mean() - p[1])) / np.maximum(d[..., 1], 1e-3)
    for _ in range(4): Q = p + d * k[..., None]; k = (_base(Q[..., 0] - _x0, Q[..., 2] - _z0) @ _co - p[1]) / np.maximum(d[..., 1], 1e-3)
    Q = p + d * k[..., None]; e = Q - q; return q + e * ((_FOND - q[1]) / np.maximum(e[..., 1], 1e-3))[..., None]
def _perce(P, cam, r):
    """pixels dont le rayon passe dans un trou du dossier (rayon r) : masque, et point du dossier sur ce rayon"""
    o = np.asarray(cam["matrix"], np.float32)[:3, 3]; d = P - o; dy = np.where(d[..., 1] > 1e-3, d[..., 1], 1e9); k = (_T[:, 1].mean() - o[1]) / dy
    for _ in range(4): Q = o + d * k[..., None]; k = (_base(Q[..., 0] - _x0, Q[..., 2] - _z0) @ _co - o[1]) / dy
    Q = o + d * k[..., None]; b = (P[..., 1] > Q[..., 1] - .004) & (np.abs(Q[..., 0] - _x0) < .2) & (np.abs(Q[..., 2] - _z0) < .2); q = Q[b]; m = np.zeros(len(q), bool)
    for x, _, z in _T: m |= np.hypot(q[:, 0] - x, q[:, 2] - z) < r
    K = np.zeros(b.shape, bool); K[b] = m; return K, Q
def au_relire(E, cam):
    """ce qu'on voit à travers un trou est rangé sur le dossier : c'est le trou qui dessine le bord, il suit la chaise (même règle que f07) ; avant, les trous pâlissaient ou blanchissaient dans les images recomposées (254 à 263)"""
    K, Q = _perce(E["pos"], cam, .0064); K &= E["pos"][..., 1] > .83; E["pos"] = np.where(K[..., None], Q, E["pos"]).astype(np.float32); return E
def _derriere(P, cam):
    """pour la finition : dans un trou, on voit l'air et le mur de derrière (les rayons s'y dessinent, comme avant)"""
    return np.where(_perce(P, cam, .0052)[0][..., None], np.float32([0, _FOND, 1.5]), P)
import milieu_flou as _mf; _mf._bords = lambda E, *a: E      # la lumière ne change pas pendant la descente : la reprise du bord (05:00) blanchissait les trous du dossier au bas du cadre
def _doux(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def LISSE(t): t = min(1., max(0., t)); return t * t * t * (t * (6 * t - 15) + 10)
def cone(W, f):
    """part de la lampe qui atteint W à l'image f : bord du faisceau (même loi que Cycles : pas adouci sur 30 % du cône)"""
    x = min(1., max(0., (f - 74) / 24. / 4.15)); r = .62 * x * x * (3 - 2 * x) + .38 * (x - math.sin(2 * math.pi * x) / (2 * math.pi)); P8, P0, p = np.array(_G["P8"]), np.array(_G["P0"]), lampe_(f); b = P8 + (P0 - P8) * float(LISSE(r)); v = b - p; v = v / np.linalg.norm(v); demi = math.radians(15.5 + 14.5 * float(LISSE(r / .55)))
    d = W - p; c = (d @ v) / np.maximum(np.linalg.norm(d, axis=-1), 1e-6); return _doux((c - math.cos(demi)) / ((1 - math.cos(demi)) * .30)).astype(np.float32)
def recompose(E, V, f, relire):
    """E : image recomposée ordinaire ; V : ((image, couches, caméra) avant, idem après) ; relire(f) → couches et caméra d'une image calculée"""
    (u, Eu, cu), (v, Ev, cv), ct = V[0], V[1], V[2]
    if f > 200 or u < 13: return E
    ordinaire = E["rgb"].copy()
    from reproj import motion, warp, project, grid
    if not _noir: _noir["E"], _noir["c"] = relire(9)      # lampe encore éteinte : le mur seul
    h, w = E["rgb"].shape[:2]; gx, gy = grid(h, w); An, ca = _noir["E"], _noir["c"]
    def eteint(Eq, cq): x, y, _ = project(Eq["pos"], ca, h, w); return Eq["rgb"] - warp(An["rgb"], x, y)
    t = (f - u) / (v - u); Su, Sv = eteint(Eu, cu), eteint(Ev, cv); W = E["pos"].astype(np.float64); mur = cv2.GaussianBlur(cv2.erode((np.abs(W[..., 1] - _FOND) < .05).astype(np.float32), np.ones((5, 5))), (0, 0), 1.5)[..., None]; plan = np.abs(W[..., 1:2] - _FOND) < .05; W = np.where(plan, W, np.array([0, _FOND, 1.5]))
    m = cone(W, f)
    def pris(S, q, cq):
        G = glisse(W, f, q); a = project(G.astype(np.float32), cq, h, w); b = project(W.astype(np.float32), cq, h, w); s0 = warp(S, b[0], b[1]) * plan; bon = np.clip(np.minimum(np.minimum(a[0], w - 1 - a[0]), np.minimum(a[1], h - 1 - a[1])) / 6., 0, 1); return np.where(plan, warp(S, a[0], a[1]), 0), s0, cone(G, q), bon
    def lueur(S):      # la clarté douce autour des taches (rebond de la pièce) : elle ne dépend pas du bord du faisceau
        q = cv2.resize(S, (w // 8, h // 8), interpolation=cv2.INTER_AREA); K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(130 * w / 1600 / 8) * 2 + 1,) * 2); return cv2.resize(cv2.GaussianBlur(cv2.dilate(cv2.erode(q, K), K), (0, 0), 6), (w, h), interpolation=cv2.INTER_LINEAR)
    a, a0, ma, ia = pris(Su, u, cu); b, b0, mb, ib = pris(Sv, v, cv); wa, wb = (1 - t) * (ma ** 3 + .001) * (ia + 1e-4), t * (mb ** 3 + .001) * (ib + 1e-4); s = wa + wb; ga, gb = lueur(a), lueur(b); k = lambda S, g, q: (S - g) * np.clip(m / np.maximum(q, .10), 0, 6)[..., None]
    N = (k(a, ga, ma) * wa[..., None] + k(b, gb, mb) * wb[..., None]) / s[..., None] + ga * (1 - t) + gb * t
    E["rgb"] = np.maximum(E["rgb"] + mur * (N - (a0 * (1 - t) + b0 * t)), 0).astype(np.float32)
    dans = cv2.GaussianBlur(cv2.dilate((np.maximum.reduce([m, cone(W, u), cone(W, v)]) > .002).astype(np.float32), np.ones((9, 9))), (0, 0), 4)[..., None]; E["rgb"] = ordinaire * (1 - dans) + E["rgb"] * dans; return E      # hors du faisceau, l'image recomposée ordinaire : la correction y assombrissait le mur, d'où un battement
