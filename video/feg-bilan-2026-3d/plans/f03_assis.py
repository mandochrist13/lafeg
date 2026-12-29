"""f03_assis.py : personnes ASSISES à table, tirées des personnages debout de bl_gens.py (à importer après b3d.reset(), rien n'est modifié dans les fichiers communs).
  assis(nom, loc, rz, regard=None, buste=9., torsion=0., mains=("table", "table"), h=.45, res="2k", teinte=None, ech=1., leger=False) → vide à déplacer
      loc : milieu du siège, au sol ; rz = 0 : le corps regarde vers +y ; regard : lacet de la tête en degrés (positif = vers sa gauche) ou point (x, y) de la salle ; buste : inclinaison vers la table ;
      mains : (gauche, droite) parmi « table », « loin », « croise », « bloc », « genou », « menton » ; h : hauteur de l'assise
      noms : homme_chemise, jeune (sans sac), ancien, maman, conseillere (sans dossier), etudiante, marchande (sans panier), conseiller
      baisse : la tête penche vers l'avant (degrés) ; gris : part de cheveux blancs (0 à 1)
  coiffe(e, "casque" | "casquette" | "chapeau", couleur)   pose un couvre-chef sur la tête de cette personne
Méthode : chaque sommet suit le buste (qui se penche et tourne), les jambes (pliées en arc à la hanche et au genou) ou le bras (épaule, coude, poignet placés par le calcul). Jamais de visage : à montrer de dos, de trois quarts dos ou d'en haut."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
import numpy as np
import bl_gens as _G
SANS = {"sac", "sac_poche", "sac_zip", "sac_sangles", "dossier", "panier", "oranges"}
_ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def _R(axe, a):
    """rotations (n, 3, 3) d'angles a (n) autour d'un axe fixe"""
    x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); a = np.atleast_1d(a); c, s = np.cos(a), np.sin(a); C = 1 - c; return np.stack([np.stack([c + x * x * C, x * y * C - z * s, x * z * C + y * s], -1), np.stack([y * x * C + z * s, c + y * y * C, y * z * C - x * s], -1), np.stack([z * x * C - y * s, z * y * C + x * s, c + z * z * C], -1)], -2)
def _app(R, v): return np.einsum("...ij,...j->...i", R, v)
def _vers(a, b):
    """rotation la plus courte qui mène la direction a sur b"""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); n = np.linalg.norm(v); return np.eye(3) if n < 1e-6 else _R(v, math.atan2(n, float(a @ b)))[0]


def _os(nom, D):
    """articulations du personnage debout"""
    if nom != "conseiller": J = {str(a): np.array(b, float) for a, b in zip(D["os_noms"], D["os_t"])}; return {"hanche": (J["upperleg01.L"] + J["upperleg01.R"]) / 2, "genou": float((J["lowerleg01.L"][2] + J["lowerleg01.R"][2]) / 2), "cou": J["neck01"], "tete": J["head"], "S": (J["upperarm01.L"], J["upperarm01.R"]), "E": (J["lowerarm01.L"], J["lowerarm01.R"]), "W": (J["wrist.L"], J["wrist.R"])}
    V = D["veste/v"].astype(float); w = _bras_veste(D["veste/a_repos"]); S, E, W = [], [], []
    for sg, p in ((1, "poignet_l"), (-1, "poignet_r")): q = (w > .95) & ((V[:, 0] + .02) * sg > 0) & (np.abs(V[:, 2] - 1.15) < .02); S.append(np.array([-.02 + sg * .185, -.015, 1.415])); E.append(V[q].mean(0)); W.append(D[p + "/v"].astype(float).mean(0))
    return {"hanche": np.array([-.02, 0., .935]), "genou": .545, "cou": np.array([-.02, -.01, 1.515]), "tete": np.array([-.025, -.04, 1.61]), "S": S, "E": E, "W": W}
def _bras_veste(R): x = np.abs(R[:, 0] - .0245); return _ss(x - np.interp(R[:, 2], [.86, 1.25, 1.45], [.243, .1875, .172]), -.012, .028)
def _morceaux(F, n):
    """numéro de morceau (sommets reliés par des faces) de chaque sommet"""
    L = np.arange(n)
    while True:
        m = L[F].min(1); N = L.copy(); np.minimum.at(N, F.ravel(), np.repeat(m, F.shape[1])); N = N[N]
        if (N == L).all(): return L
        L = N
def _poids_bras(nom, D, q, V, J, k):
    """part du bras dans le mouvement de chaque sommet (0 : buste, 1 : bras)"""
    if q + "/a_repos" in D and q in ("veste", "chemise"): return _bras_veste(D[q + "/a_repos"])
    if q in ("mains", "poignet_r", "poignet_l"): return np.ones(len(V))
    if q == "boutons": return ((np.abs(V[:, 0] + .02) > .16) & (V[:, 2] < 1.02)).astype(float)
    if q + "/a_dem" in D: return _ss(D[q + "/a_dem"].astype(float), -.012, .055)
    if q == "corps" and q + "/a_rep" in D:                                    # au repos (bras écartés), le corps est déjà en morceaux : tête et cou, bras, jambes ; un morceau est un bras s'il va loin sur le côté, au-dessus des hanches
        r = D[q + "/a_rep"]; L = _morceaux(D[q + "/f"], len(V)); w = np.zeros(len(V))
        for i in np.unique(L):
            m = L == i
            if np.abs(r[m, 0]).max() > .35 * k and r[m, 2].min() > .60 * k: w[m] = 1.
        return w
    return np.zeros(len(V))


def _ik(S, T, l1, l2, pole):
    d = T - S; n = np.linalg.norm(d); m = .995 * (l1 + l2)
    if n > m: T = S + d * m / n; d = T - S; n = m
    u = d / n; a = (l1 * l1 - l2 * l2 + n * n) / (2 * n); h = math.sqrt(max(l1 * l1 - a * a, 0)); p = pole - (pole @ u) * u; p /= np.linalg.norm(p); return S + u * a + p * h, T


MAINS = {  # poignet : écart au milieu, avancée depuis le milieu du siège, hauteur au-dessus de la table ; tour de l'avant-bras ; pôle du coude (dehors, avant, haut)
    "table": (.175, .430, .034, 62, (.85, -.25, -.7)), "loin": (.150, .530, .034, 66, (.75, -.2, -.7)), "croise": (.045, .395, .040, 75, (1., -.1, -.35)), "bloc": (.115, .400, .038, 50, (.9, -.2, -.6)), "genou": (.140, .300, -.105, 50, (.8, -.5, -.3)), "menton": (.050, .270, .285, 0, (.75, .25, -.75))}


def _assis(nom, tete=(0., 0.), buste=9., torsion=0., mains=("table", "table"), h=.45, table=.745):
    D = _G.donnees(nom); J = _os(nom, D); k = float(D["H"]) / 1.75 if float(D["H"]) > 1 else 1.; zj = J["hanche"][2]; y0 = J["hanche"][1] * .5; x0 = J["hanche"][0]; r1, r2 = .115 * k, .070 * k; bas = zj - (h + .088 * k); zh = zj + r1; sk = zh - J["genou"]; cz = J["cou"][2]; g_, t_ = math.radians(buste), math.radians(torsion); la, ta = (math.radians(a) for a in tete)
    # ---- ligne du dos : inclinaison progressive, longueur gardée
    zz = np.linspace(zh, zh + .60, 61); th = g_ * _ss(zz, zh - .02, zh + .34); f_ = np.r_[0, np.cumsum(np.sin((th[1:] + th[:-1]) / 2) * np.diff(zz))]; u_ = np.r_[0, np.cumsum(np.cos((th[1:] + th[:-1]) / 2) * np.diff(zz))]; F_, U_ = lambda z: np.where(z > zz[-1], f_[-1] + math.sin(g_) * (z - zz[-1]), np.interp(z, zz, f_)), lambda z: np.where(z > zz[-1], u_[-1] + math.cos(g_) * (z - zz[-1]), np.interp(z, zz, u_))
    def tronc(V, tete_=True):
        """buste, cou, tête (z > zh) et jambes pliées"""
        x, y, z = V[:, 0] - x0, V[:, 1] - y0, V[:, 2]; a = t_ * _ss(z, zh, cz - .06); p = np.stack([x, y, np.zeros_like(z)], 1)
        if tete_ and (la or ta or g_):
            c = J["cou"]; w = _ss(z + .8 * np.maximum(0, (c[1] - (y + y0)) - .035 * k), cz - .010 * k, cz + .080 * k); R = _R((1, 0, 0), (-ta - g_ * .72) * w); q = np.stack([x + x0 - c[0], y + y0 - c[1], z - cz], 1); q = np.where((w > 0)[:, None], _app(_R((0, 0, 1), la * w), _app(R, q)), q); x, y, z2 = q[:, 0] + c[0] - x0, q[:, 1] + c[1] - y0, q[:, 2] + cz; p = np.stack([x, y, z2 - z], 1)
        p = _app(_R((0, 0, 1), a), p); e = g_ * _ss(z, zh - .02, zh + .34); p = _app(_R((1, 0, 0), e), p); T = np.stack([p[:, 0] + x0, p[:, 1] + y0 - F_(np.maximum(z, zh)), p[:, 2] + zh + U_(np.maximum(z, zh))], 1); T[:, 2] -= bas
        # jambes : arc à la hanche, cuisse, arc au genou, tibia
        s = np.maximum(zh - V[:, 2], 0); f = -(V[:, 1] - y0); q1, q2 = 2 * r1, 2 * r2; H = math.pi / 2
        t1 = H * np.clip(s / q1, 0, 1); droit = np.clip(s - q1, 0, sk - r1 - r2 - (q1 - r1)); s2 = q1 + (sk - r1 - r2 - (q1 - r1)); t2 = H * np.clip((s - s2) / q2, 0, 1); tib = np.maximum(s - s2 - q2, 0); an = t1 - t2; ax_f = r1 * (1 - np.cos(t1)) + droit + r2 * np.sin(t2); ax_u = -r1 * np.sin(t1) - r2 * (1 - np.cos(t2)) - tib
        L = np.stack([V[:, 0], y0 - (ax_f + f * np.cos(an)), zh - bas + ax_u + f * np.sin(an)], 1); return np.where((V[:, 2] < zh)[:, None], L, T)
    # ---- bras
    B = []; 
    for i, sg in ((0, 1), (1, -1)):
        S, E, W = J["S"][i], J["E"][i], J["W"][i]; S2 = tronc(S[None], False)[0]; dx, av, dz, roul, pole = MAINS[mains[i]]; T = np.array([x0 * .5 + sg * dx, -av * (1 if mains[i] in ("genou", "menton") else 1), (table + dz)]); l1, l2 = np.linalg.norm(E - S), np.linalg.norm(W - E); P = np.array([sg * pole[0], -pole[1], pole[2]]); E2, T = _ik(S2, T, l1, l2, P); R1, R2 = _vers(E - S, E2 - S2), _vers(W - E, T - E2)
        d2 = (T - E2) / l2; pa = R2 @ np.array([-sg, 0., 0.]); best = min((math.radians(roul), -math.radians(roul)), key=lambda a: (_R(d2, a)[0] @ pa)[2]); B.append((S, E, W, S2, E2, T, l1, l2, R1, R2, d2, best))
    def bras(V, i):
        S, E, W, S2, E2, T, l1, l2, R1, R2, d2, rl = B[i]; u1, u2 = (E - S) / l1, (W - E) / l2; a = (V - S) @ u1; b = (V - E) @ u2; d = np.where(a < l1 - .02, a, l1 + np.maximum(b, a - l1)); e1 = np.linalg.norm(V - S - np.clip(a, 0, l1)[:, None] * u1, axis=1); e2 = np.linalg.norm(V - E - np.clip(b, 0, l2 + .2)[:, None] * u2, axis=1); d = np.where((a < l1 - .02) & (e2 < e1 - .035), l1 + np.maximum(b, 0), d); wf = _ss(d, l1 - .055, l1 + .055)[:, None]; A = S2 + (V - S) @ R1.T; q = (V - E) @ R2.T; tw = rl * _ss(d, l1 + .02, l1 + l2 * .9); q = _app(_R(d2, tw), q); return A * (1 - wf) + (E2 + q) * wf
    D2 = {x: v for x, v in D.items() if "/" not in x}; ga = [i for i, q in enumerate(D["noms"].tolist()) if q not in SANS]
    for x in ("noms", "matieres", "sous", "ep"): D2[x] = D[x][ga]
    for q in D2["noms"].tolist():
        V = D[q + "/v"].astype(float); w = _poids_bras(nom, D, q, V, J, k)[:, None]; N = tronc(V)
        if w.max() > 0: N = N * (1 - w) + np.where((V[:, 0] > J["cou"][0])[:, None], bras(V, 0), bras(V, 1)) * w
        for x in D:
            if x.startswith(q + "/"): D2[x] = D[x]
        D2[q + "/v"] = N.astype(np.float32)
    if nom == "conseiller":                                                  # la chemise ne garde que le plastron : plus rien ne perce sous la veste
        V = D["chemise/v"]; F = D["chemise/f"]; ok = ((np.abs(V[:, 0] + .03) < .085) & (V[:, 1] < .0) & (V[:, 2] > 1.10))[F].all(1); D2["chemise/f"] = F[ok]; D2["chemise/uv"] = D["chemise/uv"][ok]; D2["chemise/mi"] = D["chemise/mi"][ok]
    D2["sol"] = np.float64(0.); D2.pop("poing", None); c = tronc((J["cou"] + np.array([0, -.02, .16 * k]))[None])[0]; D2["tete_c"] = c; D2["tete_k"] = k; return D2


def assis(nom, loc=(0, 0, 0), rz=0., regard=None, buste=9., torsion=0., mains=("table", "table"), h=.45, res="2k", teinte=None, ech=1., leger=False, table=.745, baisse=4., gris=None):
    if regard is None: la = 0.
    elif isinstance(regard, (int, float)): la = float(regard)
    else: a = math.atan2(-(regard[0] - loc[0]), regard[1] - loc[1]) - rz; la = math.degrees((a + math.pi) % math.tau - math.pi)
    la = max(-96., min(96., la)); to = torsion + (la * .30 if regard is not None else 0.); la = round((la - to) / 4) * 4.; to = round(to / 3) * 3.
    n2 = "%s_a%+03d%+03d%02d%s%s%03d%d" % (nom, la, to, buste, mains[0][:2], mains[1][:2], h * 100, baisse) + ("" if gris is None else "g%d" % (gris * 100))
    if n2 not in _G._dat:
        _G._dat[n2] = _assis(nom, (la, -baisse), buste, to, mains, h / ech, table / ech)
        if nom in _G.PEAUX: _G.PEAUX[n2] = _G.PEAUX[nom]
        if nom in _G.CHEVEUX: _G.CHEVEUX[n2] = _G.CHEVEUX[nom] if gris is None else _G.CHEVEUX[nom][:2] + (gris,)
    r = _G.personne(n2, loc, rz, 0, res, teinte, leger, ech=ech); e = r["vide"]; e["perso"] = n2; e["tete_lacet"] = la + to; return e


def coiffe(e, quoi="casque", couleur=(.80, .50, .03)):
    """casque de chantier, casquette ou chapeau de paille, posé sur la tête ; suit la personne"""
    D = _G._dat[e["perso"]]; c = D["tete_c"]; k = float(D["tete_k"]); o = bpy.data.objects.new(quoi, None); link(o); o.parent = e; o.location = (float(c[0]), float(c[1]) - .005, float(c[2]) + .052 * k); o.rotation_euler = (math.radians(7), 0, math.radians(e["tete_lacet"])); n = 48; a = np.arange(n) * math.tau / n
    def rev(nom, P, m, avance=0., ovale=1.18):
        V, F = [], []
        for r, z, v in P: V += [(r * math.cos(t), r * ovale * math.sin(t) - v * max(0., -math.sin(t)) ** 1.6, z - .12 * v * max(0., -math.sin(t))) for t in a]
        for i in range(len(P) - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
        q = mesh(nom, V, F, m, True); q.parent = o; s = q.modifiers.new("ep", "SOLIDIFY"); s.thickness = .0035; q.modifiers.new("s", "SUBSURF").render_levels = 1; return q
    if quoi == "casque": m = material("casque_%d" % len(bpy.data.materials), couleur, .32, 0., Coat_Weight=.4); rev("casque", [(.128, -.012, .030), (.112, -.006, .014), (.110, .010, 0), (.108, .045, 0), (.095, .085, 0), (.066, .112, 0), (.030, .124, 0), (.001, .127, 0)], m); box("nervure", (.026, .19, .012), (0, 0, .118), m, .004).parent = o
    elif quoi == "casquette": m = material("casquette_%d" % len(bpy.data.materials), couleur, .85, 0., Sheen_Weight=.2); rev("casquette", [(.090, -.004, .070), (.0895, .002, .0), (.092, .020, 0), (.090, .055, 0), (.074, .086, 0), (.044, .102, 0), (.001, .108, 0)], m)
    else: m = material("paille_%d" % len(bpy.data.materials), couleur, .8); rev("chapeau", [(.185, -.004, 0), (.165, -.010, 0), (.120, -.002, 0), (.096, .004, 0), (.092, .040, 0), (.084, .078, 0), (.060, .092, 0), (.001, .088, 0)], m)
    return o


def vivants(L, graine=3):
    """liste de personnes à faire respirer : balance(G, f) dans animate(f), et leurs vides (premier terme) dans la liste donnée à run()"""
    g = np.random.default_rng(graine); return [(e, e.rotation_euler.copy(), g.uniform(0, 6), g.uniform(.030, .046)) for e in L]
def balance(G, f, k=1.):
    """tout petits mouvements du corps, chacun à son rythme"""
    for e, r, p, w in G: e.rotation_euler = (r.x + k * math.radians(.50) * math.sin(f * w + p), r.y + k * math.radians(.35) * math.sin(f * w * .7 + 2 * p), r.z + k * math.radians(.55) * math.sin(f * w * .5 + 3 * p))
