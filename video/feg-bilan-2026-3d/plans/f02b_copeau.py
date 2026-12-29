"""f02b_copeau.py : le grand copeau de f02b, en numpy seul (la scène et l'aperçu tools s'en servent).
C'est le copeau que f03_salle reprend (copeau_raccord() de f03_commun.py) : même hélice (mêmes nombres, même hasard), même largeur par rapport à ses tours, même fil du bois en long. Vu ici de très près, il est lissé (plus de gondole en travers ni de bord festonné : c'est elle qui faisait « pâte alimentaire ») et réduit (ECH) à la taille d'un copeau sorti d'un trou de 15 mm."""
import math, numpy as np
TAU = 2 * math.pi
GRAND = dict(graine=9, longueur=.150, large=.0092, r0=.0056, r1=.0122, pas=.0095); ECH, FIN, TILT = .70, .84, .45; NC, MC = 420, 9          # ECH : taille ; FIN : largeur du ruban, un rien plus étroit pour que l'air passe entre les tours


def forme(ech=ECH, graine=9, longueur=.150, large=.0092, r0=.0056, r1=.0122, pas=.0095, gondole=.00022, creux=.00030):
    """→ sommets (NC, MC, 3), ligne du milieu (NC, 3), abscisse (NC), uv (NC x MC, 2) ; axe y ; indice 0 : le petit bout, libre"""
    h = np.random.default_rng(graine); L = longueur * h.uniform(.6, 1.35); q = np.linspace(0, L, NC); r = np.linspace(r0, r1, NC) * (1 + .10 * np.sin(q * h.uniform(60, 120) + h.uniform(0, 6))); th = np.cumsum(np.r_[0, np.diff(q)] / r); ax = pas * th / TAU * h.uniform(.4, 1.6); C = np.stack([r * np.cos(th), ax, r * np.sin(th)], 1)
    w = FIN * large * h.uniform(.7, 1.15) * np.clip(np.minimum(q / .012, (L - q) / .02), .12, 1); v = np.linspace(-.5, .5, MC); g = np.random.default_rng(4); k = np.arange(1, 9); a = g.uniform(0, TAU, (2, 8)); bruit = lambda i: (np.sin(q[:, None] * 95 * k + a[i]) / k ** .7).sum(1) * .006      # bords : à peine irréguliers, chacun à sa façon
    y = w[:, None] * v * np.where(v < 0, (1 + bruit(0))[:, None], (1 + bruit(1))[:, None]); rad = np.stack([np.cos(th), 0 * th, np.sin(th)], 1); d = creux * (1 - 4 * v ** 2) + gondole * np.sin(v * 5 + q[:, None] * 160) + .00005 * np.sin(q[:, None] * 2100 + v * 2)
    V = C[:, None] + np.stack([0 * y, y, 0 * y], -1) + rad[:, None] * d[..., None]; U = np.stack(np.broadcast_arrays(q[:, None], w[:, None] * v), -1); return V * ech, C * ech, q * ech, (U * ech).reshape(-1, 2)


def rot(axe, a):
    x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); c, s = math.cos(a), math.sin(a); k = 1 - c; return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def vers(a, b, t=1.):
    """rotation la plus courte qui mène la direction a vers b, faite à la fraction t"""
    a, b = np.asarray(a, float) / np.linalg.norm(a), np.asarray(b, float) / np.linalg.norm(b); n = np.cross(a, b); s = np.linalg.norm(n); return np.eye(3) if s < 1e-9 else rot(n, t * math.atan2(s, float(a @ b)))


def doux(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)


def courbe(cles, f):
    """Catmull-Rom à pas inégal entre des repères (image, vecteur)"""
    T = [k for k, _ in cles]; P = [np.asarray(p, float) for _, p in cles]
    if f <= T[0]: return P[0]
    if f >= T[-1]: return P[-1]
    i = next(k for k in range(len(T) - 1) if T[k] <= f <= T[k + 1]); h = T[i + 1] - T[i]; t = (f - T[i]) / h; tan = lambda j: (P[j + 1] - P[j - 1]) / (T[j + 1] - T[j - 1]) if 0 < j < len(T) - 1 else (P[1] - P[0]) / (T[1] - T[0]) if j == 0 else (P[-1] - P[-2]) / (T[-1] - T[-2])
    return (2 * t ** 3 - 3 * t * t + 1) * P[i] + (t ** 3 - 2 * t * t + t) * h * tan(i) + (3 * t * t - 2 * t ** 3) * P[i + 1] + (t ** 3 - t * t) * h * tan(i + 1)


class Copeau:
    """cam(f) → (position, matrice 3 x 3 : droite, haut, arrière en colonnes) ; point(f) : profondeur du point net ; champ : largeur du champ à 1 m ; il pousse au bord du trou de f0 à fs, puis saute et sort en haut à droite"""
    def __init__(s, cam, point, champ, f0, fs, attache=(.0082, -.0030, .0012), axe=(58, -20), tangente=5, vol=None, ech=ECH):
        s.cam, s.point, s.champ, s.f0, s.fs = cam, point, champ, f0, fs; s.V, s.C, s.q, s.uv = forme(ech); s.L = s.q[-1]; s.cg = s.C.mean(0); s.att = np.asarray(attache, float); s.axe = rot((0, 0, 1), math.radians(axe[0])) @ rot((1, 0, 0), math.radians(axe[1])); s.tg = math.radians(tangente)
        s.R0, D, _ = s.pousse(fs); s.P0 = s.R0 @ s.cg + D; s.d0 = s.R0 @ np.array([0, -1., 0])                          # d0 : du gros bout vers le petit bout (libre)
        s.vol = vol or [(90, .712, .510), (94, .745, .375), (98, .790, .255), (102, .850, .125), (105, .905, .000), (108, .970, -.170), (118, 1.25, -.90)]; K = [(k, s.monde(k, u, v)) for k, u, v in s.vol]; s.cles = [(fs - 3, s.P0 - (K[0][1] - s.P0) * .9), (fs, s.P0)] + K
    def monde(s, f, u, v, dz=0.): o, M = s.cam(f); D = s.point(f) + dz; W = s.champ * D; return o + M @ np.array([(u - .5) * W, -(v - .5) * W * 201 / 480, -D])
    def pousse(s, f):
        l = s.L * max(.02, doux((f - s.f0) / (s.fs - s.f0))); i = float(np.interp(l, s.q, np.arange(NC))); a = int(min(NC - 2, i)); C = s.C[a] + (s.C[a + 1] - s.C[a]) * (i - a); t = s.C[a + 1] - s.C[a]; R = s.axe @ rot((0, 1, 0), math.atan2(t[2], t[0]) - s.tg); return R, s.att - R @ C, i
    def saute(s, f):
        """centre et rotation : l'axe se couche dans le plan de l'image et se redresse vers le haut à droite, le ruban tourne sur lui-même comme une vis qui avance"""
        t = f - s.fs; o, M = s.cam(f); al = math.radians(24 + 30 * doux(t / 19.)); d = M @ np.array([math.cos(al), math.sin(al), TILT]); A = vers(s.d0, d, max(0., 1 - math.exp(-t / 5.5))); return courbe(s.cles, f), A @ s.R0 @ rot((0, 1, 0), .24 * t + .9 * (1 - math.exp(-t / 3.5)))
    def __call__(s, f):
        if f < s.f0: return np.tile([[0., 0., -9.]], (NC * MC, 1))
        if f <= s.fs: R, D, i = s.pousse(f); V = s.V @ R.T + D; a = int(min(NC - 1, math.ceil(i))); V[a:] = V[a][None]; return V.reshape(-1, 3)
        p, R = s.saute(f); t = (f - s.fs) / 24.; e = 1 + .10 * math.exp(-5 * t) * math.sin(t * 34); W = (s.V - s.cg) * (1, e, 1); return (W @ R.T + p).reshape(-1, 3)              # en se détachant il se détend un peu, comme un ressort
