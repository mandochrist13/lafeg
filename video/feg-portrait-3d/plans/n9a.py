"""Plan n9a « Porter la voix » : une grande salle de conférence, la nuit ; un homme de dos, au pupitre. Quand il porte la voix, les anneaux des micros s'allument, rang après rang. (24 i/s, 107 images)
Trois passes : la salle (images <n>.exr), la lumière des anneaux (anneaux/<n>.exr), l'orateur et son pupitre (homme/<n>.exr, fond transparent, toutes les images). n9a_fini.py les assemble,
allume les rangs, dessine les anneaux et fait la mise au point. Mesures, calendrier, caméra : n9a_commun.py."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
from b3d import *
import numpy as np, n9a_commun as C
from n9a_commun import SOL, YC, N, PAS, rayon, gradin, troncons, OUV, ALLEE
S = reset(); rng = np.random.default_rng(9); LAST = C.LAST; E_ = lambda k, d: float(os.environ.get(k, d)); A_ = parse(); T0 = time.time()
S.render.use_texture_cache = S.render.use_auto_generate_texture_cache = True                       # textures filtrées selon la distance


# ================================================================ outils
def nd(t, typ, ent=None, **pr):
    n = t.nodes.new(typ)
    for k, v in pr.items(): setattr(n, k, v)
    for k, v in (ent or {}).items():
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v
    return n
def maille(nom, V, F, mat=None, uv=None, lisse=False, lier=True):
    """F : (M, 4) quadrilatères, ou liste de polygones ; uv : une paire par coin (M, 4, 2)"""
    me = bpy.data.meshes.new(nom); V = np.asarray(V, np.float32); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    if isinstance(F, np.ndarray): li, lt = F.astype(np.int32).ravel(), np.full(len(F), F.shape[1], np.int32)
    else: li, lt = np.concatenate([np.asarray(f, np.int32) for f in F]), np.array([len(f) for f in F], np.int32)
    me.loops.add(len(li)); me.loops.foreach_set("vertex_index", li); me.polygons.add(len(lt)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(lt)[:-1]].astype(np.int32)); me.update(calc_edges=True)
    if uv is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    if lisse: me.polygons.foreach_set("use_smooth", [True] * len(lt))
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    return link(o) if lier else o
def fusion(L):
    """[(V, F, uv)] → un seul maillage"""
    V, F, U, k = [], [], [], 0
    for v, f, u in L: V.append(v); F.append(f + k); U.append(u); k += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(U)
def arc(prof, R, a0, a1, z0, pas=.30, ferme=True, bouts=True, du=0.0):
    """profil (r, z) tiré le long d'un arc de rayon R autour de (0, YC) ; UV en mètres : longueur d'arc, périmètre"""
    p = np.asarray(prof, float); m = len(p); n = max(2, int(math.ceil((a1 - a0) * R / pas)) + 1); a = np.linspace(a0, a1, n); r = R + p[:, 0]
    V = np.stack([np.sin(a)[:, None] * r, YC + np.cos(a)[:, None] * r, np.broadcast_to(z0 + p[:, 1], (n, m))], -1).reshape(-1, 3); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[p, p[:1]], axis=0).T))]; q = m if ferme else m - 1
    i, j = np.meshgrid(np.arange(n - 1), np.arange(q), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (j + 1) % m; F = np.stack([i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j], 1); x = a * R + du
    U = np.stack([np.c_[x[i], s[j]], np.c_[x[i], s[j + 1]], np.c_[x[i + 1], s[j + 1]], np.c_[x[i + 1], s[j]]], 1)
    if ferme and bouts:                                                      # bouts fermés par des bandes de quadrilatères (profil en vis-à-vis)
        h = m // 2; b = np.array([(t, t + 1, m - 2 - t, m - 1 - t) for t in range(h - 1)]); F = np.r_[F, b, (b + (n - 1) * m)[:, ::-1]]; g = np.stack([p[b][..., 0] + x[0], p[b][..., 1]], -1); U = np.concatenate([U, g, g[:, ::-1]])
    return V, F, U
def pave(c, h, rz=0.0, b=.004):
    """boîte à arêtes abattues : centre, demi-tailles, rotation autour de Z"""
    h = np.asarray(h, float); s = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); V = np.concatenate([s * (h - b * np.array(m)) for m in ((0, 1, 1), (1, 0, 1), (1, 1, 0))]); F = []
    q = lambda ax, sg: [i for i in range(8) if s[i][ax] == sg]
    for ax in range(3):
        for sg in (-1, 1): a, b_, c_, d = q(ax, sg); f = [a, b_, d, c_]; F.append([8 * ax + i for i in (f if (sg > 0) == (ax != 1) else f[::-1])])
    for ax in range(3):                                                     # chanfreins des 12 arêtes
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for su in (-1, 1):
            for sv in (-1, 1): i0, i1 = [i for i in range(8) if s[i][u] == su and s[i][v] == sv]; f = [8 * u + i0, 8 * u + i1, 8 * v + i1, 8 * v + i0]; F.append(f if su * sv > 0 else f[::-1])
    co, si = math.cos(rz), math.sin(rz); W = V.copy(); W[:, 0], W[:, 1] = V[:, 0] * co - V[:, 1] * si, V[:, 0] * si + V[:, 1] * co; F = np.array(F); n = V[F]; ax = np.argmax(np.abs(np.cross(n[:, 1] - n[:, 0], n[:, 2] - n[:, 0])), 1); U = np.stack([np.delete(n[i], ax[i], 1) for i in range(len(F))])
    return W + np.asarray(c), F, U
def tour(prof, n=24, ferme=False):
    """solide de révolution autour de Z : profil (rayon, z)"""
    p = np.asarray(prof, float); m = len(p); a = np.arange(n) / n * math.tau; V = np.stack([np.cos(a)[:, None] * p[:, 0], np.sin(a)[:, None] * p[:, 0], np.broadcast_to(p[:, 1], (n, m))], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(m if ferme else m - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); i2, j2 = (i + 1) % n, (j + 1) % m
    F = np.stack([i * m + j, i2 * m + j, i2 * m + j2, i * m + j2], 1); return V, F, np.zeros((len(F), 4, 2))
def tube(P, r, n=10, bouts=True):
    """tube le long d'une ligne de points ; r : rayon ou liste de rayons"""
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T[0], (.3, .9, .2)); u /= np.linalg.norm(u); V = []
    for p, t, q in zip(P, T, r): u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); a = np.arange(n) / n * math.tau; V.append(p + q * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
    i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(n), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (j + 1) % n; F = np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], 1); return np.concatenate(V), F, np.zeros((len(F), 4, 2))
def place(L, M):
    """déplace un morceau (V, F, uv) par une matrice"""
    M = np.array(M); return L[0] @ M[:3, :3].T + M[:3, 3], L[1], L[2]
def sans(o, **k):
    for a, v in k.items(): setattr(o, "visible_" + a, v)
    return o


# ================================================================ matières de la salle
def bois(nom, teinte, rug=(.30, .30), vernis=.35, taille=1.6, tex="okoume_veneer"):
    m = pbr(nom, tex, taille, "UV", .5, rug, teinte); p = principled(m); p.inputs["Coat Weight"].default_value = vernis; p.inputs["Coat Roughness"].default_value = .16; return m
BOIS_T = bois("table", (.42, .34, .28)); BOIS_F = bois("facade", (.34, .27, .22), (.36, .3), .15); BOIS_M = bois("mur", (.40, .30, .22), (.40, .3), .1, 2.4)
MOQ = material("moquette", (.020, .026, .040), .95); PARQ = bois("parquet", (.30, .24, .20), (.22, .3), .5, 2.0); NOIR = material("noir", (.012, .012, .013), .38); TIGE = material("tige", (.035, .035, .038), .32, .6); ASSISE = material("assise", (.030, .034, .050), .62); PAPIER = material("papier_salle", (.62, .60, .55), .8)

# ================================================================ la salle
SALLE = []
def salle(o, **k): SALLE.append(sans(o, **k)); return o
# gradins : une seule nappe en escalier
pr = [(-3.2, SOL)]
for i in range(N): r = rayon(i) - .36; pr += [(r, gradin(i)), (r + PAS, gradin(i))]
v, f, u = arc(pr, 0.0, -OUV - .12, OUV + .12, 0.0, ferme=False); n_ = 90; a_ = np.linspace(-OUV - .12, OUV + .12, n_)
def nappe(prof, a):
    p = np.asarray(prof, float); m, n = len(p), len(a); V = np.stack([np.sin(a)[:, None] * p[:, 0], YC + np.cos(a)[:, None] * p[:, 0], np.broadcast_to(p[:, 1], (n, m))], -1).reshape(-1, 3); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    return V, np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], 1), np.stack([np.c_[a[i] * 8, s[j]], np.c_[a[i] * 8, s[j + 1]], np.c_[a[i + 1] * 8, s[j + 1]], np.c_[a[i + 1] * 8, s[j]]], 1)
v, f, u = nappe(pr[1:], a_); salle(maille("gradins", v, f, MOQ, u))
salle(maille("parterre", [(-22, 1.2, SOL), (22, 1.2, SOL), (22, 8.2, SOL), (-22, 8.2, SOL)], np.array([(0, 1, 2, 3)]), PARQ, [[(-22, 0), (22, 0), (22, 7), (-22, 7)]]))
# tables : dessus et façade
dessus = [(-.27, .708), (.225, .708), (.232, .715), (.232, .733), (.225, .74), (-.27, .74), (-.278, .732), (-.278, .716)]; facade = [(-.245, .03), (-.222, .03), (-.222, .708), (-.245, .708)]
LT, LF = [], []
for i in range(N):
    for a, b in troncons(i): LT.append(arc(dessus, rayon(i), a, b, gradin(i), .28, du=rng.uniform(0, 9))); LF.append(arc(facade, rayon(i), a + .02 / rayon(i), b - .02 / rayon(i), gradin(i), .28, du=rng.uniform(0, 9)))
salle(maille("tables", *(lambda t: (t[0], t[1], BOIS_T, t[2]))(fusion(LT)))); salle(maille("facades", *(lambda t: (t[0], t[1], BOIS_F, t[2]))(fusion(LF))))

# micros : socle, tige, tête (les anneaux sont dessinés en finition)
Q = C.P_; I, A, PL = Q["rang"], Q["a"], ~Q["vide"]; NP = len(I); base = C.monde(rayon(I), A, gradin(I)); anneau = C.ANNEAUX
soc = maille("socle", *pave((0, 0, .751), (.045, .032, .011), 0, .004)[:2], NOIR, lier=False); LM, LH = [], []
for k in range(NP):
    p1 = anneau[k]; b = C.monde(np.array(rayon(I[k]) - .115), np.array(A[k]), gradin(I[k]) + .755); t = np.linspace(0, 1, 7)[:, None]; mid = np.array([b[0], b[1], p1[2] - .06]); P = (1 - t) ** 2 * b + 2 * t * (1 - t) * mid + t ** 2 * p1; LM.append(tube(P, .0036, 6)); d = P[-1] - P[-2]; d /= np.linalg.norm(d); LH.append(tube([p1 + d * s for s in (-.004, .0, .012, .040, .046)], [.006, .0085, .0088, .0085, .004], 8))
v, f, u = fusion(LM); salle(maille("tiges", v, f, TIGE, None, True)); v, f, u = fusion(LH); TETES = salle(maille("capsules", v, f, NOIR, None, True), shadow=False)
v, f, u = fusion([pave(C.monde(np.array(rayon(I[k]) - .115), np.array(A[k]), gradin(I[k]) + .751), (.045, .030, .011), -A[k], .004) for k in range(NP)]); salle(maille("socles", v, f, NOIR))

# personnes
def buste_simple(graine):
    g = np.random.default_rng(graine); L = []
    def boule(c, r, n=18, m=12):
        t = np.linspace(-math.pi / 2, math.pi / 2, m); v, f, u = tour(np.c_[np.maximum(np.cos(t), .02), np.sin(t)], n); return v * r + c, f, u
    L += [boule((0, -.02, 1.23), (.078, .098, .118)), boule((0, 0, 1.09), (.055, .055, .10)), boule((0, .03, .84), (.19 + .02 * g.random(), .115, .27)), boule((0, .02, .985), (.215, .09, .085))]
    for s in (-1, 1): L += [tube([(s * .20, .02, 1.0), (s * .26, -.05, .80), (s * .22, -.30, .775), (s * .08, -.40, .77)], [.055, .05, .042, .03], 10)]
    return fusion(L)
def gens():
    p = LIB + "/n9a/gens.npz"; HAB = [material("habit_%d" % k, c, .8) for k, c in enumerate(((.010, .012, .020), (.016, .016, .018), (.35, .36, .40), (.07, .012, .015), (.02, .05, .10)))]
    return [maille("buste%d" % k, *buste_simple(k)[:2], HAB[k % 5], None, True, lier=False) for k in range(10)]
G_ = gens(); k = np.flatnonzero(PL); al = Q["alea"][k]; pos = C.monde(rayon(I[k]) + C.TETE_R + (al[:, 0] - .5) * .08, A[k] + (al[:, 1] - .5) * .08 / rayon(I[k]), gradin(I[k])); vers = np.arctan2(-pos[:, 0], pos[:, 1]); rz = .6 * vers + .4 * (-A[k]) + (al[:, 2] - .5) * .30; e = .95 + .10 * al[:, 3]
o = scatter("public", G_, pos, rz, np.c_[e, e, .96 + .08 * al[:, 2]]); salle(o)
# fauteuils
v1 = pave((0, .30, .80), (.235, .030, .20), 0, .02); v2 = pave((0, .05, .47), (.24, .23, .045), 0, .02); fa = maille("fauteuil_src", *fusion([v1, v2])[:2], ASSISE, lier=False)
salle(scatter("fauteuils", [fa], C.monde(rayon(I) + .42, A, gradin(I)), -A + (Q["alea"][:, 3] - .5) * .3 * (1 + 2 * Q["vide"]), pick=np.zeros(NP, int)))

# mur du fond, portes, régie
RF = rayon(N - 1) + PAS + .55; ZF = gradin(N - 1); salle(maille("palier", *(lambda t: (t[0], t[1], MOQ, t[2]))(nappe([(rayon(N - 1) + PAS - .36, ZF), (RF + .3, ZF)], a_))))
v, f, u = nappe([(RF, ZF), (RF, ZF + 7)], a_); salle(maille("mur_fond", v, f, BOIS_M, u))
salle(maille("plafond", *(lambda t: (t[0], t[1], MOQ, t[2]))(nappe([(-6, 9.2), (RF, 9.2)], a_))))
def emission(nom, c, e): m = material(nom, (0, 0, 0)); p = principled(m); p.inputs["Emission Color"].default_value = (*c, 1); p.inputs["Emission Strength"].default_value = e; return m
def panneau(nom, R, a, z0, z1, l, mat):
    c, s = math.cos(a), math.sin(a); x, y = R * s, YC + R * c; h = l / 2; return salle(maille(nom, [(x - h * c, y + h * s, z0), (x + h * c, y - h * s, z0), (x + h * c, y - h * s, z1), (x - h * c, y + h * s, z1)], np.array([(0, 1, 2, 3)]), mat))
panneau("porte_jour", RF - .03, ALLEE + .010, ZF, ZF + 2.25, .55, emission("foyer", (1, .74, .46), 3.0))

# ================================================================ lumière de la salle
LAMPES_S, LAMPES_A = [], []
def lampe(o, L): L.append(o); return o
lampe(area((0, YC + RF - 1.5, 8.3), (0, 9, 0), 16, E_("BLEU", 420), (.42, .60, 1.0), "contre_bleu", size_y=1.2), LAMPES_S)
lampe(area((0, 6, 9.0), (0, 13, 0), 10, E_("BLEU2", 90), (.36, .52, 1.0), "plafond_bleu", size_y=8), LAMPES_S)
a = ALLEE; lampe(area((RF * .985 * math.sin(a), YC + RF * .985 * math.cos(a), ZF + 1.2), (6, 12, 0), .55, 55, (1, .74, .46), "porte", size_y=2.1), LAMPES_S)
for k in np.flatnonzero(PL | (Q["f"] < 0)):
    l = bpy.data.lights.new("anneau", "POINT"); l.energy, l.color, l.shadow_soft_size = 1.0, (1, .52, .13), .012; o = bpy.data.objects.new("anneau", l); o.location = anneau[k]; lampe(link(o), LAMPES_A)
W = bpy.data.worlds.new("nuit"); S.world = W; W.use_nodes = True; bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.30, .45, 1, 1); bg.inputs[1].default_value = .004

# ================================================================ l'orateur et son pupitre
HOMME, LAMPES_H = [], []
def orateur():
    e = link(bpy.data.objects.new("orateur", None))
    for o in append(os.path.join(LIB, "human", "homme.blend")).values():
        link(o); HOMME.append(o)
        if o.parent is None: o.parent = e
        for m in o.modifiers:
            if m.type == "SUBSURF": m.levels = m.render_levels = 1
    return e
HOM = orateur()
pup = [pave((0, .53, 1.10), (.36, .24, .018), 0, .006), pave((0, .60, .56), (.30, .16, .55), 0, .01)]
v, f, u = fusion(pup); HOMME.append(maille("pupitre", v, f, BOIS_T, u))
for s in (-1, 1): HOMME.append(maille("col_de_cygne", *tube([(s * .17, .70, 1.12), (s * .17, .70, 1.25), (s * .15, .66, 1.36), (s * .11, .58, 1.42)], .005, 10)[:2], TIGE, None, True)); HOMME.append(maille("bonnette", *tube([(s * .11, .58, 1.42), (s * .108, .576, 1.424), (s * .095, .55, 1.44), (s * .085, .53, 1.45), (s * .083, .527, 1.452)], [.008, .016, .019, .016, .006], 16)[:2], NOIR, None, True))
HOMME.append(maille("estrade", [(-9, -7, 0), (9, -7, 0), (9, 1.15, 0), (-9, 1.15, 0)], np.array([(0, 1, 2, 3)]), PARQ, [[(-9, -7), (9, -7), (9, 1), (-9, 1)]]))
l = bpy.data.lights.new("poursuite", "SPOT"); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = E_("POURSUITE", 90000), (1, .80, .56), math.radians(6.5), .35, .16; o = bpy.data.objects.new("poursuite", l); o.location = C.POURSUITE; o.rotation_euler = (Vector((0, .1, 1.25)) - Vector(C.POURSUITE)).to_track_quat("-Z", "Y").to_euler(); lampe(link(o), LAMPES_H)
lampe(area((-3.2, -3.5, 3.6), (0, 0, 1.4), 2.6, E_("DOS", 16), (.42, .60, 1.0), "dos_bleu"), LAMPES_H); lampe(area((0, 10, 6), (0, 0, 1.4), 8, E_("FACE", 130), (.46, .62, 1.0), "salle_bleue", size_y=3), LAMPES_H)

# ================================================================ caméra et passes
CAM = camera(lens=C.FOCALE, clip=(.05, 200))
def animate(f):
    p, v, foc = C.chemin(f); aim(CAM, p, v, shake=.45, f=f); CAM.data.dof.focus_distance = foc
def passe(nom):
    s_, a_, h_ = nom == "salle", nom == "anneaux", nom == "homme"
    for o in SALLE: o.hide_render = h_
    for o in HOMME: o.hide_render = not h_
    for o in LAMPES_S: o.hide_render = not s_
    for o in LAMPES_A: o.hide_render = not a_
    for o in LAMPES_H: o.hide_render = not h_
    bg.inputs[1].default_value = .004 if s_ else 0. if a_ else .010; S.render.film_transparent = h_
def before(out):
    """les deux passes supplémentaires, avant celle de la salle"""
    fr = [int(x) for x in A_.still.split(",")] if A_.still else (lambda a, b: (list(range(a, b + 1, A_.step)), list(range(a, b + 1, 1 if A_.step <= 2 else A_.step))))(*(int(x) for x in A_.frames.split("-"))) if A_.frames else [1]
    for nom, L, spp in (("homme", fr[1] if isinstance(fr, tuple) else fr, 2), ("anneaux", fr[0] if isinstance(fr, tuple) else fr, 1)):
        passe(nom); d = os.path.join(out, nom); os.makedirs(d, exist_ok=True); S.cycles.samples = int(A_.spp * spp)
        for f in L:
            p = "%s/%04d.exr" % (d, f)
            if os.path.exists(p) and not A_.force and not A_.still: continue
            S.frame_set(f); S.render.filepath = p[:-4] + "_part"; t = time.time()
            with turn(): t1 = time.time(); bpy.ops.render.render(write_still=True); t2 = time.time()
            os.replace(p[:-4] + "_part.exr", p); print("IMAGE n9a/%s %d : %.1f s de calcul, %.1f s d'attente" % (nom, f, t2 - t1, t1 - t), flush=True)
    passe("salle"); S.cycles.samples = A_.spp
print("INFO sommets : %d k ; places : %d ; préparation %.1f s" % (sum(len(o.data.vertices) for o in S.objects if o.type == "MESH") // 1000, NP, time.time() - T0), flush=True)
run("n9a", LAST, animate, [CAM], bounces=(4, 2, 2, 2, 4), before=before)
