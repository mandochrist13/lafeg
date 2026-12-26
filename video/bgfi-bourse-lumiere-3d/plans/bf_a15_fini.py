"""Finition de A15 : les couches de bf_a15.py (ciel, lampes, étoile) recalées à chaque image, les hublots allumés un à un, l'éclat de 70,8 s, la mer et les reflets de la coque.
    image(t, w, h) → image linéaire          essai : venv/bin/python plans/bf_a15_fini.py 70.2,71.4 960x402 [dossier]          film : plans/bf_a14_film.py a15"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from bf_a14_fini import *
from bf_a14_fini import _env, _pas, _lit, _hdr, _bruit, _TAPS, _POIDS
import bf_a15_commun as C5
EXPO = .30
def _hum(t): u = (t - C5.T0) / C5.DUREE; return f4(.92 + .16 * u), np.array((1 + .05 * u, 1.0, 1 - .03 * u), f4)
def ciel5(d, t):
    """ciel flou (reflets dans l'eau), même photographie et même orientation que dans Blender"""
    c = C5.CIEL; im = _hdr(c["nom"], True); H, W = im.shape[:2]; a = math.radians(C5.rot_ciel()); x, y, z = -d[..., 0], d[..., 1], np.abs(d[..., 2]); X, Y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); u = np.mod((-np.arctan2(Y, X) / (2 * math.pi) + .5) * W - .5, W - 1); v = (.5 - np.arctan2(z, np.hypot(X, Y)) / math.pi) * H - .5; g, te = _hum(t); return _lit(im, u, v) * f4(c["force"]) * np.array(c["teinte"], f4) * g * te
def poids(P, t):
    """part de chaque lampe en chaque point : dans une cabine, la sienne ; sur la tôle, les plus proches"""
    on = C5.lampes(t).astype(f4); x, z = P[..., 0], P[..., 2]; H = N.HUBLOTS.astype(f4); s, n = 0, 0
    for i in range(24): k = 1 / ((x - H[i, 0]) ** 2 + (z - H[i, 2]) ** 2 + .04) ** 2; s = s + k * on[i]; n = n + k
    dedans = P[..., 1] > -11.96; ix = np.clip(np.round((x - H[0, 0]) / (H[1, 0] - H[0, 0])), 0, 11).astype(int); r = (np.abs(z - H[0, 2]) > np.abs(z - H[12, 2])).astype(int); return np.where(dedans, on[r * 12 + ix], s / n).astype(f4)
def mer5(t, cam, h, w, S):
    """(h, w, 3), couverture : l'eau au pied de la coque ; le navire avance, l'eau file vers l'arrière"""
    d, o = cam_rays(cam, h, w); q = -o[2] / np.minimum(d[..., 2], -1e-4); av = (d[..., 2] < -1e-4) & (o[1] + d[..., 1] * q < -12.0); bas = cv2.GaussianBlur(av.astype(f4), (0, 0), .45 * w / 1600); M = np.array(cam["matrix"], float); dx = 3.0 * (t - 60); M[0, 3] += dx; e = Eau(dict(cam, matrix=M.tolist()), h, w, t, av.astype(f4), force=_env("FORCE5", .30), vent=.55, rug=.05); R_ = np.zeros((h, w, 3), f4)
    if e.vide: return R_, bas, e, dx
    y0, y1 = e.y0, e.y1; X, Y = e.X - f4(dx), e.Y; ex = -12.0 - Y; g = _bruit(e.X * .8, Y * 1.6); e.su += (.10 * np.exp(-ex / .8) * (g - .5)).astype(f4); e.vu *= (1 + 2.0 * np.exp(-ex / 1.0)).astype(f4); se = e.eau > .004; q_ = lambda q: q[se]; cx, cy, ct, st, su0, sv0, du, dv, X, Y, ex, g = (q_(q) for q in (e.cx, e.cy, e.ct, e.st, e.su, e.sv, np.sqrt(e.vu), np.sqrt(e.vv), X, Y, ex, g)); Vx, Vy, Vz = cx * ct, cy * ct, st; W3 = np.stack([X, Y, np.zeros_like(X)], -1).astype(f4); acc, pw = 0, 0; lo = cv2.GaussianBlur(S, (0, 0), 1.2 * w / 1600)
    for (a, b), p in zip(_TAPS, _POIDS):
        su, sv = su0 + f4(a) * du, sv0 + f4(b) * dv; nx, ny = -su * cx + sv * cy, -su * cy - sv * cx; nn = 1 / np.sqrt(nx * nx + ny * ny + 1); co = (Vx * nx + Vy * ny + Vz) * nn; q = f4(p) * np.maximum(co / nn, .004); co = np.clip(co, .004, 1); D = np.stack([2 * co * nx * nn - Vx, 2 * co * ny * nn - Vy, np.abs(2 * co * nn - Vz) + 1e-4], -1).astype(f4); F = .02 + .98 * (1 - co) ** 5; c = ciel5(D, t); ry = np.maximum(D[..., 1], 1e-3); s = np.maximum(ex, 0) / ry; H = W3 + D * s[..., None].astype(f4); ok = (D[..., 1] > .02) & (H[..., 2] < 24)
        x, y, _ = Q.R.project(H, cam, h, w); v = _lit(lo, np.clip(x, 0, w - 1), np.clip(y, 0, h - 1)); c = np.where(ok[..., None], v, c); acc = acc + c * (F * q)[..., None]; pw = pw + q
    im = acc / pw[..., None] + np.array((.0030, .0052, .0062), f4); ec = np.exp(-(ex / .20) ** 2) * _pas(g, .40, .80) * .55 + np.exp(-(ex / .75) ** 2) * _pas(g, .60, .92) * .28; amb = ciel5(np.array([[[.1, -.3, .95]]], f4), t)[0, 0]; im = im * (1 - ec[..., None]) + ec[..., None] * amb * 1.1; R_[y0:y1][se] = im; return R_, bas, e, dx
def image(t, w=1600, h=670):
    cam = C5.camera(t, w, h); O = objet("a15", t, cam, h, w); L, P = O["L"], O["P"]; g, te = _hum(t); p = poids(P, t); S = L["ciel"] * g * te + L["lampes"] * (p * f4(_env("K_LAMPE5", 1.0)))[..., None] + L["etoile"] * (C5.passage(P[..., 0], t) * f4(_env("K_ETOILE5", .8)))[..., None]
    M, bas, e, dx = mer5(t, cam, h, w, S.astype(f4))
    if not e.vide: on = C5.lampes(t); Pl = N.HUBLOTS + np.array((dx, .05, -.05)); M = M + e.lampes(Pl, (on * _env("W5", .55))[:, None] * K.CHAUD, gros=.34)
    return (S * (1 - bas[..., None]) + M * bas[..., None]).astype(f4)
def developper5(im): im = bloom(im.astype(f4), .10, (2, 6, 20, 70), 40); return to_display(vignette(im, .18), "AgX - Medium High Contrast", EXPO + _env("EXPO", 0))
def fini(E, cam, f, d): return developper5(image(K.temps("a15", f), *reversed(E["rgb"].shape[:2])))
if __name__ == "__main__":
    import time; w, h = (int(x) for x in sys.argv[2].split("x")); o = sys.argv[3] if len(sys.argv) > 3 else os.path.join(K.RACINE, "epreuves", "bf_a15"); os.makedirs(o, exist_ok=True)
    for t in (float(x) for x in sys.argv[1].split(",")): t0 = time.time(); im = image(t, w, h); p = os.path.join(o, "t%05.2f_%d.png" % (t, w)); cv2.imwrite(p, (developper5(im)[..., ::-1] * 255 + .5).astype(np.uint8)); print(p, "%.1f s" % (time.time() - t0), flush=True)
