"""A01 « Le ciel dans l'eau » (0,00 → 5,75 s), sans Blender. Le vrai ciel de Libreville, plein sud, dans une eau presque lisse : on croit voir le ciel. Une onde passe, les étoiles plient : c'était de l'eau. On lève les yeux : la Croix du Sud, la Voie lactée, et une étoile posée sur l'horizon.
Étoiles : Yale Bright Star Catalogue ; Voie lactée : NASA SVS 4851 (domaine public)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl_ciel import *
import bf_commun as K
from bf_etoile import etoile, bord
from bf_reflets import Eau
GRAIN = .009
AZ, LST, OEIL, FX = 160.0, 10.0, 1.5, 24 / 36                       # cap (degrés), heure sidérale, hauteur de l'œil (m), 24 mm
FAZ, FD, FH = 153.0, 900.0, 26.0                                     # l'étoile de l'horizon : cap, distance, hauteur
PAS, A0, A1, E1, E0 = .036, AZ - 58, AZ + 58, 66.0, -2.0             # carte du ciel (degrés)
CROIX = np.array([(186.65, -63.10), (191.93, -59.69), (187.79, -57.11), (183.79, -58.75)])      # alpha, bêta, gamma, delta de la Croix du Sud
_m = {}
def s5(t): t = min(max(t, 0.), 1.); return t * t * t * (t * (6 * t - 15) + 10)
def pas_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def assiette(t): return -28.4 + .4 * min(t / 3, 1) + 36.2 * s5((t - 2.90) / 1.62) + .25 * s5((t - 4.3) / 1.6) + .05 * math.sin(t * 1.3 + .4)
def camera(t):
    a, p = math.radians(AZ + .06 * math.sin(t * .9)), math.radians(assiette(t)); F = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)]); R = np.array([math.cos(a), -math.sin(a), 0.0]); U = np.cross(R, F); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R, U, -F, (0, 0, OEIL + .02 * math.sin(t * 1.1)); return {"matrix": M.tolist(), "fx": FX, "shift": (0, 0)}
def carte():
    """le ciel rangé par cap et hauteur (degrés), et ses réductions successives"""
    if "c" in _m: return _m["C"], _m["c"]
    C = Ciel(); k = np.argmin(np.hypot((C.et[:, 0][:, None] - CROIX[:, 0]) * .5, C.et[:, 1][:, None] - CROIX[:, 1]), 0); C.croix = k; C.fl0 = C.fl.copy(); W, H = int((A1 - A0) / PAS), int((E1 - E0) / PAS); A, E = np.radians(A0 + (np.arange(W) + .5) * PAS), np.radians(E0 + (np.arange(H) + .5) * PAS); d = np.stack([np.sin(A)[None] * np.cos(E)[:, None], np.cos(A)[None] * np.cos(E)[:, None], np.repeat(np.sin(E)[:, None], W, 1)], -1).astype(np.float32)
    ra, de = C.equatorial(d, LST); h, w = C.vl.shape[:2]; v = np.maximum(cv2.remap(C.vl, ((.5 - np.radians(ra) / (2 * math.pi)) % 1 * w - .5).astype(np.float32), ((.5 - np.radians(de) / math.pi) * h - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP), 0); im = v * (v.mean(-1, keepdims=True) / .045) ** .55 * .42
    def pose(ra, de, fl, co, sig):
        v = C.local(ra, de, LST); e = np.arcsin(np.clip(v[:, 2], -1, 1)); a = np.degrees(np.arctan2(v[:, 0], v[:, 1])) % 360; x, y = (a - A0) / PAS - .5, (np.degrees(e) - E0) / PAS - .5; q = (x > 9) & (x < W - 10) & (y > 9) & (y < H - 10) & (e > 0); x, y, e = x[q], y[q], e[q]; ex = np.exp(-.18 / np.maximum(np.sin(e), .03)); c = co[q] * (fl[q] * ex * 3.29e-5 / math.radians(PAS) ** 2 / np.cos(e))[:, None]; sx, sy = sig / np.cos(e), sig; ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); L = np.zeros((H, W, 3), np.float32); R = int(math.ceil(sig * 3.4))
        for j in range(-R, R + 2):
            for i in range(-R, R + 2): p = np.exp(-((ix + i - x) / sx) ** 2 / 2 - ((iy + j - y) / sy) ** 2 / 2) / (2 * math.pi * sx * sy); np.add.at(L, (iy + j, ix + i), c * p[:, None])
        return L
    im += pose(C.et[:, 0], C.et[:, 1], C.fl, C.co, 1.15) + pose(*C.fa, .9); s = np.maximum(np.sin(E), .02)[:, None, None]; im = im * np.exp(-.10 / s) + np.array([.0010, .0020, .0050]) + np.exp(-np.maximum(np.sin(E), 0) / .11)[:, None, None] * np.array([.0085, .0120, .0190]); L = [im.astype(np.float32)]
    while min(L[-1].shape[:2]) > 24: L.append(cv2.resize(L[-1], (L[-1].shape[1] // 2, L[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    _m["C"], _m["c"] = C, L; return C, L
def lire(L, az, el, J):
    """ciel dans la direction (az, el) en degrés, moyenné sur J pas de carte"""
    lv = np.clip(np.log2(np.maximum(J, 1)), 0, len(L) - 1.001); i0 = lv.astype(int); a = (lv - i0)[..., None]; out = np.zeros(az.shape + (3,), np.float32); H, W = L[0].shape[:2]; x, y = (az - A0) / PAS, (el - E0) / PAS
    for i in range(int(i0.min()), int(i0.max()) + 2):
        k = np.where(i0 == i, 1 - a[..., 0], 0) + np.where(i0 == i - 1, a[..., 0], 0)
        if not k.any(): continue
        h, w = L[i].shape[:2]; out += cv2.remap(L[i], (x * w / W - .5).astype(np.float32), (y * h / H - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * k[..., None].astype(np.float32)
    return out
def pur(f, W, H):
    t = K.temps("a01", f); C, L = carte(); cam = camera(t); p = assiette(t); M = np.asarray(cam["matrix"]); R, o = cam_rays(cam, H, W); fort, faible = K.eclat(t); bat = math.exp(-((t - 1.80) / .22) ** 2) if t < 1.8 else math.exp(-((t - 1.80) / .55) ** 2)
    fov = math.degrees(2 * math.atan(.5 / FX)); C.fl = C.fl0.copy(); C.fl[C.croix] *= 1.5 + 2.2 * bat; hor = R[..., 2]; tw = np.random.default_rng(3).uniform(0, 6.28, (len(C.fl), 2)); C.fl *= 1 + .16 * np.sin(t * 9.1 + tw[:, 0]) * np.sin(t * 5.3 + tw[:, 1])
    ha = hor > -.002; im = np.zeros((H, W, 3), np.float32)
    if ha.any(): S, d, _ = C.vue(AZ + .06 * math.sin(t * .9), p, fov, W, H, lst=LST, psf=.62 * max(W / 1600, .8)); im = S * pas_(hor, -.0012, .0006)[..., None]
    if (hor < 0).any():
        br = .012 + .958 * s5((t - 2.45) / 2.3); e = Eau(cam, H, W, t, (hor < 0).astype(np.float32), vent=math.radians(90 - AZ + 200), force=1.0, rug=0.0); y0, y1 = e.y0, e.y1; X, Y = e.X, e.Y; dr = np.array([math.cos(math.radians(AZ)), -math.sin(math.radians(AZ))]); av = np.array([math.sin(math.radians(AZ)), math.cos(math.radians(AZ))]); lat, prof = X * dr[0] + Y * dr[1], X * av[0] + Y * av[1]
        front = pas_((t - 2.35) * 3.4 - 3.6 - lat + .25 * prof, -1.5, 2.5); m = np.clip(.012 + (br - .012) * front, 0, 1).astype(np.float32); su, sv, vu, vv = e.su * m, e.sv * m, np.maximum(e.vu - 2.1e-5, 0) * m * m, np.maximum(e.vv - 2.1e-5, 0) * m * m
        # l'onde : un seul train de vagues longues, de gauche à droite
        c0, lam = 1.75, 1.55; ph = math.radians(24); q = lat * math.cos(ph) - prof * math.sin(ph) - c0 * (t - 2.30) + 2.6; en = np.exp(-(q / (1.25 * lam)) ** 2) * .105 * pas_(t, 1.6, 2.2); g = en * np.cos(2 * math.pi * q / lam); gx, gy = g * (dr[0] * math.cos(ph) - av[0] * math.sin(ph)), g * (dr[1] * math.cos(ph) - av[1] * math.sin(ph)); att = np.exp(-prof / 40); su = su + (gx * e.cx + gy * e.cy) * att; sv = sv + (-gx * e.cy + gy * e.cx) * att
        n2 = 1 + su * su + sv * sv; nv = (-su * e.ct + e.st) / np.sqrt(n2); ru, rv, rz = 2 * nv * -su / np.sqrt(n2) - e.ct, 2 * nv * -sv / np.sqrt(n2), 2 * nv / np.sqrt(n2) - e.st; rx, ry = ru * e.cx - rv * e.cy, ru * e.cy + rv * e.cx; az = np.degrees(np.arctan2(rx, ry)) % 360; el = np.degrees(np.arctan2(np.abs(rz), np.hypot(rx, ry)))
        gyx, gxx = np.gradient(az * np.cos(np.radians(el))); gyy, gxy = np.gradient(el); J = np.sqrt(np.maximum(gxx ** 2 + gxy ** 2, gyx ** 2 + gyy ** 2)) / PAS; J = np.sqrt(np.minimum(J, 400) ** 2 + (2.2 * np.degrees(np.sqrt(vu)) / PAS) ** 2); S = lire(L, np.clip(az, A0 + .5, A1 - .5), np.clip(el, 0, E1 - .5), J)
        if bat > .02:                                                                            # la Croix bat une fois dans l'eau
            v = C.local(C.et[C.croix, 0], C.et[C.croix, 1], LST); aa, ee = np.degrees(np.arctan2(v[:, 0], v[:, 1])) % 360, np.degrees(np.arcsin(v[:, 2]))
            for q_ in range(4): S += (np.exp(-(((az - aa[q_]) * np.cos(np.radians(el))) ** 2 + (el - ee[q_]) ** 2) / .09 ** 2) * bat * .8)[..., None] * np.array([.8, .9, 1.0], np.float32) + (np.exp(-(((az - aa[q_]) * np.cos(np.radians(el))) ** 2 + (el - ee[q_]) ** 2) / .5 ** 2) * bat * .03)[..., None] * np.array([.6, .8, 1.0], np.float32)
        F = .02 + .98 * (1 - np.clip(nv, 0, 1)) ** 5; F = F ** (.42 + .33 * s5((t - 3.1) / 1.3)); eau = S * F[..., None] + np.array([.0006, .0016, .0026], np.float32)
        e.su, e.sv, e.vu, e.vv = su, sv, vu + 2.2e-5, vv + 2.2e-5; P = np.array([FD * math.sin(math.radians(FAZ)), FD * math.cos(math.radians(FAZ)), FH]); Is = np.array(K.BLANC) * (900 + 26000 * fort + 6000 * faible) * pas_(t, 3.0, 4.2); G = e.lampes([P], [Is], gros=2.0)[y0:y1]
        ch = s5((t - 5.25) / .5)
        if ch > 0: q_ = -3.1 * dr + 3.4 * av; G += e.lampes([(q_[0], q_[1], 1.15)], [K.CHAUD * 5.0 * ch], gros=.12)[y0:y1]
        im[y0:y1] += (eau + G) * pas_(-hor[y0:y1], -.0006, .0012)[..., None]
    P = np.array([FD * math.sin(math.radians(FAZ)), FD * math.cos(math.radians(FAZ)), FH]); x, y, z = bord(cam, P, H, W); s = W / 1600
    if z > 0 and -200 * s < y < H + 300 * s:
        q = 1 + .07 * math.sin(t * 11) * math.sin(t * 4.7); im += etoile(H, W, x, y, (30 * q + 150 * fort + 46 * faible) * s, .55 * q + 1.0 * fort + .3 * faible, halo=.30); r2 = ((np.arange(W) - x) ** 2)[None] + (((np.arange(H) - y) * 1.7) ** 2)[:, None]; im += (np.exp(-r2 / (330 * s) ** 2) * (.0035 + .040 * fort + .008 * faible))[..., None].astype(np.float32) * np.array(K.BLANC, np.float32)
    im = bloom(im, .11, (2, 6, 18, 50), 40); im = vignette(im, .20); ev = 3.75 - 1.65 * s5((t - 2.95) / 1.45); return to_display(im, "AgX - Medium High Contrast", ev) * min(1, (f - .0) / 7)
