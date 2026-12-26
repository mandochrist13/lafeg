"""Finition du plan bf_a18 « Une seule étoile reste ». Blender a calculé la terre seule, en deux couches : le ciel (E["rgb"]) et le premier soleil (E["sol"], ou d/couches/%04d.exr).
Ici, à chaque image : le jour qui se lève (dosage des deux couches), la mer (bf_a18_mer.py), les lampes du port et la file de lampes d'épargne, la brume avec les ombres du soleil, les faisceaux et l'étoile (bf_etoile.py), les couleurs qui glissent vers celles du logo."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from finish import *
import reproj as RP, bf_etoile as ET, bf_a18_commun as K, bf_a18_mer as M, bf_a19 as A19
from bf_a18_mer import pas_, mel, nappe, oklab, srgb
GRAIN = .010; f4 = np.float32; C = K.C
E_CIEL = np.array((2.05, 2.55, 3.25), f4)                              # éclairement horizontal donné par la couche « ciel » en terrain dégagé (mesuré sur le quai, voir mesure())
E_SOL = np.array(K.C_SOLEIL, f4) * K.F_SOLEIL * float(K.SUN[2])


# ------------------------------------------------------------------ le jour qui se lève
def interp(t, *kv): return float(np.interp(t, [a for a, _ in kv], [b for _, b in kv]))
def doux(t, a, b): return float(pas_(np.float64(t), a, b))
def jour(t):
    """dosage du ciel, du soleil, altitude que le soleil a atteinte (m : il touche d'abord la lanterne, puis les cimes, puis le sable), exposition (diaphragmes)"""
    gc = .56 - .20 * doux(t, 83.2, 84.5); gs = .55 + .90 * doux(t, 82.25, 83.7); zf = 9 - 17 * doux(t, 82.1, 82.9); ex = .98 + .17 * doux(t, 82.4, 83.0) - .30 * doux(t, 83.5, 84.6); return gc, gs, zf, ex
def chaud(t): return np.array((1.0, mel(.72, 1.0, doux(t, 82.6, 84.2)), mel(.48, 1.02, doux(t, 82.6, 84.4))), f4)              # le soleil sort de l'horizon plus rouge, puis pâlit


# ------------------------------------------------------------------ carte du soleil : ombres dans la brume, sur la mer et sur l'écume
_so = {}
def soleil():
    if "d" not in _so: e = read_exr(K.DON + "/soleil.exr"); m = json.load(open(K.DON + "/soleil.json")); _so["d"] = e["depth"]; _so["m"] = np.array(m["matrix"], f4)
    return _so["d"], _so["m"]
def au_soleil(q, flou=0, biais=.9):
    """1 si le point q voit le soleil"""
    D, m = soleil(); n = D.shape[0]; p = q @ m[:3, :3].T + m[:3, 3]; r = 0; T = ((0, 0),) if not flou else [(flou * a, flou * b) for a, b in ((-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7), (0, 0))]; e = 1 / 410.0
    for a, b in T: d = cv2.remap(D, (p[..., 0] * n - .5 + a * e * n).astype(f4), (p[..., 1] * n - .5 + b * e * n).astype(f4), cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=1e6); r = r + (p[..., 2] < d + biais)
    return (r / len(T)).astype(f4)


# ------------------------------------------------------------------ brume : une nappe basse entre les arbres et sur l'eau près du bord, un voile léger au-dessus ; le soleil l'allume, les cimes y tracent leurs ombres
def nappes(t):
    """épaisseur optique de la nappe basse et du voile"""
    return .07 + .27 * doux(t, 82.6, 84.7) + .30 * doux(t, 84.9, 86.0), .020 + .050 * doux(t, 82.8, 84.7) + .10 * doux(t, 84.9, 86.0)
H1, H2 = 6.5, 45.0
def densite(x, y, z, t, n1, n2):
    v = (x - K.eau(y)).astype(f4); mer_ = mel(1.0, .006 + .035 * pas_(nappe(x - 2.2 * t, y, 230, 71), .55, .9), pas_(-v, -46, 2)); g = (.45 + 1.1 * nappe(x + 1.3 * t, y + .6 * t, 120, 72)) * (.72 + .56 * nappe(x * 1.0 + .9 * t, y * 1.0, 34, 73)); return n1 / H1 * np.exp(-np.maximum(z, 0) / H1) * mer_ * g + n2 / H2 * np.exp(-np.maximum(z, 0) / H2) * mel(1.0, .22, pas_(-v, -10, 25))
def brume(L_, P, cam, t, gc, gs, zf, N=12):
    """marche verticale : transmission exacte à l'image entière, lumière diffusée à demi-taille"""
    h, w = L_.shape[:2]; hh, ww = h // 2, w // 2; o = np.asarray(cam["matrix"], f4)[:3, 3]; Q = cv2.resize(P, (ww, hh), interpolation=cv2.INTER_AREA).astype(f4); n1, n2 = nappes(t); zt = 60.0; r = np.random.default_rng(5).random((hh, ww)).astype(f4); d = Q - o; dz = np.maximum(-d[..., 2], 1.0); sec = np.linalg.norm(d, axis=-1) / dz; T = np.ones((hh, ww), f4); S = np.zeros((hh, ww, 3), f4); mu = float(K.SUN[2]); ph = .30 + .10 * mu
    amb = E_CIEL * gc / math.pi * np.array((1.02, 1.0, .98), f4) * .92; so_ = np.array(K.C_SOLEIL, f4) * K.F_SOLEIL * gs * chaud(t) * ph * 1.45 / math.pi; b = zt * (np.arange(N + 1) / N)[::-1] ** 1.9
    for i in range(N):
        za, zb = b[i], b[i + 1]; z = zb + (za - zb) * r; zb_ = np.maximum(zb, Q[..., 2]); ds = np.maximum(za - np.maximum(zb_, 0), 0) * sec; z = np.maximum(z, Q[..., 2] + .05); k = (o[2] - z) / dz; q = o + d * k[..., None]; rho = densite(q[..., 0], q[..., 1], z, t, n1, n2); tr = np.exp(-rho * ds); vis = au_soleil(q, 0, .4) * pas_(z, zf - 5, zf + 5) if gs > 1e-3 else 0 * z; S += (T * (1 - tr))[..., None] * (amb + so_ * vis[..., None]); T *= tr
    S = cv2.resize(cv2.GaussianBlur(S, (0, 0), 1.1), (w, h), interpolation=cv2.INTER_LINEAR); T = cv2.resize(cv2.GaussianBlur(T, (0, 0), .6), (w, h), interpolation=cv2.INTER_LINEAR); return L_ * T[..., None] + S, T


# ------------------------------------------------------------------ lampes : flaques de lumière chaude, têtes et halos ; chacune s'éteint en un dixième de seconde
FEU = np.array(C.CHAUD, f4) / max(C.CHAUD)
def halo(im, x, y, R, coul):
    """tache douce ajoutée en place, seulement dans son voisinage"""
    h, w = im.shape[:2]; r = int(3.2 * R) + 2; x0, x1, y0, y1 = max(0, int(x) - r), min(w, int(x) + r + 1), max(0, int(y) - r), min(h, int(y) + r + 1)
    if x1 <= x0 or y1 <= y0: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(f4); d2 = ((X + .5 - x) ** 2 + (Y + .5 - y) ** 2) / R ** 2; im[y0:y1, x0:x1] += np.exp(-d2)[..., None] * np.asarray(coul, f4)
def lampes(P, alb, cam, t, w, h):
    """(lumière reçue, lumière des ampoules et de leur halo)"""
    G, A = np.zeros((h, w, 3), f4), np.zeros((h, w, 3), f4); px = cam["fx"] * w; cadre = lambda p, m: (lambda q: -m < q[0] < w + m and -m < q[1] < h + m)(ET.bord(cam, p, h, w))
    for x, y, z, p, te in K.LAMPES:
        k = 1 - doux(t, te, te + .11); k = k * (1 if te - t > .11 or t > te else 1 + .25 * math.sin((te - t) * 90) * 0)
        if k <= 0 or not cadre((x, y, z), 260): continue
        d = P - np.array((x, y, z), f4); r2 = (d * d).sum(-1) + .3; c = np.maximum(-d[..., 2], 0) / np.sqrt(r2); G += (62.0 * p * k * c ** 1.3 * (.25 + .75 * c) / r2 * np.clip(1 - np.sqrt(r2) / 34, 0, 1))[..., None] * FEU; a, b, dz = ET.bord(cam, (x, y, z), h, w); halo(A, a, b, max(.9, .17 * px / dz), FEU * 2.0 * k * (.5 + .5 * p)); halo(A, a, b, .75 * px / dz, FEU * .22 * k * (.5 + .5 * p)); halo(A, a, b, 3.6 * px / dz * (.6 + .4 * p), FEU * .050 * k * (.5 + .5 * p))
    return G * alb / math.pi, A


# ------------------------------------------------------------------ la file : un petit tracteur et ses wagonnets, une lampe d'épargne sur chacun (dessin vu d'en haut, à l'échelle)
def boite(X, Y, a, b, r): qx, qy = np.abs(X) - a + r, np.abs(Y) - b + r; return np.minimum(np.maximum(qx, qy), 0) + np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - r
def file_(L_, P, alb, cam, t, w, h, Ec):
    px = cam["fx"] * w; A = np.zeros((h, w, 3), f4); F = K.file_(t); G = np.zeros((h, w, 3), f4); z0 = 3.0
    for i, (x, y, cap) in enumerate(F):
        z = float(K.z_route(x)); u, v_, dz = ET.bord(cam, (x, y, z + .55), h, w)
        if not (-200 < u < w + 200 and -200 < v_ < h + 200): continue
        m = px / dz; r = int(2.4 * m) + 3; x0, x1, y0, y1 = max(0, int(u) - r), min(w, int(u) + r + 1), max(0, int(v_) - r), min(h, int(v_) + r + 1)
        if x1 > x0 and y1 > y0:
            S = 3; Y, X = np.mgrid[y0 * S:y1 * S, x0 * S:x1 * S].astype(f4); X = ((X + .5) / S - u) / m; Y = -((Y + .5) / S - v_) / m; c, s = math.cos(cap), math.sin(cap); X, Y = X * c + Y * s, -X * s + Y * c; aa = .5 / (S * m) + .01; cov = lambda d: np.clip(.5 - d / (2 * aa), 0, 1); im = np.zeros(X.shape + (3,), f4); al = np.zeros(X.shape, f4)
            def pose(d, coul, k=1.0): nonlocal im, al; a = cov(d) * k; im = im * (1 - a[..., None]) + np.asarray(coul, f4) * a[..., None]; al = al * (1 - a) + a
            pose(boite(X - .05, Y + .06, .95 if i else 1.35, .62 if i else .72, .12), (0, 0, 0), .55)                                             # ombre de contact
            if i == 0:
                for sx in (-.78, .80): [pose(boite(X - sx, Y - sy, .30, .13, .05), (.012, .012, .012)) for sy in (-.60, .60)]
                pose(boite(X, Y, 1.25, .56, .16), (.50, .30, .030)); pose(boite(X - .72, Y, .40, .40, .08), (.33, .20, .022)); pose(boite(X + .42, Y, .62, .60, .10), (.52, .51, .47)); pose(boite(X + .42, Y, .50, .48, .07), (.60, .59, .55))
            else:
                pose(boite(X - 1.15, Y, .55, .035, .01), (.05, .05, .05)); [pose(boite(X - sx, Y - sy, .16, .07, .03), (.012, .012, .012)) for sx in (-.58, .58) for sy in (-.56, .56)]
                pose(boite(X, Y, .85, .52, .06), (.045, .060, .070)); pose(boite(X, Y, .78, .45, .04), (.135, .085, .048)); [pose(boite(X, Y - q, .78, .006, .001), (.05, .032, .018)) for q in (-.22, 0, .22)]; pose(np.hypot(X, Y) - .21, (.30, .20, .075)); pose(np.hypot(X, Y) - .165, FEU * 3.0); pose(np.hypot(X, Y) - .075, (.42, .29, .11))
            q = lambda a: cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); al, im = q(al)[..., None], q(im); ecl = np.minimum(Ec / math.pi, 9); vive = (im.max(-1, keepdims=True) > .9); L_[y0:y1, x0:x1] = L_[y0:y1, x0:x1] * (1 - al) + np.where(vive, im * 1.0, im * (ecl + (.5 if i else .25) * FEU))
        if i: p = np.array((x, y, z + 1.15), f4); d = P - p; r2 = (d * d).sum(-1) + .55; c = np.maximum(-d[..., 2], .15) / np.sqrt(r2); G += (1.9 * c / r2 * np.clip(1 - np.sqrt(r2) / 9, 0, 1))[..., None] * FEU; e_ = .82 + .30 * ((i * .618) % 1); halo(A, u, v_, max(1.0, .17 * m), FEU * 4.2 * e_); halo(A, u, v_, 1.05 * m, FEU * .17 * e_)
        else: a = np.array((math.cos(cap), math.sin(cap), 0), f4); d = P - np.array((x, y, z + .7), f4); s_ = d @ a; tr = np.linalg.norm(d - s_[..., None] * a, axis=-1); G += (5.0 * np.exp(-(tr / (.45 + .30 * np.maximum(s_, 0))) ** 2) * pas_(s_, .9, 2.2) * np.exp(-np.maximum(s_, 0) / 7) / (1.5 + s_ * s_ * .10))[..., None] * np.array((1, .9, .72), f4)
    return L_, G * alb / math.pi, A


# ------------------------------------------------------------------ couleurs du logo : la teinte moyenne de la mer et de la forêt glisse vers les deux pavés ; le détail (écart à la moyenne) reste
def ok_(c): return oklab(np.asarray(c, f4).reshape(1, 1, 3) / 255)[0, 0]
OK_BLEU, OK_SAUGE = ok_((22, 98, 131)), ok_((203, 211, 167))
MOY = {"mer": np.array((.450, -.023, -.028), f4), "terre": np.array((.456, -.002, .024), f4)}        # moyennes à l'arrivée (image 60), mesurées par mesure()
def vers_logo(y, m_mer, m_ter, km, kt, cl_mer=.60, cl_ter=.55):
    q = oklab(y.astype(f4)); out = q.copy()
    for m, k, moy, cib, cl, red in ((m_mer, km, MOY["mer"], OK_BLEU, cl_mer, (.0, .15, .15)), (m_ter, kt, MOY["terre"], OK_SAUGE, cl_ter, (.14, .38, .38))):
        dq = (cib - moy) * np.array((cl, 1, 1), f4) - (q - moy) * np.array(red, f4); vif = (1 - pas_(q[..., 0], .74, .95)) if m is m_mer else (1 - .5 * pas_(q[..., 0], .80, 1.0)); out += (m * k * vif)[..., None] * dq
    return np.clip(srgb(out.astype(f4)), 0, 1)
def glisse(t): return doux(t, 83.3, 84.9)


# ------------------------------------------------------------------ image
def couches(E, d_, f):
    if "sol" in E: return E["rgb"], E["sol"]
    p = "%s/couches/%04d.exr" % (d_, f); return E["rgb"], (read_exr(p)["rgb"] if os.path.exists(p) else np.zeros_like(E["rgb"]))
def toit(L_, P, v, t, w):
    """le toit du bâtiment du phare se fond dans la brume pendant que l'image devient le logo : le pavé vert ne garde que des arbres et de la brume"""
    k = doux(t, 84.1, 85.1)
    if k <= 0: return L_
    s = w / 1600; x, y, _ = K.MAISON; m = 1 - pas_(np.maximum(np.abs(P[..., 0] - x - 21.4) - 23.3, np.abs(P[..., 1] - y - 4.2) - 7.7), .5, 3.5); m = cv2.GaussianBlur(cv2.dilate(m.astype(f4), np.ones((5, 5), np.uint8)), (0, 0), 2.0 * s)
    a = ((1 - m) * (v > 12)).astype(f4); fond = cv2.GaussianBlur((L_ * a[..., None]).astype(f4), (0, 0), 34 * s) / np.maximum(cv2.GaussianBlur(a, (0, 0), 34 * s), 1e-3)[..., None]; m = (m * k * f4(.92))[..., None]; return (L_ * (1 - m) + fond * m).astype(f4)
def photo(E, cam, f, d_, avec_etoile=True, retour=None):
    """le plan sans étoile ni voile final si avec_etoile est faux"""
    h, w = E["rgb"].shape[:2]; t = K.temps(f); al = np.clip(E["alpha"], 0, 1).astype(f4); P = E["pos"] if E.get("suite") else RP.fill_pos(E, cam)[0]; ci, so = couches(E, d_, f); gc, gs, zf, ex = jour(t); o = np.asarray(cam["matrix"], f4)[:3, 3]; rays, _ = cam_rays(cam, h, w); k0 = o[2] / -rays[..., 2]; X, Y = (o[0] + rays[..., 0] * k0).astype(f4), (o[1] + rays[..., 1] * k0).astype(f4); pied = float(o[2]) / (cam["fx"] * w)
    v = K.vers_terre(X, Y).astype(f4); ia = 1 / np.maximum(al, 1e-3)[..., None]; bas = (P[..., 2] < 1.4).astype(f4); mont = pas_(P[..., 2], zf - 5, zf + 5)[..., None]; ch = chaud(t); sl = so * ia * gs * ch * mont; cl = ci * ia * gc; terre = cl + sl; alb = np.clip(ci * ia * math.pi / E_CIEL, 0, .9)
    fo = cv2.GaussianBlur(((P[..., 2] > 2.2) & (v > 9)).astype(f4) * pas_(alb[..., 1] / np.maximum(alb[..., 2], 1e-3), 1.12, 1.45), (0, 0), 1.2 * w / 1600 + .3); terre = terre * (1 + fo[..., None] * mel(np.array((.62, .74, .30), f4), np.array((.30, .36, .12), f4), doux(t, 83.4, 84.6)))      # feuillages : la lumière qui les traverse, un peu plus au lever du jour
    terre, gf, af = file_(terre, P, alb, cam, t, w, h, E_CIEL * gc) if K.AVEC_FILE else (terre, 0, 0); gl, a_l = lampes(P, alb, cam, t, w, h); terre = terre + gl + gf
    # mer : partout où l'eau passe devant le sable ; le quai, les rochers et la terrasse la cachent
    Q = np.stack([X, Y, np.zeros_like(X)], -1); so_mer = au_soleil(Q, .5, 1.2) * float(pas_(np.float64(0.), zf - 5, zf + 5)); bord = P[..., 2] < 1.15; dehors = al < .5; Ec, Es = E_CIEL * gc, E_SOL * gs * ch; mc = v < 7.5
    y1 = int(np.nonzero(mc.any(0))[0].max()) + 2 if mc.any() else 0; Lm, cm = np.zeros((h, w, 3), f4), np.zeros((h, w), f4)
    if y1 > 2: a, b = M.mer(f, t, X[:, :y1], Y[:, :y1], pied, np.where(dehors[:, :y1, None], .06, terre[:, :y1]), Ec, Es, so_mer[:, :y1], E_CIEL * gc / math.pi); Lm[:, :y1], cm[:, :y1] = a, b
    c = np.where(dehors, 1.0, cm * (bord & (v < 7.4))); c = np.maximum(c, (1 - al) * (v < 3)); gm = np.where(dehors[..., None], .06, 0); L_ = terre * (1 - c[..., None]) + Lm * c[..., None]; L_ = np.where(dehors[..., None] & (v > 7)[..., None], terre * 0 + .01, L_)
    Pm = np.where((c > .5)[..., None], Q, P); L_, T = brume(L_, Pm, cam, t, gc, gs, zf); L_ = toit(L_, P, v, t, w); nuit = .75 * (1 - doux(t, 82.5, 84.0)); L_ = L_ + (a_l + af) * (.55 + .45 * nuit)
    an = K.angle(t); FX = ET.faisceaux(cam, h // 2, w // 2, (0, 0, C.H_FEU), an, force=mel(.22, 1.0, nuit), portee=420., air=4000.); L_ = L_ + cv2.resize(FX, (w, h), interpolation=cv2.INTER_LINEAR) * (1 if avec_etoile else 1 - doux(t, 85.2, 86.0))
    if K.temps(f) < 85.0: L_ = RP.motion_blur(L_.astype(f4), Pm.astype(f4), K.cam(f - 1, w, h), K.cam(f + 1, w, h), .4, 11, 80 * w / 1600)
    L_ = bloom(L_, .045); L_ = aberration(vignette(L_, .16 * (1 - doux(t, 84.6, 85.6))), .4); y = np.clip(to_display(L_.astype(f4), "AgX - Medium High Contrast", ex), 0, 1).astype(f4)
    mm = cv2.GaussianBlur((c * pas_(-v, -1.5, 2.0)).astype(f4), (0, 0), 1.5 * w / 1600); mt = cv2.GaussianBlur((pas_(v, 8, 13) * (Y > K.QUAI_N + 2)).astype(f4), (0, 0), 1.5 * w / 1600)
    if retour is not None: retour.update(brut=y, mm=mm, mt=mt)
    k = glisse(t); y = vers_logo(y, mm, mt, .85 * k, .80 * k)
    if retour is not None: retour["sans"] = y
    return etoile(y, f) if avec_etoile else y
def etoile(y, f, force=1.0):
    """l'éclat, posé à l'écran comme une lumière sur la pellicule : il blanchit sans changer de teinte d'un côté à l'autre de la côte ; flou de vitesse compris"""
    h, w = y.shape[:2]; F_ = (0, 0, C.H_FEU); R = K.R_ETOILE * w / 1920; a, b = (np.array(ET.bord(K.cam(f + q, w, h), F_, h, w)[:2]) for q in (-.25, .25)); n = int(np.clip(np.hypot(*(b - a)) / 1.5, 1, 7)); S = 0
    if max(a[1], b[1]) < -1.6 * R: return y
    for i in range(n): u = (i + .5) / n; p = a + (b - a) * u; S = S + ET.etoile(h, w, p[0], p[1], R, force / n, (1.0, .985, .95), K.angle(K.temps(f - .25 + .5 * u)), halo=.24, net=.95)
    return (y + (1 - y) * (1 - np.exp(-FORCE * S))).astype(f4)
FORCE = 2.3
def fini(E, cam, f, d_):
    t = K.temps(f); r = {}; y = photo(E, cam, f, d_, True, r)
    if t > A19.T_VOILE: y = A19.voile(r["sans"], t, y.shape[1] / 1920, etoile=y)                # la brume du matin blanchit tout, sauf les deux pavés : même calcul que dans bf_a19
    return y
def mesure(f, d_=None):
    """moyennes de la mer et de la forêt avant glissement (à reporter dans MOY)"""
    d_ = d_ or K.RACINE + "/epreuves/bf_a18"; r = {}; photo(read_exr("%s/%04d.exr" % (d_, f)), load_cam(d_ + "/cams.json", f), f, d_, False, r); q = oklab(r["brut"])
    for n, m in (("mer", r["mm"]), ("terre", r["mt"])): m = m > .98; print(n, np.round(q[m].mean(0), 3), "sRGB", np.round(r["brut"][m].mean(0) * 255), "écart-type L", round(float(q[m][:, 0].std()), 3))
    print("cibles", OK_BLEU, OK_SAUGE)
if __name__ == "__main__": mesure(int(sys.argv[1]) if len(sys.argv) > 1 else 60)
