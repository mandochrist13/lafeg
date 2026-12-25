"""Finition du plan 7 « Derrière eux » : assemble les deux couches (ciel couvert, soleil), fait passer le bord du nuage au sol pendant « derrière eux », adapte l'exposition,
flou de mouvement de la descente, air, halo, étalonnage (ombres bleutées, latérite dorée)."""
from finish import *
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; import n7_commun as K, reproj as RP
GRAIN = .011; LUM = np.array([.2126, .7152, .0722], np.float32); F_SOLEIL = 40; E_ = lambda n, v: float(os.environ.get(n, v)); COT = math.cos(K.EL) / math.sin(K.EL)
sstep = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))


def cam_de(f, modele):
    """caméra exacte à l'image f (même formule que dans n7.py)"""
    x, y, z, c, r, t = K.camera(f)
    def R(a, i, j): m = np.eye(4); m[i, i] = m[j, j] = math.cos(a); m[i, j] = -math.sin(a); m[j, i] = math.sin(a); return m
    M = R(c, 0, 1) @ R(t, 1, 2) @ R(r, 2, 0); M[:3, 3] = (x, y, z); return {"matrix": M.tolist(), "fx": modele["fx"], "shift": modele.get("shift", [0, 0]), "res": modele["res"]}


_n = np.random.default_rng(9).random((64, 64)).astype(np.float32); _n = cv2.copyMakeBorder(_n, 2, 2, 2, 2, cv2.BORDER_WRAP)
def bruit(X, Y, m, dec=0.):
    """bruit doux 0..1 ; m : taille des taches en mètres"""
    return cv2.remap(_n, ((X / m + dec) % 64).astype(np.float32) + 1.5, ((Y / m + dec * 1.7) % 64).astype(np.float32) + 1.5, cv2.INTER_CUBIC)


def masque(P, f):
    """part du soleil qui atteint le point P à l'image f : bord du nuage qui file de gauche à droite, un peu en biais, irrégulier, avec des trouées devant lui"""
    P = np.asarray(P, np.float32); X, Y = P[..., 0], P[..., 1] + P[..., 2] * COT                           # le rayon qui passe par P est suivi jusqu'au sol : l'ombre d'une tête s'éclaire avec son ombre
    b = K.bord(f); u = (b + .30 * Y - X) / K.PENOMBRE; v = X - .55 * b; n = .62 * bruit(v, Y, 5.2, 3.1) + .38 * bruit(v, Y, 2.1, 7.7) - .5; amp = 1.9 * np.exp(-((u + .9) / 2.0) ** 2); return sstep(u + amp * n + .5).astype(np.float32)


def expo(f):
    """le diaphragme : ouvert sous les nuages, il se referme un peu après le passage du soleil"""
    t = (f - 1) / K.IPS; return E_("EXPO0", 1.25) + (E_("EXPO1", .30) - E_("EXPO0", 1.25)) * float(sstep((t - 2.72) / 1.05))


# ------------------------------------------------------------------ couche du soleil, recalée comme l'autre par suite.py (moyenne des voisines, images sautées)
_it, _ac, _cams = {}, {}, {}
def soleil(f, d, cam, E):
    cd = d + "/couches/%04d.exr"
    if "suite" not in E: return read_exr(cd % f)["rgb"] if os.path.exists(cd % f) else np.zeros_like(E["rgb"])
    if d not in _cams: _cams[d] = ({int(k): v for k, v in json.load(open(d + "/cams.json")).items()}, sorted(int(q[:4]) for q in os.listdir(d + "/couches") if q[4:] == ".exr" and q[:4].isdigit()))
    C, L = _cams[d]
    if not L or f < L[0]: return np.zeros_like(E["rgb"])
    def item(k):
        if k < 0 or k >= len(L): return None
        if k not in _it:
            e = read_exr(cd % L[k]); P, miss = RP.fill_pos(e, C[L[k]]); _it[k] = {"rgba": np.concatenate([e["rgb"], np.ones_like(e["rgb"][..., :1])], -1).astype(np.float32), "P": P, "miss": miss, "cam": C[L[k]], "f": L[k]}
            for q in [q for q in _it if abs(q - k) > 6]: del _it[q]
        return _it[k]
    def acc(k):
        if k not in _ac:
            T = [item(q) for q in range(k - 2, k + 3)]; _ac[k] = {**T[2], "rgba": RP.accum(T, 2, 2, .10)}
            for q in [q for q in _ac if abs(q - k) > 2]: del _ac[q]
        return _ac[k]
    a = max(k for k, x in enumerate(L) if x <= f); b = min([k for k, x in enumerate(L) if x >= f], default=len(L) - 1)
    if a == b: return np.maximum(acc(a)["rgba"][..., :3], 0)
    X, Y = acc(a), acc(b); h, w = E["rgb"].shape[:2]; return np.maximum(RP.middle(X, Y, cam, h, w, (f - L[a]) / (L[b] - L[a]))["rgba"][..., :3], 0)


def fini(E, cam, f, d):
    h, w = E["rgb"].shape[:2]; P = RP.clean_pos(E, cam)[0]; c = np.asarray(cam["matrix"], np.float32)[:3, 3]; t = (f - 1) / K.IPS; s = float(sstep((t - K.T_SOLEIL) / (K.T_PLEIN - K.T_SOLEIL)))
    v = bruit(P[..., 0], P[..., 1], 34., 5.3) * .6 + bruit(P[..., 0], P[..., 1], 13., 11.) * .4 - .5; r = E["rgb"] * (E_("KC", 1.) * (1 + .34 * v))[..., None]      # nuages : la lumière plate n'est jamais tout à fait égale
    if f >= F_SOLEIL: m = masque(P, f); r = r + soleil(f, d, cam, E) * (E_("KS", 1.) * m)[..., None]
    if f < 130: r = RP.motion_blur(r, P, cam_de(f - 1, cam), cam_de(f + 1, cam), shutter=.40, maxlen=40 * w / 1600)
    z = np.linalg.norm(P - c, axis=-1); k = (1 - np.exp(-np.maximum(z - 6, 0) / 1300.))[..., None]; r = r * (1 - k) + k * (np.array([.30, .34, .40], np.float32) * (1 - s) + np.array([1.0, .72, .46], np.float32) * s)                              # air : voile gris sous les nuages, poussière dorée ensuite
    r = bloom(r, .05); r = aberration(vignette(r, .32), .4)
    y = np.maximum(r @ LUM, 1e-4) * 2 ** expo(f); q = np.clip((np.log2(y) - np.log2(.18)) / 3.0 + .5, 0, 1)[..., None]; froid, chaud = np.array([.84, .99, 1.26], np.float32), np.array([1.06, 1., .88], np.float32); neutre = np.array([.97, 1., 1.05], np.float32)
    g = (1 - q) * froid + q * chaud; r = r * (neutre * (1 - s) + g * s)
    im = to_display(r, "AgX - Medium High Contrast", exposure=expo(f)); g = (im @ LUM)[..., None]; return (g + (im - g) * (1.06 + .08 * s)).clip(0, 1)
