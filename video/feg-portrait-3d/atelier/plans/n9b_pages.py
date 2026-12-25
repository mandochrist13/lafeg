"""n9b_pages.py : les feuilles du livre. Une feuille est simulée (n9b_vol.c) : vol de droite à gauche, matelas d'air, pose ; puis la page 258, qui se soulève dans l'appel d'air et retombe.
Toutes les feuilles suivent ce même vol, chacune à son tour : l'avance de l'une est toujours inférieure à celle de la précédente, donc rien ne peut se croiser (vérifié à la fin).
Usage : venv/bin/python plans/n9b_pages.py [clé=valeur …] → lib/n9b/coupe.npz et epreuves/n9b/coupe.png"""
import sys, os, ctypes as C, subprocess, time, numpy as np, cv2
H0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H0); import n9b_commun as K
LIB = os.environ.get("N9B_LIB", os.path.join(H0, "..", "lib", "n9b")); os.makedirs(LIB, exist_ok=True); A = dict(a.split("=") for a in sys.argv[1:]); k_ = lambda n, d: type(d)(A.get(n, d))
so, src = os.path.join(LIB, "vol.so"), os.path.join(H0, "n9b_vol.c")
if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", so, src, "-lm"])
lib = C.CDLL(so); N0, SUB, OUT = 48, 640, 16; L, t = K.W, K.EP; s = np.linspace(0, L, N0 + 1); sm = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
class Par(C.Structure): _fields_ = [(n, C.c_int) for n in ("n", "sub", "nf", "out", "ng")] + [(n, C.c_double) for n in ("L", "D", "rhoS", "madd", "g", "rhoA", "Cd", "tauD", "le", "h0", "x0", "dtf", "amort", "gx0", "gdx", "x_dos", "z_dos", "k0", "th0", "raideur")]
def feuille(p0, sol, om, pousse, nf, **o):
    gx = np.linspace(-.30, .30, 1201); z = np.interp(gx, *sol); im = np.arange(nf * SUB + 1) / SUB; d = dict(D=k_("D", 4.5e-4), rhoS=.100, madd=k_("madd", .08), g=9.81 * np.cos(np.radians(20)), rhoA=1.2, Cd=k_("cd", 1.5), tauD=k_("taud", 2e-4), le=k_("le", .055), h0=k_("h0", .0022), x0=0., amort=.5, k0=0., th0=np.pi / 2, raideur=.05); d.update(o)
    par = Par(n=N0, sub=SUB, nf=nf, out=OUT, ng=len(gx), L=L, dtf=1 / 24, gx0=gx[0], gdx=gx[1] - gx[0], x_dos=0, z_dos=0, **d); S = np.empty((nf * OUT + 1, N0 + 1, 2), np.float32); b = [np.ascontiguousarray(q, np.float64).copy() for q in (p0, z, np.broadcast_to(om(im), im.shape), np.broadcast_to(pousse(im), im.shape))]
    lib.vol(C.byref(par), *[q.ctypes.data_as(C.c_void_p) for q in b], S.ctypes.data_as(C.c_void_p)); assert np.isfinite(S).all(), "simulation instable"; return S
def lamine(r, x0, sens):
    """feuille couchée : quart de cercle de rayon r autour du bout du dos, puis à plat (sens = +1 : droite, -1 : gauche)."""
    r = max(r, 1e-6); a = np.minimum(s / r, np.pi / 2); return np.stack([x0 + sens * (r * (1 - np.cos(a)) + np.maximum(s - r * np.pi / 2, 0)), r * np.sin(a)], -1)
D_ = K.DOS; ang = np.linspace(0, np.pi / 2, 40); SOL_G = (np.r_[-.40, -D_ + D_ * np.cos(ang[::-1]), 1e-4, .4], np.r_[D_, D_ * np.sin(ang[::-1]), 0, 0])
# --- 1. le vol
VOL = feuille(np.stack([s, 0 * s + 1e-5], -1), SOL_G, lambda f: k_("om", 13.) * sm(f / 2.), lambda f: 0 * f, 40); NT = len(VOL)
def angles(P): d = np.diff(P, axis=-2); return np.unwrap(np.arctan2(d[..., 1], d[..., 0]), axis=-1)
TH = angles(VOL.astype(float)); TH = np.where(TH < -1.7, TH + 2 * np.pi, TH); np.savez_compressed(os.path.join(LIB, "vol.npz"), VOL=VOL, TH=TH)
# --- 2. la page 258 : soulevée par le départ de la 257 et par la fin du vent, elle hésite, retombe, chasse l'air, frémit
PLAT = (np.array([-.4, .4]), np.array([0., 0.])); A258, B258 = k_("a258", 9.5), k_("b258", 2.7)      # vent (rad/s), durée (images)
P258 = feuille(np.stack([s, 0 * s + 1e-5], -1), PLAT, lambda f: A258 * sm(f / 1.2) * (1 - sm((f - B258) / 2.5)) + k_("r258", 0.) * np.exp(-((f - 9.5) / 1.) ** 2), lambda f: 0 * f, 40, k0=k_("k258", 1.0), le=k_("le258", .10), h0=k_("h258", .004))
def dessin(Ps, g, w=600, h=330):
    im = np.full((h, w, 3), 24, np.uint8); e = w / .56; X = lambda p: np.round((np.stack([p[:, 0] * e + w / 2, h - 30 - p[:, 1] * e], -1)) * 8).astype(np.int32); cv2.polylines(im, [X(np.stack(SOL_G, -1))], False, (70, 90, 60), 1, cv2.LINE_AA, 3)
    for P, c in Ps: cv2.polylines(im, [X(P)], False, c, 1, cv2.LINE_AA, 3)
    cv2.putText(im, "%g" % g, (8, 24), 0, .7, (255, 255, 255), 1, cv2.LINE_AA); return im

# --- 3. toutes les feuilles : même vol, chacune à son tour
A_ = (TH - TH[0]) / (TH[-1] - TH[0]); A_ = np.maximum.accumulate(np.clip(A_, 0, 1), axis=0); A_ /= A_[-1]; TAU = np.arange(NT) / OUT                # avance de chaque point de la feuille, de 0 (à droite) à 1 (à gauche), jamais en arrière
sc = .5 * (s[1:] + s[:-1]); LAM = lambda r: np.minimum(sc / max(r, 1e-6), np.pi / 2); BOMBE = TH[-1] - (np.pi / 2 + LAM(D_))      # angles d'une feuille couchée sur la pile ; bombé que garde la feuille du dessus près du dos
TL = K.lachers(); grille = np.linspace(-40, 60, 2001); vit = np.interp(grille, [-12, 3, 9, 14, 40], [1.12, 1.10, .98, .86, .86]); HOR = np.r_[0, np.cumsum(.5 * (vit[1:] + vit[:-1]) * np.diff(grille))]; horloge = lambda f: np.interp(f, grille, HOR)      # le vent faiblit : la même course prend de plus en plus de temps
def feuille_a(k, f):
    """points (N0+1, 2) de la feuille k à l'image f (f : nombre ou tableau)"""
    f = np.atleast_1d(np.asarray(f, float)); T = TL.get(k, -99.); tau = np.clip(horloge(f) - horloge(T), 0, TAU[-1]) if k in TL else np.full(len(f), TAU[-1]); u = tau * OUT; i = np.minimum(u.astype(int), NT - 2); w = (u - i)[:, None]; a = A_[i] * (1 - w) + A_[i + 1] * w
    dessus = sum(np.clip((horloge(f) - horloge(TL[q]) - 10.5) / 2, 0, 1) for q in range(k + 1, min(k + 40, K.NB)) if q in TL) if k < K.NB - 1 else 0 * f
    puff = (np.exp(-np.asarray(dessus) / 5.) * min(1., (k * t / D_) ** .7) * (1 + .10 * (k - K.NB + 6 if k > K.NB - 6 else 0)))[:, None]; th = LAM((K.NB - k) * t); thR = np.pi / 2 - th; thL = np.pi / 2 + LAM(k * t) + (BOMBE - .010) * puff; an = thR + (thL - thR) * a; h = L / N0
    x = (k - K.NB) * t + np.concatenate([np.zeros((len(f), 1)), np.cumsum(np.cos(an) * h, 1)], 1); z = np.concatenate([np.zeros((len(f), 1)), np.cumsum(np.sin(an) * h, 1)], 1); return np.stack([x, z], -1)
F258 = K.F_POSE - k_("duree258", 10.35)                                # la page 258 commence à se soulever ici, pour toucher le plateau à F_POSE
def page258(f):
    f = np.atleast_1d(np.asarray(f, float)); u = np.clip((f - F258) * OUT, 0, len(P258) - 1.001); i = u.astype(int); w = (u - i)[:, None, None]; return P258[i] * (1 - w) + P258[i + 1] * w
def ecart(P, Q):
    """distance signée minimale de la feuille suivante Q à la feuille P (positive : Q du bon côté)."""
    d = np.diff(P, axis=0); l2 = (d * d).sum(1); m = 1e9
    for q in Q[2:]: u = np.clip(((q - P[:-1]) * d).sum(1) / l2, 0, 1); e = q - P[:-1] - u[:, None] * d; r = np.hypot(*e.T); i = int(np.argmin(r)); s_ = -(e[i] @ np.array([-d[i, 1], d[i, 0]])) ; m = min(m, r[i] * (1 if s_ >= -1e-9 else -1))
    return m
if __name__ == "__main__":
    tip = np.degrees(np.arctan2(VOL[..., -1, 1], VOL[..., -1, 0])); print("vol, angle du bout toutes les images :", np.round(tip[::OUT]).astype(int).tolist()); print("258 : hauteur du bout (mm)", np.round(P258[::OUT, -1, 1] * 1e3).astype(int).tolist()[:20], "départ à l'image %.2f" % F258)
    gs = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 32]; D = []; pire = (1, 0, 0)
    for g in gs:
        Ps = [(k, feuille_a(k, g)[0]) for k in range(K.K0 - 1, K.NB)] + [(K.NB, page258(g)[0])]; c = lambda k: (90, 90, 230) if k == K.NB else (60, 200, 250) if k == K.NB - 1 else (210, 210, 210) if k % 5 == 0 else (130, 130, 130); D.append(dessin([(P, c(k)) for k, P in Ps], g))
        for (k, P), (_, Q) in zip(Ps, Ps[1:]):
            if abs(P - Q).max() > 1e-3: e = ecart(P.astype(float), Q.astype(float)); pire = min(pire, (e, k, g))
        vis = [k for k in range(K.K0, K.NB) if TL[k] <= g]; print("image %d : feuilles parties %d, en vol %d" % (g, len(vis), sum(1 for k in vis if horloge(g) - horloge(TL[k]) < 11.5)))
    print("écart minimal entre deux voisines : %.3f mm (feuille %d, image %d)" % (pire[0] * 1e3, *pire[1:])); cv2.imwrite(os.path.join(H0, "..", "epreuves", "n9b", "coupe.png"), np.vstack([np.hstack(D[i:i + 6]) for i in range(0, len(D), 6)]))
    # ---- export : maillages et caches de points (.pc2, 8 positions par image, de l'image 0 à l'image 40)
    import struct
    PAS, FA, FB = 8, 0, 40; temps = np.arange(FA * PAS, FB * PAS + 1) / PAS
    def onde(S_, Y): u = S_ / L; y = Y / K.H; return u ** 1.2 * (3.4e-4 * np.sin(2 * np.pi * (1.35 * u + .55 * y) + .7) + 2.4e-4 * np.sin(2 * np.pi * (2.3 * u - .8 * y) + 2.1) + 1.8e-4 * np.sin(2 * np.pi * (.6 * u + 1.7 * y) + 4.0))      # papier un peu gondolé, comme toute feuille qui a vécu ; même onde pour toutes : elles ne se croisent pas
    def nappe(fn, ns, rangs, lame=False):
        """positions (temps, rangs, points, 3) ; chaque rang de la page a son petit retard : le bas (vers l'orateur) part le premier, la feuille se vrille un peu"""
        q = L * (np.arange(ns + 1) / ns) ** 1.3; out = []
        for y in rangs:
            P = fn(temps - .70 * (y / K.H)); X = np.stack([np.stack([np.interp(q, s, P[i, :, c]) for i in range(len(P))]) for c in (0, 1)], -1); d = np.gradient(X, axis=1); d /= np.linalg.norm(d, axis=-1, keepdims=True); nn = np.stack([-d[..., 1], d[..., 0]], -1); X = X + nn * onde(q, y)[None, :, None] * (1 if fn is not page258 else 1); out.append(np.stack([X[..., 0], np.full(X.shape[:2], y), X[..., 1]], -1))
            if lame and y == rangs[0]: X2 = X + nn * t; out.insert(0, out[-1].copy()); out.insert(0, np.stack([X2[..., 0], np.full(X.shape[:2], y), X2[..., 1]], -1))      # tranche de la feuille, côté orateur
        return np.stack(out, 1), q
    def pc2(p, P): P = np.ascontiguousarray(P, "<f4"); g = open(p, "wb"); g.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, P.shape[1], 0., 1., P.shape[0])); g.write(P.tobytes()); g.close()
    t0 = time.time(); R5 = np.linspace(-K.H / 2, K.H / 2, 5); NS = 26; L_ = []
    for k in range(K.K0, K.NB): P, q = nappe(lambda f: feuille_a(k, f), NS, R5, True); P[..., 1] += K.DECAL[k]; L_.append(P.reshape(len(temps), -1, 3))
    B = np.concatenate(L_, 1); pc2(os.path.join(LIB, "feuilles.pc2"), B); R2 = np.linspace(-K.H / 2, K.H / 2, 25); NF2 = 72; P, q2 = nappe(page258, NF2, R2); F_ = K.F_POSE
    # après la pose : le bord libre frémit et se calme en six ou sept images ; il garde une légère cornure en bas à droite
    u = np.clip((q2 / L - .35) / .65, 0, 1)[None, None, :]; v = (.5 - R2 / K.H)[None, :, None]; tt = temps[:, None, None]; env = np.vectorize(K.smooth)((tt - F_ + .4) / 1.6) * np.exp(-np.maximum(tt - F_, 0) / 2.4); P[..., 2] += 3.4e-3 * env * u ** 2 * (.35 + .65 * v) * (.55 + .45 * np.cos(2 * np.pi * (tt - F_ - 1.2) / 3.6 + 1.3 * v)) + 2.6e-3 * np.clip((u + .75 * v - 1.25) / .5, 0, 1) ** 2 + 9e-4 * np.clip((u + .75 * (1 - v) - 1.32) / .43, 0, 1) ** 2 + 4.2e-4 * u * (1 + np.sin(2 * np.pi * (1.55 * u + .75 * v) + 1.1)) + 3.0e-4 * u * (1 + np.sin(2 * np.pi * (.8 * u - 1.6 * v) + 4.2)) + 2.2e-4 * u
    P[..., 1] += K.DECAL[K.NB]; P[..., 2] = np.maximum(P[..., 2], 6e-5); pc2(os.path.join(LIB, "page258.pc2"), P.reshape(len(temps), -1, 3)); fixes = np.stack([np.concatenate([(lambda Q, nn: np.stack([Q, Q + nn * t], 0))(*(lambda X: (X, (lambda d: np.stack([-d[:, 1], d[:, 0]], -1) / np.linalg.norm(d, axis=1)[:, None])(np.gradient(X, axis=0))))(np.stack([np.interp(q, s, lamine(k * t, (k - K.NB) * t, -1)[:, c]) for c in (0, 1)], -1)))]) for k in range(1, K.K0)])
    np.savez_compressed(os.path.join(LIB, "maillage.npz"), q=q, q2=q2, R5=R5, R2=R2, fixes=fixes, A=B[0], B=P[0].reshape(-1, 3), pas=PAS, fa=FA, fb=FB); print("export %.0f s : feuilles %s, page 258 %s, %.0f Mo" % (time.time() - t0, B.shape, P.shape, os.path.getsize(os.path.join(LIB, "feuilles.pc2")) / 1e6))
