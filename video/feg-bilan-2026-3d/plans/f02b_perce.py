"""f02b_perce : « Le soir, toujours la même planche. Un point après l'autre. » Tout près : la mèche descend sur la planche couchée, mord, remonte ; un grand copeau blond saute et sort en haut à droite.
Repère du monde (m) : dessus de la planche en z = 0, x vers la droite, y vers le fond ; on perce en (0, 0). Repères de temps (24 i/s) : TA la pointe touche, TC les lèvres mordent, TB la mèche remonte, TS le grand copeau saute.
Essais : variables AZ, EL, DIST, LENS (caméra), LAZ, LEL (ampoule)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f02_commun import *; from ch_chaise import panneau; import f02b_commun as K
NOM = "f02b_perce"; LAST = 116; TA, TC, TT, TB, TS, TF = 43, 47, 74, 78, 87, 108; g = np.random.default_rng(21); E_ = lambda k, d: float(os.environ.get(k, d))
RT, PE = K.RT * 1e-3, K.PE * 1e-3; R = .00725; RAD = math.radians; YB = .112        # YB : bord du fond de la planche (droit, flou)
quat = lambda e: np.array(Matrix.Identity(3) if e is None else e)

# ------------------------------------------------------------------ trajectoire de la caméra (sert aussi à placer le fond et le vol du grand copeau)
def pose_cam(f):
    u = ease(f, -10, LAST + 14, "smooth"); v = ease(f, TS - 6, LAST + 4, "smooth"); a, e, D_ = RAD(E_("AZ", -14) + 5. * (u - .5)), RAD(E_("EL", 24) - 5. * (u - .5) - 1.5 * v), E_("DIST", .27) * (1.05 - .10 * u); c = Vector((E_("CX", -.010) + .006 * v, .006, E_("CZ", .0135) + .007 * v)); return c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * D_, c
def ecran_monde(f, u, v, D):                                             # point du monde vu en (u, v) à la distance D de l'objectif
    o_, c_ = pose_cam(f); Q = (c_ - o_).to_track_quat("-Z", "Y"); W_ = 36. / E_("LENS", 60) * D; return np.array(o_ + Q @ Vector(((u - .5) * W_, -(v - .5) * W_ * 201 / 480, -D)))

# ------------------------------------------------------------------ la planche, couchée : construite debout (x, z, face avant -y) puis basculée face en l'air
base = vide("planche_couchee"); base.rotation_euler = (-math.pi / 2, 0, 0); mb = okoume_gros("okoume_gros", .55, K.IMG, (K.CW * 1e-3, K.CH * 1e-3))
T = [(i * K.P * 1e-3, j * K.P * 1e-3, RT) for i, j in K.TROUS_F]; Pc = rect(.70, .42, .002, 4) + (0, YB - .21); Pc = Pc if aire2(Pc) > 0 else Pc[::-1]
def plaque(nom, trous): o = panneau(nom, Pc, trous, PE, .00040, mb, lambda V, N: (V, N), .012, fil="z", al=.83, seg=72); o.parent = base; return o
pleine = plaque("pleine", T); percee = plaque("percee", T + [(0., 0., RT)])
ZT = lambda r: np.interp(r * 1e3, [0, .05, .55, 1.15, 1.55, 1.56, 9], [0, 0, 1.2, 2.6, 3.8, 3.9, 3.9]) * 1e-3               # profil du bout de la mèche (voir meche())
na = 72; an = np.arange(na) * TAU / na; ra = np.r_[0, .0002, .0006, .0011, .00155, .0016, np.linspace(.0024, RT + .00035, 10)]; CR = np.repeat(ra, na); X0, Z0 = CR * np.tile(np.cos(an), len(ra)), CR * np.tile(np.sin(an), len(ra))
prof = lambda f: .0170 * ease(f, TA, TT, "linear") if f <= TT else .0170 - .062 * ease(f, TB, TB + 34, "smooth")       # profondeur de la pointe sous le dessus de la planche
def fond(f): d = min(prof(min(f, TT)), PE + .0039); return np.stack([X0, np.clip(d - ZT(CR), .00001, PE - .0002) if f > TC else np.maximum(d - ZT(CR), .00001) * (CR < .0018) + .00001, Z0], 1)
Vf = fond(0); bouchon = Vivant("bouchon", Vf, grille(len(ra), na)[:, ::-1], mb, fond, uv=np.stack([Z0, X0], 1) + .83 * 3.1, att={"bord": 0., "bout": 0., "al": .83}); bouchon.o.parent = base
martyr = bois_("martyr", "smoked_walnut_veneer", .8, (.34, .22, .14), (.5, .4), 0., .3, 1., .6, .2, 1.4); b = Bois(4); b.piece((.34, .20, .018), (-.02, .0, -PE - .0092), 0, .001); b.objet("martyr", martyr)

# ---- la vieille perceuse, floue derrière : table, colonne ; le fond de l'atelier (fenêtre bleue, éclats)
PC = perceuse((0, -AXE.y, -PLATEAU - PE - .0186), 0, False); PC["broche"].hide_render = True; PC["volant"].hide_render = True
def lueur(nom, u, v, D, l_, h_, coul, force):                             # carte lumineuse placée à l'image (u, v de 0 à 1) de la caméra du milieu du plan, à la distance D ; l_, h_ en fraction de la largeur
    o_, c_ = pose_cam(58); Q = (c_ - o_).to_track_quat("-Z", "Y"); W_ = 36. / E_("LENS", 60) * D; m, k = emission(nom, coul, force, False); o = link(quads(nom, [[(-l_ / 2 * W_, -h_ / 2 * W_, 0), (l_ / 2 * W_, -h_ / 2 * W_, 0), (l_ / 2 * W_, h_ / 2 * W_, 0), (-l_ / 2 * W_, h_ / 2 * W_, 0)]], m)); o.location = o_ + Q @ Vector(((u - .5) * W_, -(v - .5) * W_ * 201 / 480, -D)); o.rotation_euler = Q.to_euler(); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; return k
def fond_flou():
    for i, u in enumerate((.055, .165)): lueur("vitre%d" % i, u, -.02, 2.4, .085, .30, (.10, .19, .40), .15)
    lueur("mur", .5, .0, 3.2, 2.4, 1.2, (.085, .036, .014), .10)
    for i, (u, v, d, c, k) in enumerate(((.735, -.035, .010, (1., .58, .26), 1.5), (.860, -.015, .007, (1., .56, .24), 1.1), (.610, .000, .005, (1., .55, .22), .8), (.330, .010, .005, (1., .60, .28), .6))): lueur("eclat%d" % i, u, v, 1.5, d, d, c, k)

# ------------------------------------------------------------------ mèche et mandrin
axe = vide("broche"); ac = acier("acier_meche", (.66, .63, .58), (.15, .32), .10); M = meche("meche", 14.5, 110., 30., 40., ac); M.parent = axe; m_ = mandrin("mandrin", 5.4, axe); m_.location = (0, 0, .0600); TOUR = 15.                                    # images par tour

# ------------------------------------------------------------------ copeaux : matière blonde, mince, la lumière passe au travers
def bois_blond(nom, trans=.45, clair=(.86, .60, .39)):
    m = material(nom, clair, .62, 0., Specular_IOR_Level=.35); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); uv = uvco(m); al = attr(m, "al"); a = noise(m, etire(m, uv, (900, 160, 1)), 1., 4, .62); b_ = noise(m, etire(m, uv, (3200, 420, 1)), 1., 2, .55); c = mixc(m, remap(m, a, .30, .72), tuple(.74 * x for x in clair), tuple(min(1., 1.12 * x) for x in clair)); c = mixc(m, math_(m, "MULTIPLY", remap(m, b_, .60, .74), .45), c, (.36, .17, .08))
    v = math_(m, "MULTIPLY_ADD", al, .30, .82); c = mixc(m, 1., c, N_(m, "ShaderNodeCombineColor", {0: v, 1: math_(m, "POWER", v, 1.2), 2: math_(m, "POWER", v, 1.5)}).outputs[0], "MULTIPLY"); wire(m, c, "Base Color"); wire(m, bump(m, math_(m, "ADD", a, math_(m, "MULTIPLY", b_, .5)), .00012, .7), "Normal"); t = N_(m, "ShaderNodeBsdfTranslucent", {0: c}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: trans, 1: principled(m).outputs[0], 2: t}).outputs[0], out.inputs["Surface"]); return m
blond = bois_blond("blond"); pale = bois_blond("sciure", .25, (.80, .55, .36))
def boucle(g, L, w, r0, r1, pas, n=18, m=3):                             # petit ruban enroulé, centré ; axe y
    q = np.linspace(0, L, n); r = np.linspace(r0, r1, n) * (1 + .14 * np.sin(q / L * g.uniform(5, 12) + g.uniform(0, 6))); th = np.cumsum(np.r_[0, np.diff(q)] / r); C = np.stack([r * np.cos(th), pas * th / TAU, r * np.sin(th)], 1); la = w * np.clip(np.minimum(q / (.12 * L), (L - q) / (.18 * L)), .25, 1) * (1 + .10 * np.sin(q / L * 23)); v = np.linspace(-.5, .5, m); V = C[:, None] + np.stack([np.zeros((n, m)), la[:, None] * v, .05 * w * np.sin(v * 5 + th[:, None])], -1); V = V.reshape(-1, 3); return V - V.mean(0)
NG = 14; gab = np.stack([boucle(g, *((g.uniform(.009, .024), g.uniform(.0014, .0034), g.uniform(.0008, .0014), g.uniform(.0016, .0030), g.uniform(.0008, .0030)) if i % 3 else (g.uniform(.003, .007), g.uniform(.0006, .0014), g.uniform(.0014, .004), g.uniform(.002, .005), .0006))) for i in range(NG)]); FG = grille(18, 3, False)
def tourne(ax, an):                                                      # matrices (n, 3, 3)
    ax = ax / np.linalg.norm(ax, axis=1, keepdims=True); c, s_ = np.cos(an), np.sin(an); x, y, z = ax.T; C = 1 - c; return np.stack([np.stack([c + x * x * C, x * y * C - z * s_, x * z * C + y * s_], -1), np.stack([y * x * C + z * s_, c + y * y * C, y * z * C - x * s_], -1), np.stack([z * x * C - y * s_, z * y * C + x * s_, c + z * z * C], -1)], 1)
N = 230; naiss = np.sort(np.r_[g.uniform(TC + 1, TB + 5, N - 26), g.uniform(TB + 6, TB + 24, 26)]); qui = g.integers(0, NG, N); ech = g.uniform(.6, 1.25, N); flute = g.integers(0, 2, N) * math.pi + g.normal(0, .35, N); haut = g.gamma(1.5, .0085, N); Ax, W0 = g.normal(0, 1, (N, 3)), g.uniform(3, 11, N) * g.choice([-1, 1], N); yaw = g.uniform(0, TAU, N)
G_ = .62; SUB = 6; H = np.zeros((LAST + 3, N, 3)); H[:] = (0, 0, -9); ANG = np.zeros((LAST + 3, N)); POSE = np.full(N, 9e9); p = np.zeros((N, 3)); v = np.zeros((N, 3)); etat = np.zeros(N, int); ang = g.uniform(0, 6, N); tas = lambda r: .0052 * np.exp(-((r - .0105) / .0055) ** 2)
for q in range((LAST + 2) * SUB):
    f = q / SUB; dt = 1 / 24 / SUB; ph = -TAU * f / TOUR; n = (etat == 0) & (naiss <= f); etat[n] = 1; k = etat == 1
    if k.any():                                                          # dans la goujure : monte en tournant avec la mèche
        z = (f - naiss[k]) / 24 * .050; a = ph + flute[k] + TAU * z / .030; rr = .0066 + .0018 * np.minimum(1, z / .012); p[k] = np.stack([rr * np.cos(a), rr * np.sin(a), z + .0004], 1); L = np.nonzero(k)[0][z > haut[k]]
        if len(L): a = np.arctan2(p[L, 1], p[L, 0]); u = g.uniform(.035, .105, len(L)); t = -g.uniform(.03, .09, len(L)); v[L] = np.stack([u * np.cos(a) - t * np.sin(a), u * np.sin(a) + t * np.cos(a), g.uniform(.02, .13, len(L))], 1); etat[L] = 2
    k = etat == 2; v[k] *= math.exp(-1.7 * dt); v[k, 2] -= G_ * dt; p[k] += v[k] * dt; ang[k] += W0[k] * dt; r = np.hypot(p[:, 0], p[:, 1]); sol_ = .0013 * ech + tas(r) * min(1., max(0., (f - TC) / 26.)) * .8; sol_ = np.where(np.min([np.hypot(p[:, 0] - x, p[:, 1] - y) for x, y, _ in T], 0) < RT * .86, -.06, sol_); L = k & (p[:, 2] < sol_) & (v[:, 2] < 0); p[L, 2] = sol_[L]; etat[L] = 3; POSE[L] = f; v[L] *= .25
    k = etat == 3; v[k] *= math.exp(-9 * dt); p[k, :2] += v[k, :2] * dt
    for x, y, _ in T + [(0., 0., RT)]:                                     # au bord d'un trou : glisse dehors
        r = np.hypot(p[:, 0] - x, p[:, 1] - y); L = (etat == 3) & (p[:, 2] > 0) & (r < RT * 1.18); p[L, 0] += (p[L, 0] - x) / r[L] * .0004; p[L, 1] += (p[L, 1] - y) / r[L] * .0004
    if q % SUB == 0: i = q // SUB; H[i] = np.where((etat > 0)[:, None], p, (0, 0, -9)); ANG[i] = ang
couche = tourne(np.tile([[0., 0, 1]], (N, 1)), yaw)
def essaim(f):
    i = int(min(max(f, 0), LAST + 1)); A = tourne(Ax, ANG[i]); w = np.clip((f - POSE) / 5., 0, 1)[:, None, None]; w = w * w * (3 - 2 * w); A = A * (1 - w) + couche * w; u, _, vt = np.linalg.svd(A); A = u @ vt; return (np.einsum("nij,nkj->nki", A, gab[qui]) * ech[:, None, None] + H[i][:, None]).reshape(-1, 3)
nv = gab.shape[1]; Fe = (FG[None] + np.arange(N)[:, None, None] * nv).reshape(-1, 4); uve = (g.random((N, 1, 2)) * 3 + np.stack(np.meshgrid(np.linspace(0, .012, 18), np.linspace(0, .003, 3), indexing="ij"), -1).reshape(-1, 2)[None]).reshape(-1, 2); vol = Vivant("copeaux_vol", essaim(1), Fe, blond, essaim, uv=uve, att={"al": np.repeat(g.random(N), nv)})

# deux rubans qui sortent des goujures et s'enroulent autour de la mèche
def ruban(k, f0, f1, vz, Lmax, w, seed):
    h = np.random.default_rng(seed); n, m = 90, 5; u = np.linspace(0, 1, n); j1, j2 = h.uniform(0, 6, 2)
    def forme(f):
        t = (min(f, f1) - f0) / 24.; l = max(0., min(Lmax, vz * t)); e = u * l; up = .0004 + max(0., (f - f1)) / 24. * .02; ph = -TAU * f / TOUR + k * math.pi + .55; lib = np.clip(e / .030, 0, 1) ** 1.6; a = ph + TAU * e / .030 + lib * (.5 * np.sin(f * .22 + j1)); r = R * (.80 + .22 * np.clip(e / .008, 0, 1)) + .0052 * lib * (1 + .3 * np.sin(f * .17 + j2) * lib); z = e * (1 - .16 * lib) + up; bo = np.clip((e - l + .009) / .009, 0, 1) ** 2; z = z - .0035 * bo; r = r + .0022 * np.sin(bo * 2.6)
        C = np.stack([r * np.cos(a), r * np.sin(a), z], 1); rad = np.stack([np.cos(a), np.sin(a), np.zeros(n)], 1); la = w * np.clip(np.minimum(u * l / .004, 1), .1, 1) * np.clip((1 - u) * l / .006, .42, 1) * (1 + .07 * np.sin(u * l * 1500 + j1)); d = np.array([0, 0, .90])[None] + rad * (.44 + .25 * np.sin(e * 260 + j2))[:, None]; v = np.linspace(-.5, .5, m); V = C[:, None] + d[:, None] * (la[:, None] * v)[..., None] + rad[:, None] * (.00045 * np.sin(v * 5 + e[:, None] * 420))[..., None]
        if f <= f0: V = V * 0 + (0, 0, -9)
        return V.reshape(-1, 3)
    U = np.stack(np.broadcast_arrays(u[:, None] * Lmax * 3 + seed, np.linspace(-.5, .5, m) * w + seed * .3), -1).reshape(-1, 2); return Vivant("ruban%d" % k, forme(1), grille(n, m, False), blond, forme, uv=U, att={"al": .7 + .2 * k})
rub = [ruban(0, TC, TB, .034, .043, .0056, 3), ruban(1, TC + 3, TB, .030, .034, .0048, 8)]

# ------------------------------------------------------------------ le grand copeau (f02b_copeau.py) : celui que f03_salle reprend ; il pousse au bord du trou, puis saute et sort en haut à droite
def copeau_blond(nom, trans=.50, clair=(.97, .74, .57)):                 # même matière que copeau_blond() de f03_commun.py : le fil du bois court dans la longueur du ruban ; ici plus fin, car vu de tout près
    m = material(nom, clair, .55, 0., Specular_IOR_Level=.35); out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); uv = uvco(m); a = noise(m, etire(m, uv, (22, 900, 1)), 1., 4, .62); b_ = noise(m, etire(m, uv, (60, 3200, 1)), 1., 2, .55); c = mixc(m, remap(m, a, .30, .72), tuple(.74 * x for x in clair), tuple(min(1., 1.08 * x) for x in clair)); c = mixc(m, math_(m, "MULTIPLY", remap(m, b_, .60, .74), .40), c, (.52, .29, .14))
    wire(m, c, "Base Color"); wire(m, bump(m, math_(m, "ADD", a, math_(m, "MULTIPLY", b_, .5)), .00007, .6), "Normal"); t = N_(m, "ShaderNodeBsdfTranslucent", {0: mixc(m, .15, c, (1., .88, .80))}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: trans, 1: principled(m).outputs[0], 2: t}).outputs[0], out.inputs["Surface"]); return m          # ce qui traverse est plus pâle : la lumière franchit deux ou trois spires, sinon l'ombre vire à la moutarde
from f02b_copeau import Copeau, NC, MC
def cam_np(f): o_, c_ = pose_cam(f); return np.array(o_), np.array((c_ - o_).to_track_quat("-Z", "Y").to_matrix())
def net_np(f): o_, M_ = cam_np(f); return float(-((np.array((0, -.006, .004)) - o_) @ M_[:, 2]))
GC = Copeau(cam_np, net_np, 36. / E_("LENS", 60), TC + 6, TS); blond2 = copeau_blond("blond_grand", E_("GTR", .60)); gc = Vivant("grand_copeau", GC(TS), grille(NC, MC, False), blond2, GC, uv=GC.uv, att={"al": .9})

# ------------------------------------------------------------------ sciure et vieux copeaux déjà tombés
def grain(k): h = np.random.default_rng(300 + k); V = h.normal(0, 1, (8, 3)); V = V / np.linalg.norm(V, axis=1)[:, None] * (1, h.uniform(.3, .8), .35) * .5; import mathutils; d = delaunay = None; F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]; Q = np.array([(0, 0, .5), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, -.5)]) * (h.uniform(.35, .6), h.uniform(.2, .5), .4) + h.normal(0, .05, (6, 3)); o = npmesh("grain%d" % k, Q, np.array(F), pale, None, Q[:, :2] * .001 + h.random(2)); attribut(o, "al", np.full(6, h.random())); return o
gr = [grain(k) for k in range(6)]; n = 3600; r = np.abs(g.normal(0, .030, n)) + .0055; a = g.uniform(0, TAU, n); P1 = np.stack([r * np.cos(a), r * np.sin(a)], 1); P2 = np.concatenate([np.array([[i, j]]) * K.P * 1e-3 + g.normal(0, .011, (420, 2)) for i, j in K.TROUS_F]); P3 = g.uniform((-.13, -.09), (.13, .22), (3600, 2)); Q = np.concatenate([P1, P2, P3])
def libre(Q, marge=.0004): return np.all([np.hypot(Q[:, 0] - x, Q[:, 1] - y) > RT + marge for x, y, _ in T] + [np.hypot(Q[:, 0], Q[:, 1]) > .0010], 0)
Q = Q[libre(Q)]; n = len(Q); seme("grains", gr, np.c_[Q, np.full(n, .00012)], np.stack([g.uniform(-.4, .4, n), g.uniform(-.4, .4, n), g.uniform(0, TAU, n)], 1), g.lognormal(math.log(.00030), .45, n))
vc = []
for k in range(7): V = gab[k]; o = npmesh("vieux%d" % k, V, FG, blond, None, uve[:nv] + k * .3); attribut(o, "al", np.full(nv, g.random())); vc.append(o)
Q = np.concatenate([np.array([[i, j]]) * K.P * 1e-3 + g.normal(0, .017, (9, 2)) for i, j in K.TROUS_F] + [g.uniform((-.12, -.06), (.12, .20), (46, 2))]); Q = Q[libre(Q, .002) & (np.hypot(Q[:, 0], Q[:, 1]) > .013) & np.all([np.hypot(Q[:, 0] - i * K.P * 1e-3, Q[:, 1] - j * K.P * 1e-3) > .012 for i, j in K.CROIX], 0)]; n = len(Q); seme("vieux_copeaux", vc, np.c_[Q, np.full(n, .0014)], np.stack([g.uniform(-.3, .3, n), g.uniform(-.3, .3, n), g.uniform(0, TAU, n)], 1), g.uniform(.6, 1.1, n))

# ------------------------------------------------------------------ lumière : l'ampoule nue, basse, au fond à droite ; la nuit bleue, très faible, à gauche
la, le = RAD(E_("LAZ", 52)), RAD(E_("LEL", 14)); dl = E_("LDI", .30); pl = Vector((math.cos(le) * math.sin(la), math.cos(le) * math.cos(la), math.sin(le))) * dl; AMPB = pl + Vector((0, 0, .01)); l = bpy.data.lights.new("ampoule", "POINT"); l.energy, l.color, l.shadow_soft_size = E_("WATT", 2.7), (1., .76, .49), .021; amp = link(bpy.data.objects.new("ampoule", l)); amp.location = AMPB
froid = area((-.55, .30, .34), (0, 0, 0), .34, .60, (.36, .58, 1.), "nuit"); retour = area((-.10, -.60, .60), (0, 0, .01), .70, .085, (1., .66, .40), "retour")                       # retour : le mur clair derrière la caméra
def carte(nom, p, c, l_, h_, coul, force): m, k = emission(nom, coul, force, False); o = reflet_seul(link(quads(nom, [[(-l_ / 2, -h_ / 2, 0), (l_ / 2, -h_ / 2, 0), (l_ / 2, h_ / 2, 0), (-l_ / 2, h_ / 2, 0)]], m))); viser(o, p, c); return k
c_ = (0, 0, .03); carte("r_chaud", (.42, .10, .20), c_, .10, .55, (1., .62, .30), 3.4); carte("r_froid", (-.42, .12, .16), c_, .13, .50, (.36, .58, 1.), 1.1); carte("r_face", (.06, -.50, .30), c_, .36, .22, (1., .66, .40), .42); carte("r_fond", (-.05, .55, .22), c_, .22, .30, (1., .60, .30), .45)
w = bpy.data.worlds.new("nuit"); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"].inputs; bg[0].default_value = (.05, .08, .16, 1); bg[1].default_value = .05

# ------------------------------------------------------------------ caméra et mouvement
cam = camera(E_("LENS", 60), E_("FST", 5.6))
def animate(f):
    d = prof(f); z = -d if f >= TA else .024 * (1 - ease(f, -14, TA, "smooth")) ; axe.location = (0, 0, z); axe.rotation_euler = (0, 0, -TAU * f / TOUR)
    neuf = f >= TC; pleine.location = (0, 5, 0) if neuf else (0, 0, 0); percee.location = (0, 0, 0) if neuf else (0, 5, 0); bouchon.o.location = (0, 0, 0) if f < TT - 1 and neuf else (0, 5, 0)
    o_, c_ = pose_cam(f); aim(cam, o_, c_, lens=E_("LENS", 60), focus=Vector((0, -.006, .004)), shake=.12, f=f)
fond_flou(); vivre(); run(NOM, LAST, animate, [cam, axe, pleine, percee, bouchon.o], bounces=(5, 3, 3, 3, 10))
