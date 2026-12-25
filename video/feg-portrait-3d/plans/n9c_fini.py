"""Finition du plan n9c : le pays derrière la porte, l'air de la salle (faisceau du matin, coupé par la muraille et par l'homme), poussière, flou de mouvement de l'appareil, halo, étalonnage. D'après plans/p2_fini.py (même porte, même air)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import n9c_commun as K, reproj as RP
f4 = np.float32; V_ = lambda k, d: float(os.environ.get(k, d)); GRAIN = V_("GRAIN", .009); LUM = np.array([.2126, .7152, .0722], f4); DN = os.path.join(HERE, "..", "lib", "n9c")
SOL = np.array([1., .83, .63], f4); AIR = np.array([1., .88, .72], f4); ESOL = 11.; DENS = V_("DENS", .0016); AMB = np.array([.30, .265, .22], f4) * V_("AMB", .8); EXPO = V_("EXPO", .55)
def clef(f, *k): return K.P2.pchip(k, f)
def pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ le pays : la vue du début de n10b, dans la brume claire du matin
_pays = {}
def disque(im, R):
    """flou de mise au point : disque plein de rayon R"""
    if R < .6: return im
    n = int(math.ceil(R)); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(f4); k = np.clip(R + .5 - np.hypot(x, y), 0, 1); return cv2.filter2D(im, -1, k / k.sum(), borderType=cv2.BORDER_REPLICATE)
KP, XP = V_("KP", .30), V_("XP", 535.)                                  # réduction du paysage dans la porte ; colonne de l'image de n10b placée dans l'axe
BRUME = np.array([1.42, 1.36, 1.20], f4) * V_("BRUME", .66)
def dehors(cam, H, W, f):
    if not _pays:
        z = np.load(DN + "/pays.npz"); _pays.update(rgb=cv2.GaussianBlur(z["rgb"], (0, 0), .8), al=z["al"], YH=float(z["YH"]), FX=float(z["FX"]), ciel=np.load(DN + "/ciel.npy").astype(f4))
    R, o = cam_rays(cam, H, W); R = R.astype(f4); y = np.maximum(R[..., 1], .1); u, v = R[..., 0] / y, R[..., 2] / y; mu = (R @ K.SOLEIL.astype(f4)).clip(-1, 1); th = np.degrees(np.arccos(mu))
    C = cv2.remap(_pays["ciel"], ((u + .40) / .80 * 1199).astype(f4), ((.50 - v) / .55 * 824).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * V_("CIELP", 1.7); g = (C @ LUM)[..., None]; C = np.maximum(g + (C - g) * V_("SATC", 2.4), 0)
    kh = np.exp(-(np.maximum(v, 0) / V_("BRUMEH", .045)) ** 1.25)[..., None] * V_("BRUMEK", .72); C = C * (1 - kh) + BRUME * kh; C = C + (SOL ** .7 * V_("LUEUR", 1.1))[None, None] * np.exp(-(th / V_("LUEURA", 4.5)) ** 1.2)[..., None]
    e = _pays["FX"] / KP; x, yy = (XP + u * e).astype(f4), (_pays["YH"] - v * e).astype(f4); L = cv2.remap(_pays["rgb"], x, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); A = cv2.remap(_pays["al"], x, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
    p = np.maximum(-v, 0) * 1.; h = (V_("VOILE0", .10) + V_("VOILE1", .68) * np.exp(-(p / V_("VOILEP", .016))))[..., None]; L = L * V_("TERRE", 2.1) * (1 - h) + BRUME * .86 * h; C = C * (1 - A) + L * A
    return disque(C.astype(f4), max(.9 * W / 1600, K.flou_loin(f, W)))


def fond(E, cam, f, d):
    """image de Cycles (fond transparent) posée sur le dehors ; au ras des silhouettes le ciel est plafonné, le bord reste lisse"""
    r = E["rgb"].astype(f4); H, W = r.shape[:2]; t = 1 - np.clip(E.get("alpha", np.ones((H, W), f4)), 0, 1)
    if t.max() < .01: return r
    C = dehors(cam, H, W, f); k = cv2.GaussianBlur(cv2.erode(t, np.ones((3, 3), np.uint8)), (0, 0), .8 * W / 1600 + .3)[..., None]; L = C.max(-1, keepdims=True); B = C * np.minimum(1, 1.1 / L); return r + t[..., None] * (B + (C - B) * k ** 1.5)


# ------------------------------------------------------------------ ombre de l'homme dans l'air (d'après p2_fini.py)
_omb = {}
def ombre_homme(d):
    if d not in _omb:
        z = np.load(d + "/homme_ombre.npz"); m = np.pad(z["m"].astype(f4), 80); _omb[d] = ([cv2.GaussianBlur(m, (0, 0), s) for s in (.35, .7, 1.4, 2.8, 5.6, 11.2, 22.4)], float(z["p"]), float(z["x0"]) - 80 * float(z["p"]), -80 * float(z["p"]))
    return _omb[d]
def sans_homme(x, y, z, d, flou=0.):
    """part du soleil que l'homme laisse passer au point (x, y, z)"""
    P, p, x0, z0 = ombre_homme(d); t = (K.HOMME[1] - y) / K.P2._CA; i = (x + t * K.P2._SA - x0) / p; j = (z + t * K.P2._TE - z0) / p; s = np.clip(np.log2(np.maximum((np.maximum(t, 0) * K.DISQUE * .28 + flou * .5) / p, .35) / .35), 0, 5.999); k = s.astype(np.int32); a = s - k; h, w = P[0].shape
    ok = (t > 0) & (i > 0) & (i < w - 1) & (j > 0) & (j < h - 1); ii, jj = np.clip(i, 0, w - 1).astype(np.int32), np.clip(j, 0, h - 1).astype(np.int32); S = np.stack(P); return 1 - np.where(ok, S[k, jj, ii] * (1 - a) + S[k + 1, jj, ii] * a, 0)


# ------------------------------------------------------------------ air de la salle : faisceau de la porte
def phase(mu, g=.56, iso=.14): return iso + (1 - iso) * (1 - g * g) / np.power(1 + g * g - 2 * g * mu, 1.5)
def souffle_air(f): return clef(f, (1, 1.), (36, 1.), (48, 1.9), (77, 1.4))
def _marche(R, o, dist, f, d, n):
    vol = noise3(5); T = np.ones(dist.shape, f4); Ls = np.zeros_like(T); La = np.zeros_like(T); SA, CA, TE = K.P2._SA, K.P2._CA, K.P2._TE; dq = np.abs(R[..., 0] * CA - R[..., 1] * SA); dt = -(R[..., 0] * SA + R[..., 1] * CA); dh = np.abs(R[..., 2] + TE * dt)
    for i in range(n):
        a, b = (i / n) ** 1.15, ((i + 1) / n) ** 1.15; s = dist * (a + b) / 2; ds = dist * (b - a); q = o + R * s[..., None]; x, y, z = q[..., 0], q[..., 1], q[..., 2]
        nz = sample3(vol, (q + np.array([.004, .020, -.003], f4) * f) / 5.2 * 64) * .62 + sample3(vol, (q * 2.7 + np.array([-.006, .040, -.006], f4) * f) / 5.2 * 64 + 31) * .38
        rho = DENS * (.25 + 1.5 * nz) * (.55 + .45 * K.doux(y + 11., 7.)); tr = np.exp(-rho * ds); v = K.soleil_porte(x, y, z, dq * ds * .5, dh * ds * .5) * sans_homme(x, y, z, d, (dq + dh) * ds * .25); Ls += T * (1 - tr) * v; La += T * (1 - tr) * np.clip(1.15 + y / 26, .3, 1.2); T *= tr
    return np.stack([Ls, La, T], -1)
def air(rgb, pos, hit, cam, f, d, sc=2, n=72):
    H, W = rgb.shape[:2]; h, w = H // sc, W // sc; R, o = cam_rays(cam, h, w); RR, _ = cam_rays(cam, H, W); RR = RR.astype(f4); sortie = lambda R_: np.where(R_[..., 1] > .05, (K.Y1 + 1. - o[1]) / np.maximum(R_[..., 1], .05), 40.)
    dd = np.minimum(np.where(hit, np.linalg.norm(pos - o, axis=-1), 40.), sortie(RR)).astype(f4); dist = np.minimum(cv2.resize(dd, (w, h), interpolation=cv2.INTER_NEAREST), sortie(R)).astype(f4); ld, lh = np.log1p(dist), np.log1p(dd); X = joint_up(joint_blur(_marche(R, o, dist, f, d, n), ld, 3, .10), ld, lh)
    k = np.ones((5, 5), np.uint8); bord = (cv2.dilate(lh, k) - cv2.erode(lh, k)) > .045
    if bord.any(): X[bord] = _marche(RR[bord], o, dd[bord], f, d, n)
    PH = phase((RR @ K.SOLEIL.astype(f4)).clip(-1, 1))[..., None]; L = X[..., :1] * PH * AIR * ESOL / (4 * math.pi) + X[..., 1:2] * AMB; k = cv2.GaussianBlur(bord.astype(f4), (0, 0), 1.)[..., None]; L = L * (1 - k) + cv2.GaussianBlur(L, (0, 0), .75) * k; return rgb * X[..., 2:3] + L


# ------------------------------------------------------------------ poussière dans le jour ; quand l'air entre, elle vient vers nous
PSS = V_("PSS", .34)
def _derive(f):
    """chemin parcouru par l'air vers nous (m)"""
    x = np.arange(1, 78, dtype=float); g = .004 + .050 * np.exp(-((x - 47) / 7.) ** 2) + .012 * pas(x, 40, 60); return float(np.interp(f, x, np.cumsum(g)))
def poussiere(rgb, pos, hit, cam, f, d, n=7000):
    H, W = rgb.shape[:2]; r = np.random.default_rng(77); M = np.asarray(cam["matrix"], float); o = M[:3, 3]; fx = cam["fx"] * W; out = np.zeros((H, W), f4); dep = np.where(hit, np.linalg.norm(pos - o, axis=-1), 1e3); lo, hi = np.array([-2.6, -19.6, .80]), np.array([3.0, -.3, 5.8]); base = r.random((n, 3)); ph = r.random((n, 3)) * 6.28
    v = r.normal(0, 1, (n, 3)) * [.0022, .0024, .0018]; am = np.exp(r.normal(-1.55, 1.05, n)); amas = sample3(noise3(9), (base * (hi - lo)).astype(f4) / 4. * 64); am *= np.clip((amas - .36) * 3.2, .05, 1.6); D0 = K.foyer(f)
    for sub in (-.17, .0, .17):
        g = f + sub; q = lo + ((base * (hi - lo) + v * g + [0, -_derive(g), -.0008 * g] + .022 * np.sin(g * .06 * (1 + base) + ph)) % (hi - lo)); c = (q - o) @ M[:3, :3]; z = -c[:, 2]; ok = z > 1.2; u, w_ = W / 2 + c[:, 0] / np.maximum(z, .1) * fx, H / 2 - c[:, 1] / np.maximum(z, .1) * fx; ok &= (u > 2) & (u < W - 3) & (w_ > 2) & (w_ < H - 3)
        L = np.linalg.norm(q - o, axis=1); vis = K.soleil_porte(q[:, 0], q[:, 1], q[:, 2], 0, 0) * sans_homme(q[:, 0], q[:, 1], q[:, 2], d); mu = ((q - o) / L[:, None]) @ K.SOLEIL; e = vis * phase(mu, .80, .10) * am * .42 / np.maximum(z, 1.2) ** 1.7 * (W / 1600) ** 2
        for i in np.nonzero(ok & (e > .0012 * (W / 1600) ** 2))[0]:
            if dep[int(w_[i]), int(u[i])] < L[i]: continue
            s = max(.50 * W / 1600 + .1, .5 * (K.FOCALE * 1e-3) ** 2 / K.OUV * abs(1 / z[i] - 1 / D0) / .036 * W * .5)
            if s > 9 * W / 1600: continue
            k = int(s * 2.6) + 1; x0, y0 = int(u[i]), int(w_[i])
            if x0 - k < 0 or y0 - k < 0 or x0 + k >= W or y0 + k >= H: continue
            yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; rr = ((xx + x0 + .5 - u[i]) ** 2 + (yy + y0 + .5 - w_[i]) ** 2) / s ** 2; out[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1] += e[i] / 3 / s ** 2 * np.exp(-.5 * rr ** (1. if s < 1.2 else 2.))
    return rgb + out[..., None] * AIR * PSS * souffle_air(f)


def fini(E, cam, f, d):
    if "suite" not in E: E = {**E, "rgb": fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    P = E["pos"]; o = np.asarray(cam["matrix"], f4)[:3, 3]; hit = np.linalg.norm(P - o, axis=-1) < 600; W = P.shape[1]
    r = air(E["rgb"], P, hit, cam, f, d); r = poussiere(r, P, hit, cam, f, d); r = RP.motion_blur(r, P, K.cam(f - 1), K.cam(f + 1), maxlen=150 * W / 1600, taps=15)
    r = bloom(r, V_("HALO", .075), (3, 10, 32, 110)); r = aberration(vignette(r, .24), .15)
    t = np.clip((np.log2(np.maximum(r @ LUM, 0) + 1e-4) - np.log2(.18)) / 3.4 + .5, 0, 1)[..., None]; r = r * ((1 - t) * np.array([1.00, 1., 1.03], f4) + t * np.array([1.03, 1., .95], f4)); return lisse_bords(to_display(r, exposure=EXPO))


# ------------------------------------------------------------------ recalage (tools/suite.py --mode fixe) : les coins de feuilles se soulèvent, il faut les suivre
_proj, _ys = RP.project, {}
def _image(cam):
    if not _ys:
        for q in range(0, 2 * K.LAST + 4): _ys[q / 2] = K.etat(q / 2)[0][1]
    y = cam["matrix"][1][3]; return min(_ys, key=lambda q: abs(_ys[q] - y))
def _suivre(P, fa, fb):
    if abs(fa - fb) < .25: return P
    m = (np.abs(P[..., 0]) < .77) & (P[..., 1] > K.rang_y(0) - .16) & (P[..., 1] < K.rang_y(K.NY - 1) + .16) & (P[..., 2] > K.ZT + .0003) & (P[..., 2] < K.ZT + .075); Q = P.copy()
    if m.any(): p = P[m]; Q[m, 2] = p[:, 2] + (K.souleve(p, fb) - K.souleve(p, fa)).astype(f4)
    return Q
def _motion(P, ca, cb, h, w): x0, y0, _ = _proj(P, ca, h, w); x1, y1, z = _proj(_suivre(P, _image(ca), _image(cb)), cb, h, w); return x1 - x0, y1 - y0, z
RP.motion = _motion
