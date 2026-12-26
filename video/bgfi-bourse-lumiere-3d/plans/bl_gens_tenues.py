"""Les tenues des personnages : quelles pièces, quelles matières. Appelé par bl_gens_fab.py (F = la fabrique, p = le corps posé)."""
import numpy as np, math
import bl_gens_coiffes as co
lisse = co.lisse


def attributs(p, A):
    """coutures : dem = emmanchure (distance signée), bo = distance au bord, emp = empiècement du dos"""
    z = A["rep"][:, 2]; patch = A["zo"] < .5; av = A["rep"][:, 1] < -.02; emp = np.where(patch, z - (1.338 + .035 * av) * p.k, -1.); return dict(dem=A["dem"], bo=A["bo"], emp=emp, enc=A["enc"])


def cou_axe(p): a = p.Bf["neck03"] - p.Bf["neck01"]; return a / np.linalg.norm(a)


def souliers(F, p, cuir, bas):
    V, f, uv = p.shoes; zc = V[f][..., 2].mean(1); h = zc < p.sol + .080; F.piece(p, "souliers", V, f[h], uv[h], cuir, 1); F.piece(p, "chaussettes", V, f[~h], uv[~h], bas, 1)


def semelles(F, p, matiere, ep=.013, marge=.004, zmax=.045, brides=None):
    """semelle sous chaque pied nu, au contour du pied ; brides : matière des lanières (sandale) ou None"""
    V = p.Vf; z = V[:, 2]; Vs, Fs, k = [], [], 0; n = 72
    for s in (1, -1):
        P = V[(z < zmax) & (V[:, 0] * s > 0) & (p.bras < .1)][:, :2]; c = P.mean(0); a = np.linspace(0, math.tau, n, endpoint=False); S = np.stack([np.cos(a), np.sin(a)], 1); sup = ((P - c) @ S.T).max(0) + marge; r = np.array([(sup / np.maximum(S @ S[i], .05))[S @ S[i] > .3].min() for i in range(n)]); C = c + S * r[:, None]; prof = [(-.0030, .0015), (-.0006, .0010), (0, -.0010), (0, -ep + .002), (-.0010, -ep), (-.0040, -ep)]; L = [np.c_[C + S * d, np.full(n, h)] for d, h in prof]; Q = np.concatenate(L + [np.r_[c, .0015][None], np.r_[c, -ep][None]]); j = np.arange(n); m = len(prof)
        for i in range(m - 1): Fs.append(k + np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], 1))
        Fs.append(k + np.stack([np.full(n, m * n), (j + 1) % n, j, j], 1)); Fs.append(k + np.stack([np.full(n, m * n + 1), (m - 1) * n + j, (m - 1) * n + (j + 1) % n, (m - 1) * n + (j + 1) % n], 1)); Vs.append(Q); k += len(Q)
    F.piece(p, "semelles", np.concatenate(Vs), np.concatenate(Fs), None, matiere, 0); p.sol = min(p.sol, -ep)


def tete_cou(p, r=.125, bas=1.36):
    """la tête entière et le haut du cou (ce qui dépasse d'une encolure)"""
    x, y, z = p.V0.T / p.k; return (z > bas) & (p.bras < .5) & ((np.hypot(x, y) < r) | (z > 1.47))


def bras_nus(p, t): return (p.bras > .35) & (p.t > t)


def mollets(p, haut): return (p.V0[:, 2] < haut * p.k) & (p.bras < .3)


def habiller(F, p, nom, c):
    globals()["tenue_" + nom](F, p, nom, c)


# ------------------------------------------------------------------ l'homme à la chemise
def tenue_homme_chemise(F, p, nom, c):
    k = p.k; pt = F.pantalon(p, dict(ceinture=1.035, tour=.46, genou=.50, bas=.022, ampleur=1.055, raide=1.1)); p.pant = (pt["v"], pt["f"]); F.piece(p, "pantalon", pt["v"], pt["f"], F.uv_pantalon(p, pt), "toile_sombre", 1, .0016, bo=pt["bo"])
    A = F.haut(p, dict(nom="chemise", manche=.84, bout=.076, aise=.017, aise_bras=.018, bas=.812, tour=1.17, ouvert=.45, encolure=(.071, .068, -.021), raide=.6, aise_corps=.020, plis=(.012, 7))); U = F.uv_haut(p, A); F.piece(p, "chemise", A["v"], A["f"], U, "chemise", 1, .0013, **attributs(p, A)); p.haut = A
    v, f, u, bo = co.col_chemise(A["v"], A["f"], None, cou_axe(p)); F.piece(p, "col", v, f, u, "chemise_col", 1, .0016, bo=bo)
    souliers(F, p, "cuir_noir", "toile_noire"); F.corps_visible(p, tete_cou(p) | bras_nus(p, .62 * p.L1)); F.lampe_main(p, "L"); F.ecrire(p, nom)


# ------------------------------------------------------------------ petites pièces
def boite(p, F, nom, taille, R, c, matiere, biseau=.004):
    """bloc aux arêtes adoucies ; R : axes (3, 3) en lignes, c : centre"""
    x, y, z = (np.asarray(taille) / 2); b = biseau; P = []; n = 24; a = (np.arange(n) + .5) / n * math.tau; ca, sa = np.cos(a), np.sin(a); s = lambda q: np.sign(q)
    for zz, r in ((-z, b * 1.0), (-z + b * .3, b * .3), (-z + b, 0), (z - b, 0), (z - b * .3, b * .3), (z, b)): P.append(np.c_[s(ca) * (x - b * 2) + ca * (b * 2 - r), s(sa) * (y - b * 2) + sa * (b * 2 - r), np.full(n, zz)])
    P = np.array(P); v, f = co.grille(P, False, True); j = np.arange(n); k = (len(P) - 1) * n; v = np.r_[v, [[0, 0, -z], [0, 0, z]]]; f = np.r_[f, np.stack([np.full(n, len(v) - 2), (j + 1) % n, j, j], 1), np.stack([np.full(n, len(v) - 1), k + j, k + (j + 1) % n, k + (j + 1) % n], 1)]; F.piece(p, nom, v @ np.asarray(R) + c, f, np.stack([v[f][..., 0], v[f][..., 2]], -1), matiere, 0)


def chaussures_femme(F, p, matiere, sem, ouvert=.085, talon=.028, haut=.052):
    """escarpins bas : tirés du pied (dessus du pied découvert), semelle et petit talon"""
    V = p.Vf; no = F.norm(V, p.F); pied = (F.groupe(p, "foot*", "toe*") > .5); Vs, Fs, k = [], [], 0
    for s in (1, -1):
        q = pied & (V[:, 0] * s > 0); an = p.Bf["foot." + ("L" if s > 0 else "R")]; or_ = p.Bf["toe3-1." + ("L" if s > 0 else "R")] - an; or_[2] = 0; or_ /= np.linalg.norm(or_); t = (V - an) @ or_; w = np.abs((V - an) @ np.array([-or_[1], or_[0], 0])); tmax = t[q].max(); lim = np.interp(t, [-.07, -.02, .03, tmax - .075, tmax - .05, tmax], [haut, haut - .006, .030, .024, .060, .060]); lim = lim + .012 * (w > .024) * (t > .02) * (t < tmax - .05); g = q & (V[:, 2] < lim); f = p.F[g[p.F].all(1)]; idx, inv = np.unique(f, return_inverse=True); P = V[idx] + no[idx] * .0028; P = F.adoucir(P, inv.reshape(-1, 4), 3, .4); Vs.append(P); Fs.append(inv.reshape(-1, 4) + k); k += len(P)
    F.piece(p, "souliers", np.concatenate(Vs), np.concatenate(Fs), None, matiere, 1, .0016); semelles(F, p, sem, .012, .003, .040)


def ceinture(F, p, zs, nuages, matiere, ep=.0022, nom="ceinture"):
    """bande de tissu autour de la taille, posée sur tout ce qu'elle recouvre ; zs : bas et haut"""
    V = np.concatenate(nuages); n = 160; a = np.arange(n) / n * math.tau; S = np.stack([np.cos(a), np.sin(a)], 1); z = np.linspace(zs[0], zs[1], 9); q = V[(V[:, 2] > zs[0] - .012) & (V[:, 2] < zs[1] + .012) & (np.abs(V[:, 0]) < .24)]; c = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2]); R = []
    for h in z: w = q[np.abs(q[:, 2] - h) < .012][:, :2] - c; an = np.arctan2(w[:, 1], w[:, 0]); r = np.hypot(*w.T); R.append(np.array([r[np.abs((an - t + math.pi) % math.tau - math.pi) < .07].max(initial=0) for t in a]))
    R = np.array(R); R = np.maximum(R, R.max(0) * .985)
    for _ in range(5): R = np.maximum(R, .5 * R + .25 * (np.roll(R, 1, 1) + np.roll(R, -1, 1)))
    prof = [(0, -.004), (.02, ep * .6), (.08, ep)] + [(t, ep) for t in (.25, .5, .75)] + [(.92, ep), (.98, ep * .6), (1, -.004)]; P = np.stack([np.concatenate([c + S * (np.array([np.interp(t, np.linspace(0, 1, 9), R[:, i]) for i in range(n)]) + d)[:, None], np.full((n, 1), zs[0] + (zs[1] - zs[0]) * t)], 1) for t, d in prof]); v, f = co.grille(P, False, True); u = np.stack(np.broadcast_arrays((a * .155)[None], (np.array([t for t, _ in prof]) * (zs[1] - zs[0]))[:, None]), -1).reshape(-1, 2); F.piece(p, nom, v, f, u[f], matiere, 1)


def anneau_or(F, p, r=.0095, e=.0010):
    """petites boucles d'oreilles"""
    V0 = p.V0; top = V0[:, 2].max(); M = []; UV = []
    for s in (1, -1):
        q = V0[(V0[:, 0] * s > .062 * p.k) & (V0[:, 2] > top - .175 * p.k) & (V0[:, 2] < top - .085 * p.k)]
        if not len(q): continue
        b = q[q[:, 2].argmin()] + np.array([.001 * s, 0, -r + .001]); a = np.arange(40) / 40 * math.tau; w = np.arange(8) / 8 * math.tau; P = b + np.stack([(r + e * np.cos(w)[None]) * np.cos(a)[:, None] * .35, (r + e * np.cos(w)[None]) * np.cos(a)[:, None] * .94, (r + e * np.cos(w)[None]) * np.sin(a)[:, None]], -1) + np.array([1., 0, 0]) * (e * np.sin(w))[None, :, None]; M.append(co.grille(P)); UV.append(np.zeros((40 * 8, 2)))
    v, f, u = co.joindre(M, UV); F.piece(p, "boucles", F.a_la_tete(p, v), f, None, "or", 0)


def arbre_de(V, F_):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(q) for q in np.asarray(V).tolist()], [tuple(dict.fromkeys(f)) for f in np.asarray(F_).tolist()])


def sur(T, P, d, loin=.2):
    """ramène les points P à d mètres au-dessus de la surface T → points, normales"""
    from mathutils import Vector
    Q, N = [], []
    for q in np.asarray(P).tolist():
        c, n, _, _ = T.find_nearest(q, loin)
        if c is None: Q.append(q); N.append((0, 0, 1)); continue
        if (Vector(q) - c).dot(n) < 0 and (Vector(q) - c).length > .05: n = -n
        Q.append(tuple(c + n * d)); N.append(tuple(n))
    return np.array(Q), np.array(N)


def sangle(P, N, larg, ep=.0035, uv0=0.):
    """bande plate le long de P (n, 3), couchée sur la surface de normales N"""
    P, N = np.asarray(P), np.asarray(N); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); B = np.cross(T, N); B /= np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-9); L = np.broadcast_to(np.asarray(larg, float), (len(P),)); prof = [(-.5, 0), (-.5, ep * .8), (-.44, ep), (.44, ep), (.5, ep * .8), (.5, 0)]; Q = np.stack([P + B * (L * a)[:, None] + N * b for a, b in prof], 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.stack(np.broadcast_arrays(np.array([-.5, -.5, -.44, .44, .5, .5])[None] * .05 + uv0, d[:, None]), -1).reshape(-1, 2); v, f = co.grille(Q, False, True); return (v, f), u


def ligne_lisse(P, n):
    """courbe de Catmull-Rom par les points P, n points"""
    P = np.asarray(P, float); m = len(P) - 1; t = np.linspace(0, m, n); i = np.minimum(t.astype(int), m - 1); f = (t - i)[:, None]; g = lambda j: P[np.clip(j, 0, m)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


# ------------------------------------------------------------------ le jeune : tee-shirt, jean, sac à dos
def sac_a_dos(F, p, A):
    """sac à dos simple : corps bombé, poche, fermeture, poignée, deux bretelles couchées sur le tee-shirt"""
    k = p.k; V = A["v"]; T = arbre_de(V, A["f"]); mil = p.Bf["spine03"][0]; dos = V[(np.abs(V[:, 0] - mil) < .09) & (V[:, 2] > 1.06 * k) & (V[:, 2] < 1.36 * k)][:, 1].max(); zc, h = 1.185 * k, .43; L, P_ = .285, .150; M, UV = [], []
    def bombe(cx, y0, cz, l, h_, e, n=2.9, m=46, nn=88, plat=.10):
        th = np.arange(nn) / nn * math.tau; ph = np.linspace(-math.pi / 2, math.pi / 2, m); se = lambda q, w: np.sign(q) * np.abs(q) ** (2 / w); Y = se(np.sin(ph), 3.0); C_ = se(np.cos(ph), 3.0); S = np.stack(np.broadcast_arrays(cx + l / 2 * C_[:, None] * se(np.cos(th), n)[None], 0., cz + h_ / 2 * C_[:, None] * se(np.sin(th), n)[None]), -1).copy(); q = Y[:, None] * np.ones(nn)[None]; S[..., 1] = y0 + e * (np.where(q < 0, plat * q, q)) + e * plat + .010 * np.sin(4 * th)[None] * C_[:, None] * (q > .2) * .25; return S
    S = bombe(mil, dos + .002, zc, L, h, P_ * .86); S[..., 1] += .012 * np.clip((zc - S[..., 2]) / (h / 2), -1, 1) * (S[..., 1] > dos + .03); v, f = co.grille(S, False, True); u = np.stack([v[:, 0], v[:, 2]], -1); M.append((v, f)); UV.append(u); F.piece(p, "sac", v, f, u[f], "sac", 1)
    S2 = bombe(mil, dos + P_ * .80, zc - .075, L * .80, h * .50, .040, 3.2, 30, 72, .25); v, f = co.grille(S2, False, True); F.piece(p, "sac_poche", v, f, np.stack([v[:, 0], v[:, 2]], -1)[f], "sac", 1)
    M, UV = [], []; th = np.linspace(-.12, math.pi + .12, 60); se = lambda q, w: np.sign(q) * np.abs(q) ** (2 / w); Z = np.stack([mil + (L / 2 + .0015) * se(np.cos(th), 2.9) * .985, np.full(60, dos + P_ * .50), zc + (h / 2 + .0015) * se(np.sin(th), 2.9) * .985], 1); M.append(co.tube(Z, np.full(60, .0042), 8)); UV.append(np.zeros((480, 2))); x_ = np.linspace(-L * .30, L * .30, 24); Tp = arbre_de(v, f); Xp, _n = sur(Tp, np.c_[mil + x_, np.full(24, dos + P_ * .80 + .080), np.full(24, zc + .008)], .0008, .3); Xp[:, 2] = zc + .008 - .012 * (x_ / (L * .30)) ** 4; M.append(co.tube(Xp, np.full(24, .0030), 8)); UV.append(np.zeros((192, 2))); v, f, u = co.joindre(M, UV); F.piece(p, "sac_zip", v, f, None, "zip", 0)
    M, UV = [], []; t = np.linspace(0, math.pi, 22); H = np.c_[mil + .038 * np.cos(t), np.full(22, dos + .030), zc + h / 2 - .008 + .034 * np.sin(t)]; q, u = sangle(H, np.c_[np.cos(t), 0 * t, np.sin(t)], .020); M.append(q); UV.append(u)
    for s in (1, -1):
        ep = p.Bf["upperarm01." + ("L" if s > 0 else "R")]; Q = np.array([(mil + s * .062, dos + .020, zc + h / 2 - .035), (mil + s * .070, dos - .012, zc + h / 2 + .030), (mil + s * .083, ep[1] + .020, ep[2] + .10), (mil + s * .092, ep[1] - .060, ep[2] + .06), (mil + s * .104, ep[1] - .110, ep[2] - .04), (mil + s * .124, ep[1] - .105, ep[2] - .16), (mil + s * .160, ep[1] - .050, ep[2] - .25), (mil + s * .165, ep[1] + .020, ep[2] - .30), (mil + s * .112, dos + .022, zc - h / 2 + .078)]); C = ligne_lisse(Q, 90); X, N = sur(T, C, .0035); w = np.linspace(0, 1, 90); w = lisse(w, 0, .10) * (1 - lisse(w, .93, 1.)); X = X * w[:, None] + C * (1 - w[:, None])
        for _ in range(6): X[1:-1] = .5 * X[1:-1] + .25 * (X[2:] + X[:-2]); N[1:-1] = .5 * N[1:-1] + .25 * (N[2:] + N[:-2])
        N /= np.linalg.norm(N, axis=1, keepdims=True); q, u = sangle(X, N, np.interp(np.linspace(0, 1, 90), [0, .50, .62, 1], [.058, .056, .026, .026]), .0062); M.append(q); UV.append(u)
    v, f, u = co.joindre(M, UV); F.piece(p, "sac_sangles", v, f, u, "sangle", 0)


def tenue_jeune(F, p, nom, c):
    pt = F.pantalon(p, dict(ceinture=1.03, tour=.43, genou=.455, bas=.020, ampleur=1.075, raide=2.2, aise=.009)); p.pant = (pt["v"], pt["f"]); F.piece(p, "pantalon", pt["v"], pt["f"], F.uv_pantalon(p, pt), "jean", 1, .0018, bo=pt["bo"]); A = F.haut(p, dict(nom="teeshirt", manche=.66, bout=.074, aise=.012, aise_bras=.014, bas=.835, tour=1.08, ouvert=.5, encolure=(.075, .072, -.021), raide=.35, aise_corps=.016, plis=(.010, 6))); F.piece(p, "teeshirt", A["v"], A["f"], F.uv_haut(p, A), "maille", 1, .0012, **attributs(p, A)); v, f, u = co.col_rond(A["v"], A["f"], cou_axe(p), .016); F.piece(p, "encolure", v, f, u, "maille_col", 1, .0014)
    sac_a_dos(F, p, A); souliers(F, p, "basket", "chaussette_claire"); F.corps_visible(p, tete_cou(p) | bras_nus(p, .44 * p.L1)); F.lampe_main(p, "R"); F.ecrire(p, nom)


# ------------------------------------------------------------------ l'ancien : grand boubou, pantalon du même tissu, toque
def tenue_ancien(F, p, nom, c):
    pt = F.pantalon(p, dict(ceinture=1.03, tour=.50, genou=.53, bas=.045, ampleur=1.02, raide=1.4, NF=36)); p.pant = (pt["v"], pt["f"]); q = pt["v"][pt["f"]][..., 2].mean(1) < .62 * p.k; F.piece(p, "pantalon", pt["v"], pt["f"][q], F.uv_pantalon(p, pt)[q], "bazin", 1, .0016, bo=pt["bo"])
    A = F.haut(p, dict(nom="boubou", manche=1.90, souche=.46, bout=.165, aise=.020, aise_bras=.045, aise_aisselle=.030, bas=.205, tour=2.45, ouvert=1.0, ovale=.16, pente=.009, encolure=(.078, .074, -.018), raide=.55, tension=18, masse=.32, aise_corps=.030, plis=(.020, 9), vague=.05, NF=96, air=1.6, pas=.0145)); F.piece(p, "boubou", A["v"], A["f"], F.uv_haut(p, A), "bazin", 1, .0018, **attributs(p, A)); v, f, u = co.col_rond(A["v"], A["f"], cou_axe(p), .013, .0014, .5); F.piece(p, "encolure", v, f, u, "bazin_bord", 1, .0014)
    v, f, u = co.toque(p.V0); F.piece(p, "toque", F.a_la_tete(p, v), f, u, "toque", 0); semelles(F, p, "cuir_brun", .014); sandales(F, p, "cuir_brun"); F.corps_visible(p, tete_cou(p) | bras_nus(p, .9 * p.L1) | mollets(p, .34)); F.lampe_main(p, "R"); F.ecrire(p, nom)


def sandales(F, p, matiere):
    """deux brides larges croisées sur le cou-de-pied et une bride derrière le talon"""
    M, UV = [], []; T = arbre_de(p.Vf, p.F); V = p.Vf
    for s in (1, -1):
        cote = "L" if s > 0 else "R"; an, to = p.Bf["foot." + cote], p.Bf["toe3-1." + cote]; d = to - an; d[2] = 0; L = np.linalg.norm(d); d /= L; l = np.array([-d[1], d[0], 0]); q = V[(V[:, 0] * s > 0) & (V[:, 2] < .07) & (p.bras < .1)]; t = (q - an) @ d; w = (q - an) @ l
        for t0, t1, lar in ((.62 * L, .95 * L, .020), (.95 * L, .62 * L, .020)):
            a = np.linspace(-.05, math.pi + .05, 40); tt = t0 + (t1 - t0) * a / math.pi; ce = np.interp(tt, [0, L], [np.median(w), np.median(w)]); C = an[None] * [1, 1, 0] + d * tt[:, None] + l * (ce + .058 * np.cos(a))[:, None] + np.array([0, 0, 1.]) * (.004 + .085 * np.maximum(np.sin(a), 0))[:, None]; X, N = sur(T, C, .0016)
            for _ in range(4): X[1:-1] = .5 * X[1:-1] + .25 * (X[2:] + X[:-2])
            q_, u = sangle(X, N, lar, .0026); M.append(q_); UV.append(u)
    v, f, u = co.joindre(M, UV); F.piece(p, "brides", v, f, u, matiere, 0)


# ------------------------------------------------------------------ la maman : robe ample à empiècement, foulard d'une autre couleur
def tenue_maman(F, p, nom, c):
    A = F.haut(p, dict(nom="robe", manche=1.22, souche=.44, bout=.118, aise=.018, aise_bras=.030, aise_aisselle=.022, bas=.075, tour=3.05, ouvert=.90, ovale=.10, pente=.016, double=1, encolure=(.086, .080, -.016), raide=.85, tension=20, masse=.34, aise_corps=.040, plis=(.034, 13), vague=.06, NF=92, air=1.5, zc=1.235)); F.piece(p, "robe", A["v"], A["f"], F.uv_haut(p, A, True), "pagne_vert", 1, .0017, **attributs(p, A)); v, f, u = co.col_rond(A["v"], A["f"], cou_axe(p), .012, .0014, .6); F.piece(p, "encolure", v, f, u, "pagne_vert_bord", 1, .0014)
    v, f, u = co.foulard_noue(p.V0, 5, .026, .8, noeud="chignon"); F.piece(p, "foulard", F.a_la_tete(p, v), f, u, "foulard_ocre", 0); anneau_or(F, p); semelles(F, p, "cuir_brun"); sandales(F, p, "cuir_brun"); F.corps_visible(p, tete_cou(p, .14, 1.33) | bras_nus(p, .92 * p.L1) | mollets(p, .20)); F.lampe_main(p, "L"); F.ecrire(p, nom)


# ------------------------------------------------------------------ l'étudiante : chemisier, jupe aux genoux, longues tresses
def tenue_etudiante(F, p, nom, c):
    j = F.jupe(p, dict(ceinture=1.055, bas=.475, tour=1.16, plis=(.016, 7), raide=1.1, recul=.004)); p.pant = (j["v"], j["f"]); F.piece(p, "jupe", j["v"], j["f"], F.uv_haut_jupe(p, j), "pagne_bleu", 1, .0016, bo=j["bo"]); A = F.haut(p, dict(nom="chemisier", manche=.60, bout=.064, aise=.012, aise_bras=.012, bas=.850, tour=1.09, ouvert=.6, taille=.42, encolure=(.068, .064, -.022), dos=.034, raide=.60, aise_corps=.014, plis=(.006, 5))); F.piece(p, "chemisier", A["v"], A["f"], F.uv_haut(p, A), "chemisier", 1, .0011, **attributs(p, A)); zc_ = j["v"][:, 2].max(); ceinture(F, p, (zc_ - .034, zc_ + .004), [A["v"], j["v"]], "pagne_bleu"); v, f, u, bo = co.col_chemise(A["v"], A["f"], None, cou_axe(p), .018, .034, .55, .022); F.piece(p, "col", v, f, u, "chemisier_col", 1, .0014, bo=bo); T = arbre_de(A["v"], A["f"]); p.tete = lambda X: F.a_la_tete(p, X)
    T = arbre_de(np.concatenate([A["v"], v]), np.concatenate([np.asarray(A["f"]), np.asarray(f) + len(A["v"])]))
    def dehors(Z, d):
        Z = np.array(Z, float); m = np.full(len(Z), -9.)
        for i, q in enumerate(Z.tolist()):
            c_, *_r = T.ray_cast((q[0], q[1] + .30, q[2]), (0, -1, 0), .60)
            if c_ is not None: m[i] = c_[1] + d
        m = np.array([m[max(0, i - 2):i + 3].max() for i in range(len(m))]); Z[:, 1] = np.maximum(Z[:, 1], m)
        for _ in range(4): Z[1:-1] = .5 * Z[1:-1] + .25 * (Z[2:] + Z[:-2]); Z[:, 1] = np.maximum(Z[:, 1], m)
        return Z
    (v, f, u), Kw, ax_ = co.tresses_collees(p, dehors=dehors); F.piece(p, "tresses", v, f, u, "tresses", 0); v, f, u = co.lien(Kw + ax_ * .012, ax_ + np.array([0, 0, .15])); F.piece(p, "lien", v, f, u, "pagne_bleu", 1); anneau_or(F, p, .0065); chaussures_femme(F, p, "cuir_brun", "cuir_noir"); F.corps_visible(p, tete_cou(p) | bras_nus(p, .42 * p.L1) | mollets(p, .56)); F.lampe_main(p, "L"); F.ecrire(p, nom)


# ------------------------------------------------------------------ la marchande : camisole et pagne noué du même tissu, foulard, panier au bras
def tenue_marchande(F, p, nom, c):
    j = F.jupe(p, dict(ceinture=1.05, bas=.085, tour=1.34, plis=(.014, 7), raide=1.3, recul=.012, NF=56)); v0 = j["v0"]; an = np.arctan2(v0[:, 0] - v0[:, 0].mean(), v0[:, 1] - v0[:, 1].mean()); N = F.norm(j["v"], j["f"]); pan = lisse(an, .55, .64) * (1 - lisse(an, 1.9, 2.6)); j["v"] = j["v"] + N * (.0042 * pan)[:, None]; p.pant = (j["v"], j["f"]); F.piece(p, "pagne", j["v"], j["f"], F.uv_haut_jupe(p, j), "pagne_violet", 1, .0016, bo=j["bo"])
    A = F.haut(p, dict(nom="camisole", manche=.86, bout=.094, aise=.013, aise_bras=.024, bas=.865, tour=1.18, ouvert=.55, taille=.50, encolure=(.088, .080, -.014), dos=.075, raide=.50, aise_corps=.016, plis=(.020, 9), vague=.06)); F.piece(p, "camisole", A["v"], A["f"], F.uv_haut(p, A), "pagne_violet", 1, .0014, **attributs(p, A)); v, f, u = co.col_rond(A["v"], A["f"], cou_axe(p), .011, .0014, .6); F.piece(p, "encolure", v, f, u, "pagne_violet_bord", 1, .0014)
    v, f, u = co.foulard_noue(p.V0, 9, .036, .45, ((.34, .10, -.004, .034, .010, .009, 3.0), (.30, -.18, .012, .030, .011, .015, 2.4), (.18, .06, .034, .024, .011, .021, 2.0)), "nuque", (.095, .080), 9); F.piece(p, "foulard", F.a_la_tete(p, v), f, u, "pagne_violet", 0); anneau_or(F, p, .0115); semelles(F, p, "cuir_brun"); sandales(F, p, "cuir_brun"); panier(F, p, "L"); F.corps_visible(p, tete_cou(p, .14, 1.33) | bras_nus(p, .60 * p.L1) | mollets(p, .20)); F.lampe_main(p, "R"); F.ecrire(p, nom)


def panier(F, p, cote):
    """panier ovale tressé, à grande anse, pendu au milieu de l'avant-bras"""
    a, b = p.Bf["lowerarm01." + cote], p.Bf["wrist." + cote]; c = a * .52 + b * .48; av = b - a; av[2] = 0; av /= np.linalg.norm(av); la = np.array([-av[1], av[0], 0]); M, UV = [], []; h, A1, B1, A0, B0 = .150, .165, .115, .125, .085; anse = .250; z0 = c[2] + .040 - anse - .0 ; O = np.array([c[0], c[1], z0]); O = O - np.array([0, 0, 0]); n = 260; t = np.arange(n) / n * math.tau; nb = 34; R3 = np.stack([la, av, [0, 0, 1.]], 0); P = lambda X: np.asarray(X) @ R3 + O
    prof = lambda z: (A0 + (A1 - A0) * np.sin(z / h * math.pi / 2) ** .8, B0 + (B1 - B0) * np.sin(z / h * math.pi / 2) ** .8); r = .0037
    for i in range(int(h / (1.72 * r))): z = r + i * 1.72 * r; x, y = prof(z); w = .0030 * np.cos(nb / 2 * t + math.pi * (i % 2)); X = np.c_[(x + w) * np.cos(t), (y + w) * np.sin(t), np.full(n, z)]; X = np.r_[X, X[:1]]; M.append(co.tube(P(X), np.full(n + 1, r), 6)); UV.append(np.zeros((6 * (n + 1), 2)))
    for i in range(nb): a_ = (i + .5) / nb * math.tau; z = np.linspace(0, h, 12); xy = np.array([prof(q) for q in z]); M.append(co.tube(P(np.c_[xy[:, 0] * math.cos(a_), xy[:, 1] * math.sin(a_), z]), np.full(12, .0032), 6)); UV.append(np.zeros((72, 2)))
    for k in range(3): ph = k / 3 * math.tau; X = np.c_[(A1 + .004 + .0045 * np.cos(26 * t + ph)) * np.cos(t), (B1 + .004 + .0045 * np.cos(26 * t + ph)) * np.sin(t), h + .0045 * np.sin(26 * t + ph)]; X = np.r_[X, X[:1]]; M.append(co.tube(P(X), np.full(n + 1, .0042), 6)); UV.append(np.zeros((6 * (n + 1), 2)))
    q = np.linspace(0, math.pi, 120)
    for k in range(3): ph = k / 3 * math.tau; X = np.c_[(A1 - .002) * np.cos(q) * (1 + .0), .0050 * np.cos(q * 22 + ph), h - .025 + (anse - h + .025) * np.sin(q) ** .62 + .0050 * np.sin(q * 22 + ph)]; M.append(co.tube(P(X), np.full(120, .0046), 7)); UV.append(np.zeros((840, 2)))
    x = np.linspace(0, 1, 9)[:, None]; an = np.arange(40) / 40 * math.tau; M.append(co.nappe(P(np.stack([x * A0 * np.cos(an), x * B0 * np.sin(an), 0 * x + .004 + 0 * an], -1).reshape(-1, 3)).reshape(9, 40, 3))); UV.append(np.zeros((360, 2))); v, f, u = co.joindre(M, UV); F.piece(p, "panier", v, f, None, "vannerie", 0)
    g = np.random.default_rng(4); M, UV = [], []; m1, n1 = 14, 22; vv = np.linspace(0, math.pi, m1); uu = np.arange(n1) / n1 * math.tau                       # des oranges jusqu'au bord
    for (x_, y_, z_) in ((-.085, -.030, .105), (-.020, -.050, .108), (.050, -.042, .106), (.100, .010, .108), (-.100, .030, .106), (-.040, .030, .112), (.028, .032, .110), (.080, .055, .104), (-.055, -.008, .152), (.012, -.008, .155), (.062, .012, .150), (-.010, .060, .108)): r_ = g.uniform(.034, .038); S = np.stack([np.sin(vv)[:, None] * np.cos(uu), np.sin(vv)[:, None] * np.sin(uu), np.broadcast_to(np.cos(vv)[:, None] * .95, (m1, n1))], -1) * r_ + [x_, y_, z_]; q_ = co.grille(P(S.reshape(-1, 3)).reshape(m1, n1, 3), False, True); M.append(q_); UV.append(np.zeros((m1 * n1, 2)))
    v, f, u = co.joindre(M, UV); F.piece(p, "oranges", v, f, None, "orange", 0)


# ------------------------------------------------------------------ la conseillère : tailleur sobre, chignon bas, un dossier sous le bras
def tenue_conseillere(F, p, nom, c):
    j = F.jupe(p, dict(ceinture=1.055, bas=.500, tour=.985, plis=(.0, 7), raide=5., recul=.004, rentre=.004, aise=.008, aise_corps=.009, NF=40)); p.pant = (j["v"], j["f"]); F.piece(p, "jupe", j["v"], j["f"], F.uv_haut_jupe(p, j), "tailleur", 1, .0020, bo=j["bo"]); A = F.haut(p, dict(nom="veste", manche=1.93, souche=.40, bout=.056, aise=.012, aise_bras=.008, bas=.845, tour=1.00, ouvert=.6, taille=1., encolure=(.070, .066, -.026), dos=.036, raide=14., tension=40, cis=20, masse=.45, aise_corps=.014, plis=(.0, 7), NF=72, doux=3)); F.piece(p, "veste", A["v"], A["f"], F.uv_haut(p, A), "veste", 1, .0032, **attributs(p, A)); v, f, u, bo = co.col_chemise(A["v"], A["f"], None, cou_axe(p), .024, .050, 1.0, .040); F.piece(p, "col", v, f, u, "tailleur", 1, .0030, bo=bo); B_ = dict(A); v, f, u = co.col_rond(A["v"], A["f"], cou_axe(p), .030, .0012, .42); F.piece(p, "col_blanc", v, f, u, "blouse", 1, .0012)
    (v, f, u), (K, d0, Bx) = co.chignon(p); F.piece(p, "chignon", F.a_la_tete(p, v), f, u, "cheveux_tires", 1); calotte(F, p, K, d0, Bx); anneau_or(F, p, .0050, .0012); chaussures_femme(F, p, "cuir_noir", "cuir_noir")
    w, m_ = p.Bf["wrist.L"], p.Bf["finger3-2.L"]; av = m_ - w; av[2] *= .3; av /= np.linalg.norm(av); z = np.array([0, 0, 1.]); z = z - av * (z @ av); z /= np.linalg.norm(z); lat = np.cross(av, z); F.piece; boite(p, F, "dossier", (.310, .018, .225), np.stack([av, lat, z]), p.Bf["finger3-1.L"] * .55 + w * .45 - lat * .036 * np.sign(lat[0]) * 1. + z * .055 - av * .02, "dossier", .005)
    F.corps_visible(p, tete_cou(p) | bras_nus(p, p.L1 + .80 * p.L2) | mollets(p, .58)); F.ecrire(p, nom)


def calotte(F, p, K, d0, B, ep=.0075):
    """cheveux tirés : la peau du crâne décollée de quelques millimètres ; u = angle autour du chignon (mèches), v = distance au chignon"""
    q = (p.scalp > .04)[p.F].all(1); idx, inv = np.unique(p.F[q], return_inverse=True); f = inv.reshape(-1, 4); X = (p.V0 + p.d_tete)[idx]; N = F.norm(p.V0 + p.d_tete, p.F)[idx]; w = lisse(p.scalp[idx], .05, .75); X = X + N * (ep * w - .0008)[:, None]; D = X - K; a = np.arctan2(D @ B[1], D @ B[0]); r = np.linalg.norm(D, axis=1); af = a[f]; ref = af[:, :1]; af = ref + (af - ref + math.pi) % math.tau - math.pi; F.piece(p, "calotte", F.a_la_tete(p, X), f, np.stack([af * .10, r[f]], -1), "cheveux_tires", 2)
