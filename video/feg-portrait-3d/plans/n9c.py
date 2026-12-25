"""Plan n9c « La feuille de route » : 258 feuilles de papier tombent dans la lumière de la porte et tracent un chemin, de nos pieds jusqu'au seuil. (24 i/s, 77 images)
Salle : n9c_salle.py (copie de p2, mêmes pierres). Feuilles : lib/n9c/*.pc2 (n9c_feuilles.py). Impression : lib/n9c/*.png (n9c_textures.py). Mesures et calendrier : n9c_commun.py. Air, dehors, poussière, étalonnage : n9c_fini.py (rendu sur fond transparent)."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H_, "..", "tools"), H_]
import n9c_commun as K
from n9c_salle import *
import resource, time as _t
E_ = lambda k, d: float(os.environ.get(k, d)); D = os.path.join(LIB, "n9c"); LAST = K.LAST; M = np.load(D + "/maillage.npz")
VD.rotation_euler, VG.rotation_euler = (0, 0, K.OUVERT[0]), (0, 0, -K.OUVERT[1])

# ================================================================ papier : 100 g/m², blanc cassé ; le jour passe à travers
def mixc(t, f, a, b, mode="MIX"):
    n = t.nodes.new("ShaderNodeMix"); n.data_type, n.blend_type = "RGBA", mode
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): t.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v if k == 0 else (*v, 1)
    return n.outputs[2]
def rampe(t, v, a, b, lo=0., hi=1.): return nd(t, "ShaderNodeMapRange", {0: v, 1: a, 2: b, 3: lo, 4: hi}).outputs[0]
def image(t, f, uv, data=True, interp="Linear", ext="EXTEND"):
    im = bpy.data.images.load(D + "/" + f, check_existing=True)
    if data: im.colorspace_settings.name = "Non-Color"
    return nd(t, "ShaderNodeTexImage", {0: uv}, image=im, interpolation=interp, extension=ext).outputs[0]
TR_ = (E_("TR", .30), (.84, .70, .50))                                 # part de lumière transmise, et sa couleur
def papier(nom, page=False):
    m = material(nom, (.80, .77, .70), .62, Specular_IOR_Level=.35, Diffuse_Roughness=.4); t = m.node_tree; p = principled(m); uv = nd(t, "ShaderNodeUVMap", uv_map="UVMap").outputs[0]; dos = nd(t, "ShaderNodeNewGeometry").outputs["Backfacing"]
    if page:                                                           # vue de tout près : épair, grain, encre d'un seul côté
        g = nd(t, "ShaderNodeSeparateColor", {0: image(t, "papier.png", nd(t, "ShaderNodeVectorMath", {0: nd(t, "ShaderNodeUVMap", uv_map="papier").outputs[0], 1: (1 / .12,) * 3}, operation="MULTIPLY").outputs[0], ext="REPEAT")}).outputs; im = image(t, "page.png", uv, False, "Cubic"); fond = mixc(t, rampe(t, g[0], .2, .8), (.775, .745, .665), (.825, .80, .735)); c = mixc(t, 1., fond, im, "MULTIPLY"); c = mixc(t, dos, c, fond); noir = nd(t, "ShaderNodeMath", {0: 1., 1: nd(t, "ShaderNodeRGBToBW", {0: im}).outputs[0]}, operation="SUBTRACT").outputs[0]
        tr = mixc(t, rampe(t, g[0], .15, .85), tuple(.80 * k for k in TR_[1]), tuple(1.12 * k for k in TR_[1])); tr = mixc(t, nd(t, "ShaderNodeMath", {0: noir, 1: .93}, operation="MULTIPLY").outputs[0], tr, (.012, .009, .006)); b = nd(t, "ShaderNodeBump", {"Height": g[1], "Distance": 3.5e-5, "Strength": 1.}).outputs[0]; t.links.new(b, p.inputs["Normal"])
    else:                                                              # lignes grises, ton propre à chaque feuille
        a = nd(t, "ShaderNodeAttribute", attribute_name="alea").outputs["Fac"]; e = nd(t, "ShaderNodeMath", {0: image(t, "lignes.png", uv), 1: nd(t, "ShaderNodeAttribute", attribute_name="imprime").outputs["Fac"]}, operation="MULTIPLY").outputs[0]; fond = mixc(t, a, (.755, .720, .640), (.840, .820, .765)); c = mixc(t, e, fond, (.045, .042, .040)); c = mixc(t, dos, c, fond); tr = mixc(t, nd(t, "ShaderNodeMath", {0: e, 1: .8}, operation="MULTIPLY").outputs[0], mixc(t, a, tuple(.86 * k for k in TR_[1]), tuple(1.08 * k for k in TR_[1])), (.03, .025, .02)); b = None
    t.links.new(c, p.inputs["Base Color"]); tl = nd(t, "ShaderNodeBsdfTranslucent", {0: tr}); mx = nd(t, "ShaderNodeMixShader", {0: TR_[0], 1: p.outputs[0], 2: tl.outputs[0]}); t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    if b: t.links.new(b, tl.inputs["Normal"])
    return m


def cache(o, fichier):
    """positions calculées par n9c_feuilles.py ; flou de mouvement par déformation"""
    m = o.modifiers.new("vol", "MESH_CACHE"); m.cache_format, m.filepath, m.play_mode, m.time_mode, m.interpolation = "PC2", os.path.join(D, fichier), "CUSTOM", "FRAME", "LINEAR"; pas, fa, fb = int(M["pas"]), int(M["fa"]), int(M["fb"])
    for f in (fa, fb): m.eval_frame = (f - fa) * pas; m.keyframe_insert("eval_frame", frame=f)
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points: k.interpolation = "LINEAR"
    o.cycles.use_motion_blur = o.cycles.use_deform_motion = True; o.cycles.motion_steps = 3; return o


F, n, ns = M["F"], int(M["n"]), int(M["ns"]); al = np.random.default_rng(12); var = al.integers(0, 6, n); ret = al.random(n) < .5; nq = len(F) // n; f1 = F[:nq]; uu, vv = M["uu"], M["vv"]; UV = np.zeros((n, nq, 4, 2), np.float32)
for i in range(n): u, v = (1 - uu, 1 - vv) if ret[i] else (uu, vv); UV[i] = np.stack([(var[i] % 3 + .002 + .996 * u[f1]) / 3, 1 - (var[i] // 3 + 1 - .002 - .996 * v[f1]) / 2], -1)
FEUILLES = maille("feuilles258", M["A"], F, papier("papier"), UV.reshape(-1, 4, 2), True, {"alea": np.repeat(al.random(n), ns), "imprime": np.repeat((al.random(n) < .86) * al.uniform(.75, 1., n), ns)}); cache(FEUILLES, "feuilles.pc2")
FP = M["FP"]; g = np.stack([M["pu"], M["pv"]], -1); PAGE = maille("page258", M["P"], FP, papier("papier_page", True), g[FP], True); PAGE.data.uv_layers.new(name="papier").data.foreach_set("uv", (g[FP] * (K.LO, K.LA)).astype(np.float32).ravel()); cache(PAGE, "page.pc2")

# ================================================================ lumière : le jour par la porte ; dans la salle, un peu de ciel par les hautes fenêtres
SOLEIL = sun(K.SOLEIL, 1., (1, .775, .535), math.degrees(K.DISQUE))
def sans(o, **k):
    for a, v in k.items(): setattr(o, "visible_" + a, v)
    return o
CIEL = sans(area((0, Y1 + .12, 3.75), (0, -10, 2.2), 4.4, 1., (1.0, .92, .82), "ciel_porte", size_y=7.3), camera=False, glossy=False); FR = (.62, .78, 1.0); KF = E_("FENETRES", 1.)
sans(area((-2.6, -25.5, 9.6), (.6, -9, .5), 5.0, 420 * KF, FR, "jour_arriere", size_y=2.4), camera=False)
for y, e in ((-1.9, 210), (-6.35, 400), (-11.55, 440), (-16.75, 440)): sans(area((MUR_X - .06, y, 6.6), (-1.5, y - 1.2, .8), .55, e * KF, FR, "fenetre", spread=80, size_y=2.2), camera=False, glossy=False)
for x, y, c, e, k in ((-MUR_X + .06, -2.1, (-1.5, -1.5, 2.4), 150, .5), (-MUR_X + .06, -7.1, (-3.0, -8.4, 0), 200, .35), (-MUR_X + .06, -12.3, (-3.2, -13.4, 1.), 200, .35)): sans(area((x, y, 5.9), c, k, e * KF, FR, "meurtriere", spread=75, size_y=1.8), camera=False, glossy=False)
w = bpy.data.worlds.new("dehors"); S.world = w; t = w.node_tree; bg = next(n_ for n_ in t.nodes if n_.type == "BACKGROUND")
z = nd(t, "ShaderNodeSeparateXYZ", {0: nd(t, "ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]; r = nd(t, "ShaderNodeValToRGB", {0: nd(t, "ShaderNodeMapRange", {0: z, 1: -.1, 2: .5}).outputs[0]}); E = r.color_ramp.elements
E[0].position, E[0].color = .10, (.10, .10, .085, 1); E[1].position, E[1].color = 1.0, (.42, .52, .66, 1); q = E.new(.19); q.color = (.55, .47, .38, 1); q = E.new(.30); q.color = (1.0, .87, .70, 1); q = E.new(.55); q.color = (.78, .78, .78, 1)
t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 3.2; w.cycles_visibility.diffuse = False

# ================================================================ mouvement
C_ = camera(lens=K.FOCALE, fstop=K.OUV, clip=(.05, 400)); ES, EC = E_("SOLEIL", 12.), E_("CIEL", 330.)
def animate(f):
    p, v = K.chemin(f); aim(C_, p, v, focus=K.foyer(f), shake=.30, f=f); j = 2 ** (E_("GONFLE", .8) * K.jour(f)); SOLEIL.data.energy, CIEL.data.energy = ES * j, EC * j
    g = f / 24; CHAINE.rotation_euler = (math.radians(.10 * math.sin(g * 1.02 + .5)), math.radians(.12 * math.sin(g * 1.02)), .3)


_c = {}
def _avant(*a): _c["t"] = _t.process_time()
def _apres(*a): print("INFO processeur %.0f s, soit %.1f s à 4 fils seuls ; mémoire %.2f Go" % (_t.process_time() - _c["t"], (_t.process_time() - _c["t"]) / 4, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6), flush=True)
bpy.app.handlers.render_pre.append(_avant); bpy.app.handlers.render_post.append(_apres)
S.render.film_transparent = True; S.cycles.sample_clamp_direct = 8.0
if not os.environ.get("SANS_CALCUL"): run("n9c", LAST, animate, [C_, SOLEIL, CIEL, CHAINE], blur=.5, bounces=tuple(int(x) for x in os.environ.get("REB", "4,2,2,3,6").split(",")))
