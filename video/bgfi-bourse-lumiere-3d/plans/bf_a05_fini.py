"""Finition du plan A05 : ciel vrai, air humide, reflets des feux sur l'eau, faisceaux de l'étoile, halo, courbe."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *; import bf_commun as K, bf_passe as B, bf_a05_commun as C; from bf_etoile import *; from bf_reflets import *
VOILE = np.array((.0021, .0036, .0068), np.float32)          # air humide tout près : les noirs restent bleus (vers A06) sans perdre le contraste
GRAIN = .010; EXPO = float(os.environ.get("EXPO", ".3")); _c = {}
def _pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ciel(cam, H, W):
    """dégradé commun et étoiles du vrai ciel (vue(…) ne connaît pas le roulis fin du bateau : on y lit l'image par direction)"""
    if "large" not in _c:
        import bl_ciel; im, d, b = bl_ciel.Ciel().vue(0.0, 14.0, 74.0, 2400, 1300, lst=13.2, voie=.9, haze=0.0, expo=1.0, psf=.72); im = np.maximum(im - np.array([.0010, .0020, .0050], f4), 0) * 1.5; _c["large"] = (im.astype(f4), b)
    im, (f, r, u, k) = _c["large"]; h, w = im.shape[:2]; R, _ = cam_rays(cam, H, W); z = np.maximum(R @ f.astype(f4), 1e-3); x = ((R @ r.astype(f4)) / z / k + 1) * w / 2 - .5; y = h / 2 - (R @ u.astype(f4)) / z / k * w / 2 - .5; e = cv2.remap(im, x.astype(f4), y.astype(f4), cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); return C.ciel(R[..., 2]).astype(f4), np.maximum(e, 0) * _pas(R[..., 2:], .02, .18)
def proche(D, al):
    """distance de ce qui couvre le pixel, même si peu (bords des feuilles, câbles) : pour la brume"""
    q = np.where((al > .02) & (D < 1e6), D, 1e7).astype(f4); return cv2.erode(q, np.ones((3, 3), np.uint8))
def ecran(D, al):
    """distance de ce qui cache les faisceaux. Cycles tire la position au hasard sur les bords et derrière les vitres : la médiane 5 x 5 la rend calme (la plus proche 3 x 3 cernait les objets de marches d'escalier noires et faisait fourmiller les vitres)"""
    return cv2.medianBlur(np.where((al > .5) & (D < 1e6), D, 1e7).astype(f4), 5)
import milieu as _MI
def _vitres(wa, wb, t):
    """images refaites entre deux voisines (tools/milieu.py) : derrière les vitres du rez-de-chaussée, Cycles tire la position au hasard, sur le verre ou sur la pièce ; choisir la voisine « la plus proche » y donnait un fourmillement une image sur deux. Dans cette bande, on mélange simplement les deux."""
    h, w = wa.shape; m = np.zeros((h, w), f4); m[int(.4975 * h):int(.6400 * h), int(.5338 * w):int(.9325 * w)] = 1; m = cv2.GaussianBlur(m, (0, 0), 2 * w / 1600); return wa * (1 - m) + (1 - t) * m, wb * (1 - m) + t * m
_MI.POIDS = _vitres
_n = {}; NAPPES = float(os.environ.get("NAPPES", ".25"))
def nappes(H, W, t):
    """air pas tout à fait égal, de très peu : au-delà le faisceau moucheté a l'air d'une fumée"""
    if "g" not in _n: r = np.random.default_rng(4); _n["g"] = sum(cv2.resize(r.random((n, 2 * n)).astype(f4), (1024, 512), interpolation=cv2.INTER_CUBIC) * p for n, p in ((5, .50), (11, .30), (26, .20)))
    X, Y = np.meshgrid((np.arange(W) / W * 640 + 40 + 11 * (t - 26)).astype(f4), (np.arange(H) / W * 640 + 60 + 3 * (t - 26)).astype(f4)); return 1 + NAPPES * (cv2.remap(_n["g"], X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - .5)
def feux(t, ouv=0.0, vert=0.0):
    """(positions, watts x couleur / 4 pi, rayon dessiné, part reflétée par l'eau) de toutes les petites lampes de la passe ; ouv : ouverture du cordon, vert : 0 trois feux rouges, 1 trois feux verts (A07)"""
    a, b = C.lampes(t); P, I, R, F = [], [], [], []; q = 1 / (4 * np.pi)
    def met(p, i, r, w=.62): p = np.atleast_2d(p); P.append(p); I.append(np.broadcast_to(i, (len(p), 3))); R.append(np.full(len(p), r)); F.append(np.broadcast_to(w, len(p)))
    met(B.FEU["g"], B.ROUGE * 300 * q, .16); met(B.FEU["d"], B.VERT * 230 * q, .16); met(B.SIGNAUX + np.array((0, .06, 0)), B.feu(vert, 1.0, .8) * 900 * q, .20); met(B.LANTERNES(t, ouv), B.ROUGE * 13 * q, .045, .10 * (np.arange(2 * B.N_F) > 0)); met(B.P_PANNEAU(C.N_P), a[:, None] * B.TIEDE * 60 * q, .05); met(B.P_FACADE(C.N_FA) - np.array((0, .02, .03)), b[:, None] * K.CHAUD * 130 * q, .055); met(B.REVERBERES[:, :3], K.CHAUD * 170 * q, .09)
    return np.concatenate(P), np.concatenate(I), np.concatenate(R), np.concatenate(F)                  # cordon : reflets discrets (.10), sinon ses traînées pèsent plus que ses lanternes et saignent sur l'eau ; la première lanterne est cachée par le musoir, son reflet aussi
def doux(L, m):
    """reflet d'un feu de couleur : sature sans virer au rose ni au blanc"""
    return L / (1 + L.max(-1, keepdims=True) / m)
def allumes(cam, H, W, P, I, D, R):
    """les petites lampes ; un feu rouge ou vert garde sa couleur : cœur borné avant le rose ou le blanc, la force passe dans la lueur autour"""
    ro, ve = I[:, 0] > 5 * I[:, 1], I[:, 1] > 2 * I[:, 0]; ch = ~(ro | ve); L = points(cam, H, W, P[ch], I[ch], D, R[ch], tol=.6)
    for m, mx in ((ro & (R < .2), .62), (ro & (R >= .2), .85), (ve, .34)):
        if m.any(): p = points(cam, H, W, P[m], I[m], D, R[m], tol=.6); L = L + points(cam, H, W, P[m], I[m], D, R[m], tol=.6, maxi=mx) + bloom(p, .10, (7, 22, 70), 14) - .90 * p
    return L
def rayons(cam, H, W, t, Dp, al, force=.32, r0=.45, div=.30, portee=1500., air=2600., g=.55, faible=.66):
    """bf_etoile.faisceaux, mais chaque faisceau garde sa propre hauteur (C.hauteur) : rien ne saute quand l'un prend la place de l'autre ; le décor (couverture al) les cache. Étroits et nets comme ceux de A06, dans l'ordre de lecture de C.ordre ; lissés d'un pixel et quelque, sinon leur bord derrière un objet est crénelé"""
    d, o = cam_rays(cam, H, W); d = d.astype(np.float64); w0 = np.asarray(o, float) - C.ETOILE; out = np.zeros((H, W)); tn = math.tan(math.radians(div)); D_ = np.where(np.isfinite(Dp) & (Dp > 0), Dp, 1e7); d0 = d @ w0; o_ = C.ordre(t)
    for k in range(8):
        a_ = C.angle(t) + k * math.pi / 4; a = C.vers(a_, C.hauteur(a_)); P = (1.0 if k % 2 == 0 else faible ** 2) * o_[k % 2]
        if P <= 0: continue
        b = d @ a; e0 = float(a @ w0); den = np.maximum(1 - b * b, 1e-5); s = np.clip((e0 - b * d0) / den, 0, None); u = np.maximum(b * s - d0, 0); q = w0 + u[..., None] * d - s[..., None] * a; dist2 = (q * q).sum(-1); rho = r0 + s * tn; L = np.minimum(rho * math.sqrt(math.pi) / np.sqrt(den), 400.)
        hg = (1 - g * g) / (1 + g * g + 2 * g * b) ** 1.5; vis = np.clip((D_ - u) / np.maximum(rho, .5) * .5 + .5, 0, 1); out += P * np.exp(-dist2 / rho ** 2) / (math.pi * rho ** 2) * L * hg * np.exp(-s / portee - u / air) * (vis * al + 1 - al)
    return cv2.GaussianBlur((out * force).astype(f4), (0, 0), max(.8, 1.3 * W / 1600))[..., None] * K.BLANC.astype(f4)
def decor(E, cam, t, ouv=0.0, vert=0.0, petits=True, etoiles=1.0):
    """image linéaire de la passe à l'instant t du film (ciel, brume, reflets, faisceaux), avant halo et courbe → (image, distances) ; petits=False : sans les petites lampes elles-mêmes (A07 les dessine en ronds flous)"""
    H, W = E["rgb"].shape[:2]; al = np.clip(E["alpha"], 0, 1); D = distance(E, cam); Dp = proche(D, al); a_, b_ = K.eclat(t); eau = masque_eau(E); fond, et = ciel(cam, H, W); im = E["rgb"] + (1 - al[..., None]) * (fond + etoiles * et * (1 - .55 * a_))
    v = (1 - np.exp(-np.where(Dp < 1e6, Dp, 0) / 1300.))[..., None] * al[..., None] * (1 - eau[..., None]); im = im * (1 - v) + v * (C.ZENITH + C.HORIZON * .8).astype(f4) + al[..., None] * VOILE
    P, I, R, F = feux(t, ouv, vert); e = Eau(cam, H, W, t, eau, force=C.FORCE, rug=C.RUG); ro, ve = I[:, 0] > 5 * I[:, 1], I[:, 1] > 2 * I[:, 0]; ch = ~(ro | ve); J = I * F[:, None]; im = im + e.lampes(P[ch], J[ch], gros=.12) + doux(e.lampes(P[ro], J[ro], gros=.12), .50) + doux(e.lampes(P[ve], J[ve], gros=.12), .50)
    if petits: im = im + allumes(cam, H, W, P, I, D, R)
    return im + rayons(cam, H, W, t, ecran(D, al), al) * C.depart(t) * nappes(H, W, t)[..., None], D
def lisiere(im, n=8):
    """images refaites entre deux voisines : au ras du bord gauche, une seule des deux voisines a vu le décor, et le faisceau ne l'éclaire pas comme à cet instant. On accorde la clarté de ces quelques colonnes, une par une, à celle des colonnes qui les touchent."""
    g = lambda a: cv2.GaussianBlur(a.astype(f4)[:, None], (1, 121), sigmaX=1, sigmaY=20)[:, 0]; ref = g(im[:, n:n + 8].mean((1, 2))); im = im.copy()
    for x in range(n): im[:, x] *= np.clip(ref / np.maximum(g(im[:, x].mean(1)), 1e-5), .3, 3)[:, None]
    return im
def fini(E, cam, f, d):
    if f in (20, 22, 32) or (f % 2 == 0 and 58 <= f <= 72): E = dict(E, rgb=lisiere(E["rgb"]))
    t = C.T(f); H, W = E["rgb"].shape[:2]; im, D = decor(E, cam, t); w = C.blanc(t)
    if w > 0: Y, X = np.mgrid[:H, :W].astype(f4); r = np.hypot(X - W * .80, Y - H * .10) / W; im = im * (1 + 5 * w) + (w ** 2 * 14 * np.exp(-r * 1.2) + w * 1.6 * np.exp(-r * 2.6))[..., None] * K.BLANC.astype(f4)
    im = bloom(im.astype(f4), .12, (2, 6, 20, 70), 40); return to_display(vignette(im, .2), "AgX - Medium High Contrast", EXPO)
