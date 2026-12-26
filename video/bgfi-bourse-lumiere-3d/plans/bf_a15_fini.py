"""Finition de A15 : les couches de bf_a15.py (ciel, lampes, étoile) recalées à chaque image, les hublots allumés un à un, l'éclat de 70,8 s, la mer et les reflets de la coque.
    image(t, w, h) → image linéaire          essai : venv/bin/python plans/bf_a15_fini.py 70.2,71.4 960x402 [dossier]          film : plans/bf_a14_film.py a15"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from bf_a14_fini import *
from bf_a14_fini import _env, _pas, _lit, _hdr, _bruit, _TAPS, _POIDS
import bf_a15_commun as C5
EXPO = .78
def bandeau(P):
    """1 sur la bande sauge de la coque"""
    return (_pas(P[..., 2], N.Z_BANDE[0] - .01, N.Z_BANDE[0] + .01) * (1 - _pas(P[..., 2], N.Z_BANDE[1] - .01, N.Z_BANDE[1] + .01)) * (np.abs(P[..., 1] + 12) < .05)).astype(f4)[..., None]
def _rose(P, t):
    """le premier rose du matin gagne la tôle depuis l'avant du navire (à droite), comme un reflet rasant ; il progresse pendant le plan. La bande en prend moins, pour rester sauge"""
    u = (t - C5.T0) / C5.DUREE; b = bandeau(P); k = _pas(P[..., 0], -47 - 5 * u, -13 - 7 * u).astype(f4)[..., None] * f4(.80 + .35 * u) * (1 - f4(.62) * b); r = (1 - k) * np.array((.86, 1.0, 1.10), f4) + k * np.array((1.65, 1.34, 1.33), f4); return r * (1 + b * (np.array((.70, 1.02, .86), f4) - 1))
def soudures(S, P, mat, cam, w):
    """les cordons de soudure de la coque sont dessinés pour être vus de loin (9 cm de large) : ici on les ramène à un filet, en reprenant la tôle voisine de chaque côté ; ni la peinture blanche ni les hublots ne sont touchés"""
    x, z = P[..., 0], P[..., 2]; h = len(S); lz = np.floor(z / 2.4); rx = x / 9.6 + lz * .37; dj = lambda r, pas: np.abs(r - np.round(r)) * pas; jx, jz = dj(rx, 9.6), dj(z / 2.4, 2.4); H = N.HUBLOTS; ix = np.clip(np.round((x - H[0, 0]) / (H[1, 0] - H[0, 0])), 0, 11).astype(int); r = np.minimum(np.hypot(x - H[ix, 0], z - H[0, 2]), np.hypot(x - H[ix, 0], z - H[12, 2]))
    ok = (np.abs(P[..., 1] + 12) < .05) & (r > N.HUB_R + .16) & (z > .05); loin = (np.minimum(np.abs(z - N.Z_BANDE[0]), np.abs(z - N.Z_BANDE[1])) > .09).astype(f4); bl = cv2.dilate((mat.mean(-1) > .30).astype(np.uint8), np.ones((1, 13), np.uint8)) > 0; ok = (ok & ~(bl & (bandeau(P)[..., 0] < .5))).astype(f4); e = .082 * cam["fx"] * w / C5.DIST; k = f4(_env("K_SOUDURE", .72))
    g = lambda q, dx, dy: cv2.warpAffine(q, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = ((1 - _pas(jz, .030, .070)) * ok * loin * (z > 1.12) * k).astype(f4)[..., None]; S = S + m * (.5 * (g(S, 0, e) + g(S, 0, -e)) - S); m = ((1 - _pas(jx, .030, .070)) * ok * k).astype(f4)[..., None]; S = S + m * (.5 * (g(S, e, 0) + g(S, -e, 0)) - S)
    f = np.exp(-(np.minimum(jx, jz) / .013) ** 2) * ok; return S * (1 - f4(.13) * f.astype(f4)[..., None])
def _hum(t):
    """force et teinte du ciel : un peu plus au début, pour ne pas tomber dans le noir après A14 ; ensuite ce sont le rose et les hublots qui éclaircissent l'image"""
    u = (t - C5.T0) / C5.DUREE; return f4(1.26 - .18 * u), np.array((1 + .05 * u, 1.0, 1 - .03 * u), f4)
def ciel5(d, t):
    """ciel flou (reflets dans l'eau), même photographie et même orientation que dans Blender"""
    c = C5.CIEL; im = _hdr(c["nom"], True); H, W = im.shape[:2]; a = math.radians(C5.rot_ciel()); x, y, z = -d[..., 0], d[..., 1], np.abs(d[..., 2]); X, Y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); u = np.mod((-np.arctan2(Y, X) / (2 * math.pi) + .5) * W - .5, W - 1); v = (.5 - np.arctan2(z, np.hypot(X, Y)) / math.pi) * H - .5; g, te = _hum(t); return _lit(im, u, v) * f4(c["force"]) * np.array(c["teinte"], f4) * g * te
def poids(P, t):
    """part de chaque lampe en chaque point : dans une cabine, la sienne ; sur la tôle, les plus proches"""
    on = C5.lampes(t).astype(f4); x, z = P[..., 0], P[..., 2]; H = N.HUBLOTS.astype(f4); s, n = 0, 0
    for i in range(24): k = 1 / ((x - H[i, 0]) ** 2 + (z - H[i, 2]) ** 2 + .04) ** 2; s = s + k * on[i]; n = n + k
    dedans = P[..., 1] > -11.96; ix = np.clip(np.round((x - H[0, 0]) / (H[1, 0] - H[0, 0])), 0, 11).astype(int); r = (np.abs(z - H[0, 2]) > np.abs(z - H[12, 2])).astype(int); return np.where(dedans, on[r * 12 + ix], s / n).astype(f4)
def lueurs(P, t, dd):
    """la lueur que chaque hublot allumé jette sur la tôle et dans l'air mouillé autour de lui"""
    on = C5.lampes(t); x, z = P[..., 0], P[..., 2]; s = np.zeros(x.shape, f4)
    for (hx, _, hz), o in zip(N.HUBLOTS, on):
        if o > 1e-3: r = np.maximum(np.hypot(x - hx, z - hz) - N.HUB_R, 0); s += f4(o) * (.75 * np.exp(-r / .13) + .25 * np.exp(-r / .55)).astype(f4)
    return ((s * f4(_env("K_LUEUR5", .055)))[..., None] * (1 - dd)) * (K.CHAUD * (1, .92, .85)).astype(f4)
def mer5(t, cam, h, w, S):
    """(h, w, 3), couverture : l'eau au pied de la coque ; le navire avance, l'eau file vers l'arrière"""
    d, o = cam_rays(cam, h, w); q = -o[2] / np.minimum(d[..., 2], -1e-4); av = (d[..., 2] < -1e-4) & (o[1] + d[..., 1] * q < -12.0); bas = cv2.GaussianBlur(av.astype(f4), (0, 0), .45 * w / 1600); M = np.array(cam["matrix"], float); dx = 3.0 * (t - 60); M[0, 3] += dx; e = Eau(dict(cam, matrix=M.tolist()), h, w, t, av.astype(f4), force=_env("FORCE5", .45), vent=.55, rug=.05); R_ = np.zeros((h, w, 3), f4)
    if e.vide: return R_, bas, e, dx
    y0, y1 = e.y0, e.y1; X, Y = e.X - f4(dx), e.Y; ex = -12.0 - Y; g = _bruit(e.X * .8, Y * 1.6); bul = .55 * _bruit(e.X * .55 + 3.7, Y * 2.2) + .45 * _bruit(e.X * 5.5, Y * 9.0 + 1.3); e.su += (.10 * np.exp(-ex / .8) * (g - .5)).astype(f4); e.vu *= (1 + 2.0 * np.exp(-ex / 1.0)).astype(f4); se = e.eau > .004; q_ = lambda q: q[se]; cx, cy, ct, st, su0, sv0, du, dv, X, Y, ex, bul = (q_(q) for q in (e.cx, e.cy, e.ct, e.st, e.su, e.sv, np.sqrt(e.vu), np.sqrt(e.vv), X, Y, ex, bul)); Vx, Vy, Vz = cx * ct, cy * ct, st; W3 = np.stack([X, Y, np.zeros_like(X)], -1).astype(f4); acc, pw = 0, 0; lo = cv2.GaussianBlur(S, (0, 0), 1.2 * w / 1600)
    for (a, b), p in zip(_TAPS, _POIDS):
        su, sv = su0 + f4(a) * du, sv0 + f4(b) * dv; nx, ny = -su * cx + sv * cy, -su * cy - sv * cx; nn = 1 / np.sqrt(nx * nx + ny * ny + 1); co = (Vx * nx + Vy * ny + Vz) * nn; q = f4(p) * np.maximum(co / nn, .004); co = np.clip(co, .004, 1); D = np.stack([2 * co * nx * nn - Vx, 2 * co * ny * nn - Vy, np.abs(2 * co * nn - Vz) + 1e-4], -1).astype(f4); F = .02 + .98 * (1 - co) ** 5; c = ciel5(D, t); ry = np.maximum(D[..., 1], 1e-3); s = np.maximum(ex, 0) / ry; H = W3 + D * s[..., None].astype(f4); ok = (D[..., 1] > .02) & (H[..., 2] < 24)
        x, y, _ = Q.R.project(H, cam, h, w); v = _lit(lo, np.clip(x, 0, w - 1), np.clip(y, 0, h - 1)); c = np.where(ok[..., None], v, c); acc = acc + c * (F * q)[..., None]; pw = pw + q
    # écume : quelques traînées de bulles cassées contre la tôle, grises (toute la voûte du ciel, dont la coque cache la moitié), jamais un liseré continu
    im = acc / pw[..., None] + np.array((.0030, .0052, .0062), f4); ec = (np.exp(-(ex / .11) ** 2) * _pas(bul, .50, .66) * .80 + np.exp(-(ex / .75) ** 2) * _pas(bul, .56, .76) * .50) * f4(_env("ECUME5", 1)); amb = ciel5(np.array([[[.1, -.3, .95], [.5, -.6, .6], [-.6, -.5, .6], [.2, -.95, .25]]], f4), t)[0].mean(0); amb = f4(.75) * (.35 * amb + .65 * amb.mean())
    im = im * (1 - ec[..., None]) + ec[..., None] * amb; R_[y0:y1][se] = im; return R_, bas, e, dx
def dedans(cam, h, w):
    """(h, w) : 1 derrière la vitre d'un hublot, 0 sur la tôle et sur les cercles (cercles calculés : la position rendue derrière un verre est bruitée)"""
    d, o = cam_rays(cam, h, w); q = (-12.0 - o[1]) / np.maximum(d[..., 1], 1e-4); x, z = o[0] + d[..., 0] * q, o[2] + d[..., 2] * q; H = N.HUBLOTS; ix = np.clip(np.round((x - H[0, 0]) / (H[1, 0] - H[0, 0])), 0, 11).astype(int); r = np.minimum(np.hypot(x - H[ix, 0], z - H[0, 2]), np.hypot(x - H[ix, 0], z - H[12, 2])); return (1 - _pas(r, N.HUB_R - .046, N.HUB_R - .028)).astype(f4)
def clapot(t, cam, h, w):
    """(w,) : de combien de pixels l'eau monte (+) ou descend (-) contre la coque, le long de l'image ; les vagues restent en place dans la mer, le navire passe devant à 3 m/s"""
    M = np.array(cam["matrix"], float); o = M[:3, 3]; x = (np.arange(w) + .5) / w; X = o[0] + (x - .5 + cam["shift"][0]) / cam["fx"] * C5.DIST + 3.0 * (t - 60); z = .050 * np.sin(2 * np.pi * (X / 2.7 - .42 * t)) + .032 * np.sin(2 * np.pi * (X / 1.13 + .66 * t) + 1.3) + .018 * np.sin(2 * np.pi * (X / .47 - 1.1 * t) + 4.0); z = z * (.55 + .45 * np.sin(2 * np.pi * X / 9.3 + .8)); return (z * f4(_env("CLAPOT5", 1)) / C5.DIST * cam["fx"] * w).astype(f4)
def image(t, w=1600, h=670):
    cam = C5.camera(t, w, h); O = objet("a15", t, cam, h, w); L, P = O["L"], O["P"]; g, te = _hum(t); p = poids(P, t); dd = dedans(cam, h, w)[..., None]; S = L["ciel"] * g * te * (_rose(P, t) * (1 - dd) + dd * np.array((.40, .50, .68), f4) * f4(_env("NUIT5", 1))) + L["lampes"] * (p * f4(_env("K_LAMPE5", 1.9)))[..., None] + L["etoile"] * (C5.passage(P[..., 0], t) * f4(_env("K_ETOILE5", 3.6)))[..., None] + lueurs(P, t, dd)
    S = soudures(S.astype(f4), P, O["plus"]["m"], cam, w)
    M, bas, e, dx = mer5(t, cam, h, w, S.astype(f4))
    if bas.max() > 0:                                                                # toute la nappe suit le clapot près de la tôle, et le bas de la tôle est mouillé
        y0 = float(np.argmax(bas.max(1) > .5)); dy = clapot(t, cam, h, w); yy, xx = np.meshgrid(np.arange(h, dtype=f4), np.arange(w, dtype=f4), indexing="ij"); my = yy + dy[None] * np.exp(-np.maximum(yy - y0, 0) / (26 * w / 1600)); M = cv2.remap(M, xx, y0 + 1 + np.abs(my - y0 - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); bas = cv2.remap(bas, xx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if not e.vide: on = C5.lampes(t); Pl = N.HUBLOTS + np.array((dx, .05, -.05)); M = M + e.lampes(Pl, (on * _env("W5", 1.2))[:, None] * K.CHAUD, gros=.34)
    return (S * (1 - bas[..., None]) + M * bas[..., None]).astype(f4)
def developper5(im): im = bloom(im.astype(f4), .10, (2, 6, 20, 70), 40); return to_display(vignette(im, .18), "AgX - Medium High Contrast", EXPO + _env("EXPO", 0))
def fini(E, cam, f, d): return developper5(image(K.temps("a15", f), *reversed(E["rgb"].shape[:2])))
if __name__ == "__main__":
    import time; w, h = (int(x) for x in sys.argv[2].split("x")); o = sys.argv[3] if len(sys.argv) > 3 else os.path.join(K.RACINE, "epreuves", "bf_a15"); os.makedirs(o, exist_ok=True)
    for t in (float(x) for x in sys.argv[1].split(",")): t0 = time.time(); im = image(t, w, h); p = os.path.join(o, "t%05.2f_%d.png" % (t, w)); cv2.imwrite(p, (developper5(im)[..., ::-1] * 255 + .5).astype(np.uint8)); print(p, "%.1f s" % (time.time() - t0), flush=True)
