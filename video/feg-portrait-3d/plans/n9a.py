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
def matiere_gens(nom, palette, motif=False):
    """une seule matière pour toutes les variantes : peau, cheveux, foulard, étoffe et chemise par attributs de sommet ; teintes tirées au sort pour chaque personne"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; p = principled(m); at = nd(t, "ShaderNodeAttribute", attribute_name="part"); q = nd(t, "ShaderNodeSeparateColor", {0: at.outputs["Color"]}); tissu = at.outputs["Alpha"]; coul = nd(t, "ShaderNodeAttribute", attribute_name="coul"); rnd = nd(t, "ShaderNodeObjectInfo").outputs["Random"]
    M = lambda op, a, b=0., c=0.: nd(t, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op).outputs[0]; alea = lambda k: M("FRACT", M("MULTIPLY_ADD", rnd, k, .137))
    def rampe(v, C_):
        r = nd(t, "ShaderNodeValToRGB", {0: v}); e = r.color_ramp; e.interpolation = "CONSTANT"; e.elements[0].position, e.elements[0].color = 0, (*C_[0], 1); e.elements[1].position, e.elements[1].color = 1 / len(C_), (*C_[1], 1)
        for k in range(2, len(C_)): x = e.elements.new(k / len(C_)); x.color = (*C_[k], 1)
        return r.outputs[0]
    def mix(f, a, b, mode="MIX"):
        n = nd(t, "ShaderNodeMix", {0: f}, data_type="RGBA", blend_type=mode)
        for k, v in ((6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
            else: n.inputs[k].default_value = (*v, 1)
        return n.outputs[2]
    etoffe = rampe(alea(7.31), palette)
    if motif:                                                                # une étoffe sur quatre est imprimée (pagne) : grands motifs, deux tons
        g = nd(t, "ShaderNodeTexCoord").outputs["Object"]; v = nd(t, "ShaderNodeTexVoronoi", {"Vector": g, "Scale": 17.0, "Randomness": .35}).outputs["Distance"]; f = M("MULTIPLY", M("GREATER_THAN", alea(23.7), .68), M("GREATER_THAN", M("FRACT", M("MULTIPLY", v, 2.6)), .52)); etoffe = mix(f, etoffe, rampe(alea(41.3), [(.62, .36, .05), (.55, .50, .42), (.02, .10, .22), (.42, .06, .03)]))
    peau = mix(alea(13.9), (.135, .070, .042), (.040, .021, .014)); chemise = mix(1., coul.outputs["Color"], rampe(alea(17.7), [(.86, .86, .86), (.50, .62, .84), (.80, .66, .64), (.70, .64, .52), (.10, .13, .20), (.62, .66, .70), (.045, .045, .05), (.36, .46, .62)]), "MULTIPLY"); c = mix(tissu, chemise, mix(1., coul.outputs["Color"], etoffe, "MULTIPLY")); c = mix(q.outputs[1], c, (.010, .009, .009)); c = mix(q.outputs[2], c, rampe(alea(5.7), [(.30, .03, .04), (.05, .02, .16), (.42, .22, .04), (.02, .12, .10)]))
    v = nd(t, "ShaderNodeValue"); v.outputs[0].default_value = 1.0; v.name = "PEAU"; c = mix(q.outputs[0], c, mix(1., peau, nd(t, "ShaderNodeCombineColor", {0: v.outputs[0], 1: v.outputs[0], 2: v.outputs[0]}).outputs[0], "MULTIPLY")); t.links.new(c, p.inputs["Base Color"]); t.links.new(M("MULTIPLY_ADD", q.outputs[0], -.32, .82), p.inputs["Roughness"]); p.inputs["Sheen Weight"].default_value = .12; return m
def gens():
    d = LIB + "/n9a"; H = matiere_gens("hommes", [(.012, .017, .042), (.028, .028, .031), (.010, .010, .012), (.045, .029, .019), (.075, .076, .082), (.016, .030, .080), (.020, .020, .024), (.13, .115, .095)]); F = matiere_gens("femmes", [(.110, .014, .028), (.012, .060, .042), (.018, .034, .16), (.014, .014, .017), (.34, .30, .25), (.26, .11, .025), (.20, .018, .09), (.030, .030, .036)], True); L = []
    for f in sorted(x for x in os.listdir(d) if x.startswith("g_") and x.endswith(".npz")):
        z = np.load(d + "/" + f); c = np.where(z["h"][:, None], np.clip(z["c"], 0, 3), 1.0); o = maille(f[:-4], z["v"], z["f"], F if z["femme"] else H, None, True, lier=False); me = o.data; me.validate()
        for nom, v in (("part", z["a"]), ("coul", np.c_[c, np.ones(len(c))])): me.attributes.new(nom, "FLOAT_COLOR", "POINT").data.foreach_set("color", v.astype(np.float32).ravel())
        o["femme"] = bool(z["femme"]); L.append(o)
    return L, [H, F]
G_, GMAT = gens(); k = np.flatnonzero(PL); al = Q["alea"][k]; fem = np.array([o["femme"] for o in G_]); g2 = np.random.default_rng(31); choix = np.zeros(len(k), int); prev = {}
for j, q in enumerate(k):                                                    # une femme sur trois ; jamais deux fois la même variante côte à côte ni juste derrière
    vois = [prev.get(q - 1), prev.get(q - 2)] + [prev.get(p) for p in np.flatnonzero((I == I[q] - 1) & (np.abs(A - A[q]) * rayon(I[q]) < 1.1))]; C_ = [n for n in np.flatnonzero(fem == (al[j, 4] < .35)) if n not in vois]; choix[j] = prev[q] = g2.choice(C_)
pos = C.monde(rayon(I[k]) + C.TETE_R + (al[:, 0] - .5) * .10, A[k] + (al[:, 1] - .5) * .10 / rayon(I[k]), gradin(I[k]) - .012 * al[:, 5]); vers = np.arctan2(-pos[:, 0], pos[:, 1]); rz = .6 * vers + .4 * (-A[k]) + (al[:, 2] - .5) * .34; e = .95 + .09 * al[:, 3]; mir = np.where(g2.random(len(k)) < .5, -1, 1)
o = scatter("public", G_, pos, rz, np.c_[e * mir, e, .97 + .06 * al[:, 2]], pick=choix); salle(o)
# feuilles et verres d'eau sur les tables
def sur_table(k, r, dx, rz, L): p = C.monde(np.array(rayon(I[k]) + r), np.array(A[k] + dx / rayon(I[k])), gradin(I[k]) + .7405); return L[0] @ np.array(Matrix.Rotation(rz - A[k], 3, "Z")).T + p, L[1], L[2]
fe = pave((0, 0, .001), (.105, .1485, .0009), 0, .0002); ve = tour([(.0, .002), (.026, .002), (.030, .006), (.033, .115), (.0318, .115), (.029, .012), (.0, .012)], 14); LP, LV = [], []
for q in np.flatnonzero(PL):
    h = Q["alea"][q]; r_ = np.random.default_rng(q)
    if h[4] > .25: LP.append(sur_table(q, .02 + .05 * r_.random(), .04 + .10 * r_.random(), r_.normal(0, .16), fe))
    if h[4] > .80: LP.append(sur_table(q, .03, -.20 + .05 * r_.random(), r_.normal(0, .3), place(fe, Matrix.Translation((0, 0, .001)))))
    if h[5] > .55: LV.append(sur_table(q, -.13 + .05 * r_.random(), (.20 + .06 * r_.random()) * (1 if h[3] > .4 else -1), 0, ve))
v, f, u = fusion(LP); salle(maille("papiers", v, f, PAPIER, u)); VER = bpy.data.materials.new("verre_mince"); VER.use_nodes = True; t = VER.node_tree; t.nodes.clear(); t.links.new(nd(t, "ShaderNodeMixShader", {0: nd(t, "ShaderNodeMapRange", {0: nd(t, "ShaderNodeFresnel", {0: 1.5}).outputs[0], 1: 0., 2: 1., 3: .03, 4: 1.}).outputs[0], 1: nd(t, "ShaderNodeBsdfTransparent", {0: (.86, .90, .92, 1)}).outputs[0], 2: nd(t, "ShaderNodeBsdfGlossy", {"Roughness": .03}).outputs[0]}).outputs[0], nd(t, "ShaderNodeOutputMaterial").inputs[0]); v, f, u = fusion(LV); salle(maille("verres", v, f, VER, None, True), shadow=False)
# fauteuils
v1 = pave((0, .30, .80), (.235, .030, .20), 0, .02); v2 = pave((0, .05, .47), (.24, .23, .045), 0, .02); fa = maille("fauteuil_src", *fusion([v1, v2])[:2], ASSISE, lier=False)
salle(scatter("fauteuils", [fa], C.monde(rayon(I) + .42, A, gradin(I)), -A + (Q["alea"][:, 3] - .5) * .3 * (1 + 2 * Q["vide"]), pick=np.zeros(NP, int)))

# marches des allées et leur filet de lumière
LS, LN = [], []
for sg in (-1, 1):
    for i in range(N - 1):
        h = gradin(i + 1) - gradin(i); R = rayon(i) - .36 + PAS; a = sg * ALLEE; c_ = C.monde(np.array(R - .15), np.array(a), gradin(i) + h / 4); LS.append(pave(c_, (C.LARG_A - .01, .15, h / 4), -a, .006))
        for r, z in ((R - .302, gradin(i) + h / 2 - .022), (R - .004, gradin(i + 1) - .022)): LN.append(pave(C.monde(np.array(r), np.array(a), z), (C.LARG_A - .05, .0025, .004), -a, .0008))
def emission(nom, c, e): m = material(nom, (0, 0, 0)); p = principled(m); p.inputs["Emission Color"].default_value = (*c, 1); p.inputs["Emission Strength"].default_value = e; return m
salle(maille("marches", *(lambda t: (t[0], t[1], MOQ, t[2]))(fusion(LS)))); FILET = emission("filet_marche", (1, .66, .34), E_("MARCHES", .16)); v, f, u = fusion(LN); salle(maille("filets", v, f, FILET))
# mur du fond à lames, portes au bout des allées
RF, ZF = C.RF, C.ZF; salle(maille("palier", *(lambda t: (t[0], t[1], MOQ, t[2]))(nappe([(rayon(N - 1) + PAS - .36, ZF), (RF + .3, ZF)], a_)))); LARG_P, HAUT_P = .82, 2.15
trous = [(s_ * ALLEE - LARG_P / RF, s_ * ALLEE + LARG_P / RF) for s_ in (-1, 1)]; bords = [-OUV - .1, trous[0][0], trous[0][1], trous[1][0], trous[1][1], OUV + .1]; LM_, LB = [], []
for a, b in zip(bords[::2], bords[1::2]): LM_.append(nappe([(RF, ZF), (RF, ZF + 7)], np.linspace(a, b, max(3, int((b - a) * RF / .5)))))
for a, b in trous: LM_.append(nappe([(RF, ZF + HAUT_P), (RF, ZF + 7)], np.linspace(a, b, 4)))
for a in np.arange(-OUV, OUV, .125 / RF):
    ds = [abs(a - s_ * ALLEE) * RF for s_ in (-1, 1)]; z0 = ZF + .10 if min(ds) > LARG_P + .10 else ZF + HAUT_P + .10; LB.append(pave(C.monde(np.array(RF - .025), np.array(a), (z0 + ZF + 7) / 2), (.030, .022, (ZF + 7 - z0) / 2), -a, .003))
v, f, u = fusion(LM_); salle(maille("mur_fond", v, f, material("mur_noir", (.022, .018, .015), .8), u)); v, f, u = fusion(LB); salle(maille("lames", v, f, BOIS_M, u[:, :, ::-1]))
def au_mur(a, x, y, z): c, s_ = math.cos(a), math.sin(a); return (RF * s_ + x * c + y * s_, YC + RF * c - x * s_ + y * c, ZF + z)
LO, HU = [], []
for sg, ang in ((-1, (6, 38)), (1, (1.0, 0.6))):                              # au bout de l'allée de gauche, un battant entrouvert sur le foyer éclairé ; à droite, porte fermée
    a = sg * ALLEE
    for x, z, hx, hz in ((-LARG_P - .04, HAUT_P / 2, .045, HAUT_P / 2 + .05), (LARG_P + .04, HAUT_P / 2, .045, HAUT_P / 2 + .05), (0, HAUT_P + .04, LARG_P + .085, .045)): HU.append(pave(au_mur(a, x, 0, z), (hx, .06, hz), -a, .006))
    for cote, th in zip((-1, 1), ang):
        t = math.radians(th) * -cote; L = pave((-cote * (LARG_P / 2 - .004), 0, HAUT_P / 2), (LARG_P / 2 - .006, .022, HAUT_P / 2 - .006), 0, .004); M_ = Matrix.Translation(au_mur(a, cote * (LARG_P - .002), .05, 0)) @ Matrix.Rotation(-a - t, 4, "Z"); LO.append(place(L, M_)); HU.append(place(pave((-cote * (LARG_P - .11), -.045, 1.05), (.011, .011, .16), 0, .003), M_))
v, f, u = fusion(LO); salle(maille("portes", v, f, BOIS_F, u)); v, f, u = fusion(HU); salle(maille("huisserie", v, f, NOIR))
a = -ALLEE; FOYER = emission("foyer", (1, .70, .40), E_("FOYER", .85)); salle(maille("foyer", [au_mur(a, -1.6, 1.6, -.1), au_mur(a, 1.6, 1.6, -.1), au_mur(a, 1.6, 1.6, 2.7), au_mur(a, -1.6, 1.6, 2.7)], np.array([(0, 1, 2, 3)]), FOYER))
salle(maille("plafond", *(lambda t: (t[0], t[1], MOQ, t[2]))(nappe([(-6, 9.4), (RF, 9.4)], a_))))

# le projecteur de poursuite sur son pied, et son opérateur
pj, ax = np.array(C.POURSUITE), np.array(C.VISE) - np.array(C.POURSUITE); ax /= np.linalg.norm(ax); v, f, u = fusion([tube([pj - ax * d for d in (1.05, 1.0, .62, .60, .10, .085, .0)], [.09, .115, .115, .135, .135, .15, .15], 20), tube([pj - ax * .55 + (0, 0, z) for z in (-.14, -1.78)], .022, 10), pave(tuple(pj - ax * .55 + (0, 0, -.15)), (.17, .05, .02), -C.A_PROJ, .004)]); salle(maille("projecteur", v, f, NOIR, None, True))
o = bpy.data.objects.new("operateur", G_[5].data); link(o); o.location = au_mur(C.A_PROJ, .46, -.34, .46); o.rotation_euler[2] = -C.A_PROJ + math.radians(-28); salle(o)

# une ouvreuse, debout sur le seuil, à contre-jour dans l'entrebâillement
o = bpy.data.objects.new("ouvreuse", G_[11].data); link(o); o.location = au_mur(-ALLEE, -.23, -.30, .40); o.rotation_euler[2] = ALLEE + math.radians(16); salle(o)
v, f, u = fusion([tube([(x, 0, 0), (x * .9, 0, .5), (x * .7, .01, 1.12)], [.055, .07, .10], 12) for x in (-.09, .09)]); o = maille("jambes", v, f, NOIR, None, True); o.location = au_mur(-ALLEE, -.23, -.30, 0); o.rotation_euler[2] = ALLEE; salle(o)

# ================================================================ lumière de la salle
LAMPES_S, LAMPES_A = [], []
def lampe(o, L): L.append(o); return o
lampe(area((0, YC + RF - 1.5, 8.3), (0, 9, 0), 16, E_("BLEU", 920), (.42, .60, 1.0), "contre_bleu", size_y=1.2), LAMPES_S)
lampe(area((0, 6, 9.0), (0, 13, 0), 10, E_("BLEU2", 190), (.36, .52, 1.0), "plafond_bleu", size_y=8), LAMPES_S)
lampe(area(au_mur(-ALLEE, .05, .70, 1.25), au_mur(-ALLEE, .10, -4, 0.2), .9, E_("PORTE", 60), (1, .70, .40), "porte", size_y=1.9), LAMPES_S)                         # le foyer éclaire l'allée par l'entrebâillement
for a in np.radians((-52, -12, 12, 40)): lampe(area(C.monde(np.array(RF - .55), np.array(a), ZF + 6.6), C.monde(np.array(RF - .10), np.array(a), ZF + .5), 3.6, E_("MUR", 46), (1, .66, .36), "lave_mur", size_y=.12), LAMPES_S)
l = bpy.data.lights.new("fuite", "POINT"); l.energy, l.color, l.shadow_soft_size = E_("FUITE", 9), (1, .74, .46), .05; o = bpy.data.objects.new("fuite", l); o.location = pj - ax * 1.16 + (0, 0, .10); lampe(link(o), LAMPES_S)   # la lanterne laisse fuir un peu de lumière sur le mur
for k in np.flatnonzero(PL | (Q["f"] < 0)):
    l = bpy.data.lights.new("anneau", "POINT"); l.energy, l.color, l.shadow_soft_size = 1.0, (.46, 1, .58), .012; o = bpy.data.objects.new("anneau", l); o.location = anneau[k]; lampe(link(o), LAMPES_A)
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
    for n_ in ("H_Laine", "H_Laine_col", "H_Laine_pantalon"):
        m = bpy.data.materials.get(n_)
        if m: q = principled(m).inputs["Base Color"]; h = nd(m.node_tree, "ShaderNodeHueSaturation", {"Color": q.links[0].from_socket}) if q.links else None
        if m and h: h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = .70, .70; m.node_tree.links.new(h.outputs[0], q)
    return e
HOM = orateur()
def cheveu_ras():
    """la peau sous les cheveux ras : un peu plus sombre et mate ; les fibres elles-mêmes sont dans n9a_tete.py"""
    m = bpy.data.materials["H_Peau"]; t = m.node_tree; p = principled(m); a = next(n for n in t.nodes if n.type == "ATTRIBUTE").outputs["Vector"]; q = nd(t, "ShaderNodeSeparateXYZ", {0: a}); y, z = q.outputs[1], q.outputs[2]
    M = lambda op, a, b=0., c=0.: nd(t, "ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op).outputs[0]; pas = lambda v, a, b, c, d: nd(t, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type="SMOOTHSTEP").outputs[0]; bruit = lambda e, d=2.: nd(t, "ShaderNodeTexNoise", {"Vector": a, "Scale": e, "Detail": d}).outputs[0]
    ligne = M("ADD", M("MULTIPLY_ADD", M("MAXIMUM", M("ADD", y, -.02), 0.), 1.05, 1.594), M("MULTIPLY", bruit(70.), .010)); k = M("MULTIPLY", pas(M("SUBTRACT", z, ligne), 0., .034, 0., 1.), pas(z, 1.715, 1.770, 1., .45)); grain = pas(bruit(1300.), .36, .64, 0., 1.)
    def source(nom): e = p.inputs[nom]; return e.links[0].from_socket if e.links else e.default_value
    c = nd(t, "ShaderNodeMix", {0: M("MULTIPLY", k, M("MULTIPLY_ADD", grain, .30, .30))}, data_type="RGBA"); t.links.new(source("Base Color"), c.inputs[6]); c.inputs[7].default_value = (.016, .014, .0135, 1); r = M("MINIMUM", M("MULTIPLY_ADD", k, .18, M("ADD", source("Roughness"), .16)), .92)
    ton = nd(t, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); ton.inputs[0].default_value = 1.; t.links.new(c.outputs[2], ton.inputs[6]); ton.inputs[7].default_value = (.82, .68, .57, 1); t.links.new(ton.outputs[2], p.inputs["Base Color"]); t.links.new(r, p.inputs["Roughness"]); l_ = E_("LUISANT", .045); t.links.new(M("MULTIPLY_ADD", k, .14 - l_, l_), p.inputs["Specular IOR Level"])      # nuque et oreilles : presque pas de reflet, sinon la poursuite, rasante, les blanchissait
    for l in list(p.inputs["Coat Weight"].links): t.links.remove(l)
    p.inputs["Subsurface Weight"].default_value = .07; p.inputs["Coat Weight"].default_value = 0.                                                         # peau mate
cheveu_ras()
def hocher():
    """clé de forme « Hoche » : la tête et les lunettes basculent de 5 degrés vers le bas autour de la nuque ; puis souffle, port de tête et hochements, posés en clés"""
    piv = np.array([.025, .015, 1.545]); a = math.radians(-5); R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    for o in HOMME:
        if o.type != "MESH" or not o.data.shape_keys: continue
        kb = o.data.shape_keys.key_blocks
        if "Tete_gauche_8deg" in kb:
            n = len(o.data.vertices); v = np.empty(n * 3, np.float32); kb[0].data.foreach_get("co", v); v = v.reshape(-1, 3); w = np.clip((v[:, 2] - 1.500) / .10, 0, 1); w = (w * w * (3 - 2 * w))[:, None]; k = o.shape_key_add(name="Hoche", from_mix=False); k.data.foreach_set("co", (v + ((v - piv) @ R.T + piv - v) * w).astype(np.float32).ravel())
        for f in range(0, LAST + 2, 2):
            t = f / 24
            for nom, val in (("Souffle", .5 + .5 * math.sin(t * math.tau * .27 + .6)), ("Tete_gauche_8deg", .30 + .22 * math.sin(t * 1.35 + .4) + .25 * C._s((f - 60) / 34)), ("Hoche", .20 + .16 * math.sin(t * 2.9) + .10 * math.sin(t * 5.3 + 1) - .55 * C._s((f - 68) / 13) + .20 * C._s((f - 88) / 16))):
                if nom in kb: kb[nom].slider_min = -1; kb[nom].value = val; kb[nom].keyframe_insert("value", frame=f)
hocher()
for o in [o for o in HOMME if o.name.startswith("Lunettes")]: HOMME.remove(o); o.hide_render = True                       # vu de dos, il ne restait des lunettes qu'un éclat sur une oreille et un trait clair au bord de l'autre
import n9a_tete as TT; par = {o.name.split(".")[0]: o for o in HOMME if o.type == "MESH"}; TT.veston(par["Veste"], par["Col_veste"]); TT.plis(force=E_("PLIS", 1.5)); TT.oreilles(par["Tete"]); COIFFE = TT.Coiffe(par["Tete"], int(E_("CHEVEUX", 52000))); HOMME.append(COIFFE.o)
from n9a_pupitre import pupitre
PUP, LP_ = pupitre({"maille": maille, "fusion": fusion, "pave": pave, "tube": tube, "tour": tour}); HOMME += PUP; LAMPES_H += LP_
HOMME.append(sans(maille("estrade", [(-9, -7, 0), (9, -7, 0), (9, 1.15, 0), (-9, 1.15, 0)], np.array([(0, 1, 2, 3)]), PARQ, [[(-9, -7), (9, -7), (9, 1), (-9, 1)]]), camera=False))
l = bpy.data.lights.new("poursuite", "SPOT"); l.energy, l.color, l.spot_size, l.spot_blend, l.shadow_soft_size = E_("POURSUITE", 36000), (1, .80, .56), math.radians(6.5), .35, .16; o = bpy.data.objects.new("poursuite", l); o.location = C.POURSUITE; o.rotation_euler = (Vector(C.VISE) - Vector(C.POURSUITE)).to_track_quat("-Z", "Y").to_euler(); lampe(link(o), LAMPES_H)
lampe(area((-3.8, -3.0, 3.4), (0, 0, 1.4), 2.0, E_("DOS", 205), (.42, .60, 1.0), "dos_bleu"), LAMPES_H); lampe(area((3.6, -3.4, 2.6), (.1, 0, 1.35), 2.0, E_("DOS_D", 34), (.50, .66, 1.0), "dos_droit"), LAMPES_H); lampe(area((0, 10, 6), (0, 0, 1.4), 8, E_("FACE", 160), (.46, .62, 1.0), "salle_bleue", size_y=3), LAMPES_H)

RETOUR = lampe(area((0, 9.5, .7), (0, 0, 1.35), 13, 1, (.52, 1, .62), "retour_salle", size_y=2.2), LAMPES_H)                   # la salle allumée se reflète sur l'orateur
# son anneau, doré, à la base de la bonnette du premier micro : le dernier à s'allumer, le plus fort
QM = np.array((.150, .470, 1.512)); AM = np.array((-.35, -.86, .36)); AM /= np.linalg.norm(AM); QM = QM - AM * .035; assert np.linalg.norm(QM - C.MICRO) < .002; a_ = np.arange(28) / 28 * math.tau; u_ = np.cross(AM, (0, 0, 1)); u_ /= np.linalg.norm(u_); v_ = np.cross(AM, u_)
v, f, u = tour([(.0128 + .0030 * math.cos(b), .0030 * math.sin(b)) for b in np.arange(10) / 10 * math.tau], 40, True); SIEN = emission("anneau_dore", (1, .60, .16), 0.); HOMME.append(maille("anneau_dore", v @ np.array([u_, v_, AM]) + QM, f, SIEN, None, True)); PSI = principled(SIEN).inputs["Emission Strength"]
l = bpy.data.lights.new("lueur_doree", "POINT"); l.color, l.shadow_soft_size = (1, .62, .22), .03; o = bpy.data.objects.new("lueur_doree", l); o.location = QM + (0, .02, .03); LUEUR_D = lampe(link(o), LAMPES_H)
FILET_D = lampe(area((.3, 3.4, 1.5), (0, 0, 1.35), 5, 1, (1, .64, .26), "filet_dore", size_y=1.3), LAMPES_H)                   # et cette lumière cerne sa silhouette d'un filet doré

# ================================================================ caméra et passes
CAM = camera(lens=C.FOCALE, clip=(.05, 200))
def animate(f):
    p, v, foc = C.chemin(f); aim(CAM, p, v, shake=.45, f=f); CAM.data.dof.focus_distance = foc
    RETOUR.data.energy = .01 + E_("RETOUR", 170) * C.part_allumee(f); RETOUR.data.keyframe_insert("energy", frame=f); g = C.mon_micro(f); LUEUR_D.data.energy = 1e-4 + E_("DORE", 14) * g; LUEUR_D.data.keyframe_insert("energy", frame=f); FILET_D.data.energy = 1e-4 + E_("FILET", 95) * g; FILET_D.data.keyframe_insert("energy", frame=f); PSI.default_value = E_("ANNEAU_D", 11) * g; PSI.keyframe_insert("default_value", frame=f)
    t = f / 24; HOM.rotation_euler = (math.radians(.35 * math.sin(t * 1.1 + 1)), math.radians(.30 * math.sin(t * .83)), math.radians(.9 * math.sin(t * .9 + 2.2))); HOM.location = (.004 * math.sin(t * .83 + .4), .003 * math.sin(t * 1.1), 0)
def passe(nom):
    s_, a_, h_ = nom == "salle", nom == "anneaux", nom == "homme"
    for o in SALLE: o.hide_render = h_
    for o in HOMME: o.hide_render = not h_
    for o in LAMPES_S: o.hide_render = not s_
    for o in LAMPES_A: o.hide_render = not a_
    for o in LAMPES_H: o.hide_render = not h_
    bg.inputs[1].default_value = .004 if s_ else 0. if a_ else .010; S.render.film_transparent = h_
    for m in GMAT: m.node_tree.nodes["PEAU"].outputs[0].default_value = .35 if a_ else 1.0                                    # sous la lueur des anneaux, les visages restent dans l'ombre
GRAND = int(A_.res.split("x")[0]) >= 1200
def before(out):
    """silhouette de l'orateur vue du projecteur (pour les rayons dans l'air), puis les deux passes supplémentaires, avant celle de la salle"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); V, F, n0 = [], [], 0
    for o in HOMME:
        if o.type != "MESH" or o.name.startswith("estrade"): continue
        e = o.evaluated_get(dg); me = e.to_mesh(); M_ = o.matrix_world; V += [M_ @ v.co for v in me.vertices]; me.calc_loop_triangles(); F += [tuple(i + n0 for i in t.vertices) for t in me.loop_triangles]; n0 += len(me.vertices); e.to_mesh_clear()
    T = BVHTree.FromPolygons(V, F); p, nx, nz = .010, 150, 200; x0, z0 = -.72, .05; m_ = np.zeros((nz, nx), np.uint8); a = Vector(C.POURSUITE)
    for j in range(nz):
        for i in range(nx): b = Vector((x0 + (i + .5) * p, .05, z0 + (j + .5) * p)); r = (b - a).normalized(); m_[j, i] = T.ray_cast(b - r * 1.3, r, 1.9)[0] is not None
    np.savez(os.path.join(out, "homme_ombre.npz"), m=m_, p=p, x0=x0, z0=z0)
    fr = [int(x) for x in A_.still.split(",")] if A_.still else (lambda a, b: (list(range(a, b + 1, A_.step)), list(range(a, b + 1, 1 if GRAND else A_.step))))(*(int(x) for x in A_.frames.split("-"))) if A_.frames else [1]
    if isinstance(fr, tuple) and not GRAND: fr = (sorted({*fr[0][::4], fr[0][-1]}), fr[1])                               # essai de mouvement : la lueur des anneaux, une image sur quatre, est recalée par la finition
    for nom, L, spp in (("homme", fr[1] if isinstance(fr, tuple) else fr, 2), ("anneaux", fr[0] if isinstance(fr, tuple) else fr, .5 if GRAND else 1)):
        if os.environ.get("SEUL_HOMME") and nom != "homme": continue
        passe(nom); d = os.path.join(out, nom); os.makedirs(d, exist_ok=True); S.cycles.samples = max(4, int(A_.spp * spp)); S.cycles.max_bounces = 1 if nom == "anneaux" else 4; S.render.resolution_percentage = 50 if nom == "anneaux" and GRAND else 100      # la salle est toujours dans le flou (disques de 10 pixels au moins) : la moitié de la définition suffit à la lueur
        L = [f for f in L if A_.force or A_.still or not os.path.exists("%s/%04d.exr" % (d, f))]; pas = 1 if GRAND else 5
        for f in L[::pas]:
            if not GRAND:                                                    # petites épreuves : plusieurs images de deux secondes par tour de calcul
                t = time.time()
                with turn():
                    t1 = time.time()
                    for g in L[L.index(f):L.index(f) + pas]:
                        p = "%s/%04d.exr" % (d, g); S.frame_set(g); COIFFE.suit() if nom == "homme" else None; S.render.filepath = p[:-4] + "_part"; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + "_part.exr", p)
                    print("IMAGE n9a/%s %d et suivantes : %.1f s de calcul, %.1f s d'attente" % (nom, f, time.time() - t1, t1 - t), flush=True)
                continue
            p = "%s/%04d.exr" % (d, f)
            S.frame_set(f); COIFFE.suit() if nom == "homme" else None; S.render.filepath = p[:-4] + "_part"; t = time.time()
            with turn(): t1 = time.time(); bpy.ops.render.render(write_still=True); t2 = time.time()
            os.replace(p[:-4] + "_part.exr", p); print("IMAGE n9a/%s %d : %.1f s de calcul, %.1f s d'attente" % (nom, f, t2 - t1, t1 - t), flush=True)
    if os.environ.get("SEUL_HOMME"): sys.exit(0)                              # contrôle de l'orateur seul
    passe("salle"); S.render.resolution_percentage = 100; S.cycles.samples = max(4, A_.spp // 2) if GRAND else A_.spp; S.cycles.max_bounces = 4
print("INFO sommets : %d k ; places : %d ; préparation %.1f s" % (sum(len(o.data.vertices) for o in S.objects if o.type == "MESH") // 1000, NP, time.time() - T0), flush=True)
if os.environ.get("SANS_RENDU"): sys.exit(0)                               # vérifie seulement que la scène se construit
run("n9a", LAST, animate, [CAM, HOM], bounces=(4, 2, 2, 2, 4), before=before)
