"""Finition du plan n9c : le dehors derrière la porte, l'air de la salle (faisceau de la porte), poussière, éblouissement, montée du jour, étalonnage. D'après plans/p2_fini.py (même porte, même air), sans l'homme."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import n9c_commun as K, reproj as RP
f4 = np.float32; V_ = lambda k, d: float(os.environ.get(k, d)); GRAIN = V_("GRAIN", .009); LUM = np.array([.2126, .7152, .0722], f4)
SOL = np.array([1., .775, .535], f4); AIR = np.array([1., .83, .64], f4); ESOL = 12.; DENS = V_("DENS", .0019)
def clef(f, *k): return K.P2.pchip(k, f)


# ------------------------------------------------------------------ dehors : ciel clair du matin, cimes dans la brume (rideaux d'arbres de p2)
_rid = []
def rideaux():
    if not _rid:
        for k in (1, 2, 3): _rid.append(cv2.GaussianBlur(cv2.imread(os.path.join(HERE, "..", "lib", "p2_foret", "rideau_%d.png" % k), cv2.IMREAD_UNCHANGED)[..., 3].astype(f4) / 255, (0, 0), .8))
    return _rid
def disque(im, R):
    """flou de mise au point : disque plein de rayon R"""
    if R < .6: return im
    n = int(math.ceil(R)); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(f4); k = np.clip(R + .5 - np.hypot(x, y), 0, 1); return cv2.filter2D(im, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)
def dehors(cam, H, W, f):
    R, o = cam_rays(cam, H, W); R = R.astype(f4); el = np.degrees(np.arcsin(R[..., 2])); mu = (R @ K.SOLEIL.astype(f4)).clip(-1, 1); th = np.degrees(np.arccos(mu))
    k = np.clip(el / 30, 0, 1)[..., None]; c = np.array([2.2, 1.90, 1.52], f4) * (1 - k) + np.array([1.05, 1.18, 1.36], f4) * k; c = c * (1 + 1.1 * np.exp(-(th / 7.5) ** 2))[..., None] + (SOL * 7)[None, None] * np.exp(-(th / 1.5) ** 1.3)[..., None] + (SOL * 60)[None, None] * np.clip((.46 - th) / .12, 0, 1)[..., None]
    A = rideaux(); h, w = A[0].shape; fx = w / 2 / math.tan(math.radians(9)); u = R[..., 0] / np.maximum(R[..., 1], .1); v = R[..., 2] / np.maximum(R[..., 1], .1); t0 = math.tan(math.radians(3)); px = (w / 2 + fx * u).astype(f4); py = (h / 2 - fx * (v - t0)).astype(f4); bande = np.exp(-(np.maximum(el, 0) / 1.4) ** 2)[..., None]
    for i, (tr, coul) in enumerate(((.66, (1.16, 1.08, .84)), (.40, (.70, .72, .50)), (.14, (.30, .36, .21)))):
        a = cv2.remap(A[2 - i], px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]; b = np.clip(tr + (1 - tr) * .70 * bande, 0, 1); c = c * (1 - a * (1 - b)) + np.array(coul, f4) * a * (1 - b)
    bas = np.clip((.2 - el) / 1.4, 0, 1)[..., None] * .7; c = c * (1 - bas) + np.array([1.5, 1.30, 1.04], f4) * bas
    return disque(c.astype(f4), K.flou_loin(f, W)) * f4(2 ** (V_("GONFLE_D", 1.6) * K.jour(f)))


def fond(E, cam, f, d):
    """image de Cycles (fond transparent) posée sur le dehors ; au ras des silhouettes le ciel est plafonné, le bord reste lisse"""
    r = E["rgb"].astype(f4); H, W = r.shape[:2]; t = 1 - np.clip(E.get("alpha", np.ones((H, W), f4)), 0, 1); C = dehors(cam, H, W, f); k = cv2.GaussianBlur(cv2.erode(t, np.ones((3, 3), np.uint8)), (0, 0), .8 * W / 1600 + .3)[..., None]; L = C.max(-1, keepdims=True); B = C * np.minimum(1, 1.4 / L); return r + t[..., None] * (B + (C - B) * k ** 1.5)


# ------------------------------------------------------------------ air de la salle : faisceau de la porte
def phase(mu, g=.56, iso=.14): return iso + (1 - iso) * (1 - g * g) / np.power(1 + g * g - 2 * g * mu, 1.5)
def _marche(R, o, dist, f, n):
    vol = noise3(5); T = np.ones(dist.shape, f4); Ls = np.zeros_like(T); La = np.zeros_like(T); dq = np.abs(R[..., 0] * K.P2._CA - R[..., 1] * K.P2._SA); dt = -(R[..., 0] * K.P2._SA + R[..., 1] * K.P2._CA); dh = np.abs(R[..., 2] + K.P2._TE * dt)
    for i in range(n):
        a, b = (i / n) ** 1.15, ((i + 1) / n) ** 1.15; s = dist * (a + b) / 2; ds = dist * (b - a); q = o + R * s[..., None]; x, y, z = q[..., 0], q[..., 1], q[..., 2]
        nz = sample3(vol, (q + np.array([.004, -.014, -.003], f4) * f) / 5.2 * 64) * .62 + sample3(vol, (q * 2.7 + np.array([-.006, -.020, -.006], f4) * f) / 5.2 * 64 + 31) * .38
        rho = DENS * (.25 + 1.5 * nz) * (.45 + .55 * K.doux(y + 11., 7.)); tr = np.exp(-rho * ds); v = K.soleil_porte(x, y, z, dq * ds * .5, dh * ds * .5); Ls += T * (1 - tr) * v; La += T * (1 - tr) * np.clip(1.15 + y / 26, .3, 1.2); T *= tr
    return np.stack([Ls, La, T], -1)
def air(rgb, pos, hit, cam, f, sc=2, n=72):
    H, W = rgb.shape[:2]; h, w = H // sc, W // sc; R, o = cam_rays(cam, h, w); RR, _ = cam_rays(cam, H, W); RR = RR.astype(f4); sortie = lambda R_: np.where(R_[..., 1] > .05, (K.Y1 + 1. - o[1]) / np.maximum(R_[..., 1], .05), 40.)
    dd = np.minimum(np.where(hit, np.linalg.norm(pos - o, axis=-1), 40.), sortie(RR)).astype(f4); dist = np.minimum(cv2.resize(dd, (w, h), interpolation=cv2.INTER_NEAREST), sortie(R)).astype(f4); ld, lh = np.log1p(dist), np.log1p(dd); X = joint_up(joint_blur(_marche(R, o, dist, f, n), ld, 3, .10), ld, lh)
    PH = phase((RR @ K.SOLEIL.astype(f4)).clip(-1, 1))[..., None]; j = 2 ** (V_("GONFLE_A", 1.5) * K.jour(f)); L = (X[..., :1] * PH * AIR * ESOL / (4 * math.pi) + X[..., 1:2] * np.array([.30, .255, .205], f4)) * j; return rgb * X[..., 2:3] + L


# ------------------------------------------------------------------ poussière dans le jour, poussée doucement vers la porte
PSS = V_("PSS", .40)
def poussiere(rgb, pos, hit, cam, f, n=9000):
    H, W = rgb.shape[:2]; r = np.random.default_rng(77); M = np.asarray(cam["matrix"], float); o = M[:3, 3]; fx = cam["fx"] * W; out = np.zeros((H, W), f4); dep = np.where(hit, np.linalg.norm(pos - o, axis=-1), 1e3); lo, hi = np.array([-3.4, -19.6, .02]), np.array([2.6, -.3, 5.6]); base = r.random((n, 3)); ph = r.random((n, 3)) * 6.28
    v = r.normal(0, 1, (n, 3)) * [.0022, .0024, .0018] + [0, .0060 * clef(f, (1, 1.), (18, 1.6), (40, 1.), (77, .5)), -.0008]; am = np.exp(r.normal(-1.55, 1.05, n)); amas = sample3(noise3(9), (base * (hi - lo)).astype(f4) / 4. * 64); am *= np.clip((amas - .36) * 3.2, .05, 1.6); D0 = K.foyer(f); j = 2 ** (1.2 * K.jour(f))
    for sub in (-.17, .0, .17):
        g = f + sub; q = lo + ((base * (hi - lo) + v * g + .022 * np.sin(g * .06 * (1 + base) + ph)) % (hi - lo)); c = (q - o) @ M[:3, :3]; z = -c[:, 2]; ok = z > 1.2; u, w_ = W / 2 + c[:, 0] / np.maximum(z, .1) * fx, H / 2 - c[:, 1] / np.maximum(z, .1) * fx; ok &= (u > 2) & (u < W - 3) & (w_ > 2) & (w_ < H - 3)
        L = np.linalg.norm(q - o, axis=1); vis = K.soleil_porte(q[:, 0], q[:, 1], q[:, 2], 0, 0); mu = ((q - o) / L[:, None]) @ K.SOLEIL; e = vis * phase(mu, .80, .10) * am * .42 / np.maximum(z, 1.2) ** 1.7 * (W / 1600) ** 2 * j
        for i in np.nonzero(ok & (e > .0012 * (W / 1600) ** 2))[0]:
            if dep[int(w_[i]), int(u[i])] < L[i]: continue
            s = max(.50 * W / 1600 + .1, .5 * (K.FOCALE * 1e-3) ** 2 / K.OUV * abs(1 / z[i] - 1 / D0) / .036 * W * .5)
            if s > 9 * W / 1600: continue
            k = int(s * 2.6) + 1; x0, y0 = int(u[i]), int(w_[i])
            if x0 - k < 0 or y0 - k < 0 or x0 + k >= W or y0 + k >= H: continue
            yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; rr = ((xx + x0 + .5 - u[i]) ** 2 + (yy + y0 + .5 - w_[i]) ** 2) / s ** 2; out[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1] += e[i] / 3 / s ** 2 * np.exp(-.5 * rr ** (1. if s < 1.2 else 2.))
    return rgb + out[..., None] * AIR * PSS


def eblouissement(rgb, cam, f, vis):
    """le soleil est dans le champ : voile d'objectif, selon la part visible du disque"""
    H, W = rgb.shape[:2]; R, o = cam_rays(cam, H, W); th = np.degrees(np.arccos((R @ K.SOLEIL.astype(f4)).clip(-1, 1))); voile = 1.7 / (th ** 2 + 1.3) + .15 / (th + 1.4); return rgb + (voile * vis * V_("EBL", .55) * 2 ** (1.2 * K.jour(f)))[..., None] * SOL ** .55 * .8
def soleil_vu(E, cam):
    """part du disque du soleil que la caméra voit (les feuilles qui passent devant l'éteignent)"""
    a = E.get("alpha"); H, W = E["rgb"].shape[:2]; o = np.asarray(cam["matrix"], f4)[:3, 3]; x, y, _ = RP.project((o + K.SOLEIL * 500).astype(f4)[None], cam, H, W); x, y = float(x[0]), float(y[0])
    if a is None or not (0 <= x < W and 0 <= y < H): return 0.
    r = max(2, int(.012 * W)); q = a[max(0, int(y) - r):int(y) + r + 1, max(0, int(x) - r):int(x) + r + 1]; return float(1 - np.clip(q, 0, 1).mean()) if q.size else 0.


def fini(E, cam, f, d):
    vis = soleil_vu(E, cam)
    if "suite" not in E: E = {**E, "rgb": fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    P = E["pos"]; o = np.asarray(cam["matrix"], f4)[:3, 3]; hit = np.linalg.norm(P - o, axis=-1) < 600
    r = air(E["rgb"], P, hit, cam, f); r = poussiere(r, P, hit, cam, f); r = eblouissement(r, cam, f, vis); r = bloom(r, .055 + .06 * K.jour(f), (3, 10, 32, 110)); r = aberration(vignette(r, .24), .15)
    t = np.clip((np.log2(np.maximum(r @ LUM, 0) + 1e-4) - np.log2(.18)) / 3.4 + .5, 0, 1)[..., None]; r = r * ((1 - t) * np.array([1.02, 1., 1.0], f4) + t * np.array([1.04, 1., .93], f4)); return lisse_bords(to_display(r, exposure=V_("EXPO", .7)))
