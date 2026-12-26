"""Finition de A14 (« L'entrée ») et de A16 (« La même fenêtre, à l'aube »). Blender n'a calculé que des couches de lumière à quelques instants (bf_a14_rade.py, bf_a14_salle.py, rangées par bf_a14_ranger.py) ;
ici, à chaque image : recalage exact entre deux clés, ciel, mer et ses reflets, faisceaux, lampes du nom qui s'allument une à une, volets, salle par-dessus.
    image(plan, t, w, h) → image linéaire (h, w, 3)          fini(E, cam, f, d) : interface de tools/fini.py (E n'est pas lu)          film : plans/bf_a14_film.py"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from finish import *
import bf_commun as K, bf_a14_commun as C, bf_a14_ranger as G, bf_a14_recale as Q, bf_volets as V, bf_navire as N, bf_pilote as BP
from bf_etoile import faisceaux, bord
from bf_reflets import Eau, points
f4 = np.float32; GRAIN = .010; _c = {}
def _env(n, d): return float(os.environ.get(n, d))
def _pas(x, a, b): t = np.clip((np.asarray(x) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
AMB = {"a14": dict(expo=.35, brume=2600., mer=np.array((.0012, .0032, .0052), f4), force=.16, salle=1.0, rampe=1.0, lampe=1.7, etoile=1.0, faisceau=3.2),
       "a16": dict(expo=.38, brume=6500., mer=np.array((.0040, .0060, .0070), f4), force=.36, salle=1.0, rampe=.90, lampe=.85, etoile=.55, faisceau=1.4)}
def _lit(im, x, y, bord=cv2.BORDER_REPLICATE):
    """cv2.remap, pour des listes de points aussi bien que pour des images"""
    if x.ndim == 2: return cv2.remap(im, x.astype(f4), y.astype(f4), cv2.INTER_LINEAR, borderMode=bord)
    n = len(x); m = max(1, -(-n // 1024)); a, b = np.zeros(m * 1024, f4), np.zeros(m * 1024, f4); a[:n], b[:n] = x, y; r = cv2.remap(im, a.reshape(m, 1024), b.reshape(m, 1024), cv2.INTER_LINEAR, borderMode=bord); return r.reshape((m * 1024,) + r.shape[2:])[:n]
# ---------------------------------------------------------------- ciel
def _hdr(nom, flou):
    if (nom, flou) not in _c:
        d = os.path.join(K.LIB, "hdri", nom); p = sorted(os.path.join(d, x) for x in os.listdir(d) if x.endswith((".hdr", ".exr")))[0] if os.path.isdir(d) else d; im = np.maximum(cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(f4), 0); W = im.shape[1]
        if flou: im = cv2.resize(np.minimum(im, 30), (1024, 512), interpolation=cv2.INTER_AREA); im = cv2.GaussianBlur(np.concatenate([im[:, -64:], im, im[:, :64]], 1), (0, 0), 5.0)[:, 64:-64]
        _c[nom, flou] = im
    return _c[nom, flou]
def humeur(plan, t):
    """(force, teinte) du ciel : A14 monte à peine ; A16 passe du bleu rosé à l'orangé"""
    c = C.CIELS[plan]; a = np.array(c["teinte"], f4)
    if plan == "a14": u = (t - C.T14) / C.D14; return c["force"] * (1 + .10 * u), a
    u = float(_pas(t, C.T16 - .5, C.T16 + C.D16 + .5)); return c["force"] * (.78 + .34 * u), a * ((1 - u) * np.array((.84, .97, 1.16), f4) + u * np.array((1.06, 1.0, .95), f4))
def ciel(plan, d, t, flou=False):
    """couleur du ciel dans les directions d (..., 3)"""
    im = _hdr(C.CIELS[plan]["nom"], flou); H, W = im.shape[:2]; a = math.radians(C.rot_ciel(plan)); x, y, z = -d[..., 0], d[..., 1], np.abs(d[..., 2]) if flou else d[..., 2]; X, Y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); u = (-np.arctan2(Y, X) / (2 * math.pi) + .5) * W - .5; v = (.5 - np.arctan2(z, np.hypot(X, Y)) / math.pi) * H - .5
    if ("b", id(im)) not in _c: _c["b", id(im)] = np.concatenate([im[:, -4:], im, im[:, :4]], 1)
    fo, te = humeur(plan, t); c = _lit(_c["b", id(im)], u + 4, v) * f4(fo) * te; return _filtre(c) if plan == "a16" else c
def _filtre(c):
    """A16 : comme un filtre dégradé devant l'objectif, retient les hautes lumières du ciel d'aube pour garder l'orange et le rose (ne touche pas à la lumière reçue par les objets)"""
    L = c.mean(-1, keepdims=True); c = c * (f4(_env("FILTRE", .62)) / (1 + L / f4(2.2))); L = c.mean(-1, keepdims=True); c = np.maximum(L + (c - L) * f4(_env("SAT_AUBE", 1.45)), 0); r, v, b = c[..., 0], np.maximum(c[..., 1], 1e-4), c[..., 2]
    k = (_pas(r / v, 2.2, 3.4) * _pas(b / v, .35, .80) * _env("K_ORANGE", 1.0)).astype(f4)[..., None]; v2 = np.maximum(v, f4(.40) * r); o = np.stack([r, v2, np.minimum(b, f4(.28) * v2)], -1); o = o * (c.sum(-1) / np.maximum(o.sum(-1), 1e-6))[..., None]; return c * (1 - k) + k * o      # le rouge-rose collé à l'horizon (peu de vert, autant de bleu) prend l'orange du reste de l'horizon, à clarté égale : isolé entre deux masses sombres, il passait pour un feu rouge. L'or de l'aube, sans bleu, n'est pas touché
_g = np.random.default_rng(41); _S = dict(az=_g.uniform(-.62, .62, 46), el=np.arcsin(_g.uniform(.012, .30, 46)), m=_g.pareto(1.6, 46), h=_g.random(46), c=_g.random(46))
def etoiles(plan, t, cam, h, w, a):
    """les dernières étoiles : dans A16 elles s'effacent une à une ; a : force d'un faisceau qui passe"""
    S = _S; d = np.stack([np.sin(S["az"]) * np.cos(S["el"]), np.cos(S["az"]) * np.cos(S["el"]), np.sin(S["el"])], -1); I = np.minimum(.35 + .5 * S["m"], 3.0) * _pas(S["el"], .01, .12) * (1 + .22 * np.sin(t * (7 + 5 * S["h"]) + 40 * S["c"])); f = 1.0 if plan == "a14" else .60 * (1 - _pas(t, 72.6 + 4.6 * S["h"], 73.3 + 4.6 * S["h"])); I = I * f * (.030 if plan == "a14" else .16) * (1 - .4 * a); col = np.stack([.78 + .30 * S["c"], np.full(46, .92), 1.12 - .28 * S["c"]], -1); o = np.asarray(cam["matrix"])[:3, 3]; k = cam["fx"] * w / 1e4; return points(cam, h, w, o + d * 1e4, I[:, None] * col / k ** 2 * 3.0, None, .0)
# ---------------------------------------------------------------- la côte : à droite, la terre (la mer est à gauche) ; c'est derrière elle que le jour se lève. La même dans A14 et A16
# trois plans de forêt basse, du plus lointain au plus proche, posés à l'infini comme l'horizon. Mesures en pixels d'une image de 1600 : x = 800 + 1556 tan(azimut), hauteurs au-dessus de l'horizon
COTE = (dict(pied=-1.3, voile=.55, flou=2.0, cime=(3, 7, .2, .7), relief=((1186, -1.4), (1212, -.3), (1250, .5), (1300, .9), (1360, 1.3), (1420, 2.0), (1480, 1.7), (1540, 2.4), (1610, 3.0), (1760, 3.2))),
        dict(pied=-2.3, voile=.32, flou=1.6, cime=(2.2, 5.5, .4, 1.3), relief=((1292, -2.4), (1312, -1.0), (1342, .3), (1380, 1.2), (1420, 1.5), (1452, 1.0), (1492, 1.4), (1532, 2.2), (1600, 2.0), (1760, 2.6))),
        dict(pied=-3.5, voile=.15, flou=1.3, cime=(1.8, 5, .6, 1.9), relief=((1448, -3.6), (1468, -2.0), (1492, -.2), (1520, 1.2), (1550, 2.3), (1580, 1.7), (1612, 2.8), (1680, 3.2), (1760, 2.8))))
LAMPES_COTE = ((1337.5, -1.2, .30), (1371.0, -.9, .55), (1398.0, -1.4, .24), (1499.0, -2.2, .40), (1546.5, -1.9, .70), (1557.0, -2.5, .30), (1589.0, -2.0, .50))      # A14 : quelques maisons encore éclairées au bord de l'eau (x, hauteur, force)
def _cretes():
    """ligne de cimes de chaque plan : un relief très doux, puis des houppiers ronds de tailles inégales ; tirage fixe"""
    if "cretes" not in _c:
        x = np.arange(1100, 1760, .25); g = np.random.default_rng(7); o = []
        for q in COTE:
            X, Y = np.array(q["relief"]).T; y = cv2.GaussianBlur(np.interp(x, X, Y)[None].astype(f4), (0, 0), 9.0 / .25)[0] - .3 * np.maximum(X[0] + 8 - x, 0); n1 = g.standard_normal(len(x)).astype(f4); y = y + q["cime"][3] * .45 * sum(cv2.GaussianBlur(n1[None], (0, 0), l / .25)[0] * math.sqrt(2 * l / .25 * math.sqrt(math.pi)) * m for l, m in ((14, .8), (5, .55))) * _pas(x, X[0] + 6, X[0] + 60); a, b, c, d = q["cime"]; h = np.zeros_like(x); p = X[0] + 2
            while p < 1760: l = g.uniform(a, b); e = g.uniform(c, d) * (1.6 if g.random() < .10 else 1); h = np.maximum(h, e * np.sqrt(np.maximum(1 - ((x - p) / l) ** 2, 0))); p += l * g.uniform(.55, 1.15)
            h = h * _pas(x, X[0] + 4, X[0] + 46); o.append(cv2.GaussianBlur((y + h)[None].astype(f4), (0, 0), .35 * q["flou"] / .25)[0])
        _c["cretes"] = x, o
    return _c["cretes"]
def rive(plan, t, d, im):
    """pose la côte sur l'image du ciel et de la mer, avant le navire, le pilote et le quai ; plus un plan est loin, plus il prend la couleur de l'air ; un peu de brume au ras de l'eau et un reflet sombre, à peine visible"""
    if not _env("K_COTE", 1.0): return im
    h, w = im.shape[:2]; e = 1600 / w; f = C.FOC / 36 * 1600; y = np.maximum(d[..., 1], 1e-3); v = f * d[..., 2] / y; li = np.where((v < 16).any(1) & (v > -40).any(1))[0]; co = np.where((800 + f * d[..., 0] / y).max(0) > 1150)[0]; z = np.s_[li[0]:li[-1] + 1, co[0]:co[-1] + 1]; u, v = (800 + f * d[z][..., 0] / y[z]), v[z]; q = im[z].copy(); amb = ecume(plan, t); x, cr = _cretes(); pr = 0; xx = np.linspace(1140, 1610, 48); a = ciel(plan, np.stack([(xx - 800) / f, np.ones(48), np.full(48, 7.0 / f)], -1)[None].astype(f4), t)[0]; a = np.stack([np.interp(u, xx, a[:, i]) for i in range(3)], -1).astype(f4)      # a : le ciel juste au-dessus des cimes ; la côte reste ainsi plus sombre que ce qui est derrière elle
    for p, c in zip(COTE, cr):
        H_ = np.interp(u, x, c); s = max(p["flou"], e); k = np.clip((H_ - v) / s + .5, 0, 1) * np.clip((v - p["pied"]) / max(1.5, e) + .5, 0, 1); ha = np.maximum(H_ - p["pied"], 0); pr = np.maximum(pr, _pas(ha, .5, 7.0)); vo = np.clip(p["voile"] + .20 * np.exp(-np.maximum(v - p["pied"], 0) / 1.6), 0, 1)[..., None]
        coul = (1 - vo) * amb * np.array((.045, .055, .050), f4) + vo * (.70 * a + .30 * amb * a.mean(-1, keepdims=True) / amb.mean()) * f4(.94); k = k[..., None]; q = q * (1 - k) + k * coul
    m = f4(_env("K_REFLET_COTE", .20)) * pr * _pas(-v, 2.0, 4.2) * np.exp(-np.maximum(-v - 4, 0) / 6.0); q = q * (1 - m[..., None] * np.array((1.0, .96, .90), f4))
    if plan == "a14":
        for X, Y, I in LAMPES_COTE: r = max(.80, .75 * e); q = q + (I * _env("K_LAMPES_COTE", 1.0) * (.80 / r) ** 2 * np.exp(-((u - X) ** 2 + (v - Y) ** 2) / r ** 2))[..., None] * np.array((1.0, .50, .14), f4)
    im = im.copy(); im[z] = q; return im.astype(f4)
# ---------------------------------------------------------------- ce que la caméra voit dehors
def _cle(jeu, k, w):
    if ("cle", jeu, k, w) not in _c:
        Z = G.lire(jeu, k, w)
        if Z is None: return None
        if jeu == "panier16":                                                         # ne garder que le panier et son crochet : les bouts de câbles calculés à part flotteraient (les câbles sont dessinés plus bas)
            _, la, st, _ = cv2.connectedComponentsWithStats((np.asarray(Z["alpha"], f4) > .02).astype(np.uint8)); q = (la == 1 + int(np.argmax(st[1:, 4]))).astype(f4); Z = dict(Z, alpha=np.asarray(Z["alpha"], f4) * q, pos=np.asarray(Z["pos"], f4) * q[..., None], L={n: np.asarray(v, f4) * q[..., None] for n, v in Z["L"].items()})
        q = [x for x in _c if x[0] == "cle" and x[1] == jeu and abs(x[2] - k) > 1]; [_c.pop(x) for x in q]; pose = None if jeu in ("salle", "a15") else _pose(jeu, Z["t"]); _c["cle", jeu, k, w] = dict(Q.cle(Z["L"], Z["alpha"], Z["pos"], Z["cam"], pose, {"n": Z["normal"], "m": Z["mat"]} if jeu == "navire16" else {"m": Z["mat"]} if jeu in ("navire14", "a15") else {}), t=Z["t"])
    return _c["cle", jeu, k, w]
def _pose(jeu, t):
    if jeu == "panier16": x, y, z, a, b = C.panier(t); return C.matrice((x, y, a), z)
    if jeu == "pilote": E = C.pilote(t); O = BP.monde(np.array([(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1.)]), E); M = np.eye(4); M[:3, 3] = O[0]; M[:3, :3] = (O[1:] - O[0]).T; return M
    return C.matrice(C.navire("a14" if jeu == "navire14" else "a16", t))
def objet(jeu, t, cam, h, w):
    """couches d'un objet (navire, bateau pilote, salle) à l'instant t, recalées entre les deux clés calculées les plus proches ; None s'il n'est pas (encore) calculé"""
    T = G.CLES[jeu]; dispo = [k for k in range(len(T)) if all(G.existe(jeu, k, c, w) for c in G.COUCHES)]
    if not dispo: return None
    a = max([k for k in dispo if T[k] <= t + 1e-6], default=dispo[0]); b = min([k for k in dispo if T[k] >= t - 1e-6], default=dispo[-1]); I, J = _cle(jeu, a, w), _cle(jeu, b, w); u = 0.0 if a == b else (t - T[a]) / (T[b] - T[a]); pose = None if jeu in ("salle", "a15") else _pose(jeu, t); R = Q.entre(I, J, u, cam, pose, h, w); R["pose"] = pose; R["monde"] = Q._vers(R["P"], pose).astype(f4); return R
def allumage(t):
    """quand le faisceau de 63,3 s atteint chacune des vingt lampes du nom, elle s'allume ; elle ne s'éteint plus"""
    if "ti" not in _c:
        o = []
        for x, y, z in N.LAMPES_NOM:
            s = 63.30
            for _ in range(6): p = C.matrice(C.navire("a14", s)) @ np.array((x, y, 3.5, 1)); a = C.rayon(s); d = (C._az(p) - a) % (math.pi / 4); d = d - math.pi / 4 if d > math.pi / 8 else d; s += d / (math.pi / 6)
            o.append(s + .05)
        _c["ti"] = np.array(o)
    return C.montee(t, _c["ti"], .07) * (1 + .35 * np.exp(-np.maximum(t - _c["ti"], 0) / .25))
def premier(k, t):
    """le faisceau de 61,8 s, dans A14 seulement : douze secondes plus tard, dans A16, il revient à la hauteur des autres"""
    return k % 8 == 0 and t < 69.5
def haut_du(k, t):
    """hauteur (degrés) du faisceau k : celui de 61,8 s passe au-dessus du nom, sur les conteneurs ; c'est celui de 63,3 s qui le révèle"""
    return C.ELEV + (2.7 if premier(k, t) else 0)
def rayons(cam, h, w, t, D, force, div=.62, r0=.55, g=.55, portee=1500., air=2600., faible=.80):
    """les faisceaux dans l'air (même dessin que bf_etoile.faisceaux, un seul calcul par faisceau visible, chacun à sa hauteur) ; D : distance de ce qui les cache"""
    d, o = cam_rays(cam, h, w); d = d.astype(np.float64); p = C.PHARE; w0 = np.asarray(o, float) - p; r = C.rayon(t); out = np.zeros((h, w)); D = np.minimum(D, 1e7)
    for k in range(8):
        a_, e = r + k * math.pi / 4, math.radians(haut_du(k, t)); a = np.array([math.sin(a_) * math.cos(e), math.cos(a_) * math.cos(e), math.sin(e)]); b = d @ a; d0 = d @ w0; e0 = float(a @ w0); den = np.maximum(1 - b * b, 1e-5); s = np.clip((e0 - b * d0) / den, 0, None); u = np.maximum(b * s - d0, 0); q = w0 + u[..., None] * d - s[..., None] * a; q2 = (q * q).sum(-1); rho = r0 + s * math.tan(math.radians(div))
        if float((q2 / rho ** 2).min()) > 9: continue
        L = np.minimum(rho * math.sqrt(math.pi) / np.sqrt(den), 400.); hg = (1 - g * g) / (1 + g * g + 2 * g * b) ** 1.5; vis = np.clip((D - u) / np.maximum(rho, .5) * .5 + .5, 0, 1) * (.02 + .98 * _pas(u, 58, 110)); out += (1.0 if k % 2 == 0 else faible ** 2) * np.exp(-q2 / rho ** 2) / (math.pi * rho ** 2) * L * hg * np.exp(-s / portee - u / air) * vis * (1 - _pas(s, 205, 262))      # il s'éteint avant de toucher l'eau
    return (out * force)[..., None].astype(f4) * K.BLANC.astype(f4)
def tache(P, t):
    """éclairement du flanc par les faisceaux qui passent : une tache nette et un large halo d'air mouillé"""
    d = (P - C.PHARE.astype(f4)).astype(f4); az = np.degrees(np.arctan2(d[..., 0], d[..., 1])); s = np.hypot(d[..., 0], d[..., 1]); el = np.degrees(np.arctan2(d[..., 2], s)); r = np.zeros(az.shape, f4); n = 5
    for k in range(8):
        p = 1.0 if k % 2 == 0 else .74; e_ = haut_du(k, t); bas = not premier(k, t); m = np.abs((az - f4(math.degrees(C.rayon(t) + k * math.pi / 4)) + 180) % 360 - 180) < 52        # à plus de 52 degrés du faisceau il ne reste rien
        if not m.any(): continue
        az_, el_ = az[m], el[m] - f4(e_); v, h1, h2 = np.zeros(len(az_), f4), np.exp(-(el_ / f4(2.0 if bas else 1.25)) ** 2), f4(.085 if bas else .03) * np.exp(-(el_ / f4(4.5)) ** 2)
        for j in range(n): da = (az_ - f4(math.degrees(C.rayon(t + ((j + .5) / n - .5) / 48) + k * math.pi / 4)) + 180) % 360 - 180; v += np.exp(-(da / f4(1.7)) ** 2) * h1 + np.exp(-np.abs(da) / f4(5.5)) * h2
        r[m] += f4(p / n) * v
    return r
def ecume(plan, t):
    """couleur de l'écume : tout le ciel, presque gris"""
    c = (ciel(plan, np.array([[(.1, .2, .97), (.6, .3, .7), (-.5, -.5, .7), (.3, -.9, .3)]], f4), t, True)).mean((0, 1)); return (.55 * c + .45 * c.mean()) * f4(.85)
def grappe(t):
    """la grappe de cent une lampes à l'instant t : positions (monde), intensités, cinq foyers pour éclairer ce qui l'entoure"""
    if "grappe" not in _c: p = os.path.join(C.LIB, "panier_lampes.npy"); L = np.load(p).astype(float) if os.path.exists(p) else np.stack(np.meshgrid(np.linspace(-5.6, 5.6, 13), np.linspace(-.9, .9, 2), .4 + .6 * np.arange(4)), -1).reshape(-1, 3)[:101]; g = np.random.default_rng(3); _c["grappe"] = (L - (0, 0, .17), g.uniform(.75, 1.25, len(L)), g.random(len(L)))
    L, f, ph = _c["grappe"]; M = _pose("panier16", t); f = f * (1 + .05 * np.sin(9 * t + 40 * ph)); F = np.stack([np.linspace(-4.8, 4.8, 5), np.zeros(5), np.full(5, 1.2)], -1); return Q._vers(L, M), f, Q._vers(F, M)
def eclaire(P3, n, m, F, watts, coul):
    """lumière de quelques foyers sur un décor déjà calculé (position, normale, couleur mate), sans bruit ni ombre portée"""
    r = 0
    for q in F: d = (q - P3).astype(f4); d2 = (d * d).sum(-1) + .6; r = r + np.maximum((d * n).sum(-1), 0) / (d2 * np.sqrt(d2))
    return m * (r * f4(watts / len(F) / (4 * np.pi) / np.pi))[..., None] * np.asarray(coul, f4)
def ligne(im, cam, A, B, larg, coul, D=None):
    """câble : trait fin et net entre deux points du monde"""
    h, w = im.shape[:2]; a, b = bord(cam, A, h, w), bord(cam, B, h, w); x0, x1 = max(0, int(min(a[0], b[0])) - 3), min(w, int(max(a[0], b[0])) + 4); y0, y1 = max(0, int(min(a[1], b[1])) - 3), min(h, int(max(a[1], b[1])) + 4)
    if x0 >= x1 or y0 >= y1: return
    Y, X = np.mgrid[y0:y1, x0:x1] + .5; vx, vy = b[0] - a[0], b[1] - a[1]; q = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1); e = np.hypot(X - a[0] - q * vx, Y - a[1] - q * vy); l = larg / a[2] * cam["fx"] * w; k = (np.clip(max(l, 1) / 2 + .5 - e, 0, 1) * min(1, l))[..., None].astype(f4); im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - k) + k * np.asarray(coul, f4)
def _pays(x, z):
    """couverture (0..1) du texte peint au-dessus des hublots, « Souscripteurs de 24 pays », sur le flanc du navire"""
    if "pays" not in _c: p, x0, x1, z0, z1 = N.textures()["pays"]; a = cv2.imread(p, 0).astype(f4) / 255; k = 20.0; _c["pays"] = (np.pad(cv2.resize(a, (int((x1 - x0) * k), int((z1 - z0) * k)), interpolation=cv2.INTER_AREA), 2), x0, z1, k)
    a, x0, z1, k = _c["pays"]; return cv2.remap(cv2.GaussianBlur(a, (0, 0), .8), ((x - x0) * k + 1.5).astype(f4), ((z1 - z) * k + 1.5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def coque(plan, t, O):
    """(h, w, 4) le navire éclairé comme à l'instant t, prémultiplié"""
    A = AMB[plan]; x = O["P"][..., 0]; fo, te = humeur(plan, t); g = f4(fo / C.CIELS[plan]["force"]) * te / np.array(C.CIELS[plan]["teinte"], f4); on = allumage(t) if plan == "a14" else np.ones(N.N_LAMPES); xs = np.linspace(-30, 95, 500); k = np.exp(-((xs[:, None] - N.LAMPES_NOM[:, 0]) / 2.6) ** 2) + 1e-9; q = (k * on).sum(1) / k.sum(1); q = np.where(xs < N.NOM_X[0] - 7, 1.0, q); p = np.interp(x, xs, q).astype(f4) * f4(A["lampe"] * _env("K_LAMPE", 1.0)); cl = O["L"]["ciel"]
    if plan == "a14": lettre = _pas(O["plus"]["m"].mean(-1), .10, .45) * _pas(x, N.NOM_X[0] - 2, N.NOM_X[0] - 1) * (O["P"][..., 2] < 8) * (O["P"][..., 1] < -5); cl = cl * (1 - f4(.55) * lettre * np.clip(1 - np.interp(x, xs, q), 0, 1).astype(f4))[..., None]      # le nom peint reste discret tant que ses lampes dorment
    lp = O["L"]["lampes"]; so = f4(_env("K_SATIN", .55)) * (1 - _pas(O["plus"]["m"].mean(-1), .06, .22)).astype(f4)[..., None]; lp = lp * (1 - so) + so * lp.mean(-1, keepdims=True) * f4(1.15) * (K.CHAUD / K.CHAUD.mean()).astype(f4)      # lampe chaude sur peinture bleue : le satin du vernis renvoie la couleur de la lampe, la tôle ne verdit pas
    if plan == "a16": cl = cl * np.array((.80, 1.0, 1.36), f4) * f4(1.45)            # à l'aube, le ciel derrière nous est encore froid : la coque garde son bleu
    im = cl * g + lp * p[..., None] + O["L"]["etoile"] * (tache(O["monde"], t) * f4(A["etoile"] * _env("K_ETOILE", 9.0)))[..., None]; 
    if plan in ("a14", "a16"):                                                       # le texte que A15 montre de près : même peinture crème que le nom, sans lampe pour l'éclairer
        q = (_pays(x, O["P"][..., 2]) * (O["P"][..., 1] < -5)).astype(f4)[..., None]
        if q.max() > 0: E_ = cv2.GaussianBlur(im.mean(-1), (0, 0), 1.2 * im.shape[1] / 1600) / np.maximum(cv2.GaussianBlur(O["plus"]["m"].mean(-1), (0, 0), 1.2 * im.shape[1] / 1600), .02); im = im * (1 - q) + q * (E_[..., None] * f4(_env("K_PAYS", .36)) * np.array((.94, .99, 1.07), f4))
    if plan == "a14":                                                                # la vague d'étrave monte un peu sur la tôle ; un mince liseré remué tout le long
        z = O["P"][..., 2]; b = .6 * _bruit(x * .42 - 1.4 * t, z * 1.9 + .8 * t) + .4 * _bruit(x * 1.3 - 4.0 * t, z * 3.7 + 1.1 * t); b2 = _bruit(x * .16 - .5 * t, z * .3); av = np.maximum(80.2 - x, -3); H_ = (.46 * np.exp(-((av - 1.6) / 2.6) ** 2) + .15 * np.exp(-((av - 8) / 6.0) ** 2) + .05) * (.55 + .9 * b2); m = _pas((H_ - z) / .30, 0, 1) * _pas(b + .22 * np.exp(-((av - 1.5) / 4.0) ** 2), .40, .66) * (av > -2.6) * O["alpha"]; m = (m * .85).astype(f4)[..., None]; im = im * (1 - m) + m * ecume(plan, t)
    sec = _pas(O["P"][..., 2], -.07, .07).astype(f4) if plan == "a14" else np.where(O["P"][..., 1] < 12.5, _pas(O["P"][..., 2], -.07, .07), 1).astype(f4)      # sous la flottaison, c'est l'eau qu'on voit
    return np.dstack([im * sec[..., None], O["alpha"] * sec]).astype(f4)
# ---------------------------------------------------------------- la mer du port
_TAPS = np.array([(0, 0), (.62, .35), (-.62, -.35), (.2, -1.0), (-.2, 1.0), (1.25, -.45), (-1.25, .45), (1.0, 1.2), (-1.0, -1.2)]); _POIDS = np.array([1.0, .85, .85, .7, .7, .5, .5, .4, .4])
def _echant(im4, cam, P, h, w, long=False):
    """image (h, w, 4) lue là où la caméra voit les points P ; long : l'objet (le navire) continue hors du cadre, on prolonge le bord"""
    x, y, _ = Q.R.project(P.astype(f4), cam, h, w); return _lit(im4, np.clip(x, 1, w - 2) if long else x, y, cv2.BORDER_CONSTANT)
def etrave_ondes(e, plan, t):
    """vague d'étrave modeste et bande remuée le long de la coque : penchent l'eau avant les reflets ; rend l'écume (0..1)"""
    M = C.matrice(C.navire(plan, t)); Pl = np.stack([e.X, e.Y, np.zeros_like(e.X)], -1); L = Q._depuis(Pl, M); x, y = L[..., 0], L[..., 1]; av = 80.5 - x; ex = np.abs(y) - N.demi(x, np.zeros_like(x)); ex = np.where(av < 0, np.hypot(np.maximum(-av, 0), y), ex); u = 1.0 if plan == "a14" else 0.0; g = np.sign(y); vx, vy = M[0, 0], M[1, 0]      # sens de la marche
    A = u * .10 * np.exp(-np.maximum(av, 0) / 42) * _pas(av, -1.5, 4) * (av < 120); z = 0
    for k, q in ((0, 1.0), (1, .62), (2, .36)): v = (ex - .235 * np.maximum(av, 0) + k * 4.4 - .4) / (1.25 + .012 * np.maximum(av, 0)); z = z + q * np.exp(-v * v) * v
    nl = np.stack([.23 * np.ones_like(g), g * .97], -1); nx, ny = nl[..., 0] * M[0, 0] + nl[..., 1] * M[0, 1], nl[..., 0] * M[1, 0] + nl[..., 1] * M[1, 1]; s = A * z * 2.0; e.su += (s * (nx * e.cx + ny * e.cy)).astype(f4); e.sv += (s * (-nx * e.cy + ny * e.cx)).astype(f4); b = np.exp(-np.maximum(ex, 0) / 1.6) * (x > -90) * (ex > -1.0); e.vu *= (1 + 2.5 * u * b).astype(f4)
    r = _bruit(e.X * .9 - 3.0 * t * vx * .9, e.Y * .9 - 3.0 * t * vy * .9) if u else 0; m = np.exp(-(np.maximum(ex, 0) / (.75 + .030 * np.maximum(av, 0))) ** 2) * np.exp(-np.maximum(av, 0) / 16) * _pas(av, -1.6, 1.0); m2 = np.exp(-(np.maximum(ex, 0) / .7) ** 2) * .30 * (av > 0) * (x > -90); r = .55 * r + .45 * (_bruit(e.X * 2.6 - 7.8 * t * vx, e.Y * 1.3 - 7.8 * t * vy) if u else 0); return np.clip((m * .95 + m2) * u * _pas(r, .42, .70), 0, .9).astype(f4)
def _bruit(X, Y):
    if "br" not in _c: g = np.random.default_rng(9); _c["br"] = sum(cv2.resize(np.pad(g.random((n, n)).astype(f4), ((0, 1), (0, 1)), "wrap"), (257, 257), interpolation=cv2.INTER_CUBIC)[:256, :256] * p for n, p in ((8, .4), (24, .35), (64, .25)))
    b = np.pad(_c["br"], ((0, 2), (0, 2)), "wrap"); return cv2.remap(b, np.mod(X * 8, 256).astype(f4), np.mod(Y * 8, 256).astype(f4), cv2.INTER_LINEAR)
def mer(plan, t, cam, h, w, libre, NV, PL):
    """(h, w, 3) la mer, et sa couverture. libre : part de chaque pixel qui voit dehors ; NV, PL : (image éclairée (h, w, 4), pose) du navire et du bateau pilote, pour leurs reflets"""
    A = AMB[plan]; d, o = cam_rays(cam, h, w); bas = np.clip(-d[..., 2] / .0012, 0, 1); masque = bas * (libre > .004); e = Eau(cam, h, w, t, masque, force=A["force"], vent=.55, rug=.045); S = np.zeros((h, w, 3), f4)
    if e.vide: return S, bas, e
    ec = etrave_ondes(e, plan, t); y0, y1 = e.y0, e.y1; se = e.eau > .004; g = lambda q: q[se]; cx, cy, ct, st, su0, sv0, du, dv, X, Y, ec = (g(q) for q in (e.cx, e.cy, e.ct, e.st, e.su, e.sv, np.sqrt(e.vu), np.sqrt(e.vv), e.X, e.Y, ec)); W3 = np.stack([X, Y, np.zeros_like(X)], -1).astype(f4); Vx, Vy, Vz = cx * ct, cy * ct, st; acc, pw = 0, 0
    corps = []
    for im4, pose, typ in [q for q in ((*PL, "pilote") if PL else None, (*NV, "navire") if NV else None, (*NV, "quai") if NV and plan == "a16" else None) if q]:
        lo = cv2.GaussianBlur(im4, (0, 0), .8 * w / 1600); corps.append((lo, np.asarray(pose, f4), typ, Q._depuis(W3, pose)))
    for (a, b), p in zip(_TAPS, _POIDS):
        su, sv = su0 + f4(a) * du, sv0 + f4(b) * dv; nx, ny = -su * cx + sv * cy, -su * cy - sv * cx; nn = 1 / np.sqrt(nx * nx + ny * ny + 1); co = (Vx * nx + Vy * ny + Vz) * nn; q = f4(p) * np.maximum(co / nn, .004); co = np.clip(co, .004, 1); rx, ry, rz = 2 * co * nx * nn - Vx, 2 * co * ny * nn - Vy, np.abs(2 * co * nn - Vz) + 1e-4; F = .02 + .98 * (1 - co) ** 5; D = np.stack([rx, ry, rz], -1).astype(f4); c = ciel(plan, D, t, True)
        for lo, M, typ, Pl in corps[::-1]:                                           # du plus loin au plus proche
            r = D @ M[:3, :3]; ry_ = np.maximum(r[..., 1], 1e-3)
            if typ == "navire":
                s = (-12.0 - Pl[..., 1]) / ry_
                for _ in range(3): x, z = Pl[..., 0] + r[..., 0] * s, Pl[..., 2] + r[..., 2] * s; s = np.maximum((-N.demi(np.clip(x, -89, 88), np.clip(z, 0, 13)) - Pl[..., 1]) / ry_, 0)
                x, z = Pl[..., 0] + r[..., 0] * s, Pl[..., 2] + r[..., 2] * s; ok = ((r[..., 1] > .02) & (z < 45) & (x > -95)) * (1 - _pas(x - N.etrave(z), -.4, 1.6)).astype(f4)
            elif typ == "quai":                                                       # A16 : le mur du quai (y = 14, haut de 3 m) ; son bord s'efface en douceur, sinon chaque facette d'eau ferait un point
                s = np.maximum((14.0 - Pl[..., 1]) / ry_, 0); ok = ((r[..., 1] > .02) & (Pl[..., 1] < 13.9)) * (1 - _pas(Pl[..., 2] + r[..., 2] * s, 1.6, 5.0)).astype(f4)
            else: s = -Pl[..., 1] / ry_; ok = ((r[..., 1] > .02) & (s > 0)) * (1 - _pas(np.abs(Pl[..., 0] + r[..., 0] * s), 5.7, 7.0)).astype(f4); s = np.maximum(s, 0)      # la coque va de -5,6 à 6 m : au-delà, plus de reflet (coupé net, celui du sillage faisait un carré)
            H_ = W3 + D * s[..., None].astype(f4)
            if typ != "pilote": H_[..., 2] = np.clip(H_[..., 2], .35, 2.7 if typ == "quai" else 99)              # juste au pied de la coque, lire la tôle et non l'eau : pas de fil de ciel
            v = _echant(lo, cam, H_, h, w, typ != "pilote") * ok[..., None]; c = c * (1 - v[..., 3:]) + v[..., :3]
        acc = acc + c * (F * q)[..., None]; pw = pw + q
    im = acc / pw[..., None]; fo, te = humeur(plan, t); im = im + A["mer"] * te * f4(fo / .25); im = im * (1 - ec[..., None]) + ec[..., None] * ecume(plan, t); S[y0:y1][se] = im; return S, bas, e
# ---------------------------------------------------------------- tout ensemble
def _menage(O, cam, h, w):
    """bateau pilote : efface le montant de la vitre, large d'un pixel, qui se brisait en pointillés devant la cabine éclairée ; rend au sillage le gris de l'écume (il renvoyait le bleu du ciel et faisait un trait vif)"""
    a, b = (bord(cam, Q._vers(np.array([(-.67, -1.16, z)]), O["pose"])[0], h, w) for z in (1.9, 3.2)); L = {k: v.copy() for k, v in O["L"].items()}; e = w / 1600; r = max(2.0, 3.2 * e)
    if a[2] > 1 and 8 < a[0] < w - 8 and abs(a[1] - b[1]) > 4:
        for y in range(max(0, int(min(a[1], b[1]))), min(h, int(max(a[1], b[1])) + 1)):
            xc = a[0] + (y + .5 - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) - .5; i, j = int(xc - r), int(xc + r) + 1
            if i < 1 or j > w - 2 or min(O["L"]["lampes"][y, i].mean(), O["L"]["lampes"][y, j].mean()) < .10: continue
            u = np.linspace(0, 1, j - i + 1, dtype=f4)[:, None]
            for v in L.values(): v[y, i:j + 1] = v[y, i] * (1 - u) + v[y, j] * u
    k = (_pas(-O["P"][..., 0], 5.55, 5.70) * _env("K_SILLAGE", 1.0)).astype(f4)[..., None]; return dict(O, L=L, sillage=k)      # tout ce qui est derrière le tableau arrière est de l'écume
def dehors(plan, t, cam, h, w, libre):
    """ce qu'on verrait sans la salle"""
    A = AMB[plan]; d, o = cam_rays(cam, h, w); a_, b_ = K.eclat(t); jn = "navire14" if plan == "a14" else "navire16"; ON, OP = objet(jn, t, cam, h, w), objet("pilote", t, cam, h, w) if plan == "a14" else None; fond = ciel(plan, d, t) + etoiles(plan, t, cam, h, w, max(a_, b_)); air = ciel(plan, np.stack([d[..., 0], d[..., 1], np.full_like(d[..., 0], .02)], -1), t, True) * f4(.85)
    vo = lambda D: (1 - np.exp(-D / f4(A["brume"]))).astype(f4)[..., None]; NV = PL = None; Pn = np.full((h, w), 1e7, f4)
    if ON:
        I = coque(plan, t, ON)
        if plan == "a16": I[..., :3] += eclaire(ON["monde"], ON["plus"]["n"], ON["plus"]["m"], grappe(t)[2], _env("W_GRAPPE", 9000.), K.CHAUD) * I[..., 3:]
        Dn = np.linalg.norm(ON["monde"] - o, axis=-1).astype(f4); v = vo(Dn); I[..., :3] = I[..., :3] * (1 - v) + air * v * I[..., 3:]; NV = (I, ON["pose"]); Pn = np.where(I[..., 3] > .02, Dn, 1e7).astype(f4)
    if OP: OP = _menage(OP, cam, h, w); fo, te = humeur(plan, t); g = f4(fo / C.CIELS[plan]["force"]) * te / np.array(C.CIELS[plan]["teinte"], f4); q = OP["L"]["ciel"] * g + OP["L"]["lampes"] * f4(_env("K_PILOTE", 1.0)) + OP["L"]["etoile"] * np.array((.42, .36, .34), f4) * (tache(OP["monde"], t) * f4(A["etoile"] * _env("K_ETOILE", 9.0)))[..., None]; E_ = ecume(plan, t); k = OP["sillage"]; q = q * (1 - k) + k * q.mean(-1, keepdims=True) * E_ / E_.mean(); PL = (np.dstack([q, OP["alpha"]]).astype(f4), OP["pose"])
    S, bas, e = mer(plan, t, cam, h, w, libre, NV, PL); Dm = (o[2] / np.maximum(-d[..., 2], 1e-5)).astype(f4); v = vo(np.minimum(Dm, 3e4)); S = S * (1 - v) + air * v
    if not e.vide:
        on = allumage(t) if plan == "a14" else np.ones(N.N_LAMPES); M = C.matrice(C.navire(plan, t)); Pl = Q._vers(N.LAMPES_NOM, M); S += e.lampes(Pl, (on * _env("W_REFLET", 7.0) * A["lampe"])[:, None] * K.CHAUD, gros=.25)
        if PL: X = [BP.monde(np.array(f[0]), C.pilote(t))[0] for f in BP.FEUX.values()]; J = np.array([f[1] for f in BP.FEUX.values()]) * np.array((.06, .30, .06, 1.2))[:, None]; S += e.lampes(np.array(X), J, gros=.12)
    im = rive(plan, t, d, fond * (1 - bas[..., None]) + S * bas[..., None])
    if NV: im = im * (1 - NV[0][..., 3:]) + NV[0][..., :3]
    if PL: im = im * (1 - PL[0][..., 3:]) + PL[0][..., :3]; Dp = np.where(PL[0][..., 3] > .3, np.linalg.norm(OP["monde"] - o, axis=-1), 1e7).astype(f4)
    D = np.minimum(Pn, Dp) if PL else Pn; F = 0
    if NV:
        L = Q._vers(N.LAMPES_NOM + np.array((0, .25, -.10)), C.matrice(C.navire(plan, t))); on = allumage(t) if plan == "a14" else np.ones(N.N_LAMPES); F = points(cam, h, w, L, (on * 5.0 * A["lampe"])[:, None] * K.CHAUD, D, .10, tol=3.0); T = [np.array(v[0]) for v in N.FEUX.values()]; J = np.array([v[1] for v in N.FEUX.values()]); F = F + points(cam, h, w, Q._vers(np.array(T), C.matrice(C.navire(plan, t))), J * f4(1.6), D, .12, tol=3.0)
        if plan == "a16":                                                            # les vingt-quatre hublots, chacun à la couleur de son tissu, et les trois lampes du quai
            Mn = C.matrice(C.navire(plan, t)); F = F + points(cam, h, w, Q._vers(N.HUBLOTS + np.array((0, .3, 0)), Mn), TEINTES_HUB * K.CHAUD * f4(_env("W_HUB", .62)), D, .27, tol=3.0) + points(cam, h, w, Q._vers(np.array(C.FEUX_QUAI), Mn), np.tile(K.CHAUD * f4(_env("W_QUAI", 2.2)), (3, 1)), D, .11, tol=2.5)
    if PL: F = F + points(cam, h, w, np.array([BP.monde(np.array(f[0]), C.pilote(t))[0] for f in BP.FEUX.values()]), np.array([f[1] for f in BP.FEUX.values()]) * np.array((1, 1, .35, 1.6))[:, None], Dp, [f[2] for f in BP.FEUX.values()], tol=.6)
    if plan == "a16":                                                                # la grappe descend, pendue au chariot du portique
        OG = objet("panier16", t, cam, h, w); G_, fg, FO = grappe(t); M = _pose("panier16", t); gris = air.mean((0, 1)) * .22; k_ = _env("K_GRAPPE", .40)
        for sx in (-.235, .235):                                                     # quatre brins, du moufle au chariot
            for sy in (-.055, .055): A_ = Q._vers(np.array([(sx, sy, 4.62)]), M)[0]; B_ = A_ + np.array((sx * .4, sy, 0)); B_[2] = C.Z_CHARIOT; ligne(im, cam, A_, B_, .05, gris)
        if OG: fo, te = humeur(plan, t); g = f4(fo / C.CIELS[plan]["force"]) * te / np.array(C.CIELS[plan]["teinte"], f4); q = OG["L"]["ciel"] * g + OG["L"]["lampes"] * f4(1.0 * k_) + OG["L"]["etoile"] * (tache(OG["monde"], t) * f4(A["etoile"] * _env("K_ETOILE", 9.0)))[..., None]; dg = np.linalg.norm(OG["monde"] - o, axis=-1); vu = (dg < Pn + 1.0) * OG["alpha"] * (OG["P"][..., 2] > -.4) * (OG["P"][..., 2] < 4.75); im = im * (1 - vu[..., None]) + q * (vu / np.maximum(OG["alpha"], 1e-3))[..., None]
        q = points(cam, h, w, G_, (fg * _env("COEUR", .80) * k_)[:, None] * np.array((1, .52, .15)), Pn, .11, tol=2.0) + points(cam, h, w, G_, (fg * _env("LUEUR", .50) * k_)[:, None] * np.array((1, .46, .09)), Pn, .26, tol=2.0)      # chaque lampe : un coeur doré et une petite lueur ambrée. Plus fort, la courbe du film en faisait des ronds blancs, comme des projecteurs
        ha = cv2.resize(q, (400, int(round(400 * h / w))), interpolation=cv2.INTER_AREA); ha = .6 * cv2.GaussianBlur(ha, (0, 0), 4.0) + .4 * cv2.GaussianBlur(ha, (0, 0), 11.0); im = im + q + cv2.resize(ha, (w, h), interpolation=cv2.INTER_LINEAR) * f4(_env("K_HALO", .20)) * np.array((1, .9, .8), f4)      # l'air humide autour de la charge
    if plan == "a16":                                                                # la cale rayonne quand la grappe y entre : l'air humide au-dessus de la travée prend la couleur des lampes
        q = Q._vers(np.array([(C.X_TRAVEE, 0.0, 11.6)]), C.matrice(C.navire(plan, t))); x_, y_, _ = Q.R.project(q.astype(f4), cam, h, w); gy_, gx_ = np.mgrid[0:h, 0:w].astype(f4); e_ = w / 1600; dx, dy = (gx_ - x_[0]) / (92 * e_), (gy_ - y_[0]) / e_; dedans = float(_pas(C.panier(t)[2], 17.5, 10.5)); lu = np.exp(-dx * dx) * np.where(dy < 0, np.exp(dy / 58), np.exp(-(dy / 16) ** 2)); im = im + (lu * dedans * _env("K_CALE", .30))[..., None].astype(f4) * (K.CHAUD * (1, .95, .9)).astype(f4)
    im = im + F; dm = np.where(bas > .5, Dm, 1e7).astype(f4); im = im + rayons(cam, h, w, t, np.minimum(D, dm), A["faisceau"] * _env("K_RAYON", 1.0)); return im.astype(f4)
def _teintes_hublots():
    """couleur moyenne de chacun des vingt-quatre tissus de A15 (même tirage que bf_a15.py), pour que les hublots vus de loin gardent leurs couleurs"""
    try: import bf_tissus as TI; a = cv2.imread(TI.CH)[..., ::-1].astype(f4) / 255
    except Exception: return np.ones((24, 3), f4)
    H_, W_ = a.shape[:2]; r = []
    for ti in np.random.default_rng(24).permutation(24): i, j = divmod(int(ti), TI.COLS); q = a[i * H_ // TI.RANGS:(i + 1) * H_ // TI.RANGS, j * W_ // TI.COLS:(j + 1) * W_ // TI.COLS].reshape(-1, 3).mean(0) ** 2.2; r.append(q / max(q.max(), 1e-3) * (.55 + .45 * q.mean() / .25))
    return np.clip(np.array(r, f4), .05, 1.3)
TEINTES_HUB = _teintes_hublots(); TEINTES_HUB = (f4(.20) * TEINTES_HUB + f4(.80) * TEINTES_HUB.mean(-1, keepdims=True)) * np.array((1, .93, .77), f4)      # vus de loin, ce sont des fenêtres chaudes : il ne reste qu'une nuance du tissu (vifs, ils passaient pour des voyants rouges et verts)
def voile(cam, h, w, t, air):
    """la vitre : un mince film de sel et de buée, collé au plan incliné du verre (il avance avec la salle) ; presque rien, sauf quand l'étoile passe dessus"""
    d, o = cam_rays(cam, h, w); z0 = C.ZS + C.VITRE_Z0; s = (C.VITRE_Y + C.PENTE * (o[2] - z0) - o[1]) / np.maximum(d[..., 1] - C.PENTE * d[..., 2], .05); X, Z = (o[0] + s * d[..., 0]).astype(f4), (o[2] + s * d[..., 2] - z0).astype(f4); L = C.VITRE_Z1 - C.VITRE_Z0; bas, haut = np.exp(-np.maximum(Z, 0) / .22), np.exp(-np.maximum(L - Z, 0) / .16); cote = np.exp(-np.abs(X - C.MONTANT) / .10)
    film = .35 + .9 * _pas(_bruit(X * .55 + 3.1, Z * .9), .38, .72) + .5 * _bruit(X * 2.3, Z * 5.1 + X * .6); sel = _pas(_bruit(X * 41, Z * 41), .66, .80) * _pas(_bruit(X * 1.7 + 5, Z * 1.7), .40, .70); a_, b_ = K.eclat(t, .20, .5); lueur = air * f4(.020) + K.BLANC.astype(f4) * f4(.0032 * (a_ + .55 * b_)); return (film * (.7 + .8 * bas + .6 * haut + .6 * cote) + .9 * sel * (.4 + bas)).astype(f4)[..., None] * lueur * f4(_env("K_VOILE", .40))
def pose_veilleur(t):
    """(balancement à la tête en m, souffle 0..1) : un homme debout n'est jamais immobile ; périodes qui ne se répètent pas dans un plan"""
    b = .55 * math.sin(2 * math.pi * t / 5.3 + 1.1) + .45 * math.sin(2 * math.pi * t / 8.9 + 4.0) + .18 * math.sin(2 * math.pi * t / 2.7 + .4); s = (t / 4.3 + .15) % 1.0; s = _pas(s, 0, .42) * (1 - _pas(s, .47, .97)); return .0105 * b, float(s)
def appui(t):
    """A16 : au début du plan il pèse sur sa jambe droite (m, à la tête), puis il se redresse lentement de 73 à 77 s : l'étrave ne lui touche plus le visage"""
    return _env("APPUI", .085) * (1 - float(C.pas(t, 73.0, 77.0))) if t >= C.T16 - 1e-6 else 0.0
def vivant(SA, cam, h, w, t):
    """le veilleur respire et se balance à peine (un centimètre à la tête). Blender ne l'a calculé qu'immobile : on l'isole par sa position, on remet derrière lui ce qu'il cache (vitre, appui : des bandes horizontales), on le repose décalé. zt : hauteur au-dessus du sol (m)"""
    k = f4(_env("K_VIVANT", 1.0))
    if not k: return SA
    P, al = SA["P"], SA["alpha"]; q = (P[..., 0] > C.VEILLEUR[0] - .34) & (P[..., 0] < C.VEILLEUR[0] + .52) & (np.abs(P[..., 1] - C.VEILLEUR[1]) < .22) & (al > .9); xs = np.where(q.any(0))[0]; ys = np.where(q.any(1))[0]
    if len(xs) < 9: return SA
    m = max(8, w // 40 if t >= C.T16 - 1e-6 else w // 100); x0, x1, y0, y1 = max(0, xs[0] - m), min(w, xs[-1] + m + 1), max(0, ys[0] - m), min(h, ys[-1] + m + 1); z = np.s_[y0:y1, x0:x1]; q, a = q[z].astype(np.uint8), al[z].astype(f4); n = max(3, w // 400); H, W = q.shape
    f = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((2 * n + 1, 1), np.uint8)) > q; j = np.arange(H)[:, None]; g = np.maximum.accumulate(np.where(q > 0, j, -10 ** 6), 0); d = np.minimum.accumulate(np.where(q > 0, j, 10 ** 6)[::-1], 0)[::-1]; hb = np.clip(np.where(f, np.where(j - g <= d - j, g, d), j), 0, H - 1); i = np.arange(W)[None]; a = a[hb, i]; q = np.where(f, 1, q).astype(np.uint8)      # fil clair de l'appui qui traversait son bras (un pixel de haut) : on lit la ligne voisine
    M = (q > 0) | ((cv2.dilate(q, np.ones((2 * n + 1,) * 2, np.uint8)) > 0) & (a <= .9))
    libre = ~(cv2.dilate(M.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0); g = np.maximum.accumulate(np.where(libre, i, -10 ** 6), 1); d = np.minimum.accumulate(np.where(libre, i, 10 ** 6)[:, ::-1], 1)[:, ::-1]; v = np.where(i - g <= d - i, g, d); v = np.clip(np.where(libre, i, v), 0, W - 1); r = np.arange(H)[:, None]      # voisin le plus proche sur la même ligne
    pm = cam["fx"] * w / (C.VEILLEUR[1] - np.asarray(cam["matrix"])[1, 3]); X, Y = Q.R.grid(H, W); _, ref, _ = Q.R.project(np.array([[(C.VEILLEUR[0], C.VEILLEUR[1], C.ZS)]], f4), cam, h, w); zt = (float(ref[0, 0]) - Y - y0) / pm; bal, so = pose_veilleur(t)
    dx = k * pm * (appui(t) * np.clip(zt / 1.72, 0, 1.1) + bal * np.clip(zt / 1.72, 0, 1.1) ** 1.3 + .0035 * so * np.clip((X + x0 - (.5 * (xs[0] + xs[-1]))) / (.25 * pm), -1.2, 1.2) * _pas(zt, .85, 1.15) * (1 - _pas(zt, 1.36, 1.48))); dy = -k * pm * .0062 * so * _pas(zt, .92, 1.42)
    F = M.astype(f4); lire = lambda c: cv2.remap(c.astype(f4), (X - dx).astype(f4), (Y - dy).astype(f4), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); fa = np.clip(lire(F * a), 0, 1); al = al.copy(); al[z] = fa + (1 - fa) * a[r, v]; L = {}
    for nom, c in SA["L"].items(): c = c.copy(); o = c[z][hb, i]; c[z] = np.maximum(lire(o * F[..., None]), 0) + (1 - fa)[..., None] * o[r, v]; L[nom] = c
    return dict(SA, L=L, alpha=al)
def _lisiere(SA, w):
    """au bord droit, sous le haut du cadre, une ligne d'un pixel s'allumait et s'éteignait toutes les douze images (vue d'une seule des deux images calculées) : le bois du cadre y prend la couleur de ce qui est juste à gauche"""
    e = w / 1600; y0, y1, x0, n = int(24 * e), int(56 * e), int(1544 * e), max(3, int(14 * e)); al = SA["alpha"].copy(); L = {k: v.copy() for k, v in SA["L"].items()}
    for y in range(y0, y1):
        if al[y, x0 - n:x0].min() < .6: continue
        al[y, x0:] = al[y, x0 - n:x0].mean()
        for v in L.values(): v[y, x0:] = v[y, x0 - n:x0].mean(0)
    return dict(SA, alpha=al, L=L)
def image(plan, t, w=1600, h=670, sans=()):
    """image linéaire de l'instant t"""
    A = AMB[plan]; u = C.avance(plan, t); cam = C.camera(u, w, h); SA = vivant(objet("salle", u, cam, h, w), cam, h, w, t) if "salle" not in sans else None; SA = _lisiere(SA, w) if SA is not None and plan == "a14" else SA; libre = np.ones((h, w), f4) if SA is None else np.clip(1 - SA["alpha"], 0, 1); im = dehors(plan, t, cam, h, w, libre)
    if SA is None: return im
    im = im + voile(cam, h, w, t, ciel(plan, np.array([[(0, 1, .15)]], f4), t, True)[0, 0])
    lu = SA["L"]["lampes"].mean(-1, keepdims=True); bois = (lu + (SA["L"]["lampes"] - lu) * f4(_env("BOIS_SAT", .74))) * f4(_env("BOIS", .85))      # bois patiné : moins orange, un peu plus sombre (remarque du réalisateur sur A09)
    a_, b_ = K.eclat(t, .20, .5); fo, te = humeur(plan, t); g = f4(fo / C.CIELS[plan]["force"]) * te / np.array(C.CIELS[plan]["teinte"], f4); L = SA["L"]; cl = L["ciel"] if plan == "a14" else L.get("aube", L["ciel"]); sal = cl * g * f4(A["salle"] * _env("K_SALLE", 1.0)) + bois * f4(A["rampe"] * _env("K_RAMPE", 1.0)) + L["etoile"] * f4((a_ + .55 * b_) * A["etoile"] * _env("K_SALLE_ETOILE", .05)); im = im * libre[..., None] + Q.trait(sal.astype(f4), SA["alpha"].astype(f4)); return V.poser(im.astype(f4), cam, plan, t, gain=A["rampe"] * _env("K_RAMPE", 1.0))
def developper(im, plan):
    im = bloom(im.astype(f4), .10, (2, 6, 20, 70), 40); return to_display(vignette(im, .16), "AgX - Medium High Contrast", AMB[plan]["expo"] + _env("EXPO", 0))
def fini(E, cam, f, d): return developper(image("a14", K.temps("a14", f), *reversed(E["rgb"].shape[:2])), "a14")
if __name__ == "__main__":
    import time; plan = sys.argv[1]; w, h = (int(x) for x in sys.argv[3].split("x")); o = sys.argv[4] if len(sys.argv) > 4 else os.path.join(K.RACINE, "epreuves", "bf_" + plan); os.makedirs(o, exist_ok=True)      # essai : bf_a14_fini.py a14 63.5,65,68 960x402 [dossier]
    for t in (float(x) for x in sys.argv[2].split(",")): t0 = time.time(); im = image(plan, t, w, h, os.environ.get("SANS", "").split(",")); p = os.path.join(o, "t%05.2f_%d.png" % (t, w)); cv2.imwrite(p, (developper(im, plan)[..., ::-1] * 255 + .5).astype(np.uint8)); print(p, "%.1f s" % (time.time() - t0), flush=True)
