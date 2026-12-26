"""Finition du plan n9c : le pays derrière la porte, l'air de la salle (faisceau du matin, coupé par la muraille et par l'homme), poussière, flou de mouvement de l'appareil, halo, étalonnage. D'après plans/p2_fini.py (même porte, même air)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import n9c_commun as K, reproj as RP
f4 = np.float32; V_ = lambda k, d: float(os.environ.get(k, d)); GRAIN = V_("GRAIN", .009); LUM = np.array([.2126, .7152, .0722], f4); DN = os.path.join(HERE, "..", "lib", "n9c")
SOL = np.array([1., .83, .63], f4); AIR = np.array([1., .88, .72], f4); ESOL = 11.; DENS = V_("DENS", .0012); AMB = np.array([.30, .265, .22], f4) * V_("AMB", 1.6); EXPO = V_("EXPO", .92)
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
    C = cv2.remap(_pays["ciel"], ((u + .40) / .80 * 1199).astype(f4), ((.50 - v) / .55 * 824).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * V_("CIELP", 1.7); g = (C @ LUM)[..., None]; C = np.maximum(g + (C - g) * V_("SATC", 1.42), 0)
    kh = np.exp(-(np.maximum(v, 0) / V_("BRUMEH", .045)) ** 1.25)[..., None] * V_("BRUMEK", .80); C = C * (1 - kh) + BRUME * kh; C = C + (SOL ** .7 * V_("LUEUR", 1.1))[None, None] * np.exp(-(th / V_("LUEURA", 4.5)) ** 1.2)[..., None]
    if "cote" not in _pays: z = np.load(os.environ.get("COTE_NPZ", DN + "/cote.npz")); _pays["cote"] = {"rgb": z["rgb"].astype(f4), "al": z["al"].astype(f4) / 255, "rive": z["rive"], **{k: float(z[k]) for k in ("U", "VH", "P", "OZ", "DEC", "LIGNE")}}
    return disque(cote(C, u, v, f).astype(f4), max(V_("FLOUP", 1.9) * W / 1600, K.flou_loin(f, W)))


TUILE, NT = 150., 1024                                                 # la houle : carré de 150 m qui se répète, calculé par spectre (petites vagues de baie, 20 cm)
_mer = {}
def vagues(f):
    """pentes de l'eau (en travers, vers le large) à l'image f"""
    if "h0" not in _mer:
        r = np.random.default_rng(11); k = np.fft.fftfreq(NT, TUILE / NT) * 2 * np.pi; kx, ky = np.meshgrid(k, k); K_ = np.hypot(kx, ky); K_[0, 0] = 1; kp = 2 * np.pi / 11.; an = np.arctan2(ky, kx) - math.radians(-68)
        S = np.exp(-1.25 * (kp / K_) ** 2) / K_ ** 3.7 * (.12 + .88 * np.maximum(np.cos(an), 0) ** 3) * np.exp(-(K_ * .10) ** 2); S[0, 0] = 0; h0 = (r.normal(size=S.shape) + 1j * r.normal(size=S.shape)) * np.sqrt(S); w = np.sqrt(9.81 * K_); _mer.update(h0=h0, w=w, kx=kx, ky=ky); q = np.fft.ifft2(1j * ky * h0).real; _mer["n"] = V_("PENTE", .115) / q.std()
    h = _mer["h0"] * np.exp(-1j * _mer["w"] * f / 24) * _mer["n"]; return np.fft.ifft2(1j * _mer["kx"] * h).real.astype(f4), np.fft.ifft2(1j * _mer["ky"] * h).real.astype(f4)
def eau(u, v, f, z):
    """la mer entre la rive et nous, 6 lignes par pixel : reflet du ciel et de la forêt selon la pente (Fresnel), bleu profond, éclats du soleil, écume sur la rive"""
    n = 6; h, w = u.shape; dv = (v[0, w // 2] - v[-1, w // 2]) / max(h - 1, 1); us = np.repeat(u, n, 0); vs = np.repeat(v, n, 0) + np.tile((np.arange(n, dtype=f4) + .5) / n - .5, h)[:, None] * dv; p = np.maximum(z["DEC"] - vs, .02); D = z["OZ"] / p; X = us * D; sx, sy = vagues(f)
    g = lambda i: cv2.remap(i, ((X / TUILE * NT) % NT).astype(f4), ((D / TUILE * NT) % NT).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); vol = noise3(5).astype(f4); bruit = lambda a_, b_, k, s_: cv2.remap(vol[:, :, k], ((D / b_ + s_ * f) % 64).astype(f4), ((X / a_) % 64).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    ris = .72 + .62 * bruit(9., 4., 21, .003); sx, sy = g(sx) * ris * (.5 + .5 * float(pas(f, 57, 64))), g(sy) * ris * (.5 + .5 * float(pas(f, 57, 64))); N = np.stack([-sx, -sy, np.ones_like(sx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); R = np.stack([us, np.ones_like(us), -p], -1); R /= np.linalg.norm(R, axis=-1, keepdims=True); c = np.maximum(-(R * N).sum(-1), .02); F = (.02 + .98 * (1 - c) ** 5)[..., None]; Q = R + 2 * c[..., None] * N; e = np.abs(Q[..., 2])[..., None]
    ciel = np.array([.52, .68, .86], f4) + (np.array([.10, .26, .60], f4) - np.array([.52, .68, .86], f4)) * np.clip(e / .40, 0, 1) ** .60; arbre = np.clip(1 - e / np.maximum(20. / np.maximum(420 - D, 8.), .02)[..., None], 0, 1) ** .5; ciel = ciel * (1 - arbre * .75) + np.array([.10, .16, .15], f4) * arbre * .75                                          # au ras de la rive, l'eau reflète les arbres
    q = np.interp(us[0], np.linspace(-z["U"], z["U"], len(z["rive"])), z["rive"]).astype(f4)[None] - vs; bas = np.exp(-np.clip(q, 0, 1) / .0045)[..., None]; fond_ = np.array([.016, .085, .21], f4) * (1 - bas) + np.array([.16, .30, .28], f4) * bas; m = fond_ * (1 - F) + ciel * F
    S = K.SOLEIL.astype(f4); d = np.clip((Q @ S), -1, 1); m = m + (np.exp((d - 1) / .0022) * F[..., 0] * V_("ECLATS", .13) * 14 * float(pas(f, 57, 64)))[..., None] * SOL
    seg = lambda k, s_: np.clip(cv2.remap(vol[:, :, k], np.full_like(us, 7.3 + .015 * f), (us * s_ % 64).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * 3.4 - 1.25, 0, 1); ec = 0
    for pos, l, k, s_, a_ in ((.0004, .0009, 15, 210., 1.2), (.0031, .0006, 27, 160., .95), (.0066, .0005, 52, 120., .55)): p_ = pos + .0007 * (cv2.remap(vol[:, :, k + 3], np.full_like(us, 3.), (us * 90. % 64).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) - .5); ec = ec + a_ * np.exp(-((q - p_) / l) ** 2) * seg(k, s_)
    ec = np.clip(ec, 0, .85)[..., None]; m = m * (1 - ec) + np.array([.92, .92, .90], f4) * ec; return m.reshape(h, n, w, 3).mean(1).astype(f4)


def cote(C, u, v, f):
    """en face, de l'autre côté de l'eau : la forêt et la plage du plan suivant, revues d'ici (n9c_cote.py) ; devant elles, la mer calculée : houle, risées, éclats, filet d'écume sur la rive"""
    z = _pays["cote"]; L, A, U, VH, P = z["rgb"], z["al"], z["U"], z["VH"], z["P"]; x, y = ((u + U) * P - .5).astype(f4), ((VH - v) * P - .5).astype(f4); q = lambda i: cv2.remap(i, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); s = max(.6, .42 * P * 1.333 / u.shape[1]); T, a = q(cv2.GaussianBlur(L, (0, 0), s)) * V_("TERRE", .66), q(cv2.GaussianBlur(A, (0, 0), s))
    lig = np.nonzero((v < z["LIGNE"] + .004).any(1))[0]; mer = np.zeros_like(C)
    if len(lig): j0, j1 = lig[0], lig[-1] + 1; mer[j0:j1] = eau(u[j0:j1], v[j0:j1], f, z)
    M = np.where((v < z["LIGNE"] + .004)[..., None], mer, C); a = a[..., None]; R_ = M * (1 - a) + T; gr = (R_ @ LUM)[..., None]; R_ = gr + (R_ - gr) * V_("SATP", 1.10); k = (V_("BRUMEP", .03) * np.exp(-((v - .02) / .05) ** 2))[..., None]
    t = np.maximum(a, (v < z["LIGNE"] + .004)[..., None]); return C * (1 - t) + (R_ * V_("COTE", 1.0) * (1 - k) + BRUME * k) * t


def fond(E, cam, f, d): return _fond(E, cam, f - K.DEC, d)                 # f : image du film ; tout le reste du fichier parle en instants internes (n9c_commun.py)
def _fond(E, cam, f, d):
    """image de Cycles (fond transparent) posée sur le dehors ; au ras des silhouettes le ciel est plafonné, le bord reste lisse"""
    r = E["rgb"].astype(f4); H, W = r.shape[:2]; t = 1 - np.clip(E.get("alpha", np.ones((H, W), f4)), 0, 1)
    if t.max() < .01: return r
    n = max(3, int(9 * W / 1600)) | 1; R, o_ = cam_rays(cam, H, W); ry = np.maximum(R[..., 1], .05); trou = (t > .02) & ((R[..., 2] / ry < -(o_[2] - .10) / (3.5 - o_[1]) - .012) | (np.abs(R[..., 0]) / ry > .175))
    if trou.any():                                                     # image recalculée : ce qu'aucune voisine n'a vu, loin de la porte, est comblé par ce qui l'entoure (pas de ciel ici)
        g = lambda q, s: cv2.GaussianBlur(q, (0, 0), s * W / 1600 + .5); w = (~trou).astype(f4); f_ = np.zeros_like(r); p_ = np.zeros((H, W, 1), f4)
        for s in (3, 9, 27): w_ = g(w, s)[..., None]; k_ = (1 - p_) * np.clip(w_ * 4, 0, 1); f_ += k_ * g(r * w[..., None], s) / np.maximum(w_, 1e-4); p_ += k_
        r = np.where(trou[..., None], f_ / np.maximum(p_, 1e-4), r); t = np.where(trou, 0, t)
        if "alpha" in E: E["alpha"] = np.where(trou, 1, E["alpha"]).astype(f4)
    t = np.where(R[..., 2] > .13 * R[..., 1], np.minimum(t, cv2.morphologyEx(t.astype(f4), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))), t)      # pas de ciel dans les joints des claveaux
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
def air(rgb, pos, hit, cam, f, d, al=None):
    """au bord d'une silhouette, un pixel est à moitié pierre, à moitié ciel : l'air est calculé pour les deux distances puis mêlé (sinon : ligne pointillée)"""
    if al is None or al.min() > .97: X, PH = _air(pos, hit, cam, f, d)
    else:
        t = np.clip(1 - al, 0, 1)[..., None]; o = np.asarray(cam["matrix"], f4)[:3, 3]; ok = (al > .97) & hit; dd = np.where(ok, np.linalg.norm(pos - o, axis=-1), 1e4).astype(f4); pr = cv2.erode(dd, np.ones((7, 7), np.uint8)); RR = cam_rays(cam, *al.shape)[0].astype(f4); pr = np.where(ok, dd, np.where(pr < 9e3, pr, 40.))
        X, PH = _air(o + RR * pr[..., None], np.ones_like(hit), cam, f, d); X2, _ = _air(pos, np.zeros_like(hit), cam, f, d); X = X * (1 - t) + X2 * t
    lui = hit & (np.abs(pos[..., 0] - K.HOMME[0]) < .6) & (np.abs(pos[..., 1] - K.HOMME[1]) < .5) & (pos[..., 2] > .19); lui = cv2.GaussianBlur((lui & ((al if al is not None else 1) > .5)).astype(f4), (0, 0), .7 * lui.shape[1] / 1600)[..., None]; X = np.concatenate([X[..., :2] * (1 - V_("AIRLUI", .55) * lui), X[..., 2:]], -1)      # l'air se fait plus mince devant lui : le bleu nuit et les plis du costume restent
    rgb = habit(rgb, pos, lui); return rgb * X[..., 2:3] + X[..., :1] * PH * AIR * ESOL * V_("FAISC", .38) / (4 * math.pi) + X[..., 1:2] * AMB
def habit(rgb, pos, lui):
    """lui, de dos : même homme que dans n9a. Cheveux ras gris foncé et nuque brune (le liseré chaud les blanchissait), col de chemise moins blanc, veste, pantalon et chaussures distincts"""
    z = pos[..., 2]; l = lui[..., 0]; b = lambda a_, c_: np.clip((z - a_) / (c_ - a_), 0, 1); tete = b(1.715, 1.755) * l; col = b(1.655, 1.675) * (1 - b(1.715, 1.755)) * l; bas_ = (1 - b(.965, .985)) * l; ourlet = np.exp(-((z - .972) / .014) ** 2) * l; pied = (1 - b(.235, .285)) * l
    haut = b(1.87, 1.92); g = (rgb @ LUM)[..., None]; gris = g * np.array([1.02, 1., .99], f4); T_ = rgb * .45 + gris * .55; T_ = T_ * np.minimum(1, V_("TETEMAX", .050) / np.maximum(T_ @ LUM, 1e-5))[..., None] ** .72 * (1 + .45 * haut[..., None])
    C_ = rgb * np.minimum(1, V_("COLMAX", .055) / np.maximum(g[..., 0], 1e-5))[..., None] ** .75; k = 1 + V_("LUIK", .35) * l * (1 - tete) * (1 - col); k = k * (1 - .20 * bas_) * (1 - .45 * ourlet) * (1 - .60 * pied)
    r = rgb * (1 - tete - col)[..., None].clip(0, 1) + T_ * tete[..., None] + C_ * col[..., None]; return (r * k[..., None]).astype(f4)
def _air(pos, hit, cam, f, d, sc=2, n=72):
    H, W = hit.shape; h, w = H // sc, W // sc; R, o = cam_rays(cam, h, w); RR, _ = cam_rays(cam, H, W); RR = RR.astype(f4); sortie = lambda R_: np.where(R_[..., 1] > .05, (K.Y1 + 1. - o[1]) / np.maximum(R_[..., 1], .05), 40.)
    dd = np.minimum(np.where(hit, np.linalg.norm(pos - o, axis=-1), 40.), sortie(RR)).astype(f4); dist = np.minimum(cv2.resize(dd, (w, h), interpolation=cv2.INTER_NEAREST), sortie(R)).astype(f4); ld, lh = np.log1p(dist), np.log1p(dd); X = joint_up(joint_blur(_marche(R, o, dist, f, d, n), ld, 3, .10), ld, lh)
    k = np.ones((5, 5), np.uint8); bord = (cv2.dilate(lh, k) - cv2.erode(lh, k)) > .045
    if bord.any(): X[bord] = _marche(RR[bord], o, dd[bord], f, d, n)
    PH = phase((RR @ K.SOLEIL.astype(f4)).clip(-1, 1))[..., None]; k = cv2.GaussianBlur(bord.astype(f4), (0, 0), 1.)[..., None]; return X * (1 - k) + cv2.GaussianBlur(X, (0, 0), .75) * k, PH


# ------------------------------------------------------------------ poussière dans le jour ; quand l'air entre, elle vient vers nous
PSS = V_("PSS", .08)
def _derive(f):
    """chemin parcouru par l'air vers nous (m)"""
    x = np.arange(1, 78, dtype=float); g = .004 + .050 * np.exp(-((x - 47) / 7.) ** 2) + .012 * pas(x, 40, 60); return float(np.interp(f, x, np.cumsum(g)))
def poussiere(rgb, pos, hit, cam, f, d, al=None, n=7000):
    H, W = rgb.shape[:2]; r = np.random.default_rng(77); M = np.asarray(cam["matrix"], float); o = M[:3, 3]; fx = cam["fx"] * W; out = np.zeros((H, W), f4); dep = np.where(hit, np.linalg.norm(pos - o, axis=-1), 1e3); lo, hi = np.array([-2.6, -19.6, .80]), np.array([3.0, -.3, 5.8]); base = r.random((n, 3)); ph = r.random((n, 3)) * 6.28
    v = r.normal(0, 1, (n, 3)) * [.0022, .0024, .0018]; am = np.minimum(np.exp(r.normal(-1.55, 1.05, n)), .9); net = np.exp(r.normal(.45, .38, n)); amas = sample3(noise3(9), (base * (hi - lo)).astype(f4) / 4. * 64); am *= np.clip((amas - .36) * 3.2, .05, 1.6); D0 = K.foyer(f)
    for sub in (-.17, .0, .17):
        g = f + sub; q = lo + ((base * (hi - lo) + v * g + [0, -_derive(g), -.0008 * g] + .022 * np.sin(g * .06 * (1 + base) + ph)) % (hi - lo)); c = (q - o) @ M[:3, :3]; z = -c[:, 2]; ok = z > 1.2; u, w_ = W / 2 + c[:, 0] / np.maximum(z, .1) * fx, H / 2 - c[:, 1] / np.maximum(z, .1) * fx; ok &= (u > 2) & (u < W - 3) & (w_ > 2) & (w_ < H - 3)
        L = np.linalg.norm(q - o, axis=1); vis = K.soleil_porte(q[:, 0], q[:, 1], q[:, 2], 0, 0) * sans_homme(q[:, 0], q[:, 1], q[:, 2], d); mu = ((q - o) / L[:, None]) @ K.SOLEIL; e = vis * phase(mu, .80, .10) * am * .42 / np.maximum(z, 1.2) ** 1.7 * (W / 1600) ** 2
        for i in np.nonzero(ok & (e > .0012 * (W / 1600) ** 2))[0]:
            if dep[int(w_[i]), int(u[i])] < L[i]: continue
            if al is not None and al[int(w_[i]), int(u[i])] < .5: continue                                    # aucun grain sur le ciel
            m_ = o + (q[i] - o) * (K.HOMME[1] - o[1]) / (q[i][1] - o[1])
            if abs(m_[0] - K.HOMME[0]) < .42 and m_[2] < 2.02: continue                                      # aucun grain devant lui
            s = math.hypot(max(.75, .62 * net[i]) * W / 1600 + .1, .5 * (K.FOCALE * 1e-3) ** 2 / K.OUV * abs(1 / z[i] - 1 / D0) / .036 * W * .5)
            if s > 9 * W / 1600: continue
            k = int(s * 2.6) + 1; x0, y0 = int(u[i]), int(w_[i])
            if x0 - k < 0 or y0 - k < 0 or x0 + k >= W or y0 + k >= H: continue
            yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; rr = ((xx + x0 + .5 - u[i]) ** 2 + (yy + y0 + .5 - w_[i]) ** 2) / s ** 2; out[y0 - k:y0 + k + 1, x0 - k:x0 + k + 1] += e[i] / 3 / s ** 2 * np.exp(-.5 * rr ** (1. if s < 1.2 else 2.))
    return rgb + out[..., None] * AIR * PSS * souffle_air(f)


_fil = {}
def bois(rgb, pos, cam, f):
    """le dessus de la table vu de tout près (images 1 à 30) : fil fin dans le sens de la longueur, pores courts et sombres, quelques micro-rayures ; s'efface dès qu'un pixel couvre plus d'un demi-millimètre"""
    if f > 34: return rgb
    if not _fil:
        r = np.random.default_rng(58); N = 2048; g = lambda a, sx, sy: (lambda q: (q - q.mean()) / q.std())(cv2.GaussianBlur(np.pad(a, 96, mode="wrap"), (0, 0), sigmaX=sx, sigmaY=sy)[96:-96, 96:-96])      # colonne = 0,2 mm en travers, ligne = 1 mm en long
        w = lambda: r.normal(size=(N, N)).astype(f4); fin = g(w(), .9, 24); moyen = g(w(), 4.5, 30); large = g(w(), 16, 32); pore = np.zeros((N, N), f4); pore[r.random((N, N)) < .0042] = 1; pore = np.clip(cv2.GaussianBlur(pore, (0, 0), sigmaX=.75, sigmaY=2.6) * 11 * (.55 + .45 * np.clip(moyen, -1, 1.5)), 0, 1); ray = np.zeros((N, N), f4)
        for _ in range(46): x0, y0 = r.integers(0, N, 2); a = r.normal(0, .22); l = int(r.integers(40, 260)); cv2.line(ray, (int(x0), int(y0)), (int(x0 + math.sin(a) * l * 5), int(y0 + l)), float(r.uniform(.25, 1)), 1, cv2.LINE_AA)
        _fil["t"] = np.stack([fin * .040 + moyen * .050 + large * .045 - pore * .30, ray], -1).astype(f4)
    o = np.asarray(cam["matrix"], f4)[:3, 3]; m = (np.abs(pos[..., 2] - K.ZT + .00064) < .0005) & (np.abs(pos[..., 0]) < K.TL - .003) & (pos[..., 1] > K.TY0) & (pos[..., 1] < K.TY1)
    if not m.any(): return rgb
    pix = np.linalg.norm(pos - o, axis=-1) / (cam["fx"] * rgb.shape[1]); k = cv2.GaussianBlur(m.astype(f4), (0, 0), .5) * m * np.clip((.00075 - pix) / .0004, 0, 1) * (1 - float(pas(f, 22, 34))); t = cv2.remap(_fil["t"], ((pos[..., 0] / .0002) % 2048).astype(f4), ((pos[..., 1] / .001) % 2048).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return (rgb * np.exp(t[..., 0] * V_("FIL", 1.2) * k)[..., None] + (t[..., 1] * k * V_("RAYURE", .012))[..., None] * SOL).astype(f4)


def numeros(rgb, P, f):
    """les numéros imprimés au pied des deux feuilles voisines de la page de titre font 8 pixels : illisibles, ils passaient pour une poussière. Le papier d'alentour les recouvre"""
    if f > 26: return rgb
    m = np.zeros(P.shape[:2], bool)
    for x, y in ((-.1260, -19.0820), (.1246, -19.0804)): m |= (((P[..., 0] - x) / .0040) ** 2 + ((P[..., 1] - y) / .0058) ** 2 < 1) & (P[..., 2] > K.ZT)
    if not m.any(): return rgb
    k = 1 - cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(f4); s = 5 * rgb.shape[1] / 1600; g = cv2.GaussianBlur(rgb * k[..., None], (0, 0), s) / np.maximum(cv2.GaussianBlur(k, (0, 0), s), .05)[..., None]; return np.where(k[..., None] > 0, rgb, g).astype(f4)


def pose_longue(rgb, P, cam, f):
    """pendant la traversée (images 36 à 66 du film), les rangs blancs et leurs intervalles sombres se succèdent sept fois par seconde : cela papillotait.
    Sur les feuilles seulement, la pose s'allonge jusqu'à presque un rang entier : elles se fondent en six rubans au plus fort de la vitesse, puis se séparent quand l'appareil ralentit"""
    m = V_("POSE", .85) * float(pas(f, *CLP[:2]) * (1 - pas(f, *CLP[2:])))
    if m < .02: return rgb
    H, W = rgb.shape[:2]; T = (np.abs(P[..., 0]) < .775) & (P[..., 1] > K.TY0 - .02) & (P[..., 1] < K.TY1 + .02) & (P[..., 2] > K.ZT - .012) & (P[..., 2] < K.ZT + .085); t = T.astype(f4); S = np.concatenate([rgb * t[..., None], t[..., None]], -1); A = np.zeros_like(S); n = 48
    ys, xs = np.nonzero(T); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; Q = P[y0:y1, x0:x1].copy(); Q[..., 2] = np.where(T[y0:y1, x0:x1], Q[..., 2], K.ZT); a = np.zeros((y1 - y0, x1 - x0, 4), f4)
    for i in range(n):
        q = Q.copy(); q[..., 1] += ((i + .5) / n - .5) * K.PY * m; x, y, _ = _proj(q, cam, H, W); a += cv2.remap(S, x.astype(f4), y.astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    v = a[..., :3] / np.maximum(a[..., 3:], 1e-3); k = (cv2.GaussianBlur(t, (0, 0), .7)[y0:y1, x0:x1] * T[y0:y1, x0:x1] * np.clip(a[..., 3] / (.25 * n), 0, 1))[..., None]; out = rgb.copy(); out[y0:y1, x0:x1] = rgb[y0:y1, x0:x1] * (1 - k) + v * k; return out.astype(f4)
CLP = [float(x) for x in os.environ.get("CLP", "25,32,48,57").split(",")]      # instants internes : début et fin de la montée, début et fin de la descente


def fini(E, cam, f, d):
    f = f - K.DEC; el = K.elan(f)[1]                                       # el : élan final vers la porte (0..1)
    if "suite" not in E: E = {**E, "rgb": _fond(E, cam, f, d), "pos": RP.clean_pos(E, cam)[0]}
    P = E["pos"]; o = np.asarray(cam["matrix"], f4)[:3, 3]; hit = np.linalg.norm(P - o, axis=-1) < 600; W = P.shape[1]
    r = air(pose_longue(numeros(bois(E["rgb"], P, cam, f), P, f), P, cam, f), P, hit, cam, f, d, E.get("alpha")); r = poussiere(r, P, hit, cam, f, d, E.get("alpha")); r = RP.motion_blur(r, P, K.cam(f - 1), K.cam(f + 1), shutter=V_("OBTUR", float(clef(f, (1, .30), (26, .30), (34, .42), (50, .42), (56, .32), (60, .34), (67, .46), (77, .46)))), maxlen=110 * W / 1600, taps=25)
    r = bloom(r, V_("HALO", .035) + V_("HALOEL", .030) * el, (3, 10, 32, 110)); r = aberration(vignette(r, .24), .15)
    t = np.clip((np.log2(np.maximum(r @ LUM, 0) + 1e-4) - np.log2(.18)) / 3.4 + .5, 0, 1)[..., None]; r = r * ((1 - t) * np.array([1.00, 1., 1.03], f4) + t * np.array([1.03, 1., .95], f4)); pg = 1 - float(pas(f, 20, 34)); r = to_display(r, exposure=EXPO + V_("EXPOEL", .15) * el + V_("EXPOPG", .30) * pg); al = E.get("alpha")
    if pg > 0: r = np.clip(r * (1 + V_("PAPIER", .085) * pg * pas(r @ LUM, .52, .80))[..., None], 0, 1).astype(f4)      # la page de titre : un papier franchement blanc, le temps de la lire
    if al is None or al.min() > .5: return r
    k = max(3, int(round(3 * W / 1600)) * 2 + 1); m = cv2.GaussianBlur(cv2.dilate((al < .98).astype(f4), np.ones((k, k), np.uint8)), (0, 0), .8 * W / 1600)[..., None]; return r * (1 - m) + lisse_bords(r) * m      # contours sur le ciel seulement : ailleurs, le lissage traçait un liseré clair le long des jambes


# ------------------------------------------------------------------ recalage (tools/suite.py --mode fixe) : les coins de feuilles se soulèvent, il faut les suivre
_proj, _ys = RP.project, {}
def _image(cam):
    if not _ys:
        for q in range(-2 * K.DEC, 2 * K.LAST + 4): _ys[q / 2] = K.etat(q / 2)[0][1]
    y = cam["matrix"][1][3]; return min(_ys, key=lambda q: abs(_ys[q] - y))
def _suivre(P, fa, fb):
    if abs(fa - fb) < .25: return P
    m = (np.abs(P[..., 0]) < .77) & (P[..., 1] > K.rang_y(0) - .16) & (P[..., 1] < K.rang_y(K.NY - 1) + .16) & (P[..., 2] > K.ZT + .0003) & (P[..., 2] < K.ZT + .075); Q = P.copy()
    if m.any(): p = P[m]; Q[m, 2] = p[:, 2] + (K.souleve(p, fb) - K.souleve(p, fa)).astype(f4)
    return Q
def _motion(P, ca, cb, h, w): x0, y0, _ = _proj(P, ca, h, w); x1, y1, z = _proj(_suivre(P, _image(ca), _image(cb)), cb, h, w); return x1 - x0, y1 - y0, z
RP.motion = _motion
