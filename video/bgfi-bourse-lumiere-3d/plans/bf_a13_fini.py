"""Finition de A13 : mélange des huit lumières, étoiles allumées rang par rang, petite avancée de l'appareil (homographie du sol), ombre du cordage, eau du port (bf_a13_eau.py). Une seule image calculée : <dossier>/0001.exr."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import bf_commun as K, bf_a13_commun as P
from bf_debruit import groupes
from bf_a13_eau import Bande
LAITON = [float(x) for x in os.environ.get("LAITON", ".50,1.75,2.0").split(",")]                          # force, contraste, niveau moyen du laiton
GRAIN = .012; R_ = {}; NC = len(P.GRAPPE); f4 = np.float32
def couches(d):
    """les huit lumières nettoyées, les positions, le masque du laiton (tirés de la couleur propre) ; gardées en mémoire"""
    p = d + "/0001.exr"; k = (p, os.path.getmtime(p))
    if R_.get("k") != k:
        G = groupes(p, ["nuit", "etoile", "doux"] + ["c%d" % i for i in range(NC)], True); E = read_exr(p); a = G["albedo"]; o = (a[..., 0] - a[..., 2]) / (a[..., 0] + a[..., 2] + .02); G["laiton"] = smooth_(o, .30, .48) * smooth_(a[..., 0], .20, .34) * (E["pos"][..., 1] < P.RANGS[-1] + .4); G["pos"] = E["pos"]; G["egal"] = egalise(G)
        X, Y = E["pos"][..., 0], E["pos"][..., 1]; q = smooth_(X, -1.60, -1.30) * (Y < P.Y_BORD) * (G["laiton"] < .3); G["etoile"] = adoucit(G["etoile"], q, 1.35, .012, 4.)
        for i in range(NC): G["c%d" % i] = adoucit(G["c%d" % i], q, 1.7, .02, 4.)
        z = cv2.GaussianBlur(cv2.dilate((G["laiton"] > .25).astype(f4), np.ones((5, 5), np.uint8)), (0, 0), 1.0)[..., None]; e = G["etoile"]; u = lambda a: cv2.GaussianBlur(a, (0, 0), 14.); la = G["laiton"].astype(f4); z = z * (1 - smooth_(u(np.minimum(e.max(-1), 1.6) * la) / np.maximum(u(la), 1e-3), .18, .55))[..., None]; e = e * np.minimum(1, 1.6 / np.maximum(e.max(-1, keepdims=True), 1e-6)); G["etoile"] = G["etoile"] * (1 - z) + cv2.GaussianBlur(e, (0, 0), 1.0) * z      # l'arête polie du laiton brille plus fin qu'un pixel : bornée puis adoucie là où le reste du métal est sombre, sinon elle fait des marches d'escalier
        G["eau"] = Bande(G["pos"], G["nuit"], load_cam(d + "/cams.json", 1)); R_.clear(); R_.update(k=k, G=G)
    return R_["G"]
def adoucit(L, q, k, b, borne):
    """les arêtes mouillées des joints brillent sans faire de traits blancs : la pierre (q = 1) ne dépasse pas k fois son voisinage"""
    v = L.max(-1); h, w = v.shape; e = max(1, w // 400); u = cv2.resize(np.minimum(v, borne), (w // e, h // e), interpolation=cv2.INTER_AREA); u = cv2.resize(cv2.GaussianBlur(cv2.medianBlur(u, 5), (0, 0), 1.5), (w, h), interpolation=cv2.INTER_LINEAR) * k + b; return L * (1 - q + q * np.minimum(1, u / np.maximum(v, 1e-6)))[..., None].astype(f4)
def egalise(G):
    """gain lent, étoile par étoile et le long du texte, pour que chacune reçoive la même lumière (le bollard fait de l'ombre à la dernière)"""
    X, Y = G["pos"][..., 0], G["pos"][..., 1]; la = G["laiton"]; L = sum(q * G["c%d" % i] for i, q in enumerate(P.LARGE)) @ np.array([.2126, .7152, .0722], f4); K_ = np.ones_like(la); S = []
    for x, y in P.ETOILES: z = (np.abs(X - x) < P.PAVE / 2) & (np.abs(Y - y) < P.PAVE / 2); w = la * z; S.append((z, float((L * w).sum() / max(w.sum(), 1e-3))))
    c = np.median([v for _, v in S]) * 1.10
    for z, v in S: K_[z] = np.clip((c / max(v, 1e-6)) ** .80, .6, 3.2)
    z = (Y < P.RANGS[0] - P.PAVE * .5) & (la > .3); xs = np.linspace(-1.5, 1.5, 61); m = np.array([(lambda w: (L * w).sum() / max(w.sum(), 1e-3))(la * z * np.exp(-((X - a) / .16) ** 2)) for a in xs]); g = np.clip((np.median(m) / np.maximum(m, 1e-6)) ** .85, .6, 3.); K_ = np.where(Y < P.RANGS[0] - P.PAVE * .5, np.interp(X, xs, g), K_); return K_.astype(f4)
def smooth_(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def base(d, th): return np.array([[1, 0, 0], [0, math.sin(th), math.cos(th)], [0, -math.cos(th), math.sin(th)]]) @ d
def matrices(h, w, C, th, fx):
    """sol (x, y, 1) → pixel, pour un appareil en C, plongée th, focale fx (en largeurs d'image)"""
    r, f = np.array([1., 0, 0]), np.array([0, math.cos(th), -math.sin(th)]); u = np.cross(r, f); Rm = np.stack([r, -u, f]); Kf = np.array([[fx * w, 0, w / 2 - .5], [0, fx * w, h / 2 - .5], [0, 0, 1]]); M = Kf @ Rm; return np.stack([M[:, 0], M[:, 1], -M @ np.asarray(C, float)], 1)
def cadre(im, t, h, w):
    """refait l'image vue de l'appareil avancé : exact pour le sol"""
    H, W = im.shape[:2]; th = math.radians(P.VISE); A = matrices(H, W, P.CAM, th, P.FOC / P.MARGE / 36); B_ = matrices(h, w, np.array(P.CAM) + P.derive(t), th - math.radians(.10) * (P.derive(t)[1] / .16), P.FOC / 36); M = (A @ np.linalg.inv(B_)).astype(np.float64); im = im.astype(f4); lu = lambda q, mode: cv2.warpPerspective(q, M, (w, h), flags=mode | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    vif = lu(cv2.GaussianBlur(cv2.dilate((im.max(-1) > .8).astype(f4), np.ones((7, 7), np.uint8)), (0, 0), 1.2), cv2.INTER_LINEAR)[..., None]; return lu(im, cv2.INTER_CUBIC) * (1 - vif) + lu(im, cv2.INTER_LINEAR) * vif      # autour des reflets très vifs, pas de lecture cubique : elle ferait un trait noir
def ombre(X, Y, t):
    """ombre douce de l'amarre (elle part du bollard, hors champ) : elle glisse sur la pierre et se balance quand la corne sonne"""
    v = float(P.pas(t, 60.35, 61.05)); b = -.30 * (1 - v) + .085 * math.sin(2 * math.pi * (t - 60.9) / 1.15) * math.exp(-max(0., t - 60.9) / 1.6) * v; q = (Y - (4.12 + b - 1.02 * (X - 1.50) + .16 * (X - 1.5) ** 2)) / 1.43; return 1 - .52 * np.exp(-(q / .075) ** 2) * smooth_(X, .75, 1.35) * v
def melange(d, f):
    t = P.T(f); G = couches(d); X, Y = G["pos"][..., 0], G["pos"][..., 1]; n1, n2 = K.eclat(t); w = P.poids(t); fr = P.front(t); la = G["laiton"]
    ch = sum(w[i] * G["c%d" % i] for i in range(NC) if w[i] > 0); large = sum(q * G["c%d" % i] for i, q in enumerate(P.LARGE)); ch = ch + (large - ch) * (la * np.where(Y < P.RANGS[0] - P.PAVE * .5, .80, .50))[..., None]      # le laiton voit une source plus large que la pierre : la ligne de texte se lit d'un bout à l'autre
    bord = fr + .10 * np.sin(X * 1.7 + 1.1) + .05 * np.sin(X * 4.3); M = smooth_(Y, bord - .34, bord + .30) * .97 + .03
    g = np.zeros_like(Y); rang = np.clip(np.round((Y - P.RANGS[0]) / P.PAVE), 0, 3).astype(int)
    for k, a in P.ALLUME.items(): v = float(P.pas(t, a - .07, a + .07)); g = np.where(rang == k, v * (1 + 1.1 * math.exp(-max(0, t - a) / .16)), g)
    v = float(P.pas(t, P.ALLUME_T - .10, P.ALLUME_T + .12)); g = np.where(Y < P.RANGS[0] - P.PAVE * .5, v * (1 + .35 * math.exp(-max(0, t - P.ALLUME_T) / .25)), g); M = M * (1 - la) + (.03 + .97 * g) * la; S = ombre(X, Y, t)
    ch = ch * (1 + (G["egal"] - 1) * la)[..., None] * (1 + la[..., None] * (np.array([.96, 1.17, 1.02], f4) - 1))                  # l'or du laiton, jamais rose
    l = ch @ np.array([.2126, .7152, .0722], f4); ch = ch * (1 - la + la * LAITON[0] * np.clip(l / LAITON[2], .02, 6.) ** (LAITON[1] - 1))[..., None]                   # le métal garde ses rayures et sa patine : moins fort, plus contrasté que la pierre
    chaud = ch * float(os.environ.get("CHAUD", .42)) * (S * M)[..., None] + G["doux"] * float(os.environ.get("DOUX", 1.)) * (M * smooth_(-Y, -4.0, -2.9))[..., None]; nuit, et = G["nuit"], G["etoile"]
    if os.environ.get("EAU", "1") != "0": en, ee, m = G["eau"].image(t); m = m[..., None]; nuit = nuit * (1 - m) + en * m; et = et * (1 - m) + ee * m * float(os.environ.get("EAU", .35))      # l'eau du port bouge vraiment (bf_a13_eau.py)
    return nuit * float(os.environ.get("NUIT_", 2.9)) + et * (n1 + .55 * n2) * float(os.environ.get("ECLAT", .9)) + chaud
def fini(E, cam, f, d, taille=None):
    im = melange(d, f); H, W = im.shape[:2]; w, h = taille or (W, H); t = P.T(f); im = cadre(im, t, h, w)
    im = bloom(im, .07, (3, 9, 28, 90), 40); im = vignette(im, .24); return to_display(im, "AgX - Medium High Contrast", float(os.environ.get("EXPO", ".5")))
