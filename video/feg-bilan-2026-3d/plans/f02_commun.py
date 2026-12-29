"""f02_commun.py : ce que partagent les quatre plans de l'atelier la nuit (f02_nuit, f02b_perce, f08_mur, f14_lampe). À importer après b3d.reset().
  Vivant(nom, V0, F, mat, forme, …)   maillage dont les sommets sont recalculés à chaque image par une fonction (copeaux qui s'enroulent, sciure qui vole)
  seme(nom, objs, pts, …)              scatter() sans laisser les modèles d'origine dans la scène
  okoume_gros(nom, …)                  okoumé brut vu de très près : pores en petits tirets, fibres relevées, voile de sciure
  perceuse(…)                          la vieille perceuse à colonne (Poly Haven, CC0), découpée : corps fixe, volant à trois bras, broche
  mandrin(…)                           mandrin à trois mors, pour les gros plans
Rappel : _ajoute() de ch_atelier.py ignore les modèles dont le nom commence par « old » (old_drill_press) : passer par perceuse()."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_outils import *
F02 = os.path.join(LIB, "f02")


# ------------------------------------------------------------------ maillages recalculés à chaque image
class Vivant:
    """forme(f) → sommets (n, 3) à l'image f (f réel) ; normales : fonction facultative (f, V) → (n, 3). La mise à jour se fait au changement d'image, avant le calcul."""
    tous = []
    def __init__(s, nom, V0, F, mat, forme, uv=None, att=None, normales=None, lisse=True):
        s.o = npmesh(nom, V0, F, mat, None, uv); s.forme, s.normales, s.f = forme, normales, None; Vivant.tous.append(s)
        if not lisse: s.o.data.polygons.foreach_set("use_smooth", np.zeros(len(s.o.data.polygons), bool))
        for k, v in (att or {}).items(): attribut(s.o, k, np.full(len(V0), v) if np.ndim(v) == 0 else v)
    def maj(s, f):
        if s.f == f: return
        s.f = f; V = np.asarray(s.forme(f), np.float32); me = s.o.data; me.vertices.foreach_set("co", V.ravel())
        if s.normales is not None: me.normals_split_custom_set_from_vertices(s.normales(f, V).tolist())
        me.update()


def _suivre(sc, dg=None):
    for v in Vivant.tous: v.maj(sc.frame_current)


def vivre():
    """à appeler juste avant run()"""
    bpy.app.handlers.frame_change_post.append(_suivre)


def compteur():
    """écrit au journal le temps de processeur de chaque image (4 cœurs : diviser par 4 pour une machine libre)"""
    import resource, time; T = {}; h = bpy.app.handlers; c = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_utime
    h.render_pre.append(lambda *a: T.update(c=c(), t=time.time())); h.render_write.append(lambda *a: print("INFO processeur %.1f s (%.1f s au mur)" % (c() - T["c"], time.time() - T["t"]), flush=True))


MOYENNE = {"enduit": (.23, .20, .155), "sol": (.17, .14, .115), "okoume_huile": (.42, .20, .11), "okoume_brut": (.55, .32, .21), "vieux_bois": (.12, .075, .045), "kraft": (.37, .23, .12), "billot": (.13, .085, .05), "tole": (.20, .17, .15), "ficelle": (.6, .47, .30), "panneau_peint": (.05, .11, .055), "chemise": (.62, .62, .60), "pantalon": (.03, .032, .04), "peau": (.09, .045, .028)}
def rebonds_simples(moyenne={}, noeuds=9, journal=False):
    """les matières à nombreux nœuds ne sont calculées en entier que pour le rayon de la caméra ; les rebonds de lumière voient une couleur moyenne unie (deux à trois fois plus rapide, même image). À appeler juste avant run()"""
    T = {**MOYENNE, **moyenne}
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("simple") or not m.users: continue
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None); ty = {n.type for n in nt.nodes}; nom = m.name.split(".")[0]; col = next((c for k, c in T.items() if nom.startswith(k)), None)
        if out is None or not out.inputs["Surface"].links or len(nt.nodes) < noeuds or ty & {"EMISSION", "BSDF_TRANSPARENT", "BSDF_GLASS", "BSDF_REFRACTION", "HOLDOUT", "LIGHT_PATH"} or "glass" in m.name:
            if journal: print("INFO entier", m.name, len(nt.nodes), sorted(ty)[:4])
            continue
        if col is None:
            p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None); q = p.inputs["Base Color"] if p else None; im = None
            if q is not None and q.links:                                # couleur moyenne de l'image de couleur, s'il y en a une
                f = [q.links[0].from_node]; vu = set()
                while f and im is None:
                    n = f.pop(0)
                    if n in vu: continue
                    vu.add(n); im = n.image if n.type == "TEX_IMAGE" else None; f += [l.from_node for i in n.inputs for l in i.links]
            if im is not None and im.size[0]:
                w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, im.channels)[::97, :3]; a = a if im.colorspace_settings.name != "sRGB" or im.is_float else np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); col = tuple(float(x) for x in a.mean(0)[:3])
            else: col = tuple(q.default_value[:3]) if q is not None and not q.links else (.22, .15, .10)
        s_ = out.inputs["Surface"].links[0].from_socket; d = N_(m, "ShaderNodeBsdfDiffuse", {0: tuple(col[:3]) + (1.,)}); nt.links.new(N_(m, "ShaderNodeMixShader", {0: N_(m, "ShaderNodeLightPath").outputs["Is Camera Ray"], 1: d.outputs[0], 2: s_}).outputs[0], out.inputs["Surface"]); m["simple"] = 1
        if journal: print("INFO simple", m.name, len(nt.nodes), tuple(round(c, 3) for c in col))


def seme(nom, objs, *a, **k):
    """scatter(), mais les modèles d'origine quittent la scène (sinon ils restent visibles à l'origine du monde)"""
    o = scatter(nom, objs, *a, **k)
    for q in objs:
        if q.name in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.unlink(q)
    return o


# ------------------------------------------------------------------ okoumé vu de très près
def okoume_gros(nom="okoume_gros", sciure=.35, crayon=None, plan=(.26, .20), fil=0):
    """okoume(brut) + pores (tirets sombres le long du fil, en creux), fibres claires, sciure prise dans les pores. UV « uv » en mètres, u le long du fil.
    crayon : image (blanc = mine) posée sur la face avant, plan : taille en m, centrée sur l'origine de l'objet (x, z) ; fil : 0 si u = x, 1 si u = z"""
    m = okoume(nom, True); p = principled(m); uv = uvco(m); src = p.inputs["Base Color"].links[0].from_socket; nr = p.inputs["Normal"].links[0].from_socket
    a = noise(m, etire(m, uv, (330, 5200, 1)), 1., 2, .5); a2 = noise(m, etire(m, uv, (150, 2600, 1), (0, 0, .02), (3.1, 1.7, 0)), 1., 2, .5); dens = remap(m, noise(m, etire(m, uv, (9, 60, 1)), 1., 3, .6), .30, .70)
    pores = math_(m, "MAXIMUM", remap(m, a, .655, .74), math_(m, "MULTIPLY", remap(m, a2, .66, .76), .9)); pores = math_(m, "MULTIPLY", pores, math_(m, "MULTIPLY_ADD", dens, .75, .25))
    fib = noise(m, etire(m, uv, (120, 9000, 1), (0, 0, -.015)), 1., 3, .65); c = mixc(m, math_(m, "MULTIPLY", pores, .62), src, (.17, .075, .040)); c = mixc(m, math_(m, "MULTIPLY", remap(m, fib, .50, .72), .16), c, (.86, .60, .42))
    if crayon:
        q = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs; co = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY_ADD", q[0], 1 / plan[0], .5), 1: math_(m, "MULTIPLY_ADD", q[2], 1 / plan[1], .5)}).outputs[0]; t = N_(m, "ShaderNodeSeparateColor", {0: image(m, crayon, co, True, "CLIP")}).outputs[0]
        no = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Normal"]}).outputs[1]; k = math_(m, "MULTIPLY", math_(m, "MULTIPLY", t, math_(m, "LESS_THAN", no, -.6)), math_(m, "MULTIPLY", remap(m, fib, .30, .58, .55, 1.), math_(m, "SUBTRACT", 1., math_(m, "MULTIPLY", pores, .55)))); c = mixc(m, math_(m, "MULTIPLY", k, .92, clamp_=True), c, (.045, .042, .044)); m["crayon"] = 1
    if sciure:
        g = noise(m, uv, 2300, 3, .7); nap = remap(m, noise(m, uv, 26, 5, .65), .42, .72); c = mixc(m, math_(m, "MULTIPLY", math_(m, "MULTIPLY", remap(m, g, .52, .66), nap), sciure), c, (.80, .56, .37))
    wire(m, c, "Base Color"); h = math_(m, "SUBTRACT", math_(m, "MULTIPLY", fib, .35), pores); wire(m, bump(m, h, .00016, .75, nr), "Normal"); return m


# ------------------------------------------------------------------ mandrin (mm, axe z, bas du nez en z = 0)
def mandrin(nom="mandrin", tige=5.4, parent=None):
    e = vide(nom); e.parent = parent; ac = acier("acier_mandrin", (.50, .485, .46), (.22, .44), .32); so = acier("acier_sombre", (.20, .19, .18), (.30, .52), .45)
    tour(nom + "_nez", [(tige + 2.2, 1.6, .4), (9.6, 0, .8), (12.4, 5.5, .8), (16.4, 10, 1.), (16.4, 17, .5)], ac, 96, parent=e); tour(nom + "_bague", [(15.6, 16.8), (18.6, 16.8, .5), (18.6, 39, .6), (15.6, 39)], so, 96, parent=e, cannelures=(44, .55, 17.5)); tour(nom + "_corps", [(15.4, 38.5), (17.0, 38.9, .6), (17.0, 62, 1.), (9.0, 66, 1.), (9.0, 96)], ac, 96, parent=e)
    s = Bois(9)                                                          # trois mors, serrés sur la queue de la mèche
    for k in range(3):
        a = k * TAU / 3 + .3; M = Matrix.Rotation(a, 3, "Z"); c = M @ Vector((tige + 2.0, 0, 4.0)); s.piece((4.2, 4.6, 14.), tuple(c), 2, .5, 2, np.array(M))
    o = s.objet(nom + "_mors", ac); o.data.transform(Matrix.Scale(1e-3, 4)); o.parent = e
    for k in range(3): a = k * TAU / 3 + 1.2; t = tour(nom + "_trou", [(0, 0), (2.9, 0, .2), (3.6, .5, .2), (3.6, -1)], material("noir_trou", (.01, .01, .01), .6), 32, parent=e); t.rotation_euler = (0, math.pi / 2, a); t.location = (.0167 * math.cos(a), .0167 * math.sin(a), .0505)
    return e


# ------------------------------------------------------------------ la vieille perceuse à colonne
MOYEU = Vector((0., -.020, .7625)); AXE = Vector((0., -.063, 0.)); PLATEAU = .445                 # axe du volant ; axe de la broche ; dessus du plateau (repère du modèle)
def perceuse(loc=(0, 0, 0), rz=0., cable=True, nom="perceuse"):
    """→ {"vide", "corps", "volant" (tourne autour de x : rotation_euler[0]), "broche" (descend : location.z ; tourne : rotation_euler[2])}. Devant : -y"""
    e = vide(nom, loc); e.rotation_euler = (0, 0, rz); O = ph_model("old_drill_press"); src = next(o for n, o in O.items() if n.startswith("old_drill_press") and "cable" not in n); me = src.data; N = len(me.vertices); co = np.empty(N * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); a = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", a); a = a.reshape(-1, 2); lab = np.arange(N)
    while True:                                                          # composantes connexes
        m = np.minimum(lab[a[:, 0]], lab[a[:, 1]]); n = lab.copy(); np.minimum.at(n, a[:, 0], m); np.minimum.at(n, a[:, 1], m); n = n[n]
        if (n == lab).all(): break
        lab = n
    quoi = np.zeros(N, np.int8)
    for u in np.unique(lab):
        q = lab == u; lo, hi = co[q].min(0), co[q].max(0)
        if lo[0] > .099 and lo[2] > .65 and hi[2] < .95 and hi[0] > .115 and hi[1] - lo[1] < .16: quoi[q] = 1                                     # bras et boules
        elif lo[0] > .08 and hi[0] < .121 and .73 < lo[2] and hi[2] < .80 and lo[1] > -.05 and hi[1] < .01 and hi[0] > .11: quoi[q] = 1            # moyeu, s'il est à part
        elif abs((lo[0] + hi[0]) / 2) < .004 and hi[2] < .706 and lo[2] > .62 and hi[1] < -.04: quoi[q] = 2                                          # broche et mandrin
    R = {"vide": e}; import bmesh
    for k, n in ((0, "corps"), (1, "volant"), (2, "broche")):
        d = me.copy(); b = bmesh.new(); b.from_mesh(d); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.nonzero(quoi != k)[0]], context="VERTS"); b.to_mesh(d); b.free(); o = link(bpy.data.objects.new(nom + "_" + n, d)); o.parent = e; R[n] = o
    for n, c in (("volant", MOYEU), ("broche", AXE + Vector((0, 0, .634)))): R[n].data.transform(Matrix.Translation(-c)); R[n].location = c; R[n]["z0"] = c.z
    if cable: o = link(next(o for n, o in O.items() if "cable" in n)); o.parent = e; R["cable"] = o
    return R
