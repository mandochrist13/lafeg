"""A10, finition : la rive d'en face et ses petites lampes, leurs reflets dans l'eau, les faisceaux dans l'air, l'éclat, le halo, le blanc de la fin, la courbe"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import cv2, bf_commun as K
GRAIN = .012; ENV = lambda n, d: float(os.environ.get(n, d)); ZC = 1.908; H_MER = 30.                  # hauteur du foyer (dite par bf_a10.py : INFO foyer) ; hauteur de la chambre au-dessus de l'eau


def _voir(cam, d):
    """directions (n, 3) → pixels en fraction de la largeur (x, y compté depuis le milieu de l'image vers le bas)"""
    M = np.asarray(cam["matrix"], float); v = np.asarray(d, float) @ M[:3, :3]; sx, sy = cam.get("shift", (0, 0)); z = -v[..., 2]; return v[..., 0] / z * cam["fx"] - sx + .5, -(v[..., 1] / z * cam["fx"] - sy)


# ------------------------------------------------------------------ dehors : la rive d'en face, entre l'eau et le ciel (azimut et hauteur en radians, vus de la chambre de veille ; un pixel de l'image livrée = PX)
PX = 36 / 35 / 1920; _g = np.random.default_rng(58); AZ = np.arange(-.70, .70, 1.2e-4)
def eau_(a): return -(56 + 3.2 * np.sin(7.1 * a + .6) + 1.7 * np.sin(23 * a + 2.)) * PX                                                         # ligne d'eau
def colline(a): return np.clip(13 + 8.5 * np.sin(5.3 * a + 2.6) + 5 * np.sin(11.7 * a + .4) + 2.4 * np.sin(27 * a + 1.), 4, None) * PX             # crête, sans les arbres
def _cimes(n, wa, wb, ha, hb):                                                                                                                  # cimes : des couronnes serrées, inégales
    T = np.zeros(len(AZ))
    for a, w, h in zip(_g.uniform(-.69, .69, n), _g.uniform(wa, wb, n) * PX, _g.uniform(ha, hb, n)): i, j = np.searchsorted(AZ, (a - w, a + w)); T[i:j] = np.maximum(T[i:j], h * np.sqrt(np.clip(1 - ((AZ[i:j] - a) / w) ** 2, 0, 1)))
    return T * PX
CRETE = colline(AZ) + np.maximum(_cimes(1500, 2.5, 8, .8, 4.6), _cimes(60, 2.5, 5, 5., 8.5)); LOINT = (17 + 9 * np.sin(4.1 * AZ + 5.) + 4 * np.sin(13 * AZ + 1.2)) * PX + _cimes(900, 2, 5, .4, 1.6)
_ma = sum(cv2.resize(_g.random((int(8 * q), int(90 * q))).astype(np.float32), (2048, 192), interpolation=cv2.INTER_CUBIC) * w for q, w in ((1, .30), (2.3, .34), (5., .36)))         # masses d'arbres sur la pente
_vg = sum(cv2.resize(_g.random((int(40 * q), int(60 * q))).astype(np.float32), (2048, 256), interpolation=cv2.INTER_CUBIC) * w for q, w in ((1, .5), (2.4, .5)))                       # rides de l'eau


# ------------------------------------------------------------------ l'épargne de chacun : une petite lampe par maison, toutes À TERRE. Deux sur trois au bord de l'eau, les autres en rangs irréguliers sur la pente ; serrées vers la lentille
N_B, N_P = 214, 107; N_L = N_B + N_P; _co = _g.choice([-1, 1], N_L); LA_AZ = _co * (.080 + .46 * _g.random(N_L) ** 1.55); LA_BORD = np.arange(N_L) < N_B
for _ in range(60):                                                                                                                             # au bord : jamais deux lampes l'une sur l'autre
    o_ = np.argsort(LA_AZ[:N_B]); q_ = LA_AZ[:N_B][o_]; d_ = np.diff(q_); f_ = np.clip(4.6 * PX - d_, 0, None) * .5; q_[:-1] -= f_; q_[1:] += f_; LA_AZ[:N_B] = q_
_rg = np.r_[np.zeros(N_B), _g.choice([.30, .52, .74], N_P, p=[.48, .32, .20])]; LA_H = np.where(LA_BORD, _g.uniform(2.6, 6., N_L), 0) * PX; LA_EL = eau_(LA_AZ) + np.where(LA_BORD, LA_H, (colline(LA_AZ) - eau_(LA_AZ)) * _rg + _g.uniform(-4.5, 4.5, N_L) * PX)
LA_F = _g.uniform(.60, 1.25, N_L) * (1 - .72 * _rg); LA_S = _g.uniform(.86, 1.14, N_L) * (1 - .30 * _rg); LA_PH = _g.uniform(0, 6.28, N_L); LA_V = _g.uniform(2.5, 6., N_L); LA_T = _g.uniform(-.05, .07, N_L) + .10 * _rg; LA_L = _g.uniform(15, 30, N_L); LA_M = np.stack([_g.uniform(4., 7.5, N_L), _g.uniform(2.2, 3.6, N_L), _g.uniform(-3.5, 3.5, N_L), _g.random(N_L) < .72], 1)
N_E = 150; ET = np.stack([_g.uniform(-.62, .62, N_E), _g.uniform(.05, .46, N_E)], 1); ET_F = .05 + .55 * _g.random(N_E) ** 5; ET_P = _g.uniform(0, 6.28, N_E)
def etoiles(cam, H, W, ciel, t):
    az, el = ET.T; x, y = _voir(cam, np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], 1)); X, Y = x * W, y * W + H / 2; k = W / 1600.; out = np.zeros((H, W), np.float32)
    for i in range(N_E):
        a, b, u, v = max(int(X[i] - 5 * k), 0), min(int(X[i] + 5 * k + 2), W), max(int(Y[i] - 5 * k), 0), min(int(Y[i] + 5 * k + 2), H)
        if a < b and u < v: yy, xx = np.mgrid[u:v, a:b]; out[u:v, a:b] += (ET_F[i] * (1 + .18 * math.sin(5.1 * t + ET_P[i])) * np.exp(-((xx + .5 - X[i]) ** 2 + (yy + .5 - Y[i]) ** 2) / (2 * (.72 * k) ** 2))).astype(np.float32)
    return (out * ciel)[..., None] * np.array((.86, .93, 1.), np.float32)


def balayage(az, t):
    """ce que reçoit la mer à l'azimut az (radians, 0 = droit devant nous, au-delà de la lentille ; + à droite) quand les faisceaux passent"""
    g = 0.
    for k in range(8): d = (az - (K.angle(t) + k * math.pi / 4) + math.pi) % (2 * math.pi) - math.pi; g = g + (1. if k % 2 == 0 else .5) * (np.exp(-(d / .10) ** 2) + .35 * np.exp(-np.clip(-d, 0, None) / .16) * (d < 0))
    return g


def contours(im, dehors_):
    """dehors_ : vrai là où l'on voit dehors. La couche de position est franche, la couleur non : sur la lisière, la part de dehors est retrouvée par la couleur (mélange du premier plan et du ciel voisins).
    Rend (part de dehors 0..1, le dehors seul, prolongé sous la lisière)"""
    m = dehors_.astype(np.float32); K3 = np.ones((3, 3), np.uint8); b = cv2.erode(m, K3); f = cv2.erode(1 - m, K3); bande = 1 - b - f; G = lambda q: cv2.GaussianBlur(q, (0, 0), 1.7); gb, gf = G(b), G(f); B = G(im * b[..., None]) / np.maximum(gb, 1e-5)[..., None]; F = G(im * f[..., None]) / np.maximum(gf, 1e-5)[..., None]
    v = B - F; q = (v * v).sum(-1); a = np.clip(((im - F) * v).sum(-1) / np.maximum(q, 1e-9), 0, 1); a = np.where((q < 1e-5) | (gb < 1e-3) | (gf < 1e-3), cv2.GaussianBlur(m, (0, 0), .7), a); return b + bande * a, np.where((b > .5)[..., None], im, np.where((gb > 1e-3)[..., None], B, 0)).astype(np.float32)


def rive(im, cam, H, W, t):
    """im : le dehors seul (ciel et mer). La bande de terre presque noire, l'eau sombre devant elle, le faisceau qui passe dessus"""
    d, _ = cam_rays(cam, H, W); az, el = np.arctan2(d[..., 0], d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1)); px = PX * 1920 / W; dx = 1.5 * PX + .35 * px; I = lambda T: np.interp(az, AZ, T).astype(np.float32); e0, e1, e2 = eau_(az).astype(np.float32), I(CRETE), I(LOINT); b = balayage(az, t).astype(np.float32); cou = lambda q: np.clip(q / (2 * dx) + .5, 0, 1)[..., None]
    u = np.clip((e0 - el) / PX, 0, 200); ma = cv2.remap(_ma, ((az + .70) / 1.4 * 2047).astype(np.float32), ((el + .06) / .11 * 191).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    rd = cv2.remap(_vg, ((az + .70) / 1.4 * 2047 + 5 * math.sin(.7 * t)).astype(np.float32) % 2047, ((u / 2.2 / (1 + u / 60) * 9 + 14 * t) % 255).astype(np.float32), cv2.INTER_LINEAR)
    m = 1 - np.clip((u / 74 - .50) / .85, 0, 1); eau = im * (1.05 - .50 * m[..., None]) * (.74 + .52 * rd[..., None]) + (.030 * b * np.exp(-((u - 20) / 26) ** 2))[..., None] * np.array((.80, .92, 1.), np.float32)                                        # l'eau devant la rive reflète la terre : plus sombre près du bord
    loin = im * .30 + np.array((.0060, .0094, .0165), np.float32); terre = np.array((.0044, .0066, .0112), np.float32) * (.50 + 1.0 * ma[..., None]) * (1 + .5 * np.clip((el - e0) / (e1 - e0 + 1e-6), 0, 1))[..., None] + (.024 * b * (.35 + 1.3 * ma))[..., None] * np.array((.80, .92, 1.), np.float32)
    f = np.where((el < e0)[..., None], eau, im); f = f * (1 - cou(e2 - el) * (el > e0)[..., None]) + loin * cou(e2 - el) * (el > e0)[..., None]; k = cou(e1 - el) * cou(el - e0); return f * (1 - k) + terre * k


def lampes(cam, H, W, ciel, t):
    """ciel : part de dehors visible à chaque pixel (0..1). Au bord de l'eau : la lampe, un pan de mur qu'elle éclaire, et le reflet qui descend dans l'eau en courtes touches et s'éteint ; sur la pente : plus petites, plus pâles, sans reflet"""
    vers = lambda a, e: _voir(cam, np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], 1)); x, y = vers(LA_AZ, LA_EL); y0 = vers(LA_AZ, eau_(LA_AZ))[1]; X, Y, Y0 = x * W, y * W + H / 2, y0 * W + H / 2; k = W / 1920.; out = np.zeros((H, W, 3), np.float32); passe = balayage(LA_AZ, t)
    for i in range(N_L):
        bord = LA_BORD[i]; s = max(1.02 * LA_S[i] * k, .55); L = LA_L[i] * k; g = min(1., passe[i]); f = LA_F[i] * (1 + .14 * math.sin(LA_V[i] * 2.3 * t + LA_PH[i])) * (1 + 3.4 * g); c = np.array((1., .59 + LA_T[i] + .10 * g, .24 + .6 * LA_T[i] + .16 * g), np.float32); r = 13 * k + 3
        a, b, u, v = max(int(X[i] - r), 0), min(int(X[i] + r + 1), W), max(int(Y[i] - r), 0), min(int((Y0[i] + 2.6 * L + 6 * k) if bord else Y[i] + r) + 1, H)
        if a >= b or u >= v: continue
        yy, xx = np.mgrid[u:v, a:b].astype(np.float64); dx, dy = xx + .5 - X[i], yy + .5 - Y[i]; q = yy + .5 - Y0[i]; terre = np.clip(.5 - q, 0, 1); rr = dx * dx + dy * dy
        p = 5.4 * min(1., (1.02 * LA_S[i] * k / s) ** 2) * np.exp(-rr / (2 * s * s)) + (.055 * np.exp(-rr / (2 * (4.2 * k) ** 2)) + .016 * np.exp(-dx * dx / (2 * (9 * k) ** 2) - dy * dy / (2 * (4 * k) ** 2))) * terre
        if LA_M[i, 3]: w_, h_, x_ = LA_M[i, 0] * k, LA_M[i, 1] * k, LA_M[i, 2] * k; S = lambda z: np.clip(z / max(.9 * k, .6) + .5, 0, 1); p = p + .17 * S(w_ - np.abs(dx - x_)) * S(h_ - np.abs(dy - .4 * k)) * np.exp(-np.abs(dx) / (5.5 * k)) * terre
        if bord:
            z = q - .75 * LA_H[i] / PX * k; w = (.80 + .040 * np.clip(z, 0, None) / k) * 1.05 * k; tou = .5 + .5 * np.sin(z / (1.25 * k + .045 * np.clip(z, 0, None)) * 1.55 - 2.6 * t * LA_V[i] * .5 + LA_PH[i]); xo = (.55 + .030 * np.clip(z, 0, None) / k) * k * np.sin(z / (2.9 * k) + 2.1 * t + LA_PH[i])
            p = p + 1.05 * np.clip(z / k, 0, 1) * np.exp(-np.clip(z, 0, None) / (.52 * L)) * np.clip(1.9 - np.clip(z, 0, None) / (1.35 * L), 0, 1) * np.exp(-(dx + xo) ** 2 / (2 * w * w)) * (.16 + .84 * tou ** 2)
        out[u:v, a:b] += (p * f)[..., None].astype(np.float32) * c
    return out * ciel[..., None]


def air(cam, H, W, D, ang, force=.05, r0=.52, div=1.6, zmax=11., n=36, g=.30):
    """lumière diffusée par l'air de la pièce le long des huit faisceaux de l'optique (tranches de profondeur calculées en petit, puis lues à la profondeur de chaque point : les bords restent nets).
    ang : azimut du premier grand panneau, compté depuis l'avant (-y) vers la gauche de l'image (radians)"""
    h, w = H // 5, W // 5; d, o = cam_rays(cam, h, w); d = d.astype(np.float64); o = np.asarray(o, float); z = np.linspace(.3, zmax, n); dz = z[1] - z[0]; cum = np.zeros((n, h, w), np.float32); s = np.zeros((h, w))
    for i in range(n):
        p = o + d * (z[i] + .0) - np.array([0, 0, ZC]); a_ = np.zeros((h, w)); rr = np.hypot(p[..., 0], p[..., 1])
        for k in range(8):
            a = ang + k * math.pi / 4; e = np.array([-math.sin(a), -math.cos(a)]); u = p[..., 0] * e[0] + p[..., 1] * e[1]; v = p[..., 0] * -e[1] + p[..., 1] * e[0]; R = r0 * (1 if k % 2 == 0 else .72) + np.clip(u, 0, None) * math.tan(math.radians(div)); q = (v / R) ** 2 + (p[..., 2] / (1.55 * R)) ** 2
            c = -(d[..., 0] * e[0] + d[..., 1] * e[1]); a_ += (1. if k % 2 == 0 else .44) * np.exp(-q ** 1.5) * np.clip((u - 1.0) / .5, 0, 1) * (1 - g * g) / (1 + g * g - 2 * g * c) ** 1.5 * (r0 / R) ** 2
        a_ += .16 * np.exp(-((rr - 1.2) / 1.1) ** 2 - (p[..., 2] / 1.3) ** 2) * (rr > 1.1); s = s + a_ * dz * math.exp(-z[i] / 40); cum[i] = s
    cum = np.stack([cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC) for c in cum]); x = np.clip((D - z[0]) / dz, 0, n - 1.001); i = x.astype(int); t = x - i; yy, xx = np.mgrid[:H, :W]; v = cum[i, yy, xx] * (1 - t) + cum[i + 1, yy, xx] * t
    return (np.clip(v, 0, None) * force)[..., None].astype(np.float32)


def fini(E, cam, f, d):
    im = E["rgb"].copy(); t = K.temps("a10", f); fo, fa = K.eclat(t); H, W = im.shape[:2]; M = np.asarray(cam["matrix"], float); o = M[:3, 3]; P = E["pos"]; D = np.linalg.norm(P - o, axis=-1); D = np.where((np.abs(P).sum(-1) < 1e-4) | (D > 60), 1e7, D); cap = math.atan2(o[0], -o[1])
    ciel, fond = contours(im, D > 60)
    im = im + (rive(fond + etoiles(cam, H, W, np.ones((H, W), np.float32), t), cam, H, W, t) - fond) * ciel[..., None] + lampes(cam, H, W, ciel, t)
    im = im + air(cam, H, W, D, K.angle(t) - cap, ENV("BRUME", .004)) * np.array((.86, .93, 1.), np.float32)
    im = bloom(im, .09 + .13 * fo + .02 * fa, (3, 10, 34, 130), 60)
    b = float(np.clip((t - 49.06) / .39, 0, 1))                                             # l'éclat suivant arrive (49,8 s) : le blanc naît dans le grand panneau qui se tourne vers nous, son halo gagne toute l'image
    if b > 0:
        a_ = math.radians(30 * (49.8 - t)) + cap; cx, cy = _voir(cam, np.array([1.25 * math.sin(a_), -1.25 * math.cos(a_), ZC]) - o); yy, xx = np.mgrid[:H, :W]; r2 = ((xx + .5) / W - cx) ** 2 + ((yy + .5 - H / 2) / W - cy) ** 2; R1 = .010 + .150 * b ** 1.25; im = im + ((30 * b ** 1.25 * (.86 * np.exp(-r2 / R1 ** 2) + .14 * np.exp(-np.sqrt(r2) / (1.5 * R1))) + 22 * b ** 4.4 / (1 + r2 / (.05 + 1.1 * b ** 3.2) ** 2) ** 1.5)[..., None] * np.array((.95, .975, 1.))).astype(np.float32)
    im = vignette(im, .20 * (1 - b)); return to_display(im, "AgX - Medium High Contrast", ENV("EXPO", .30) - .25 * fo * (1 - b))
