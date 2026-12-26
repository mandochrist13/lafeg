"""A03, finition : les lampes (une, puis toute la rive), leur lueur sur les murs et le sol (éclairage différé, sans bruit), leurs reflets exacts dans l'eau, l'étoile au bout de la baie, la brume, le nuage du raccord."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *; import bf_commun as K; import bf_a03_commun as A; from bf_etoile import etoile, faisceaux, bord; from bf_reflets import Eau, distance, masque_eau, points
from bl_ciel import Ciel; from bf_nuage import nuee
f4 = np.float32; GRAIN = .010; pas, s5 = A.pas, A.s5; _m = {}; SODIUM = np.array((1, .74, .42)); PROJC = np.array((1, .70, .38))
def lampes():
    if "l" not in _m:
        T = A.TL.copy(); d = np.linalg.norm(A.LAMPES[:, :2] - A.SEULE[:2], axis=1); o = np.argsort(d); T[o[1]] = 12.44
        for k in range(2, 11): T[o[k]] = min(T[o[k]], 12.74 + .066 * k) if k > 2 else 12.80
        _m["l"] = (A.LAMPES, T, A.IL)
    return _m["l"]
def allume(t, T, m=.10): u = t - T; return np.where(u <= 0, 0, pas(u, 0, m) * (1 + .55 * np.exp(-np.maximum(u, 0) / .22)))
def ajoute(S, P3, N_, Al, cam, W, H, P, I, coul, r0=.35, dirs=None, expo=1.0, Lmin=.0012):
    """lueur des lampes sur la scène : somme albédo/pi · I · cos / d² ; dirs : axe d'un projecteur (lobe cos^expo)"""
    M = np.asarray(cam["matrix"], float); v = (P - M[:3, 3]) @ M[:3, :3]; kp = cam["fx"] * W
    for k in range(len(P)):
        if I[k] <= 1e-3 or v[k, 2] > -2: continue
        z = -v[k, 2]; x, y = v[k, 0] / z * kp + W / 2, H / 2 - v[k, 1] / z * kp; r = math.sqrt(I[k] * .16 / Lmin) / z * kp + 2; x0, x1, y0, y1 = int(max(0, x - r)), int(min(W, x + r + 1)), int(max(0, y - r)), int(min(H, y + r + 1))
        if x0 >= x1 or y0 >= y1: continue
        q = np.s_[y0:y1, x0:x1]; L = P[k].astype(f4) - P3[q]; d2 = (L * L).sum(-1); d = np.sqrt(d2) + 1e-4; c = np.maximum((L * N_[q]).sum(-1) / d, 0) * .86 + .14 * np.exp(-d / 3); g = f4(I[k] / math.pi) * c / (d2 + r0 * r0)
        if dirs is not None: g = g * np.maximum(-(L * dirs[k].astype(f4)).sum(-1) / d, 0) ** expo
        S[q] += Al[q] * g[..., None] * coul.astype(f4)
    return S
def ciel(cam, W, H, t):
    if "c" not in _m: _m["c"] = Ciel(lat=.39)
    M = np.asarray(cam["matrix"], float); f = -M[:3, 2]; az = 90 + math.degrees(math.atan2(f[0], f[1])); alt = math.degrees(math.asin(f[2])); im = _m["c"].vue(az, alt, 2 * math.degrees(math.atan(.5 / cam["fx"])), W, H, lst=10.0, haze=0., t=t, voie=1.0); return im[0] if isinstance(im, tuple) else im
EAU = {}                                                                                       # images sautées : milieu_eau.py (reflets portés par la rive, pas par la surface)
EV = float(os.environ.get("EV", "1.9"))
def fini(E, cam, f, d):
    t = K.temps("a03", f); im = E["rgb"].copy(); H, W = im.shape[:2]; s = W / 1600; D = distance(E, cam); eau = masque_eau(E); P3 = E["pos"]; ciel_ = (np.abs(P3).sum(-1) < 1e-6) & (E["alpha"] > .5); N_ = E.get("normal"); Al = E.get("diffuse color")
    if Al is None: Al = np.full(im.shape, .30, f4)
    if N_ is None: N_ = np.dstack([np.zeros((H, W)), -np.ones((H, W)) * .8, np.ones((H, W)) * .6]).astype(f4)
    sec = ((1 - eau) * ~ciel_).astype(f4)[..., None]; Al = np.minimum(Al, .8) * sec; S = np.zeros_like(im); LP, LT, LI = lampes(); a = allume(t, LT); I = LI * a; ajoute(S, P3, N_, Al, cam, W, H, LP, I, K.CHAUD)
    ar = allume(t, A.TMAT, .05); Ir = 330 * ar; ajoute(S, P3, N_, Al, cam, W, H, A.LMAT, Ir, SODIUM, dirs=np.tile([0, 0, -1.0], (len(A.LMAT), 1)), expo=.7, Lmin=.004); ap = allume(t, A.TPROJ, .05); dp = np.array([0, .72, -.69]); Ip = 1150 * ap; ajoute(S, P3, N_, Al, cam, W, H, A.PROJ, Ip, PROJC, dirs=np.tile(dp, (5, 1)), expo=1.6, Lmin=.006)
    # l'étoile, au bout de la baie : son faisceau effleure la rive
    px, py, pz = A.PH3; o = np.asarray(cam["matrix"], float)[:3, 3]; cap = math.atan2(o[0] - px, o[1] - py); an = K.angle(t) + cap; L = A.PH3.astype(f4) - P3; dd = np.sqrt((L * L).sum(-1)) + 1; az = np.arctan2(-L[..., 0], -L[..., 1]); e = np.zeros((H, W), f4)
    for k in range(8): x = np.angle(np.exp(1j * (az - an - k * math.pi / 4))); e += (1.0 if k % 2 == 0 else .42) * np.exp(-(x / .060) ** 2)
    S += Al * (e * np.maximum((L * N_).sum(-1) / dd, 0) * 5.0e4 / np.maximum(dd, 800) ** 2)[..., None] * K.BLANC.astype(f4)
    im = im + S; im[ciel_] *= .60; im[ciel_] += ciel(cam, W, H, t)[ciel_] * 2.1
    # air : la distance s'éclaircit, et la ville donne sa lueur à la brume
    ville = float((I.sum() / LI.sum()) * .55 + (ar.mean() + ap.mean()) * .25); F = (K.NUIT * K.NUIT_FORCE * np.array((1.35, 1.25, 1.1)) + np.array((.0100, .0058, .0030)) * ville).astype(f4); q = np.where(ciel_, 0, 1 - np.exp(-np.minimum(D, 2e4) / 4200))[..., None].astype(f4); im = im * (1 - q) + F * q; hz = np.asarray(cam["matrix"], float); im = im + (np.exp(-((np.arange(H)[:, None] - horizon(cam, H, W)) / (70 * s)) ** 2) * np.where(ciel_, 1, .25))[..., None].astype(f4) * np.array((.010, .0062, .0036), f4) * ville
    # reflets et lampes
    w = Eau(cam, H, W, t, eau, force=.55, vent=.6); vue = I > 1e-3; g3 = lambda P, I, c: (np.asarray(I)[:, None] * c); fo, fa = K.eclat(t)
    if vue.any(): im += w.lampes(LP[vue], g3(LP, I, K.CHAUD)[vue], gros=.12)
    Iq = Ir * .42 * np.exp(-np.maximum(A.LMAT[:, 1] - A.rive(A.LMAT[:, 0]) - 6, 0) / 34.)                                         # l'eau ne voit que les premiers lampadaires, les autres sont cachés par le quai et les maisons
    if Iq.max() > .5: im += w.lampes(A.LMAT[Iq > .5], g3(A.LMAT, Iq, SODIUM)[Iq > .5], gros=.3)
    if Ip.max() > 0: im += w.lampes(A.PROJ[Ip > 0], g3(A.PROJ, Ip * .16, PROJC)[Ip > 0], gros=.5)
    vis = D[tuple(np.clip([int(bord(cam, A.PH3, H, W)[1]), int(bord(cam, A.PH3, H, W)[0])], 0, [H - 1, W - 1]))] if 0 < bord(cam, A.PH3, H, W)[0] < W else 0; Ie = 600 + 9000 * fo + 3000 * fa; im += w.lampes(A.PH3[None], (Ie * K.BLANC)[None], gros=1.2)
    # flou de filé des lampes : trois positions pendant l'obturation
    for u in (-.17, 0., .17):
        p, c, foc = A.camera(t + u / K.FPS); fw = (c - p) / np.linalg.norm(c - p); r = np.cross(fw, (0, 0, 1.)); r /= np.linalg.norm(r); up = np.cross(r, fw); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, up, -fw, p; c2 = dict(cam, matrix=M.tolist()); im += points(c2, H, W, LP[vue], g3(LP, I, K.CHAUD)[vue], D, .10, tol=3.0) / 3
        if Ir.max() > 0: im += points(c2, H, W, A.LMAT, g3(A.LMAT, Ir * .16, SODIUM), D, .22, tol=3.0) / 3
        if Ip.max() > 0: im += points(c2, H, W, A.PROJ, g3(A.PROJ, Ip * .10, PROJC), D, .5, tol=3.0) / 3
    im += faisceaux(cam, H, W, A.PH3, an, D, force=.50, portee=900., air=3200.); x, y, z = bord(cam, A.PH3, H, W)
    if -200 < x < W + 200 and z > 0: im += etoile(H, W, x, y, (46 + 60 * fo + 22 * fa) * s, .55 + .9 * fo + .3 * fa, halo=.30)
    u = (t - 19.14) / .36
    if u > 0: a_, l = nuee(W, H, 0, 330 * (1 - u), 1.0, -3.4 + 6.4 * u ** .8, file=(0, -330 * .5 / 24 / .36, 0)); a_ = 1 - (1 - a_) * (1 - float(pas(u, .45, .88))); im = im * (1 - a_[..., None]) + a_[..., None] * (((.35 + 1.5 * l) ** 1.6)[..., None].astype(f4) * (np.array([.0150, .0235, .0420], f4) * 1.4 + np.array([.010, .006, .003], f4) * (1 - u) * ville))
    im = bloom(im, .12, (2, 6, 20, 64), 30); im = vignette(im, .20); return to_display(im, "AgX - Medium High Contrast", EV + .35 * float(1 - pas(t, 12.6, 15.5)))
def horizon(cam, H, W): M = np.asarray(cam["matrix"], float); f = -M[:3, 2]; u = M[:3, 1]; h = np.array([f[0], f[1], 0]); h /= np.linalg.norm(h); return H / 2 - (h @ u) / (h @ f) * cam["fx"] * W
