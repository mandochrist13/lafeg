"""bf_lentille.py : l'optique tournante du phare (huit panneaux de Fresnel, quatre grands et quatre petits), en vrai verre calculé.
Optique juste : chaque anneau est un corps de révolution autour de l'axe de son panneau ; profils obtenus par la loi de Descartes (indice 1,52) :
  - œil-de-bœuf et anneaux dioptriques (réfraction seule), profil en dents de scie, face plane vers les lampes ;
  - au-delà, prismes catadioptriques (réfraction, réflexion totale, réfraction), comme sur les optiques de premier ordre.
Un point placé au foyer remplit donc vraiment toute la lentille quand le panneau est en face de nous.

profils(...)               : numpy seul, les sections de verre (x le long de l'axe du panneau, r la distance à l'axe), en mètres
optique(...)               : dans Blender, construit l'ensemble tournant ; rend {"axe": vide à faire tourner, …}
leger=True                 : version pour les plans lointains (moins de facettes, verre sans détail)"""
import math, os, sys
import numpy as np
N_V = 1.52                                                     # verre de phare (crown un peu vert)


# ------------------------------------------------------------------ optique dans le plan (x, r)
def _asin(x): return np.arcsin(np.clip(x, -1, 1))
def u2(a): return np.array([math.cos(a), math.sin(a)])
def _inc(d):
    """angle d'incidence qui dévie un rayon de d (radians) à l'entrée dans le verre"""
    a, b = 0., math.pi / 2
    for _ in range(60):
        m = (a + b) / 2
        if m - math.asin(math.sin(m) / N_V) < d: a = m
        else: b = m
    return (a + b) / 2


def _psi(x, r, L): return -math.atan2(r, L - x) if L < 1e5 else 0.


def dioptre(f, ta, tb, ep, L=1e9, kappa=1., pts=7, jeu=.0004):
    """anneau réfringent entre les directions ta et tb (radians, vues du foyer) → liste de faces [(points (k,2), normales (k,2)), …]
    f : distance du foyer à la face plane ; ep : épaisseur au bord mince ; kappa : cambrure de la face courbe (1 = image exacte, plus = chaque anneau refait sa propre image)"""
    M = 160; th = np.linspace(tb, ta, M); tp = _asin(np.sin(th) / N_V); s = np.empty(M); al = np.empty(M); s[0] = ep
    def alpha(t, t_, s_): r = f * math.tan(t) + s_ * math.tan(t_); q = _psi(f + s_, r, L); return math.atan2(N_V * math.sin(t_) - math.sin(q), N_V * math.cos(t_) - math.cos(q))
    tm = (ta + tb) / 2; am = alpha(tm, math.asin(math.sin(tm) / N_V), ep + .5 * (f * (math.tan(tb) - math.tan(ta))) * math.tan(tm * 1.9)) if ta > 1e-6 else 0.
    kap = kappa if ta > 1e-6 else 1.
    for i in range(M):
        a = alpha(th[i], tp[i], s[i]); a = am + kap * (a - am); al[i] = a
        if i + 1 < M: dt = th[i + 1] - th[i]; T = math.tan(a); s[i + 1] = s[i] - T * (f / math.cos(th[i]) ** 2 + s[i] / math.cos(tp[i]) ** 2 * math.cos(th[i]) / (N_V * math.cos(tp[i]))) / (1 + T * math.tan(tp[i])) * dt
    x = f + s; r = f * np.tan(th) + s * np.tan(tp); k = np.linspace(0, M - 1, pts).round().astype(int); F = []
    ra, rb = f * math.tan(ta), f * math.tan(tb); j = jeu
    F.append((np.array([(f, ra + (j if ra > 0 else 0)), (f, rb - j)]), np.array([(-1., 0.)] * 2)))                                   # face plane, vers les lampes
    c, t = math.cos(tp[0]), math.sin(tp[0]); F.append((np.array([(f, rb - j), (x[0], r[0] - j)]), np.array([(-t, c)] * 2)))              # flanc extérieur
    F.append((np.stack([x[k], r[k] + np.linspace(-j, j if ra > 0 else 0, pts)], 1), np.stack([np.cos(al[k]), np.sin(al[k])], 1)))         # face courbe
    if ra > 1e-6: c, t = math.cos(tp[-1]), math.sin(tp[-1]); F.append((np.array([(x[-1], r[-1] + j), (f, ra + j)]), np.array([(t, -c)] * 2)))  # flanc intérieur (contremarche)
    return F


def prisme(t1, t2, rho, d1=.17, d3=.17, L=1e9, bombe=0., pts=6, marge=.0025):
    """prisme catadioptrique qui prend la lumière du foyer entre t1 et t2 ; rho : distance du foyer à son arête basse. Rend (faces, hauteur de sortie basse, hauteur du sommet)"""
    A = rho * u2(t1); tm = (t1 + t2) / 2; eta = tm + _inc(d1); te = np.array([-math.sin(eta), math.cos(eta)]); M = 120; th = np.linspace(t2, t1, M)
    def entree(t): v = u2(t); D = np.array([[v[0], -te[0]], [v[1], -te[1]]]); q = np.linalg.solve(D, A); return q[0] * v                      # rayon t ∩ face d'entrée
    E = np.array([entree(t) for t in th]); ti = eta + _asin(np.sin(th - eta) / N_V); psm = _psi(A[0], A[1] * 1.05, L); ep = psm - _inc(d3); P = np.empty((M, 2)); P[0] = E[0]; W = np.empty((M, 2))
    for i in range(M):
        ps = _psi(P[i][0] if i == 0 else P[i - 1][0], P[i][1] if i == 0 else P[i - 1][1], L); om = ep + math.asin(math.sin(ps - ep) / N_V); m = u2(ti[i]) - u2(om); m /= np.linalg.norm(m)
        if i: v = u2(ti[i]); t = np.array([-W[i - 1][1], W[i - 1][0]]); D = np.array([[v[0], -t[0]], [v[1], -t[1]]]); q = np.linalg.solve(D, P[i - 1] - E[i]); P[i] = E[i] + q[0] * v
        W[i] = m
    C = P[-1]; e = u2(ep); ts = np.array([math.sin(ep), -math.cos(ep)]); om = ep + math.asin(math.sin(psm - ep) / N_V); v = u2(om); D = np.array([[v[0], -ts[0]], [v[1], -ts[1]]]); q = np.linalg.solve(D, C - P[0]); XB = P[0] + q[0] * v; Ap = XB + ts * marge
    k = np.linspace(0, M - 1, pts).round().astype(int); b = Ap - A; nb = np.array([b[1], -b[0]]) / np.linalg.norm(b); cor = np.linspace(0, 1, 5)[:, None]; sort = C + (Ap - C) * cor; h = np.linalg.norm(Ap - C); de = (np.linspace(1, -1, 5) * bombe)
    nr = np.stack([np.cos(ep + de), np.sin(ep + de)], 1); sort = sort + e * (h * bombe / 4 * (1 - np.linspace(-1, 1, 5) ** 2))[:, None]
    F = [(np.stack([A, P[0]]), np.array([-u2(eta)] * 2)), (P[k], W[k]), (sort, nr), (np.stack([Ap, A]), np.array([nb] * 2))]; return F, XB[1], C[1]


def profils(f=1.25, grand=26.4, petit=17.2, larg=.050, L=1e9, kappa=1.6, bombe=.05, haut=1.36, bas=1.10, oeil=.135, Lp=None):
    """sections de verre des deux panneaux. L, Lp : distance où les anneaux et les prismes rassemblent la lumière (celle de la caméra : tout blanchit d'un coup ; plus loin : le blanc passe d'un bord à l'autre). haut, bas : demi-hauteurs de verre (m) au-dessus et au-dessous du foyer.
    Rend {"grand": {...}, "petit": {...}} : "disque" (anneaux entiers), "arcs" (anneaux coupés par les montants), f, rd (rayon du disque), prof (points (x, r) du contour, pour l'armature)"""
    R = {}; d = math.radians; c = f / math.cos(d(grand)) * (1 + math.cos(d(grand))); fp = c * 1.034 / (1 + math.cos(d(petit))) * math.cos(d(petit))
    def suite(f_, a, b, l0):                                      # bords d'anneaux de largeur à peu près constante, un peu plus fins vers le dehors
        r0, r1 = f_ * math.tan(a), f_ * math.tan(b); n = max(1, round((r1 - r0) / l0)); w = np.linspace(1.12, .90, n); e = np.r_[0, np.cumsum(w / w.sum())]; return np.arctan((r0 + (r1 - r0) * e) / f_)
    def ruche(t, rho, tmax_r, cote):                              # prismes empilés sans se faire d'ombre
        out = []; ysous = -1.; dt = d(2.75)
        while True:
            def pr(q): return prisme(t, t + dt, q, L=Lp or L, bombe=bombe)
            if ysous > 0:
                a, b = rho, rho * 1.25
                for _ in range(30):
                    m = (a + b) / 2
                    if pr(m)[1] < ysous + .004: a = m
                    else: b = m
                rho = b
            F, y0, y1 = pr(rho)
            if y1 > tmax_r: return out
            out.append(dict(F=F, t=(t, t + dt), rho=rho, y=(y0, y1))); ysous = y1; t += dt + d(.10); dt *= .985
    for nom, f_, t0 in (("grand", f, d(grand)), ("petit", fp, d(petit))):
        ro = oeil * (1 if nom == "grand" else .72); T = suite(f_, math.atan(ro / f_), t0, larg * (1 if nom == "grand" else .86)); D = [dioptre(f_, 0., T[0], .013, L, 1., 9)] + [dioptre(f_, a, b, .013, L, kappa) for a, b in zip(T[:-1], T[1:])]; A = []; t = t0 + d(1.55); lim = d(29.5)
        if t < lim - d(1.5): U = suite(f_, t, lim, larg * .86); A += [dict(F=dioptre(f_, a, b, .013, L, kappa), t=(a, b), rho=None, y=(f_ * math.tan(a), f_ * math.tan(b) + .01)) for a, b in zip(U[:-1], U[1:])]; t = lim + d(.6)
        P = ruche(t, f_ / math.cos(t) * .985, haut, 1); R[nom] = dict(f=f_, disque=D, arcs=A + P, rd=f_ * math.tan(t0), nprismes=len(P), c=c * (1 if nom == "grand" else 1.034), t0=t0, bords=T)
    R["bas"], R["haut"] = bas, haut; return R


# ------------------------------------------------------------------ contrôle : rayons tracés dans la section
def trace(F, p, v, verbeux=False):
    """suit un rayon (p, v) dans une section fermée ; rend le point et la direction de sortie"""
    S = [(a, b, na, nb) for P, N in F for a, b, na, nb in zip(P[:-1], P[1:], N[:-1], N[1:])]; dedans = False
    for _ in range(12):
        best = (1e9, None)
        for a, b, na, nb in S:
            t = b - a; D = np.array([[v[0], -t[0]], [v[1], -t[1]]]); de = np.linalg.det(D)
            if abs(de) < 1e-14: continue
            q = np.linalg.solve(D, a - p)
            if q[0] > 1e-7 and -1e-9 <= q[1] <= 1 + 1e-9 and q[0] < best[0]: n = na + (nb - na) * q[1]; best = (q[0], n / np.linalg.norm(n))
        if best[1] is None: return p, v
        p = p + best[0] * v; n = best[1]; c = v @ n; k = N_V if c > 0 else 1 / N_V; n_ = n if c > 0 else -n; c = abs(c); s2 = k * k * (1 - c * c)
        if s2 > 1: v = v - 2 * c * n_
        else: v = k * v + (math.sqrt(1 - s2) - k * c) * n_
        v = v / np.linalg.norm(v)
    return p, v


# ------------------------------------------------------------------ Blender : maillages de révolution
def _revol(F, phi, n, ferme):
    """fait tourner une section autour de l'axe x ; phi(x, r) -> demi-angle permis (ou None : tour complet), centré en haut. Rend sommets, faces, normales"""
    V, Q, NN, k = [], [], [], 0
    for P, Nr in F:
        m = len(P); x, r = P[:, 0], P[:, 1]
        if ferme: a = np.arange(n) / n * 2 * math.pi; A = np.broadcast_to(a, (m, n)); nc = n
        else: h = phi(x, r); A = h[:, None] * np.linspace(-1, 1, n + 1)[None]; nc = n + 1
        S, C = np.sin(A), np.cos(A); v = np.stack([np.broadcast_to(x[:, None], A.shape), r[:, None] * S, r[:, None] * C], -1).reshape(-1, 3); q = np.stack([np.broadcast_to(Nr[:, :1], A.shape), Nr[:, 1:] * S, Nr[:, 1:] * C], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % nc; f = np.stack([i * nc + j, i * nc + j2, (i + 1) * nc + j2, (i + 1) * nc + j], 1)
        g = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); s = (g * q[f].mean(1)).sum(1); f[s < 0] = f[s < 0][:, ::-1]; V.append(v); NN.append(q); Q += (f + k).tolist(); k += len(v)
    if not ferme:                                              # bouts plans, dans le plan des montants
        P = np.concatenate([p for p, _ in F]); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]; P = P[keep]; P = P[:-1] if np.linalg.norm(P[0] - P[-1]) < 1e-6 else P; h = phi(P[:, 0], P[:, 1])
        for s in (-1, 1):
            v = np.stack([P[:, 0], P[:, 1] * np.sin(h * s), P[:, 1] * np.cos(h)], 1); q = np.cross(v[1] - v[0], v[len(v) // 2] - v[0]); a = sum(np.cross(v[i], v[(i + 1) % len(v)]) for i in range(len(v))); a = a / np.linalg.norm(a); i = np.arange(len(v))
            if a[1] * s < 0: i, a = i[::-1], -a
            V.append(v); NN.append(np.repeat(a[None], len(v), 0)); Q.append((i + k).tolist()); k += len(v)
    return np.concatenate(V), Q, np.concatenate(NN)


def _objet(nom, parts, mat):
    import bpy
    V, Q, N, k = [], [], [], 0
    for v, q, n in parts: V.append(v); N.append(n); Q += [[i + k for i in f] for f in q]; k += len(v)
    V, N = np.concatenate(V), np.concatenate(N); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], Q); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); me.normals_split_custom_set_from_vertices(N.tolist()); me.materials.append(mat); return me


def _tour(P, n=96, a0=0., a1=2 * math.pi, axe="z"):
    """révolution d'un contour fermé (R, z) à arêtes vives autour de z : pièces de laiton"""
    P = np.asarray(P, float); m = len(P); F = []; c = P.mean(0)
    for i in range(m): a, b = P[i], P[(i + 1) % m]; t = b - a; q = np.array([t[1], -t[0]]) / (np.linalg.norm(t) + 1e-12); F.append((np.stack([a, b])[:, ::-1], np.stack([q, q])[:, ::-1]))
    aire = .5 * sum(P[i][0] * P[(i + 1) % m][1] - P[(i + 1) % m][0] * P[i][1] for i in range(m)); F = [(p, q if aire > 0 else -q) for p, q in F]; v, q, nn = _revol(F, None, n, True); return v[:, [1, 2, 0]], q, nn[:, [1, 2, 0]]


def _biseau(x0, x1, y0, y1, b): return [(x0 + b, y0), (x1 - b, y0), (x1, y0 + b), (x1, y1 - b), (x1 - b, y1), (x0 + b, y1), (x0, y1 - b), (x0, y0 + b)]


def _barre(C, T, N_, w, d0, d1, b=.0015):
    """barre à section rectangulaire le long d'une courbe : C points (k,3), N_ direction de la profondeur, T largeur ; d0, d1 profondeur (nombres ou tableaux)"""
    k = len(C); d0, d1 = np.broadcast_to(d0, k), np.broadcast_to(d1, k); S = [(-w / 2, 0), (w / 2, 0), (w / 2, 1), (-w / 2, 1)]; V, Q, NN, o = [], [], [], 0
    for i in range(4):
        a, c = S[i], S[(i + 1) % 4]; p = [C + T * u[0] + N_ * (d0 + (d1 - d0) * u[1])[:, None] for u in (a, c)]; v = np.concatenate(p); n = [-N_, T, N_, -T][i]; V.append(v); NN.append(np.concatenate([n, n])); j = np.arange(k - 1); f = np.stack([j, j + 1, j + 1 + k, j + k], 1); g = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); s = (g * n[f[:, 0]]).sum(1) < 0; f[s] = f[s][:, ::-1]; Q += (f + o).tolist(); o += 2 * k
    for e, s in ((0, -1), (k - 1, 1)):
        v = np.array([C[e] + T[e] * u[0] + N_[e] * (d0[e] + (d1[e] - d0[e]) * u[1]) for u in S]); n = np.cross(v[1] - v[0], v[2] - v[0]); n /= np.linalg.norm(n); V.append(v); NN.append(np.repeat(n[None], 4, 0)); Q.append([o, o + 1, o + 2, o + 3]); o += 4
    return np.concatenate(V), Q, np.concatenate(NN)


def verre(nom="verre de phare", teinte=(.955, .985, .945)):
    """verre plein, un peu vert : la teinte s'accumule à chaque passage, donc la tranche est plus verte que la face"""
    import bpy
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new("ShaderNodeBsdfGlass"); g.inputs["Color"].default_value = (*teinte, 1); g.inputs["Roughness"].default_value = 0.; g.inputs["IOR"].default_value = N_V; o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(g.outputs[0], o.inputs[0]); return m


def optique(z=0., R=None, laiton=None, sombre=None, seg=1., **kw):
    """l'ensemble tournant (verre et armature), foyer à la hauteur z, sur l'axe vertical. Rend {"axe": vide à tourner (rotation_euler[2] = -angle), "verre": [...], "R": profils}
    Le grand panneau n° 0 regarde vers -y quand la rotation est nulle."""
    import bpy
    from b3d import link, material
    R = R or profils(**kw); B1, B2 = math.radians(27.3), math.radians(17.7); LA, SO = laiton or material("laiton", (.62, .43, .19), .27, 1.), sombre or material("mastic", (.035, .032, .028), .8); V_ = verre(); axe = link(bpy.data.objects.new("optique", None)); axe.location = (0, 0, z); out = {"axe": axe, "R": R, "verre": [], "laiton": LA}
    def pose(me, az, nom):                                     # repère du panneau : x = axe optique, y = côté, z = haut
        o = link(bpy.data.objects.new(nom, me)); o.parent = axe; o.rotation_euler = (0, 0, az - math.pi / 2); return o
    for nom, be, az0 in (("grand", B1, 0.), ("petit", B2, math.pi / 4)):
        P = R[nom]; cb = .0085 / math.cos(be); phi = lambda x, r: np.arcsin(np.clip((x * math.tan(be) - cb) / r, 0, 1)); n = int((200 if nom == "grand" else 144) * seg); G, J = [], []
        for i, F in enumerate(P["disque"]): G.append(_revol(F, None, n, True)); fl = F[1]; J.append(_revol([(fl[0] + np.array([[.0006, .0004], [-.0006, .0004]]), fl[1])], None, n, True))
        bas = [a for a in P["arcs"] if a["y"][1] < R["bas"]]
        for a in P["arcs"]: G.append(_revol(a["F"], phi, int(76 * seg), False))
        for a in bas: v, q, nn = _revol(a["F"], phi, int(76 * seg), False); G.append((v * (1, 1, -1), [f[::-1] for f in q], nn * (1, 1, -1)))
        me = _objet("verre_" + nom, G, V_); mj = _objet("joints_" + nom, J, SO); f_, rd = P["f"], P["rd"]; r0 = rd + .0025; pr = [(f_ - .010, r0), (f_ + .050, r0), (f_ + .053, r0 + .003), (f_ + .053, r0 + .017), (f_ + .050, r0 + .020), (f_ - .010, r0 + .020), (f_ - .013, r0 + .017), (f_ - .013, r0 + .003)]
        v, q, nn = _tour([(b, a) for a, b in pr], n); ba = _objet("bague_" + nom, [(v[:, [2, 0, 1]], q, nn[:, [2, 0, 1]])], LA)
        for k in range(4):
            az = az0 + k * math.pi / 2; o = pose(me, az, "verre_%s_%d" % (nom, k)); o.visible_shadow = False; out["verre"].append(o); pose(mj, az, "joints_%s_%d" % (nom, k)).visible_shadow = False; pose(ba, az, "bague_%s_%d" % (nom, k))
        P["nbas"] = len(bas)
    # montants : courbe intérieure et extérieure relevées sur les bouts des prismes du grand panneau
    P = R["grand"]; pts = lambda q: np.array([q(a) for a in P["arcs"]]); hz = lambda p: np.stack([p[:, 0] / math.cos(B1), np.sqrt(np.maximum(p[:, 1] ** 2 - (p[:, 0] * math.tan(B1)) ** 2, 0))], 1)
    I = hz(pts(lambda a: min((tuple(x) for p, _ in a["F"] for x in p), key=lambda x: x[0]))); E = hz(pts(lambda a: max((tuple(x) for p, _ in a["F"] for x in p), key=lambda x: x[0]))); rf = P["f"] / math.cos(B1)
    zi = np.r_[0, I[1:, 1]]; ri = np.r_[rf - .005, I[1:, 0] - .004]; ze = np.r_[0, E[1:, 1]]; re = np.r_[rf + .075, E[1:, 0] + .010]; ci, ce = np.polyfit(zi ** 2, ri, 2), np.polyfit(ze ** 2, re, 2); zh = float(E[-1, 1]) + .035; zb = float(E[P["nbas"] - 1, 1]) + .035; out.update(zh=zh, zb=zb, Rh=float(np.polyval(ci, zh ** 2)), Rb=float(np.polyval(ci, zb ** 2)))
    zz = np.linspace(-zb, zh, 60); L = []
    for k in range(8):
        s = 1 if k % 2 == 0 else -1; a = (k // 2) * math.pi / 2 + s * B1; er = np.array([math.cos(a), math.sin(a), 0.]); et = np.array([-math.sin(a), math.cos(a), 0.]); C = np.outer(np.zeros(60), er) + np.outer(zz, [0, 0, 1.]); ones = np.ones((60, 1)); d0, d1 = np.polyval(ci, zz ** 2), np.polyval(ce, zz ** 2)
        L.append(_barre(C, ones * et, ones * er, .010, d0, d1)); L.append(_barre(C, ones * et, ones * er, .034, d1 - .004, d1 + .007)); L.append(_barre(C, ones * et, ones * er, .030, d0 - .007, d0 + .001))
    r = out["Rh"]; w = float(np.polyval(ce, zh ** 2)) - r; L.append(_tour([(p + r, q + zh) for p, q in _biseau(-.02, w + .02, -.012, .045, .005)], 160)); r2 = out["Rb"]; w2 = float(np.polyval(ce, zb ** 2)) - r2; L.append(_tour([(p + r2, q - zb) for p, q in _biseau(-.02, w2 + .03, -.05, .012, .005)], 160))
    # entretoise verticale au milieu des grands panneaux, au-dessus et au-dessous du disque
    for k in range(4):
        a = k * math.pi / 2; er = np.array([math.cos(a), math.sin(a), 0.]); et = np.array([-math.sin(a), math.cos(a), 0.])
        for s, za in ((1, zh), (-1, zb)):
            Q_ = [(P["f"] + .052, P["rd"] + .012)] + [max((tuple(x) for p, _ in a_["F"] for x in p), key=lambda x: x[0]) for a_ in P["arcs"] if a_["y"][1] < za]; Q_ = np.array(Q_); Q_[1:, 0] += .003; C = np.outer(Q_[:, 0], er) + np.outer(s * Q_[:, 1], [0, 0, 1.]); n_ = len(C); ones = np.ones((n_, 1)); L.append(_barre(C, ones * et, ones * er, .013, 0., .012))
    me = _objet("armature", L, LA); o = link(bpy.data.objects.new("armature", me)); o.parent = axe; o.rotation_euler = (0, 0, -math.pi / 2); out["armature"] = o
    return out


def grappe(axe, n=300, rg=.55, coeur=.10, watts=28., blanc=80., graine=11, laiton=None, haut=0., taille=1.):
    """la source : une grappe serrée de petites lampes chaudes au bout de fines tiges, autour d'un cœur blanc que seule la lentille montre quand elle est en face.
    n lampes dans une boule de rayon rg (m), plus serrées au centre. haut : décalage du cœur (m) quand la caméra n'est pas à la hauteur du foyer (écart de hauteur × f / distance, de l'autre côté).
    Rend les nœuds d'émission (pour les animer)"""
    import bpy
    from b3d import link, material
    g = np.random.default_rng(graine); LA = laiton or material("laiton grappe", (.55, .37, .16), .32, 1.); mats = []; noeuds = []
    for c, k in (((1., .55, .20), 1.), ((1., .60, .27), .8), ((1., .50, .16), 1.15)):          # verre de lampe allumé : plus vif au milieu qu'au bord
        m = bpy.data.materials.new("lampe"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); lw = t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; mr = t.nodes.new("ShaderNodeMapRange"); t.links.new(lw.outputs["Facing"], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0., .85, 1., .10
        mu = t.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; t.links.new(mr.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = watts * k; t.links.new(mu.outputs[0], e.inputs[1]); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); mats.append(m); noeuds.append((mu.inputs[1], k))
    a = np.arange(14) / 14 * 2 * math.pi
    def tour(P): return [(r * math.cos(q), r * math.sin(q), z) for r, z in P for q in a], [(i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) * 14 + (j + 1) % 14, (i + 1) * 14 + j) for i in range(len(P) - 1) for j in range(14)]
    V1, F1 = tour([(.0045, -.011), (.0075, -.008), (.0092, -.001), (.0086, .006), (.0055, .012), (.0002, .0135)]); V2, F2 = tour([(.0002, -.019), (.0068, -.018), (.0072, -.012), (.0046, -.0105)]); V3, F3 = tour([(.0060, .0105), (.0064, .0125), (.0030, .0165), (.0002, .0175)]); nv = len(V1); mes = []
    for m in mats:
        me = bpy.data.meshes.new("lampe"); me.from_pydata(V1 + V2 + V3, [], F1 + [tuple(q + nv for q in f) for f in F2] + [tuple(q + nv + len(V2) for q in f) for f in F3]); me.materials.append(m); me.materials.append(LA); me.polygons.foreach_set("material_index", [0] * len(F1) + [1] * (len(F2) + len(F3))); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update(); mes.append(me)
    P = []; essais = 0
    while len(P) < n and essais < 60000:
        essais += 1; q = g.normal(0, .46, 3) * rg; d = np.linalg.norm(q)
        if np.linalg.norm(q - [0, 0, haut]) > coeur + .012 and d < rg and all(np.linalg.norm(q - w) > .024 + .03 * d for w in P[-4000:]): P.append(q)
    L = []
    for q in P:
        o = link(bpy.data.objects.new("lampe", mes[g.integers(3)])); o.parent = axe; o.location = q; o.scale = (g.uniform(.65, 1.1) * taille,) * 3; o.rotation_euler = (g.normal() * .16, g.normal() * .16, g.random() * 6.3); o.visible_diffuse = False; o.visible_shadow = False
        e = q - [0, 0, .018]; b = e + [-.10 * q[0], -.10 * q[1], -.045]  # tige courte : devant le cœur, une longue tige se lirait comme une fêlure du verre
        t = (e - b) / np.linalg.norm(e - b); u = np.cross(t, [.3, .2, .9]); u /= np.linalg.norm(u); w = np.cross(t, u); L.append(_barre(np.array([b, e]), np.array([u, u]), np.array([w, w]), .0022, -.0011, .0011))
    o = link(bpy.data.objects.new("tiges", _objet("tiges", L, LA))); o.parent = axe; o.visible_shadow = False
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=coeur); c = bpy.context.object; c.name = "coeur"; c.parent = axe; c.location = (0, 0, haut); m = bpy.data.materials.new("coeur"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1., .955, .88, 1); lw = t.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; mr = t.nodes.new("ShaderNodeMapRange"); t.links.new(lw.outputs["Facing"], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0., .95, 1., .16; mu = t.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; t.links.new(mr.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = blanc; t.links.new(mu.outputs[0], e.inputs[1]); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], o.inputs[0]); c.data.materials.append(m); c.visible_diffuse = False; c.visible_shadow = False
    for q in mats + [m]:                                       # les lampes se voient à travers le verre, elles n'éclairent rien elles-mêmes : inutile que Cycles les tire au sort (plus rapide, moins de grain)
        if hasattr(q, "cycles") and hasattr(q.cycles, "emission_sampling"): q.cycles.emission_sampling = "NONE"
        else: print("INFO emission_sampling absent")
    return {"lampes": noeuds, "coeur": mu.inputs[1], "watts": watts, "blanc": blanc, "n": len(P)}


def _mur_grave(R, z0, z1, texte, police, hl, prof, mur, dore, demi=1.05, esp=1.18):
    """paroi cylindrique (rayon R, de z0 à z1, tournée vers -y) avec le mot gravé en creux ; hl : hauteur des capitales (m)"""
    import bpy, bmesh
    from b3d import link
    X = R * demi; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.); [setattr(v, "co", (v.co.x * 2 * X, v.co.y * .04 + .02, v.co.z * (z1 - z0) + (z0 + z1) / 2)) for v in bm.verts]; me = bpy.data.meshes.new("mur"); bm.to_mesh(me); bm.free(); me.materials.append(mur); me.materials.append(dore); o = link(bpy.data.objects.new("mur", me)); outils = []
    for dec, pf in ((.0022, .0022), (0., prof)):
        c = bpy.data.curves.new("t", "FONT"); c.body, c.font = texte, bpy.data.fonts.load(police, check_existing=True); c.align_x = "CENTER"; c.space_character = esp; c.resolution_u = 24; c.size = 1.; q = link(bpy.data.objects.new("t", c)); bpy.context.view_layer.update(); H = max(v[1] for v in q.bound_box) - min(v[1] for v in q.bound_box); hc = H / (1.02 if any(x in texte for x in "OCS") else 1.); c.size = hl / hc; c.offset = dec; bpy.context.view_layer.update()
        m0 = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); b = bmesh.new(); b.from_mesh(m0); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-5); ys = [v.co.y for v in b.verts]; xs = [v.co.x for v in b.verts]; yc, xc = (min(ys) + max(ys)) / 2, (min(xs) + max(xs)) / 2
        for v in b.verts: v.co = (v.co.x - xc, -.02, v.co.y - yc + (z0 + z1) / 2)
        r = bmesh.ops.extrude_face_region(b, geom=list(b.faces))["geom"]; bmesh.ops.translate(b, verts=[v for v in r if isinstance(v, bmesh.types.BMVert)], vec=(0, .02 + pf, 0)); bmesh.ops.recalc_face_normals(b, faces=b.faces); m1 = bpy.data.meshes.new("outil"); b.to_mesh(m1); b.free(); m1.materials.append(dore if pf == prof else mur); t = link(bpy.data.objects.new("outil", m1)); outils.append(t); bpy.data.objects.remove(q)
        k = o.modifiers.new("g", "BOOLEAN"); k.object, k.solver, k.operation, k.material_mode = t, "EXACT", "DIFFERENCE", "TRANSFER"
    bpy.context.view_layer.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); b = bmesh.new(); b.from_mesh(m2)
    for x in np.arange(-X + .035, X, .035): bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(float(x), 0, 0), plane_no=(1, 0, 0), dist=1e-6)
    for v in b.verts: a = v.co.x / R; q = R - v.co.y; v.co = (q * math.sin(a), -q * math.cos(a), v.co.z)
    b.to_mesh(m2); b.free(); o.modifiers.clear(); o.data = m2; [bpy.data.objects.remove(t) for t in outils]; return o


def socle(O, z, sol=0., Rm=1.46, texte="OPC", hl=.245, police=None, laiton=None, bronze=None, dore=None, z_texte=None):
    """chemin de rouleaux et socle fixe. O : ce que rend optique() ; z : hauteur du foyer. Le mot est gravé dans la paroi, face à -y. Rend {"galets": vide qui tourne deux fois moins vite, …}"""
    import bpy
    from b3d import link, material
    LA = laiton or O["laiton"]; BR = bronze or material("bronze", (.16, .105, .055), .42, 1.); DO = dore or material("dore", (.95, .70, .33), .30, 1.); axe = O["axe"]; zb = -O["zb"]; Rb = O["Rb"]; L = []
    # table tournante (parentée à l'optique) et sa couronne dentée
    z1 = zb - .05; L.append(_tour([(r, q) for r, q in [(Rb - .10, z1), (Rb - .10, z1 - .035), (Rm - .20, z1 - .035), (Rm - .20, z1 - .050), (Rm - .045, z1 - .050), (Rm - .040, z1 - .045), (Rm - .040, z1 - .012), (Rm - .052, z1)]], 200)); nd = 220; a = np.arange(nd) / nd * 2 * math.pi; er = np.stack([np.cos(a), np.sin(a), 0 * a], 1); et = np.stack([-np.sin(a), np.cos(a), 0 * a], 1)
    for i in range(nd): c = er[i] * (Rm - .041); L.append(_barre(np.array([c + [0, 0, z1 - .043], c + [0, 0, z1 - .014]]), np.array([et[i]] * 2), np.array([er[i]] * 2), .021, 0., .012))
    o = link(bpy.data.objects.new("table", _objet("table", L, LA))); o.parent = axe
    # galets : rouleaux coniques sur deux rails, dans une cage
    zr = z1 - .050; rg = .048; G = link(bpy.data.objects.new("galets", None)); G.location = (0, 0, z); ng = 22; prof = [(-.030, .0), (-.030, rg * .80), (-.027, rg * .93), (.020, rg), (.024, rg * .96), (.024, .018), (.040, .016), (.040, 0.)]; V, Q = [], []; b_ = np.arange(28) / 28 * 2 * math.pi
    F = [(np.array([p, q]), np.array([(-(q[1] - p[1]), q[0] - p[0])] * 2) / (math.hypot(q[1] - p[1], q[0] - p[0]) + 1e-9)) for p, q in zip(prof[:-1], prof[1:])]; me = _objet("galet", [_revol(F, None, 28, True)], LA)
    for i in range(ng): c = i / ng * 2 * math.pi; q = link(bpy.data.objects.new("galet", me)); q.parent = G; q.location = ((Rm - .115) * math.cos(c), (Rm - .115) * math.sin(c), zr - rg); q.rotation_euler = (0, 0, c)
    q = link(bpy.data.objects.new("cage", _objet("cage", [_tour([(p + Rm - .068, w + zr - rg) for p, w in _biseau(-.004, .004, -.011, .011, .0015)], 200)], LA))); q.parent = G
    # partie fixe : rail, corniche, paroi gravée, plinthe
    zt = z + zr - 2 * rg; L = [_tour([(p, w + zt) for p, w in [(Rm - .22, -.012), (Rm - .22, 0.), (Rm - .045, 0.), (Rm - .042, -.012)]], 200), _tour([(p, w + zt - .012) for p, w in [(.3, -.03), (.3, 0.), (Rm + .012, 0.), (Rm + .018, -.006), (Rm + .018, -.026), (Rm + .012, -.032), (Rm - .004, -.036), (Rm - .012, -.050), (Rm - .030, -.054), (.3, -.054)]], 220)]
    zp = zt - .066; hp = hl + .125; L.append(_tour([(p, w + zp - hp) for p, w in [(.3, -.05), (.3, .0), (Rm - .030, 0.), (Rm - .012, -.004), (Rm - .004, -.018), (Rm + .014, -.024), (Rm + .018, -.030), (Rm + .018, -.05)]], 220)); q = link(bpy.data.objects.new("corniche", _objet("corniche", L, LA)))
    zf = max(.02, zp - hp - .05); q = link(bpy.data.objects.new("plinthe", _objet("plinthe", [_tour([(.3, sol), (.3, zf), (Rm - .02, zf), (Rm - .02, sol)], 200)], BR)))
    m = _mur_grave(Rm - .030, zp - hp - .002, zp + .002, texte, police, hl, .008, BR, DO); t = np.linspace(1.05, 2 * math.pi - 1.05, 160); C = np.stack([(Rm - .030) * np.sin(t), -(Rm - .030) * np.cos(t), 0 * t], 1); v = np.concatenate([C + [0, 0, zp - hp], C + [0, 0, zp]]); n = np.stack([np.sin(t), -np.cos(t), 0 * t], 1); j = np.arange(159); q = link(bpy.data.objects.new("paroi", _objet("paroi", [(v, np.stack([j, j + 1, j + 161, j + 160], 1).tolist(), np.concatenate([n, n]))], BR)))
    return {"galets": G, "mur": m, "z_texte": zp - hp / 2, "zt": zt, "Rm": Rm}


if __name__ == "__main__" and "bpy" not in sys.modules:
    import cv2
    L = float(os.environ.get("CONJ", "1e9")); R = profils(L=L, kappa=float(os.environ.get("KAPPA", "1"))); W, H, K = 900, 1500, 900; im = np.full((H, 2 * W, 3), 24, np.uint8)
    for q, nom in enumerate(("grand", "petit")):
        P = R[nom]; print(nom, "f %.3f" % P["f"], "rayon du disque %.3f" % P["rd"], "anneaux", len(P["disque"]), "arcs", len(P["arcs"]), "dont prismes", P["nprismes"], "haut", round(P["arcs"][-1]["y"][1], 3))
        for i, F in enumerate(P["disque"] + [a["F"] for a in P["arcs"]]):
            pts = np.concatenate([p for p, n in F]); X = ((pts[:, 0] - .75) * K + q * W, H - pts[:, 1] * K - 20); cv2.polylines(im, [np.stack(X, 1).round().astype(np.int32)], True, (200, 235, 190) if i < len(P["disque"]) else (120, 200, 255), 1, cv2.LINE_AA)
            for pp, nn in F:                                       # normales vers le dehors ?
                a = pp.mean(0); b = a + nn.mean(0) * .012; cv2.line(im, tuple(int(v) for v in ((a[0] - .75) * K + q * W, H - a[1] * K - 20)), tuple(int(v) for v in ((b[0] - .75) * K + q * W, H - b[1] * K - 20)), (60, 60, 200), 1, cv2.LINE_AA)
        T = [(P["bords"][i], P["bords"][i + 1], P["disque"][i + 1]) for i in range(len(P["bords"]) - 1)] + [(*a["t"], a["F"]) for a in P["arcs"]]; e = []
        for a, b, F in T:
            for t in np.linspace(a, b, 7)[1:-1]: p, v = trace(F, np.zeros(2), u2(t)); e.append(math.degrees(math.atan2(v[1], v[0]) - _psi(p[0], p[1], L)))
        print("   écart de sortie (degrés) : ", np.round(np.array(e).reshape(-1, 5), 2).tolist())
    cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../bgfi/lentille_profils.png"), im)
