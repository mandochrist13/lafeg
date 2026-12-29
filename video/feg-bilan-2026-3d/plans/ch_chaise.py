"""ch_chaise.py : la chaise du film « Prenez place » (à importer après b3d.reset()).
Chaise d'okoumé : pieds galbés, assise creusée, dossier cintré percé de trous. Les 71 trous sont les 71 points du logo de la FEG : la carte du Gabon.
Repère de la chaise : origine au sol, au centre ; l'assise regarde vers -y (quelqu'un d'assis regarde vers -y) ; le dossier est du côté +y ; z vers le haut. Mètres.
  points()                       → centres (71, 2) en mètres dans le plan du dossier (x vers la DROITE quand on regarde la face AVANT, z vers le haut), rangés dans l'ordre de perçage, et le rayon
  chaise(etape, perces, col)     → dictionnaire des pièces (objets) ; etape 1 : pieds avant et arrière debout ; 2 : ceinture ; 3 : assise ; 4 : dossier ; perces : rangs des trous ouverts (None = tous)
  dossier_pose(x, z, y=0)        → point du monde de la chaise pour un point (x, z) du dossier à plat (y : profondeur depuis la face avant)
Matière : bois_("okoume", …) de bf_objets ; attributs « bord », « bout », « al » sur toutes les pièces."""
import sys, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from bf_objets import *
from mathutils.geometry import delaunay_2d_cdt

# ---- cotes (m)
SIEGE = .452; LARG_AV, LARG_AR, PROF = .468, .420, .440                  # hauteur de l'assise, largeurs, profondeur
DL, DH, DEP, DR = .436, .366, .0078, .66                                 # dossier : largeur, hauteur, épaisseur, rayon du cintre
DZ, DY, INCL = .742, .222, math.radians(11.5)                            # centre du dossier (z, y) et inclinaison vers l'arrière
CARTE = .286                                                             # hauteur de la carte dans le dossier


def points(rapport=.56):
    """centres des 71 trous, dans l'ordre de perçage (de la côte vers l'intérieur, rang par rang, avec un peu de hasard) et rayon"""
    d = json.load(open(os.path.join(LIB, "feg", "points.json"))); P = np.array(d["points"]); lo, hi = P.min(0), P.max(0); k = CARTE / (hi[1] - lo[1] + d["diametre"]); C = (P - (lo + hi) / 2) * k; C[:, 1] *= -1
    pas = 40.3 * k; g = np.random.default_rng(4); o = np.argsort(-C[:, 1] * 1. + C[:, 0] * .35 + g.uniform(-.012, .012, len(C))); return C[o], rapport * pas / 2


def _cadre(P, haut):
    """repère le long d'une ligne : tangente, largeur (haut x tangente), épaisseur"""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); L = np.cross(np.broadcast_to(np.asarray(haut, float), P.shape), T); L /= np.linalg.norm(L, axis=1, keepdims=True); return T, L, np.cross(T, L)


def barre(nom, P, l, h, mat, r=.004, haut=(0, 1, 0), n=4, lisse=48, parent=None, col=None, u0=0., al=.5):
    """pièce de bois le long d'une ligne P : section rectangulaire arrondie de largeur l (vers haut x tangente) et d'épaisseur h, qui peuvent varier ; bouts chanfreinés"""
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = lisse if len(P) > 2 else 6; q = np.linspace(0, t[-1], m)
    if len(P) > 2:                                                      # ligne lissée (Catmull-Rom par affine)
        A = affine(P, 12); ta = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; q = np.linspace(0, ta[-1], m); C = np.stack([np.interp(q, ta, A[:, k]) for k in range(3)], 1); t = ta
    else: C = np.stack([np.interp(q, t, P[:, k]) for k in range(3)], 1)
    k = np.linspace(0, 1, len(np.atleast_1d(l))) if np.ndim(l) else [0, 1]; w = np.interp(np.linspace(0, 1, m), k, l if np.ndim(l) else [l, l]); k = np.linspace(0, 1, len(np.atleast_1d(h))) if np.ndim(h) else [0, 1]; e = np.interp(np.linspace(0, 1, m), k, h if np.ndim(h) else [h, h])
    T, L, H = _cadre(C, haut); V, N, U, B, E = [], [], [], [], []; s = q; b = min(r * .8, .0035)
    def anneau(c, L_, H_, w_, e_, r_, s_, tn, be, bo):
        S = rect(w_, e_, r_, n); a = np.concatenate([np.linspace(0, np.pi / 2, n + 1) + x for x in (0, np.pi / 2, np.pi, 1.5 * np.pi)]); nx, ny = np.cos(a), np.sin(a); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]
        V.append(c + S[:, :1] * L_ + S[:, 1:] * H_); nn = (nx[:, None] * L_ + ny[:, None] * H_) * math.cos(tn[0]) + tn[1] * math.sin(tn[0]); N.append(nn); U.append(np.stack([np.full(len(S), s_ + u0), per + al * 5.3], 1)); B.append(np.maximum(be, np.where((np.arange(len(S)) % (n + 1) > 0) & (np.arange(len(S)) % (n + 1) < n), .8, 0))); E.append(np.full(len(S), bo))
    for a in (90, 60, 30): a_ = math.radians(a); anneau(C[0] + T[0] * b * (1 - math.sin(a_)), L[0], H[0], w[0] - 2 * b * (1 - math.cos(a_)), e[0] - 2 * b * (1 - math.cos(a_)), max(r - b * .6 * (1 - math.cos(a_)), .0008), 0, (a_, -T[0]), .9 if a < 90 else .3, .6)
    for i in range(m): p = C[i] + (T[0] * b if i == 0 else -T[-1] * b if i == m - 1 else 0); anneau(p, L[i], H[i], w[i], e[i], r, s[i], (0, T[0]), 0., 0.)
    for a in (30, 60, 90): a_ = math.radians(a); anneau(C[-1] - T[-1] * b * (1 - math.sin(a_)), L[-1], H[-1], w[-1] - 2 * b * (1 - math.cos(a_)), e[-1] - 2 * b * (1 - math.cos(a_)), max(r - b * .6 * (1 - math.cos(a_)), .0008), s[-1], (a_, T[-1]), .9 if a < 90 else .3, .6)
    j = len(V[0]); R = len(V); F = grille(R, j); VV, NN, UU, BB, EE = (np.concatenate(x) for x in (V, N, U, B, E))
    ex = []                                                              # bouts : éventail fait de quadrilatères plats
    for i, sg in ((0, -1), (R - 1, 1)):
        o = len(VV); c = V[i].mean(0); VV = np.concatenate([VV, V[i], c[None]]); NN = np.concatenate([NN, np.repeat((T[0] if sg < 0 else T[-1])[None] * sg, j + 1, 0)]); dd = V[i] - c; UU = np.concatenate([UU, np.stack([dd @ L[0 if sg < 0 else -1], dd @ H[0 if sg < 0 else -1]], 1) + al, [[al, al]]]); BB = np.r_[BB, np.zeros(j + 1)]; EE = np.r_[EE, np.ones(j + 1)]; a = np.arange(j); q_ = np.stack([o + a, o + (a + 1) % j, np.full(j, o + j), np.full(j, o + j)], 1); ex.append(q_ if sg > 0 else q_[:, [1, 0, 2, 3]])
    tri = np.concatenate(ex)[:, :3]; me = _maille(nom, VV, F, tri, NN, UU, mat); o = bpy.data.objects.new(nom, me); (col or bpy.context.scene.collection).objects.link(o); o.parent = parent
    attribut(o, "bord", BB); attribut(o, "bout", EE); attribut(o, "al", np.full(len(VV), al)); return o


def _maille(nom, V, Q, T, N, U, mat):
    """maillage de quadrilatères Q et de triangles T, normales par sommet"""
    V = np.asarray(V, np.float32); Q, T = np.asarray(Q, np.int32).reshape(-1, 4), np.asarray(T, np.int32).reshape(-1, 3); NN = np.asarray(N, float)
    for F in (Q, T):                                                    # chaque face regarde du même côté que ses normales
        if len(F): g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) + (np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]]) if F.shape[1] == 4 else 0); k = (g * NN[F].sum(1)).sum(1) < 0; F[k] = F[k][:, ::-1]
    idx = np.r_[Q.ravel(), T.ravel()]; st = np.r_[np.arange(len(Q)) * 4, len(Q) * 4 + np.arange(len(T)) * 3]
    me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(len(idx)); me.loops.foreach_set("vertex_index", idx.astype(np.int32)); me.polygons.add(len(st)); me.polygons.foreach_set("loop_start", st.astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(st), bool))
    me.uv_layers.new(name="uv").data.foreach_set("uv", np.asarray(U, np.float32)[idx].ravel()); me.normals_split_custom_set_from_vertices([tuple(n) for n in np.asarray(N, float)])
    if mat: me.materials.append(mat)
    return me


def panneau(nom, P, trous, ep, bis, mat, pose, pas=.009, parent=None, col=None, fil="z", al=.4, seg=30):
    """panneau mince découpé (contour direct P, trous [(cx, cz, r)]), chanfreiné des deux côtés, puis mis en forme par pose(X (n,3), N) → (X, N). Plan de départ : x, z ; face avant y = 0, dos y = ep."""
    V, N, U, B, Q, T = [], [], [], [], [], []; n0 = 0
    def ajoute(v, n, b): nonlocal n0; V.append(v); N.append(n); U.append(np.stack([v[:, 2], v[:, 0]], 1) if fil == "z" else np.stack([v[:, 0], v[:, 2]], 1)); B.append(np.full(len(v), b) if np.ndim(b) == 0 else b); n0 += len(v); return n0 - len(v)
    arcs = [math.radians(a) for a in (0, 30, 60, 90)]
    def bande(C, sens):                                                 # tranche le long d'un contour ; sens 1 : dehors (contour), -1 : trou
        m = len(C); e = np.roll(C, -1, 0) - np.roll(C, 1, 0); e /= np.linalg.norm(e, axis=1, keepdims=True); no = np.stack([e[:, 1], -e[:, 0]], 1); rgs = []
        prof = [(bis * (1 - math.cos(a)), bis * (1 - math.sin(a)), a, -1) for a in arcs[::-1]] + [(bis * (1 - math.cos(a)), ep - bis * (1 - math.sin(a)), a, 1) for a in arcs]
        for d, y, a, s in prof: c = C - no * d; rgs.append(ajoute(np.stack([c[:, 0], np.full(m, y), c[:, 1]], 1), np.stack([no[:, 0] * math.cos(a), np.full(m, s * math.sin(a)), no[:, 1] * math.cos(a)], 1), 0. if a < 1e-3 else .85))
        j = np.arange(m); k = (j + 1) % m
        for a, b in zip(rgs, rgs[1:]): Q.append(np.stack([a + j, a + k, b + k, b + j], 1))
        return C - no * bis
    ext = bande(np.asarray(P, float), 1); cer = [bande(cercle(r, seg, cx, cz)[::-1], -1) for cx, cz, r in trous]
    lo, hi = P.min(0), P.max(0); X, Z = np.meshgrid(np.arange(lo[0], hi[0], pas) + pas * .37, np.arange(lo[1], hi[1], pas) + pas * .41); G = np.stack([X.ravel(), Z.ravel()], 1); ok = np.array([dedans(g, ext) for g in G]); dm = np.min(np.linalg.norm(G[:, None] - ext[None], axis=-1), 1); ok &= dm > pas * .45
    for cx, cz, r in trous: ok &= np.hypot(G[:, 0] - cx, G[:, 1] - cz) > r + bis + pas * .30
    pts = np.concatenate([ext] + cer + [G[ok]]); ed, i = [], 0; faces = []
    for k, c in enumerate([ext] + cer): m = len(c); ed += [(i + a, i + (a + 1) % m) for a in range(m)]; i += m
    v2, _, f2, *_ = delaunay_2d_cdt([Vector(p) for p in pts], ed, [], 0, 1e-7); v2 = np.array([tuple(v) for v in v2]); f2 = [f for f in f2 if len(f) == 3]; ce = v2[np.array(f2)].mean(1); g = np.array([dedans(c, ext) for c in ce])
    for cx, cz, r in trous: g &= np.hypot(ce[:, 0] - cx, ce[:, 1] - cz) > (r + bis) * .985
    f2 = np.array(f2)[g]; a, b, c = v2[f2[:, 0]], v2[f2[:, 1]], v2[f2[:, 2]]; inv = ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) < 0; f2[inv] = f2[inv][:, ::-1]
    for y, s in ((0., -1), (ep, 1)): i = ajoute(np.stack([v2[:, 0], np.full(len(v2), y), v2[:, 1]], 1), np.tile([[0., s, 0.]], (len(v2), 1)), 0.); T.append((f2 if s < 0 else f2[:, ::-1]) + i)
    V, N, U, B = np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(B); V2, N2 = pose(V, N); me = _maille(nom, V2, np.concatenate(Q), np.concatenate(T), N2, U + al * 3.1, mat); o = bpy.data.objects.new(nom, me); (col or bpy.context.scene.collection).objects.link(o); o.parent = parent
    attribut(o, "bord", B); attribut(o, "bout", np.where(np.abs(N[:, 1]) < .3, .35, 0.)); attribut(o, "al", np.full(len(V), al)); return o


# ------------------------------------------------------------------ mise en forme du dossier et de l'assise
def _dossier(V, N=None):
    """dossier à plat (x, y, z) → cintré, incliné, posé"""
    V = np.asarray(V, float); th = V[:, 0] / DR; r = DR + V[:, 1]; X = np.stack([r * np.sin(th), r * np.cos(th) - DR, V[:, 2]], 1); c, s = math.cos(INCL), math.sin(INCL)      # creux vers l'avant (-y) : le bord revient vers la personne assise
    R = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); X = X @ R.T + (0, DY, DZ)
    if N is None: return X
    N = np.asarray(N, float); M = np.stack([N[:, 0] * np.cos(th) + N[:, 1] * np.sin(th), -N[:, 0] * np.sin(th) + N[:, 1] * np.cos(th), N[:, 2]], 1) @ R.T; return X, M


def dossier_pose(x, z, y=0.): return Vector(_dossier(np.array([[x, y, z]]))[0])


def _contour_dossier():
    """rectangle aux grands coins ronds, un peu plus large en haut, sommet bombé"""
    a = np.linspace(0, TAU, 220, endpoint=False); e = 4.2; c, s = np.cos(a), np.sin(a); r = (np.abs(c) ** e + np.abs(s) ** e) ** (-1 / e); x, z = r * c * DL / 2, r * s * DH / 2; return np.stack([x * (1 + .045 * z / (DH / 2)), z + .010 * (1 - (x / (DL / 2)) ** 2) * (z > 0) * (z / (DH / 2))], 1)


def _contour_assise():
    """x, profondeur (vers l'avant = +) : trapèze aux coins ronds, bord avant à peine bombé"""
    a = np.linspace(0, TAU, 200, endpoint=False); e = 6.; c, s = np.cos(a), np.sin(a); r = (np.abs(c) ** e + np.abs(s) ** e) ** (-1 / e); x, y = r * c, r * s; w = (LARG_AR + (LARG_AV - LARG_AR) * (y + 1) / 2) / 2 + .012; return np.stack([x * w, y * (PROF / 2 + .010) + .008 * (1 - x * x) * (y > 0)], 1)


def _assise(V, N):
    """plan (x, profondeur) → horizontale : la face avant du panneau devient le dessus ; creux de selle"""
    x, y, p = V[:, 0], V[:, 1], V[:, 2]; u, v = x / (LARG_AV / 2), (p + .045) / (PROF / 2); g = np.clip(1 - u * u, 0, 1) ** 1.5 * np.clip(1 - v * v, 0, 1) ** 1.3; h = -.0115 * g - .010 * np.clip((p - .15) / .075, 0, 1) ** 2; e = 1e-3
    def H(x, p): u, v = x / (LARG_AV / 2), (p + .045) / (PROF / 2); return -.0115 * np.clip(1 - u * u, 0, 1) ** 1.5 * np.clip(1 - v * v, 0, 1) ** 1.3 - .010 * np.clip((p - .15) / .075, 0, 1) ** 2
    gx, gp = (H(x + e, p) - H(x - e, p)) / 2e-3, (H(x, p + e) - H(x, p - e)) / 2e-3; X = np.stack([x, -p, SIEGE + h - y], 1); M = np.stack([N[:, 0], -N[:, 2], -N[:, 1]], 1); hz = M[:, 2]; M = np.stack([M[:, 0] - gx * hz, M[:, 1] + gp * hz, hz], 1); return X, M / np.linalg.norm(M, axis=1, keepdims=True)


def chaise(etape=4, perces=None, mat=None, col=None, vis=True, nom="chaise"):
    """construit la chaise ; renvoie {"vide": parent, "pieds": […], "ceinture": […], "assise": o, "dossier": o, "vis": […]}"""
    e = bpy.data.objects.new(nom, None); (col or bpy.context.scene.collection).objects.link(e); R = {"vide": e, "pieds": [], "ceinture": [], "assise": None, "dossier": None, "vis": []}; k = dict(parent=e, col=col); xa, xr = LARG_AV / 2 - .026, LARG_AR / 2 - .020; ya, yr = -PROF / 2 + .034, PROF / 2 - .036
    dz = DZ + DH / 2 * math.cos(INCL) - .020; yh = lambda z: DY + DEP + .0125 + (z - DZ) * math.tan(INCL) - (xr ** 2) / (2 * DR)
    for sx in (-1, 1):
        R["pieds"].append(barre("pied_av", [(sx * (xa + .020), ya - .022, 0), (sx * (xa + .006), ya - .006, .24), (sx * xa, ya, SIEGE - .020)], [.024, .030, .036], [.024, .030, .036], mat, .010, al=.31 + .13 * sx, u0=.7 * sx, **k))
        R["pieds"].append(barre("pied_ar", [(sx * (xr + .012), yr + .064, 0), (sx * (xr + .003), yr + .018, .22), (sx * xr, yr, SIEGE - .03), (sx * xr, yr + .006, SIEGE + .06), (sx * xr, yh(DZ - .05), DZ - .05), (sx * xr, yh(dz), dz)], [.022, .026, .030, .029, .026, .020], [.026, .036, .044, .038, .026, .017], mat, .0085, al=.55 + .17 * sx, u0=1.3 * sx, lisse=72, **k))
    if etape >= 2:
        zc = SIEGE - .055; L = []
        L.append(("traverse_av", [(-xa, ya, zc), (xa, ya, zc)], .056, .020)); L.append(("traverse_ar", [(-xr, yr + .002, zc), (xr, yr + .002, zc)], .056, .020))
        for sx in (-1, 1): L.append(("cote", [(sx * xa, ya, zc), (sx * xr, yr, zc)], .056, .020)); L.append(("barreau", [(sx * (xa + .008), ya - .009, .205), (sx * (xr + .005), yr + .022, .215)], .022, .016))
        L.append(("entretoise", [(-(xa + xr) / 2 - .006, .004, .210), ((xa + xr) / 2 + .006, .004, .210)], .022, .016))
        for i, (n_, P, h, l) in enumerate(L): R["ceinture"].append(barre(n_, P, l if n_ in ("barreau", "entretoise") else l, h, mat, .003 if h > .03 else .007, haut=(0, 0, 1) if True else None, al=(.17 + .23 * i) % 1, u0=.4 * i, **k))
    if etape >= 3: R["assise"] = panneau("assise", _contour_assise(), [], .021, .0045, mat, _assise, .018, fil="z", al=.62, **k)
    if etape >= 4:
        C, r = points(); q = range(len(C)) if perces is None else perces; R["dossier"] = panneau("dossier", _contour_dossier(), [(C[i][0], C[i][1], r) for i in q], DEP, .0011, mat, _dossier, .0095, fil="z", al=.83, **k)
        if vis:
            lv = laiton_("laiton_vis", patine=.25)
            for sx in (-1, 1):
                for z in (-.118, .128): p = dossier_pose(sx * (DR * math.asin(xr / DR)), z, -.0004); n = (dossier_pose(sx * DR * math.asin(xr / DR), z, -.02) - p).normalized(); o = tour("vis", [(0, 1.1), (2.6, .9, .8), (4.4, 0, .4), (4.4, -.4)], lv, 40); o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = n.to_track_quat("Z", "Y"); o.parent = e; R["vis"].append(o)
    return R


def okoume(nom="okoume", brut=False):
    """okoumé : brut (rosé, mat, à peine poncé) ou verni à l'huile (plus chaud, satiné)"""
    return bois_(nom, "okoume_veneer", 1.05, (.60, .345, .205) if brut else (.50, .245, .118), (.38, .45) if brut else (.16, .42), 0. if brut else .30, .22, .75, .12, .16, 2.3)
