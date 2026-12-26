"""Foulard noué et petites boucles d'oreilles de l'épargnante (création originale), dans le repère de la tête au repos (visage vers -Y)."""
import numpy as np, math


def crane(V):
    """rayon du crâne dans une direction, depuis le centre c : enveloppe lissée des sommets de la tête"""
    top = V[:, 2].max(); T = V[V[:, 2] > top - .155]; T = T[np.abs(T[:, 0]) < .078]; c = np.array([0, (T[:, 1].min() + T[:, 1].max()) / 2 + .004, top - .100]); D = T - c; R = np.linalg.norm(D, axis=1); U = D / R[:, None]
    def f(d):
        d = d / np.linalg.norm(d, axis=-1, keepdims=True); w = np.exp((d @ U.T - 1) * 90.); return (w * R).sum(-1) / w.sum(-1)
    return c, f


def grille(P, ferme_u=True, ferme_v=True):
    m, n = P.shape[:2]; F = []; i, j = np.meshgrid(np.arange(m if ferme_u else m - 1), np.arange(n if ferme_v else n - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    return P.reshape(-1, 3), np.stack([i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j], 1)


def foulard(V, graine=3):
    c, R = crane(V); g = np.random.default_rng(graine); M = []; UV = []
    rx = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); ry = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    # calotte : le volume des cheveux relevés, plus haut et vers l'arrière, avec des plis qui tournent
    m, n = 60, 160; v = np.linspace(.02, 1.95, m); u = np.arange(n) / n * math.tau; U_, V_ = np.meshgrid(u, v); d = np.stack([np.sin(V_) * np.sin(U_), np.sin(V_) * np.cos(U_), np.cos(V_)], -1); e = np.array([0, .42, .90]); k = np.clip(d @ (e / np.linalg.norm(e)), 0, 1) ** 2.2
    pli = np.abs(np.sin(9 * (U_ + .9 * V_) + 1.3 * np.sin(2 * U_ + 1))) ** .7 * np.sin(np.clip(V_ / 1.3, 0, 1) * math.pi) ** .5; r = R(d) + .012 + .042 * k + .0055 * pli; P = c + d * r[..., None]; M.append(grille(P, False, True)); UV.append(np.stack([U_ * .10, V_ * .10], -1).reshape(-1, 2))
    # bandes croisées
    for q, (tx, tyy, dec, h, ep, base, np_) in enumerate(((.42, .00, -.006, .034, .010, .008, 3.0), (.38, .20, .008, .031, .011, .015, 2.5), (.38, -.20, .010, .030, .011, .019, 2.5), (.20, .10, .034, .028, .012, .024, 2.0), (.16, -.12, .042, .024, .011, .028, 2.0))):
        A = ry(tyy) @ rx(-tx); nn = A @ np.array([0, 0, 1.]); m, n = 220, 30; u = np.arange(m) / m * math.tau; w = np.arange(n) / n * math.tau; dd = np.stack([np.sin(u), np.cos(u), np.zeros(m)], -1) @ A.T; dd = dd + nn * dec / .09; dd /= np.linalg.norm(dd, axis=1, keepdims=True)
        rr = R(dd) + base; pos = c + dd * rr[:, None]; s = np.cos(w); ph = g.uniform(0, 6); larg = h * (1 + .10 * np.sin(2 * u + ph) + .05 * np.sin(5 * u + 2 * ph)); pli = np.abs(np.sin(math.pi * (np_ * s[None] + .35 * np.sin(1.5 * u + ph)[:, None] + .12 * np.sin(7 * u)[:, None]))) ** .8
        P = pos[:, None] + nn * (larg[:, None] * s[None])[..., None] + dd[:, None] * ((ep * np.abs(np.sin(w)) ** .7 * np.sign(np.sin(w)))[None] + .0042 * pli * (np.sin(w) > 0)[None] - .20 * (larg[:, None] * s[None]) ** 2 / .1)[..., None]
        M.append(grille(P)); UV.append(np.stack(np.broadcast_arrays((u * .10)[:, None], (h * s)[None] + q * .13), -1).reshape(-1, 2))
    # nœud sur la nuque : un cœur, deux coques, deux pans courts
    d0 = np.array([0, .93, -.30]); d0 /= np.linalg.norm(d0); K = c + d0 * (R(d0[None])[0] + .030); hz, lat = np.array([0, 0, 1.]), np.array([1., 0, 0])
    m, n = 18, 28; vv = np.linspace(0, math.pi, m); U_, V_ = np.meshgrid(np.arange(n) / n * math.tau, vv); q = np.stack([.019 * np.sin(V_) * np.cos(U_), .015 * np.sin(V_) * np.sin(U_), .024 * np.cos(V_)], -1) * (1 + .10 * np.abs(np.sin(4 * U_ + V_)))[..., None]; M.append(grille(K + q, False, True)); UV.append(np.stack([U_ * .02, V_ * .02], -1).reshape(-1, 2))
    for sg, L, inc in ((1, .125, .30), (-1, .150, .16)):
        m, n = 40, 24; s = np.linspace(0, 1, m); ch = K + lat * (sg * (.012 + .040 * s ** .8 + inc * .05 * s))[:, None] + hz * (-L * s ** 1.15 - .004)[:, None] + np.array([0, 1., 0]) * (.010 + .016 * np.sin(s * 2.4) - .012 * s)[:, None]; w = np.arange(n) / n * math.tau
        larg = .010 + .030 * s ** .7; ep = .0042 * (1 + 0 * s); pl = .006 * np.sin(3 * math.pi * np.cos(w)[None] + sg + 2 * s[:, None]) * s[:, None] ** .5; ld = lat * .92 + hz * sg * .25; ld /= np.linalg.norm(ld); P = ch[:, None] + ld * (larg[:, None] * np.cos(w)[None])[..., None] + np.array([0, 1., 0]) * (ep[:, None] * np.sin(w)[None] + pl)[..., None]
        M.append(grille(P, False, True)); UV.append(np.stack(np.broadcast_arrays((s * L)[:, None], larg[:, None] * np.cos(w)[None]), -1).reshape(-1, 2))
        # coque
        a = np.linspace(-.15, 1.15, m) * math.pi; ch = K + lat * (sg * (.012 + .030 * np.sin(a)))[:, None] + hz * (.016 * np.cos(a) + .004)[:, None] + np.array([0, 1., 0]) * (.004 + .012 * np.sin(a))[:, None]; P = ch[:, None] + np.array([0, .8, .6]) * (.0165 * np.cos(w)[None] * (.6 + .4 * np.sin(np.clip(a, 0, math.pi)))[:, None])[..., None] + lat * (sg * .0045 * np.sin(w)[None] + .0022 * np.sin(5 * np.cos(w))[None])[..., None] * np.ones((m, 1, 1))
        M.append(grille(P, False, True)); UV.append(np.stack(np.broadcast_arrays((a * .03)[:, None], .017 * np.cos(w)[None]), -1).reshape(-1, 2))
    Vs, Fs, k0 = [], [], 0
    for v_, f_ in M: Vs.append(v_); Fs.append(f_ + k0); k0 += len(v_)
    return np.concatenate(Vs), np.concatenate(Fs), np.concatenate(UV)
