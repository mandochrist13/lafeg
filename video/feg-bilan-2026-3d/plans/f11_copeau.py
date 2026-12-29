"""f11_copeau.py : la forme du long copeau qui sort du rabot et s'enroule (numpy seul). Repère du rabot : x vers l'arrière (le rabot avance vers −x), z vers le haut, bouche en (XB, 0, 0).
Une seule grande boucle, qui s'ouvre à mesure que le bois sort ; le bout du ruban reste dedans, collé à la boucle, puis se détache un peu. La courbure ne fait que croître de la bouche vers le bout : le ruban ne se croise donc jamais, et l'on ne voit entre deux tours ni jour ni trou.
  courbe(L, …)            axe du copeau pour une longueur L déjà rabotée : points (n, 3), du bord de la bouche (s = 0) au bout (s = L), et angle parcouru
  ruban(L, Lmax, n, m)    sommets (n * m, 3) du ruban : chaque rangée est attachée à la matière (rangée 0 = le bout, sorti le premier) ; ce qui n'est pas encore sorti reste caché dans la bouche"""
import numpy as np
XB, LARG = -.0715, .038; TAU = 2 * np.pi
lisse = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
TOURS = ((0., .0), (.05, .012), (.09, .08), (.120, .30), (.147, .63), (.172, .93), (.205, 1.17), (.245, 1.36), (.30, 1.54), (.37, 1.73), (.44, 1.90), (.52, 2.06))      # longueur sortie (m) → nombre de tours du ruban


def _tours(L):
    """interpolation douce (Hermite monotone) de TOURS"""
    X, Y = np.array(TOURS).T; d = np.diff(Y) / np.diff(X); t = np.r_[d[0], 2 * d[1:] * d[:-1] / (d[1:] + d[:-1] + 1e-12), d[-1]]; i = int(np.clip(np.searchsorted(X, L) - 1, 0, len(X) - 2)); h = X[i + 1] - X[i]; u = np.clip((L - X[i]) / h, 0, 1)
    return (1 + 2 * u) * (1 - u) ** 2 * Y[i] + u * (1 - u) ** 2 * h * t[i] + u * u * (3 - 2 * u) * Y[i + 1] + u * u * (u - 1) * h * t[i + 1]


def courbe(L, n=1400, montee=(.066, .112), pente=(83., 57.), derive=.0105, jeu=.0011, fin=2.8, pas=.030, ovale=.055, souffle=0.):
    """pente : il sort de la bouche presque debout, puis longe le fer (degrés) ; montee : il monte presque droit, puis bascule vers l'avant ; jeu : espace entre les deux épaisseurs (m) ; fin, pas : le bout qui se détache ; ovale : la boucle s'affaisse un peu ; souffle : petit balancement (radians)"""
    L = max(L, 1e-4); s = np.linspace(0, L, n); ds = s[1] - s[0]; u = L - s; T = _tours(L) * TAU; w = .05 + .95 * lisse((s - montee[0]) / (montee[1] - montee[0])); bout = 1 + fin * np.exp(-(u / pas) ** 2) * lisse((L - .15) / .10); K = T / max((w * bout).sum() * ds, 1e-6); th = np.r_[0, np.cumsum(w * bout)[:-1] * ds * K]
    for _ in range(5): c = w * bout * (1 + jeu * min(K, 90.) * th / TAU); K = T / max(c.sum() * ds, 1e-6); th = np.r_[0, np.cumsum((c[1:] + c[:-1]) / 2 * ds)] * K
    a = np.radians(pente[1] + (pente[0] - pente[1]) * (1 - lisse((s - .008) / .020))) + th; am = (a[1:] + a[:-1]) / 2; x = np.r_[0, np.cumsum(np.cos(am) * ds)]; z = np.r_[0, np.cumsum(np.sin(am) * ds)]
    k = lisse(z / .075); p = .5; e = x * np.cos(p) + z * np.sin(p); q = -x * np.sin(p) + z * np.cos(p); e, q = e * (1 - ovale * k), q * (1 + ovale * .8 * k); x, z = e * np.cos(p) - q * np.sin(p), e * np.sin(p) + q * np.cos(p)      # la boucle un peu ovale (déformation d'ensemble : les épaisseurs restent l'une dans l'autre)
    x = x - souffle * k * z; y = derive * np.clip(th / TAU - .20, 0, None) + .0016 * np.sin(s * 19 + 1.) * k; return np.stack([XB + x, y, z], 1), s, a


def ruban(L, Lmax, n=700, m=11, larg=LARG, graine=3, **k):
    C, s, a = courbe(L, **k); g = np.random.default_rng(graine); mat = np.linspace(0, Lmax, n); q = L - mat; cache = q < 0; q = np.clip(q, 0, None); P = np.stack([np.interp(q, s, C[:, i]) for i in range(3)], 1); T = np.gradient(C[:, [0, 2]], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([np.interp(q, s, -T[:, 1]), 0 * q, np.interp(q, s, T[:, 0])], 1)
    v = np.linspace(-.5, .5, m); xi = np.linspace(0, Lmax, 260); b = [np.interp(mat, xi, np.convolve(np.pad(g.normal(0, .0030, 260), 6, "edge"), np.ones(13) / 13, "valid") + g.normal(0, .00022, 260)) for _ in range(2)]; w = larg * (.30 + .70 * lisse(mat / .030)); lat = v[None] * w[:, None] + np.where(v < 0, -np.abs(b[0])[:, None], np.abs(b[1])[:, None]) * np.abs(v)[None] * -2      # bords à peine inégaux
    creux = .0007 * np.cos(v * np.pi)[None] * (1 + .4 * np.sin(mat * 73))[:, None] + .00016 * (np.sin(mat[:, None] * 210 + v[None] * 3) + np.sin(mat[:, None] * 137 + 1.7 + v[None] * 2)) * np.abs(v[None]) * 2; V = P[:, None] + np.stack([0 * lat, lat, 0 * lat], -1) + N[:, None] * creux[..., None]
    V[cache] = np.array([XB, 0, -.004]) + np.stack([0 * lat, lat * .9, 0 * lat], -1)[cache]; return V.reshape(-1, 3), mat, v
