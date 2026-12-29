"""ch_planche.py : la planche d'okoumé que le menuisier perce toute l'année (à importer après b3d.reset()). Mètres.
Repère : planche debout, centre à l'origine, x vers la droite, z vers le haut quand on regarde la face AVANT (tournée vers -y) ; dos à y = PE.
Les 71 trous sont ceux du dossier de la chaise (ch_chaise.points()) ; notes au crayon, quadrillage et croix : feg26/notes/crayon.png.
  planche(ouverts, bouches)   → objet : planche où les rangs `ouverts` et `bouches` sont percés (les `bouches` reçoivent une pastille()) ; les autres rangs portent encore leur croix
  pastille(i)                 → le mince disque de bois qui ferme encore le trou i (même veinage, même croix) ; à faire tomber quand la mèche traverse
  rai(i, L)                   → rayon de lumière qui sort du trou i vers l'avant (cylindre additif, à orienter avec oriente(r, direction))
  centre(i)                   → Vector du centre du trou i sur la face avant ; NOTE[j] → {"note", "trou", "tx", "ty", "tw"} (mm)
  rai.k                       → prise de force commune à tous les rayons ; rai.t → prise de temps de la poussière (valeur en secondes)"""
import sys, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_chaise import *
NOTES = "/tmp/claude-0/s/484716051818/scratchpad/feg26/notes/"; PL, PH, PE = .600, .440, .0098; AL = .83
_d = json.load(open(NOTES + "crayon.json")); NOTE = _d["notes"]; TROUS, RT = points()


def centre(i, y=0.): return Vector((TROUS[i][0], y, TROUS[i][1]))


def _crayon(m, force=.86, fichier="crayon.png"):
    """ajoute les traits de crayon sur la face avant d'une matière bois_"""
    p = principled(m); src = p.inputs["Base Color"].links[0].from_socket; uv = uvco(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: uv}).outputs; x = math_(m, "SUBTRACT", q[1], AL * 3.1); z = math_(m, "SUBTRACT", q[0], AL * 3.1)
    co = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY_ADD", x, 1 / PL, .5), 1: math_(m, "MULTIPLY_ADD", z, 1 / PH, .5)}).outputs[0]; t = image(m, NOTES + fichier, co, True, "CLIP"); t = t.outputs[0] if hasattr(t, "outputs") else t; t = N_(m, "ShaderNodeSeparateColor", {0: t}).outputs[0]
    no = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Normal"]}).outputs[1]; face = math_(m, "LESS_THAN", no, -.6); fib = noise(m, etire(m, uv, (60, 900, 1)), 1., 3, .6); k = math_(m, "MULTIPLY", math_(m, "MULTIPLY", t, face), math_(m, "MULTIPLY", remap(m, fib, .28, .52, .45, 1.), force)); k = math_(m, "MINIMUM", k, 1.)
    wire(m, mixc(m, k, src, (.030, .028, .030)), "Base Color"); r = p.inputs["Roughness"]; rs = r.links[0].from_socket if r.links else r.default_value; wire(m, N_(m, "ShaderNodeMix", {0: k, 2: rs, 3: .36}).outputs[0], "Roughness"); return m


def matiere(nom="okoume_planche"):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    return _crayon(okoume(nom, True))


def planche(ouverts=(), bouches=(), mat=None, col=None, nom="planche", seg=44):
    T = [(float(TROUS[i][0]), float(TROUS[i][1]), RT) for i in sorted(set(ouverts) | set(bouches))]; P = rect(PL, PH, .004, 5)
    if aire2(P) < 0: P = P[::-1]
    return panneau(nom, P, T, PE, .00055, mat or matiere(), lambda V, N: (V, N), .011, col=col, fil="z", al=AL, seg=seg)


def pastille(i, mat=None, ep=.0007, dechire=.00055, graine=None, col=None):
    """disque mince, bord un peu déchiré, origine au centre du disque"""
    g = np.random.default_rng(900 + i if graine is None else graine); n = 72; c = TROUS[i]; a = np.arange(n) * TAU / n; r0 = RT + .00058; f = sum(g.normal(0, 1) * np.cos(k * a + g.uniform(0, TAU)) / k ** .6 for k in range(3, 22)); f = f / np.abs(f).max() * dechire
    R = [r0 * q for q in (.0, .35, .7, .9)]; V, N, U, B = [], [], [], []
    def anneau(r, y, ny, b): V.append(np.stack([np.cos(a) * r, np.full(n, y), np.sin(a) * r], 1)); N.append(np.stack([np.cos(a) * (1 - abs(ny)), np.full(n, float(ny)), np.sin(a) * (1 - abs(ny))], 1)); U.append(np.stack([c[1] + np.sin(a) * r, c[0] + np.cos(a) * r], 1) + AL * 3.1); B.append(np.full(n, b))
    for r in R: anneau(r, -.00002, -1, 0.)
    anneau(r0, -.00002, -1, .2); anneau(r0 - .0009 + f - dechire, ep, .5, .6)
    for r in R[::-1]: anneau(r * .93, ep + .0001, 1, .5)
    V, N, U, B = (np.concatenate(q) for q in (V, N, U, B)); o = npmesh("pastille%d" % i, V, grille(len(V) // n, n), mat or matiere(), N, U); o.location = centre(i)
    for k, v in (("bord", B), ("bout", B * .6), ("al", np.full(len(V), AL))): attribut(o, k, v)
    return o


def _mat_rai():
    m, sf = nu("rai"); ge = N_(m, "ShaderNodeNewGeometry").outputs; vue = math_(m, "ABSOLUTE", N_(m, "ShaderNodeVectorMath", {0: ge["Normal"], 1: ge["Incoming"]}, operation="DOT_PRODUCT").outputs[1]); q = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs; s = math_(m, "ABSOLUTE", q[1])
    po = ge["Position"]; t = N_(m, "ShaderNodeValue"); t.outputs[0].default_value = 0.; dec = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", t.outputs[0], .010), 1: math_(m, "MULTIPLY", t.outputs[0], .006), 2: math_(m, "MULTIPLY", t.outputs[0], -.013)}).outputs[0]; pp = N_(m, "ShaderNodeVectorMath", {0: po, 1: dec}, operation="ADD").outputs[0]
    nu_ = remap(m, noise(m, pp, 34, 4, .62), .28, .74, .35, 1.25); gr = math_(m, "POWER", remap(m, noise(m, pp, 900, 2, .5), .60, .80), 2.); dens = math_(m, "ADD", nu_, math_(m, "MULTIPLY", gr, 5.)); ch = math_(m, "EXPONENT", math_(m, "MULTIPLY", s, -5.5)); k = N_(m, "ShaderNodeValue"); k.outputs[0].default_value = 1.
    f = math_(m, "MULTIPLY", math_(m, "MULTIPLY", math_(m, "POWER", vue, 1.15), dens), math_(m, "MULTIPLY", ch, k.outputs[0])); e = N_(m, "ShaderNodeEmission", {0: (1., .60, .24), 1: f}).outputs[0]; tr = N_(m, "ShaderNodeBsdfTransparent").outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeAddShader", {0: e, 1: tr}).outputs[0], sf); m.use_backface_culling = False; return m, k.outputs[0], t.outputs[0]


def rai(i, L=.42, r=None, y0=.004, col=None):
    if not hasattr(rai, "m") or rai.m.name not in bpy.data.materials: rai.m, rai.k, rai.t = _mat_rai()
    r = r or RT * .94; n = 40; s = np.concatenate([[-y0], np.linspace(.0, L, 24)]); a = np.arange(n) * TAU / n; V = np.stack([np.tile(np.cos(a) * r, len(s)), -np.repeat(s, n), np.tile(np.sin(a) * r, len(s))], 1); N = np.stack([np.tile(np.cos(a), len(s)), np.zeros(n * len(s)), np.tile(np.sin(a), len(s))], 1)
    o = npmesh("rai%d" % i, V, grille(len(s), n), rai.m, N); o.location = centre(i)
    for q in ("diffuse", "glossy", "transmission", "shadow", "volume_scatter"): setattr(o, "visible_" + q, False)
    return o


def oriente(o, d):
    """tourne le rayon (axe -y) selon la direction d de la lumière"""
    o.rotation_mode = "XYZ"; o.rotation_euler = Vector((0, -1, 0)).rotation_difference(Vector(d).normalized()).to_euler()
