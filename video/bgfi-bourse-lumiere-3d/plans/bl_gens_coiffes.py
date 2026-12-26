"""Coiffures, foulards, toque et cols des personnages (créations originales, numpy seulement). Repère : la tête au repos (visage vers -Y) pour les coiffures, la pose finale pour les cols."""
import numpy as np, math
from bl_foulard import crane, grille
lisse = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rx = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); ry = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def joindre(M, UV):
    """réunit des morceaux (sommets, quadrilatères) et leurs dépliages par sommet → V, F, uv par coin"""
    Vs, Fs, k = [], [], 0
    for v, f in M: Vs.append(v); Fs.append(np.asarray(f) + k); k += len(v)
    V, F, U = np.concatenate(Vs), np.concatenate(Fs), np.concatenate(UV); return V, F, U[F]


def cycles_bord(F):
    """boucles de bord, ordonnées, d'un maillage de quadrilatères"""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); E = E[E[:, 0] != E[:, 1]]; S = np.sort(E, 1); u, c = np.unique(S, axis=0, return_counts=True); u = u[c == 1]; vo = {}
    for a, b in u.tolist(): vo.setdefault(a, []).append(b); vo.setdefault(b, []).append(a)
    L, vus = [], set()
    for v in vo:
        if v in vus: continue
        q = [v]; vus.add(v)
        while True:
            s = [w for w in vo[q[-1]] if w not in vus]
            if not s: break
            q.append(s[0]); vus.add(s[0])
        L.append(np.array(q))
    return L


def tour_du_cou(V, F, n=144):
    """bord de l'encolure du vêtement simulé, relu à angles réguliers : 0 = nuque, ±π = devant"""
    L = [q for q in cycles_bord(F) if len(q) > 16]; q = max(L, key=lambda q: V[q][:, 2].mean() - 3 * abs(V[q][:, 0].mean())); X = V[q]; c = X.mean(0); a = np.arctan2(X[:, 0] - c[0], X[:, 1] - c[1]); o = np.argsort(a); a, X = a[o], X[o]; a3 = np.concatenate([a - math.tau, a, a + math.tau]); X3 = np.concatenate([X] * 3); t = np.linspace(-math.pi, math.pi, n, endpoint=False); Y = np.stack([np.interp(t, a3, X3[:, i]) for i in range(3)], 1)
    for _ in range(12): Y = .5 * Y + .25 * (np.roll(Y, 1, 0) + np.roll(Y, -1, 0))
    return t, Y, c


def nappe(P, uv=None):
    """grille ouverte (m, n, 3) → sommets, faces, uv par sommet"""
    m, n = P.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); return P.reshape(-1, 3), np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], 1)


def col_chemise(V, F, cou, axe, pied=.030, tombe=.046, ouvert=.42, pointe=.030):
    """col rabattu : pied de col le long du cou, pli, puis tombant ; ouvert devant. cou(t, z) : rayon du cou. → V, F, uv"""
    t, Y, c = tour_du_cou(V, F); k = np.abs(t) < math.pi - ouvert * .5; t, Y = t[k], Y[k]; a = np.asarray(axe) / np.linalg.norm(axe); o = np.stack([np.sin(t), np.cos(t), 0 * t], 1); dev = lisse(np.abs(t), 1.9, math.pi - ouvert * .5)
    haut = Y + a * pied * (1 - .25 * dev)[:, None]; r = np.hypot(haut[:, 0] - c[0], haut[:, 1] - c[1]); P = []; U = []; s = 0
    prof = [(0, -.004, -.0012), (0, .30, -.0004), (0, .62, 0), (0, .86, .0004), (0, .98, .0018)]                            # pied (part de la hauteur, vers l'extérieur)
    for _, h, e in prof: q = Y * (1 - h) + haut * h + o * e; P.append(q)
    L = tombe + pointe * dev; base = Y * 0 + haut + o * .0044 + a * .0016; P.append(base)
    for h in (.08, .22, .40, .60, .80, 1.): z_ = h * L; e = .0052 + .0100 * h ** .8 + .004 * np.sin(math.pi * h) + .010 * dev * h; q = haut + o * np.broadcast_to(e, t.shape)[:, None] - a * (z_ - .001)[:, None]; P.append(q)
    P = np.array(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; V_, F_ = nappe(P); u = np.stack(np.broadcast_arrays((t * .075)[None], d[:, None]), -1).reshape(-1, 2); return V_, F_, u[F_], np.repeat(d[-1] - d, len(t))


def col_rond(V, F, axe, larg=.017, ep=.0016, rentre=.35):
    """bord-côte d'un tee-shirt ou parementure d'une tunique : bande qui suit l'encolure"""
    t, Y, c = tour_du_cou(V, F); a = np.asarray(axe) / np.linalg.norm(axe); o = np.stack([np.sin(t), np.cos(t), 0 * t], 1); up = a - o * rentre; up /= np.linalg.norm(up, axis=1, keepdims=True); P = []
    w = np.linspace(-.35, 1, 9)
    for h in w: P.append(Y + up * (larg * h) + o * (.0012 + ep * math.sin(math.pi * np.clip((h + .35) / 1.35, 0, 1)) ** .5))
    P = np.array(P); P = np.concatenate([P, P[:, :1]], 1); V_, F_ = nappe(P); u = np.stack(np.broadcast_arrays((np.r_[t, math.pi] * .075)[None], (w * larg)[:, None]), -1).reshape(-1, 2); return V_, F_, u[F_]


# ------------------------------------------------------------------ toque ronde de l'ancien
def toque(V, h=.088, incl=9., marge=.0065):
    """toque ronde en tissu : bandeau droit brodé, dessus légèrement bombé, posée un peu en arrière"""
    c, R = crane(V); A = rx(-math.radians(incl)); n = 160; u = np.arange(n) / n * math.tau; e = np.stack([np.sin(u), np.cos(u), 0 * u], 1); top = V[:, 2].max(); base = top - .086 - c[2]; M, UV = [], []
    def rayon(z): d = e * .085 + np.array([0, 0, z]); return R(d) * np.hypot(.085, 0) / np.linalg.norm(d, axis=1)      # rayon horizontal de la tête à cette hauteur
    r0 = np.maximum(rayon(base), rayon(base + .02)) + marge; r0 = np.real(np.fft.ifft(np.fft.fft(r0) * (np.abs(np.fft.fftfreq(n) * n) < 6))); P, U = [], []
    prof = [(-.0022, .004), (-.0006, .0008), (.0010, .0002), (.0016, .002), (.0014, .012), (.0012, .030), (.0006, .050), (-.0002, .068), (-.0010, .080), (-.0028, .0862), (-.0062, .0893), (-.0100, .0904)]
    for dr, z in prof: P.append(np.c_[(r0 + dr)[:, None] * e[:, :2] * (1 - .10 * z / h), np.full(n, base + z * h / .088)]); U.append(np.c_[u * .092, np.full(n, z)])
    rf = np.linalg.norm(P[-1][:, :2], axis=1)
    for f in (.93, .84, .72, .58, .42, .26, .11): P.append(np.c_[(rf * f)[:, None] * e[:, :2], np.full(n, base + .0904 * h / .088 + .0075 * (1 - f * f))]); U.append(np.c_[u * .092 * f, np.full(n, .12 + .092 * (1 - f))])
    P = np.array(P); P = P + np.array([0, 0, .0012]) * np.sin(3 * u + 1)[None, :, None] * 1.; P = (P @ A.T) + c + np.array([0, .004, 0]); v, f = grille(P, False, True); j = np.arange(n); k = (len(P) - 1) * n; v = np.r_[v, [P[-1].mean(0) + A @ np.array([0, 0, .0004])]]; f = np.r_[f, np.stack([k + j, k + (j + 1) % n, np.full(n, len(v) - 1), np.full(n, len(v) - 1)], 1)]; uv = np.r_[np.concatenate(U), [[0, .22]]]
    # la couture du dépliage : dernière colonne ramenée à côté de la première
    F_ = f; uf = uv[F_].copy(); d = uf[:, :, 0] - uf[:, :1, 0]; uf[:, :, 0] = np.where(d < -.25, uf[:, :, 0] + math.tau * .092, np.where(d > .25, uf[:, :, 0] - math.tau * .092, uf[:, :, 0])); return v, F_, uf


# ------------------------------------------------------------------ foulards
def foulard_noue(V, graine=5, volume=.030, arriere=.75, bandes=((.50, .06, -.010, .030, .010, .008, 2.6), (.46, -.16, .006, .028, .010, .014, 2.2), (.30, .18, .026, .026, .011, .019, 2.0)), noeud="nuque", pans=(.10, .085), plis=7):
    """un autre foulard que celui de l'héroïne : volume, bandes et nœud réglables (nuque : petit nœud plat ; dessus : nœud en rosette sur l'avant ; aucun)"""
    c, R = crane(V); g = np.random.default_rng(graine); M, UV = [], []; m, n = 60, 160; v = np.linspace(.02, 1.95, m); u = np.arange(n) / n * math.tau; U_, V_ = np.meshgrid(u, v); d = np.stack([np.sin(V_) * np.sin(U_), np.sin(V_) * np.cos(U_), np.cos(V_)], -1); e = np.array([0, arriere, .75]); k = np.clip(d @ (e / np.linalg.norm(e)), 0, 1) ** 2.0
    pli = np.abs(np.sin(plis * (U_ - .7 * V_) + 1.1 * np.sin(2 * U_ + graine))) ** .8 * np.sin(np.clip(V_ / 1.3, 0, 1) * math.pi) ** .5; r = R(d) + .011 + volume * k + .0045 * pli; M.append(grille(c + d * r[..., None], False, True)); UV.append(np.stack([U_ * .10, V_ * .10], -1).reshape(-1, 2))
    for q, (tx, tyy, dec, h, ep, base, np_) in enumerate(bandes):
        A = ry(tyy) @ rx(-tx); nn = A @ np.array([0, 0, 1.]); m, n = 220, 30; u = np.arange(m) / m * math.tau; w = np.arange(n) / n * math.tau; dd = np.stack([np.sin(u), np.cos(u), np.zeros(m)], -1) @ A.T; dd = dd + nn * dec / .09; dd /= np.linalg.norm(dd, axis=1, keepdims=True); rr = R(dd) + base; pos = c + dd * rr[:, None]; s = np.cos(w); ph = g.uniform(0, 6); larg = h * (1 + .10 * np.sin(2 * u + ph) + .05 * np.sin(5 * u + 2 * ph)); pl = np.abs(np.sin(math.pi * (np_ * s[None] + .35 * np.sin(1.5 * u + ph)[:, None] + .12 * np.sin(7 * u)[:, None]))) ** .8
        P = pos[:, None] + nn * (larg[:, None] * s[None])[..., None] + dd[:, None] * ((ep * np.abs(np.sin(w)) ** .7 * np.sign(np.sin(w)))[None] + .0038 * pl * (np.sin(w) > 0)[None] - .20 * (larg[:, None] * s[None]) ** 2 / .1)[..., None]; M.append(grille(P)); UV.append(np.stack(np.broadcast_arrays((u * .10)[:, None], (h * s)[None] + q * .13), -1).reshape(-1, 2))
    hz, lat, y = np.array([0, 0, 1.]), np.array([1., 0, 0]), np.array([0, 1., 0])
    if noeud == "nuque":                                                             # nœud plat, deux pans courts rentrés vers le bas
        d0 = np.array([.10, .95, -.24]); d0 /= np.linalg.norm(d0); Kn = c + d0 * (R(d0[None])[0] + .024); m, n = 18, 28; vv = np.linspace(0, math.pi, m); U_, V_ = np.meshgrid(np.arange(n) / n * math.tau, vv); q = np.stack([.021 * np.sin(V_) * np.cos(U_), .012 * np.sin(V_) * np.sin(U_), .017 * np.cos(V_)], -1) * (1 + .10 * np.abs(np.sin(3 * U_ + V_)))[..., None]; M.append(grille(Kn + q, False, True)); UV.append(np.stack([U_ * .02, V_ * .02], -1).reshape(-1, 2))
        for sg, L, inc in ((1, pans[0], .55), (-1, pans[1], .40)):
            m, n = 34, 24; s = np.linspace(0, 1, m); w = np.arange(n) / n * math.tau; ch = Kn + lat * (sg * (.012 + .050 * s ** .8 * inc * 1.6))[:, None] + hz * (-L * s ** 1.2)[:, None] + y * (.006 + .012 * np.sin(s * 2.4) - .010 * s)[:, None]; larg = .010 + .022 * s ** .7; pl = .005 * np.sin(3 * math.pi * np.cos(w)[None] + sg + 2 * s[:, None]) * s[:, None] ** .5; ld = lat * .85 + hz * sg * .45; ld /= np.linalg.norm(ld)
            M.append(grille(ch[:, None] + ld * (larg[:, None] * np.cos(w)[None])[..., None] + y * (.0036 * np.sin(w)[None] + pl)[..., None], False, True)); UV.append(np.stack(np.broadcast_arrays((s * L)[:, None], larg[:, None] * np.cos(w)[None]), -1).reshape(-1, 2))
    if noeud == "chignon":                                                           # le tissu enveloppe un chignon bas, serré par un tour torsadé
        d0 = np.array([0, .97, -.08]); d0 /= np.linalg.norm(d0); Kn = c + d0 * (R(d0[None])[0] + .040); m, n = 34, 64; vv = np.linspace(0, math.pi, m); U_, V_ = np.meshgrid(np.arange(n) / n * math.tau, vv); B = np.stack([lat, np.cross(d0, lat), d0], 0); q = np.stack([.050 * np.sin(V_) * np.cos(U_), .046 * np.sin(V_) * np.sin(U_), .040 * np.cos(V_)], -1) * (1 + .035 * np.abs(np.sin(5 * U_ + 2.4 * V_)))[..., None]; M.append(grille(Kn + q @ B, False, True)); UV.append(np.stack([U_ * .045, V_ * .045], -1).reshape(-1, 2))
        m, n = 120, 16; a = np.arange(m) / m * math.tau; w = np.arange(n) / n * math.tau; ce = Kn - d0 * .022 + .050 * (np.cos(a)[:, None] * B[0] + .94 * np.sin(a)[:, None] * B[1]); ra = np.cos(a)[:, None] * B[0] + np.sin(a)[:, None] * B[1]; t_ = .0085 * (1 + .22 * np.abs(np.sin(6 * a)[:, None] * np.cos(w + 3 * a[:, None]))); M.append(grille(ce[:, None] + ra[:, None] * (t_ * np.cos(w)[None])[..., None] + d0 * (t_ * np.sin(w)[None])[..., None])); UV.append(np.stack(np.broadcast_arrays((a * .05)[:, None], (w * .009)[None]), -1).reshape(-1, 2))
    return joindre(M, UV)


# ------------------------------------------------------------------ cheveux
def tube(P, Rr, n=8, phase=0.):
    """tube le long d'une ligne ; Rr : rayon par point"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); a = np.cross(T, [.31, .92, .24]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(T, a); q = np.arange(n) / n * math.tau + phase; V = P[:, None] + np.asarray(Rr)[:, None, None] * (np.cos(q)[None, :, None] * a[:, None] + np.sin(q)[None, :, None] * b[:, None]); return grille(V, False, True)


def natte(P, larg, pas, n=6):
    """natte à trois brins autour de la ligne P (points réguliers), largeur par point"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); return P, T, L


def tresses(p, F_, long=.27, rangs=((-.10, 15), (.12, 17), (.34, 15), (.55, 11)), graine=4, r=.0040, epaules=None):
    """longues tresses fines : elles partent du cuir chevelu, se rassemblent dans la nuque et tombent dans le dos. epaules(P) : repousse les points hors du dos"""
    c, R = crane(p.V0); g = np.random.default_rng(graine); M, UV = [], []
    for h, n in rangs:
        for q in range(n):
            f = (q / (n - 1) - .5) * 2; an = f * (1.62 - .35 * max(h, 0)); d = np.array([math.sin(an), math.cos(an), h * 1.15]); d /= np.linalg.norm(d); A = c + d * (R(d[None])[0] + .001); L = long * g.uniform(.86, 1.06); m = 64; s = np.linspace(0, 1, m); bas = np.array([d[0] * .078 * (1 - .25 * abs(f)), .085 - .012 * abs(f) + g.normal(0, .004), -.075 - .012 * h]) + c
            B1 = A + np.array([d[0] * .012, .016 + .012 * h, -.012]); C = bas + np.array([f * .010 + g.normal(0, .004), .004 + g.normal(0, .003), -L]); t = s[:, None]; X = A * (1 - t) ** 3 + 3 * B1 * t * (1 - t) ** 2 + 3 * (bas + [0, .010, .030]) * t * t * (1 - t) + bas * t ** 3; t2 = np.linspace(0, 1, m)[1:, None]; Y = bas + (C - bas) * t2 + np.array([1, 0, 0]) * .004 * np.sin(t2 * 7 + 6 * g.random()); Z = np.concatenate([X, Y]); Z = a_pas(p.tete(Z), .0050)
            if epaules is not None: Z = epaules(Z, r + .0012)
            k = len(Z); s = np.linspace(0, 1, k); ph = np.arange(k) * .0050 / .0115 * math.pi; ray = r * (1 - .35 * lisse(s, .75, 1.)) * (1 + .20 * np.abs(np.sin(ph))); M.append(tube(Z, ray, 7)); UV.append(np.stack(np.broadcast_arrays((np.arange(7) / 7)[None], (np.arange(k) * .0050)[:, None]), -1).reshape(-1, 2))
    return joindre(M, UV)


def tresses_collees(p, n=28, long=.31, r=.0052, graine=4, dehors=None):
    """tresses collées de la lisière du front jusqu'à l'arrière de la tête, réunies par un lien, puis libres dans le dos. p.tete : repère de la tête → décor ; dehors(P, d) : repousse les points hors du col et du dos → (V, F, uv), centre du lien, axe"""
    c, R = crane(p.V0); g = np.random.default_rng(graine); d0 = np.array([0, .99, .02]); d0 /= np.linalg.norm(d0); b0 = np.array([1., 0, 0]); b1 = np.cross(d0, b0); K = c + d0 * (R(d0[None])[0] + .010); top = p.V0[:, 2].max(); q = p.V0[:, 2] > top - .28 * p.k; Vt, sc = p.V0[q] + p.d_tete[q], p.scalp[q]; M, UV = [], []; Kw = p.tete(K[None])[0]; dehors_ = p.tete((K + d0)[None])[0] - Kw
    for i in range(n):
        a = (i + .5) / n * math.tau; th = np.linspace(.16, 2.35, 110)[:, None]; D = np.cos(th) * d0 + np.sin(th) * (math.cos(a) * b0 + math.sin(a) * b1); P = c + D * (R(D) + r * .50)[:, None]; w = sc[((P[:, None] - Vt[None]) ** 2).sum(-1).argmin(1)]; ko = np.nonzero(w < .30)[0]; fin = ko[0] if len(ko) else len(P)
        X = p.tete(P[:max(fin, 4)][::-1]); e = g.normal(0, .0062, 3); S = Kw + e * [1, .4, 1]; et = g.uniform(0, 1); L = long * g.uniform(.86, 1.05); C1 = S + dehors_ * .034 + [0, 0, .010]; C2 = S + dehors_ * (.036 + .012 * et) + [e[0] * 2.4, 0, -.055]; C3 = S + dehors_ * (.026 + .012 * et) + [e[0] * 4.2 + g.normal(0, .004), 0, -.115]; t = np.linspace(0, 1, 40)[:, None]; Y = S * (1 - t) ** 3 + 3 * C1 * t * (1 - t) ** 2 + 3 * C2 * t * t * (1 - t) + C3 * t ** 3; t2 = np.linspace(0, 1, 40)[1:, None]; bout = C3 + [e[0] * 1.2 + g.normal(0, .005), .004, -(L - .115)]; ph = g.uniform(0, 6.3); Y = np.concatenate([Y, C3 + (bout - C3) * t2 + np.array([1., 0, 0]) * .0035 * np.sin(t2 * 6 + ph) * t2]); Y = a_pas(Y, .0050)
        if dehors is not None: Y = dehors(Y, r + .0015 + .006 * et)
        X = a_pas(X, .0050); Z = np.concatenate([X, Y]); k = len(Z); nx = len(X); sX = np.arange(k) - nx; ray = r * np.where(sX < 0, .62 + .38 * lisse(-sX, 2, 14), .80) * (1 - .40 * lisse(np.arange(k), k - 9, k)) * (1 - .35 * lisse(-np.arange(k), -5, 0)) * (1 + .20 * np.abs(np.sin(np.arange(k) * .0050 / .0115 * math.pi))); M.append(tube(Z, ray, 8)); UV.append(np.stack(np.broadcast_arrays((np.arange(8) / 8)[None], (np.arange(k) * .0050)[:, None]), -1).reshape(-1, 2))
    return joindre(M, UV), Kw, dehors_


def lien(K, axe, R=.0175, r=.0085, plis=17):
    """chouchou de tissu froncé autour de K"""
    axe = axe / np.linalg.norm(axe); a = np.cross(axe, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(axe, a); t = np.arange(150) / 150 * math.tau; w = np.arange(14) / 14 * math.tau; rr = r * (1 + .22 * np.sin(plis * t) + .10 * np.sin(29 * t + 1))[:, None]; rad = a[None] * np.cos(t)[:, None] + b[None] * np.sin(t)[:, None]; P = K + rad[:, None] * (R + rr * np.cos(w)[None])[..., None] + axe * (rr * np.sin(w)[None])[..., None]; v, f = grille(P); u = np.stack(np.broadcast_arrays(t[:, None] * .05, w[None] * .012), -1).reshape(-1, 2); return v, f, u[f]


def a_pas(P, pas):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(4, int(d[-1] / pas)); t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, i]) for i in range(3)], 1)


def chignon(p, bas=.10, rayon=.040, epcal=.006):
    """cheveux tirés vers un chignon bas : la calotte épouse le crâne, les mèches convergent vers le chignon. → deux pièces (V, F, uv)"""
    c, R = crane(p.V0); d0 = np.array([0, .985, -bas]); d0 /= np.linalg.norm(d0); lat = np.array([1., 0, 0]); B = np.stack([lat, np.cross(d0, lat), d0], 0); Kn = c + d0 * (R(d0[None])[0] + rayon * .62); m, n = 60, 120; vv = np.linspace(0, math.pi, m); U_, V_ = np.meshgrid(np.arange(n) / n * math.tau, vv)
    tor = U_ + 1.5 * V_; q = np.stack([rayon * np.sin(V_) * np.cos(U_), rayon * .96 * np.sin(V_) * np.sin(U_), rayon * .80 * np.cos(V_)], -1) * (1 + .055 * np.abs(np.sin(1.5 * tor)) ** .6)[..., None]; v, f = grille(Kn + q @ B, False, True); u = np.stack([tor / math.tau * .30, V_ * rayon], -1).reshape(-1, 2); return (v, f, u[f]), (Kn, d0, B)
