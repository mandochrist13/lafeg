"""Finition du plan A06 : ciel vrai, brume légère, faisceaux, étoile, lampes et leurs reflets, sillage."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *; import bf_commun as K, bf_a06_commun as C; from bf_etoile import *; from bf_reflets import *; from bf_pilote import FEUX, monde
GRAIN = .010; _c = {}
def ciel(cam, H, W, elev):
    """le vrai ciel de Libreville vu vers le nord (étoiles et Voie lactée), sur le dégradé commun"""
    cle = (H, W, round(elev, 4))
    if cle not in _c:
        import bl_ciel
        if "ciel" not in _c: _c["ciel"] = bl_ciel.Ciel()
        k = W / 1600; dy = int(round(C.DECENTRE * W)); H2 = H + 2 * abs(dy); im, d, _ = _c["ciel"].vue(0.0, elev, 2 * math.degrees(math.atan(18 / C.FOC)), W, H2, lst=13.2, voie=.9, haze=0.0, expo=1.0, psf=.60 * max(.8, k)); im, d = im[:H], d[:H]      # le décentrement montre le haut de l'image
        im = np.maximum(im - np.array([.0010, .0020, .0050], f4), 0) * 1.5 * _pas(d[..., 2:], .015, .16); _c[cle] = (C.ciel(d[..., 2]).astype(f4), im.astype(f4))
        for q in [q for q in _c if q not in (cle, "ciel", "decor")]: del _c[q]
    return _c[cle]
def _pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def proche(D, al):
    """distance de ce qui couvre le pixel, même si peu (bords des feuilles, câbles)"""
    q = np.where((al > .02) & (D < 1e6), D, 1e7).astype(f4); return cv2.erode(q, np.ones((3, 3), np.uint8))
def etat_etoile(t):
    """(rayon des branches pour 1600 px, force, extinction vers les pointes) : éblouissement immense au départ, qui se resserre dès que le faisceau nous a dépassés ; bat ensuite avec l'horloge du film"""
    a, b = K.eclat(t); u = 1 - C.pas(t, 31.95, 32.95); return 152 + 300 * u * (.72 + .28 * a) + (1 - u) * (62 * a + 22 * b), .62 + .52 * u * (.45 + .55 * a) + (1 - u) * (.72 * a + .24 * b), 1.6 + .9 * u
_n = {}
def nappes(H, W, t):
    """air pas tout à fait égal : grandes nappes douces qui glissent lentement, pour que les faisceaux ne soient pas des rubans parfaits"""
    if "g" not in _n: r = np.random.default_rng(4); _n["g"] = sum(cv2.resize(r.random((n, 2 * n)).astype(f4), (1024, 512), interpolation=cv2.INTER_CUBIC) * p for n, p in ((5, .50), (11, .30), (26, .20)))
    g = _n["g"]; w, h = 1024, 512; X, Y = np.meshgrid((np.arange(W) / W * 640 + 40 + 11 * (t - 31)).astype(f4), (np.arange(H) / W * 640 + 60 + 3 * (t - 31)).astype(f4)); return .55 + .90 * cv2.remap(g, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def sillage(e, t, im):
    """vague d'étrave en V et remous : penchent l'eau avant les reflets des lampes, et font jouer le reflet du ciel"""
    if e.vide: return
    B = C.bateau(t); a = math.radians(B[2]); u = (math.sin(a), math.cos(a)); lg = 11.6 * C.ECH_B; dx, dy = e.X - f4(B[0]), e.Y - f4(B[1]); av = lg / 2 - (dx * u[0] + dy * u[1]); db = -dx * u[1] + dy * u[0]; g = np.sign(db); ok = (av > 0) & (av < 70) & (np.abs(db) < 24); ex = np.abs(db) - (.35 + .24 * np.maximum(av, 0)); la = 1.0 + .018 * np.maximum(av, 0)
    A = .17 * np.exp(-np.maximum(av, 0) / 26) * _pas(av, 0, 3) * ok; z = A * sum(q * np.exp(-((ex + k * 2.1 * la) / la) ** 2) * ((ex + k * 2.1 * la) / la) * 2.2 for k, q in ((0, 1.0), (1, .7), (2, .4))); nx, ny = -u[1] * g, u[0] * g; du, dv = (z * (nx * e.cx + ny * e.cy)).astype(f4), (z * (-nx * e.cy + ny * e.cx)).astype(f4); e.su += du; e.sv += dv; rm = np.exp(-(db / (1.5 + .04 * np.maximum(av - lg, 0))) ** 2) * _pas(av - lg, -.5, 2) * np.exp(-np.maximum(av - lg, 0) / 24) * ok; e.vu *= (1 + 2.0 * rm).astype(f4); im[e.y0:e.y1] *= (1 + np.clip(-3.2 * du, -.45, .9) * e.eau)[..., None]
def miroir(cam, e, H, W, an, nap):
    """reflet des faisceaux du ciel sur la mer : vus par une caméra renversée sous l'eau, étalés par les vagues"""
    if e.vide: return 0
    M = np.array(cam["matrix"], float); M[2] *= -1; q = 3; h, w = H // q, W // q; F = faisceaux(dict(cam, matrix=M.tolist()), h, w, C.F, an, None, force=.44).astype(f4); k = W / 1600 / q; F = cv2.GaussianBlur(F, (0, 0), 16 * k, sigmaY=95 * k, borderType=cv2.BORDER_REPLICATE); F = cv2.resize(F, (W, H), interpolation=cv2.INTER_LINEAR)[e.y0:e.y1] * nap[e.y0:e.y1, :, None]
    dev = _pas(e.X, C.MAISON[0] - 4, C.MAISON[0] + 2) * (1 - _pas(e.X, C.MAISON[0] + C.LG, C.MAISON[0] + C.LG + 8)); return F * (e.eau * (.46 - .20 * dev) * np.clip(1 + 5.0 * e.su, .25, 2.6))[..., None]
def bouge(im, t, W, H):
    """flou de bougé de la bascule (obturateur à 180°) : la caméra tourne sans se déplacer, l'image glisse donc d'un bloc"""
    c0, c1, c = C.camera(t - .25 / 24), C.camera(t + .25 / 24), C.camera(t); y = lambda q: bord(q, C.F, H, W)[1]; n = int(min(15, math.ceil(abs(y(c1) - y(c0)) / 1.2)))
    if n < 2: return im
    M = np.asarray(c["matrix"], f4)[:3, :3]; acc = 0
    for u in (np.arange(n) + .5) / n * .5 - .25: R, _ = cam_rays(C.camera(t + u / 24, W, H), H, W); v = R.astype(f4) @ M; z = np.maximum(-v[..., 2], 1e-4); acc = acc + cv2.remap(im, ((v[..., 0] / z * c["fx"] + .5) * W - .5).astype(f4), (H / 2 - (v[..., 1] / z * c["fx"] - c["shift"][1]) * W - .5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return acc / n
def decor():
    """la toile du décor immobile : {couche: (h, w, 3)}, couverture, position"""
    if "decor" not in _c: Z = {n: np.load(os.path.join(C.DECOR, n + ".npz")) for n in C.COUCHES}; P = Z["nuit"]["pos"].astype(f4); x, y, z = C.MAISON; d = (P[..., 0] > x + C.LG + 2.4) & (P[..., 1] > y + 2.1) & (P[..., 1] < y + 9.5) & (P[..., 2] < z + 3.3) & (P[..., 2] > .2); _c["decor"] = ({n: Z[n]["rgb"].astype(f4) * (1 if n == "nuit" else ~d[..., None]) for n in C.COUCHES}, Z["nuit"]["alpha"].astype(f4), P)      # d : la pièce éclairée de l'aile, qui n'a que sa propre lampe
    return _c["decor"]
def assemble(E, cam, t):
    """image où seuls l'eau et le bateau ont été calculés : on pose dessus le décor immobile, éclairé comme à l'instant t et recadré selon la bascule"""
    L, A, P = decor(); Hc, Wc = A.shape; H, W = E["alpha"].shape; c = C.toile(); M = np.asarray(c["matrix"], f4)[:3, :3]; R, _ = cam_rays(cam, H, W); v = R.astype(f4) @ M; z = np.maximum(-v[..., 2], 1e-4); mx = ((v[..., 0] / z * c["fx"] - c["shift"][0] + .5) * Wc - .5).astype(f4); my = (Hc / 2 - (v[..., 1] / z * c["fx"] - c["shift"][1]) * Wc - .5).astype(f4)
    a, b = C.lampes(t); g, e = C.feu(t)
    def poids(X, x, w): k = np.exp(-((X[..., None] - x.astype(f4)) / 1.9) ** 2) + 1e-9; return ((k * w.astype(f4)).sum(-1) / k.sum(-1))[..., None]
    x_ = np.linspace(-75, 5, 400).astype(f4); q = lambda x, w: np.interp(P[..., 0], x_, poids(x_, x, w)[:, 0]).astype(f4)[..., None]; S = L["nuit"] + L["feu"] * f4(g) + L["eclat"] * f4(e) + L["corniche"] * (q(C.P_A[:, 0], a) if a.max() > 0 else 0) + L["ligne"] * (q(C.P_B[:, 0], b) if b.max() > 0 else 0)
    k = max(0.0, .40 * Wc / C.TOILE[0] * 1600 / W); S = cv2.GaussianBlur(np.dstack([S, A]), (0, 0), k) if k > .3 else np.dstack([S, A]); S = np.maximum(cv2.remap(S, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT), 0); Ps = cv2.remap(P, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT); S *= 1 - (np.clip(E["alpha"], 0, 1) * (1 - _pas(Ps[..., 2], .12, .40)))[..., None]; sa = np.clip(S[..., 3], 0, 1); return dict(E, rgb=S[..., :3] + E["rgb"], alpha=np.clip(sa + E["alpha"], 0, 1), pos=np.where((E["alpha"] > sa)[..., None], E["pos"], Ps))
def en_bande(E, cam):
    """vrai si cette image n'a été calculée que pour l'eau et le bateau (la tour y est vide)"""
    H, W = E["alpha"].shape; x, y, _ = bord(cam, (0, -1.9, 26.0), H, W); return os.path.exists(os.path.join(C.DECOR, "ligne.npz")) and E["alpha"][int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))] < .5
def fini(E, cam, f, d):
    t = C.T(f); H, W = E["rgb"].shape[:2]; k = W / 1600
    if en_bande(E, cam): E = assemble(E, cam, t)
    al = np.clip(E["alpha"], 0, 1); D = distance(E, cam); Dp = proche(D, al); a_, b_ = K.eclat(t); x, y, z = bord(cam, C.F, H, W); eau = masque_eau(E); fond, et = ciel(cam, H, W, C.bascule(t)); im = E["rgb"] + (1 - al[..., None]) * (fond + et * (1 - .55 * a_))
    # air humide : léger voile bleu avec la distance, un peu plus clair autour du feu
    v = (1 - np.exp(-np.where(Dp < 1e6, Dp, 0) / 1500.))[..., None] * al[..., None] * (1 - eau[..., None]); im = im * (1 - v) + v * (C.ZENITH + C.HORIZON * .8).astype(f4)
    e = Eau(cam, H, W, t, eau, force=C.FORCE, rug=C.RUG); sillage(e, t, im); la, lb = C.lampes(t); g, _ = C.feu(t); im += e.lampes([C.F], [C.W_FEU * g * K.BLANC / (4 * np.pi) * .55], gros=.8, portee=74.0)
    P = np.concatenate([C.P_A, C.P_B]); w_ = np.concatenate([la * 10.5, lb * 5.4]); im += e.lampes(P, w_[:, None] * K.CHAUD / (4 * np.pi), gros=.12); w_ = np.concatenate([la * 95., lb * 20.]); im += points(cam, H, W, P, w_[:, None] * K.CHAUD / (4 * np.pi), D, .055)
    B = C.bateau(t); Q = np.concatenate([monde(np.array(v[0]) * C.ECH_B, B) for v in FEUX.values()]); J = np.array([v[1] for v in FEUX.values()]); im += e.lampes(Q, J * np.array([.02, .14, .05, .65])[:, None], gros=.1); im += points(cam, H, W, Q, J * np.array([1, 1, .35, 1])[:, None], D, [v[2] for v in FEUX.values()], tol=.6)
    an = K.angle(t) + C.CAP; r, fo, net = etat_etoile(t)
    nap = nappes(H, W, t)
    if not e.vide: im[e.y0:e.y1] += miroir(cam, e, H, W, an, nap)
    if not os.environ.get("SANS_ETOILE"): im += (faisceaux(cam, H, W, C.F, an, Dp, force=.44) * al[..., None] + faisceaux(cam, H, W, C.F, an, None, force=.44) * (1 - al[..., None])) * nap[..., None]; im += etoile(H, W, x, y, r * k, fo, net=net)
    im = bouge(im.astype(f4), t, W, H); im = bloom(im, .12, (2, 6, 20, 70), 40); return to_display(vignette(im, .2), "AgX - Medium High Contrast", .3)
