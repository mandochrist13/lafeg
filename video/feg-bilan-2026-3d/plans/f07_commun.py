"""f07_commun : la planche debout, face aux notes ; la lumière est derrière. À chaque date, la mèche arrive de la droite, traverse, repart : un rai sort.
  P = Planche(ouverts, {trou: image où la mèche a traversé}, dernière)   → objets animés dans P.objets ; P.anime(f)
  stations(L) → fonction f → (point visé, avance) ; L = [(image d'arrivée, image de départ, Vector)]"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_planche import *; from ch_outils import meche, cle, vide, acier
from ch_atelier import copeau, mat_copeau
import ch_planche as _CP
D = Vector((.34, -.80, -.42)).normalized()
G = Vector((0, 0, -3.2))                                                 # pesanteur ralentie (tout est très petit)


def eclat(nom, g, mat):
    """miette de bois : petite lamelle un peu tordue, 0,6 à 3 mm"""
    l, w = .0011 * g.lognormal(0, .45), .00045 * g.uniform(.6, 1.6); u = np.linspace(-1, 1, 5); V = np.array([[l * a, b * w * (1 - .5 * abs(a)), .25 * l * a * a + b * w * .5 * a] for a in u for b in (-1, 1)]); N = np.tile([0., 0., 1.], (10, 1))
    o = npmesh(nom, V, np.array([(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(4)]), mat, N, V[:, :2] * 20)
    for q in ("bord", "bout", "al"): attribut(o, q, np.full(10, .3))
    return o


def rondelle(i, mat=None):
    """le bois qui ferme encore le trou i, face aux notes (même fil, même croix) ; un trait d'ombre au bord"""
    c = TROUS[i]; n = 72; a = np.arange(n) * TAU / n; V, U = [], []
    for r in (1e-5, RT * .5, RT * .9, RT + .0007): V.append(np.stack([np.cos(a) * r, np.full(n, .00001), np.sin(a) * r], 1)); U.append(np.stack([c[1] + np.sin(a) * r, c[0] + np.cos(a) * r], 1) + AL * 3.1)
    F = np.array([(k * n + j, (k + 1) * n + j, (k + 1) * n + (j + 1) % n, k * n + (j + 1) % n) for k in range(3) for j in range(n)]); V = np.concatenate(V); o = npmesh("rondelle%d" % i, V, F, mat or matiere(), np.tile([0., -1., 0.], (len(V), 1)), np.concatenate(U)); o.location = centre(i)
    for k, v in (("bord", 0.), ("bout", 0.), ("al", AL)): attribut(o, k, np.full(len(V), v))
    return o


class Planche:
    def __init__(s, ouverts, cibles, force=.105, fond=3.4, soleil=9., n=30, chute=13., notes="crayon.png"):
        if "okoume_planche" not in bpy.data.materials: _CP._crayon(okoume("okoume_planche", True), 1.35, notes)      # mine un peu plus grasse : lisible sur un téléphone
        s.cibles = dict(cibles); s.ouverts = [i for i in ouverts if i not in s.cibles]; planche(s.ouverts, list(s.cibles)); s.past = {i: rondelle(i) for i in s.cibles}; s.rais = {}
        for i in list(s.ouverts) + list(s.cibles): r = rai(i); oriente(r, D); s.rais[i] = r
        rai.k.default_value = force; s.so = sun(tuple(-D), soleil, (1., .78, .50), .6); m, s.f_fond = emission("clair", (1., .62, .28), fond); d = quads("dehors", [[(-1.2, .9, -.8), (1.2, .9, -.8), (1.2, .9, .9), (-1.2, .9, .9)]], m); link(d); d.visible_diffuse = False
        s.froid = area((-.55, -.55, .30), (0, 0, 0), .16, 1.5, (.70, .84, 1.), "froid"); s.retour = area((.5, -.9, -.35), (0, 0, 0), .5, 1.2, (1., .66, .36), "retour")
        w = bpy.data.worlds.new("nuit"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .13, .20, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .012
        s.m = meche("meche", 14.6, 104., 30., 46.); s.mv = vide("mandrin"); s.m.parent = s.mv; s.m.rotation_euler = (math.pi / 2, 0, 0)       # axe +z de la mèche → vers nous (-y) ; pointe vers la planche (+y)
        for q in rai.m.node_tree.nodes:                                    # rais plus courts : ils ne voilent pas les notes voisines
            if q.type == "MATH" and q.operation == "MULTIPLY" and abs(q.inputs[1].default_value + 5.5) < 1e-4: q.inputs[1].default_value = -chute
        mc = okoume("sciure", True); c_ = principled(mc).inputs["Base Color"].links[0].from_socket; ou = next(q for q in mc.node_tree.nodes if q.type == "OUTPUT_MATERIAL"); em = N_(mc, "ShaderNodeEmission", {0: (1., .56, .24), 1: .55}).outputs[0]; tl = N_(mc, "ShaderNodeBsdfTranslucent", {0: c_}).outputs[0]; mc.node_tree.links.new(N_(mc, "ShaderNodeAddShader", {0: N_(mc, "ShaderNodeMixShader", {0: .5, 1: principled(mc).outputs[0], 2: tl}).outputs[0], 1: em}).outputs[0], ou.inputs["Surface"])
        s.cop = {}; g = np.random.default_rng(17)
        for i, t in s.cibles.items():
            L = []
            for k in range(n):
                o = eclat("c%d_%d" % (i, k), g, mc); a = g.uniform(0, TAU); q = g.uniform(.4, 1.)
                L.append(dict(o=o, t=t - g.uniform(0, 12), p=centre(i) + Vector((math.cos(a) * RT * q, -.0025, math.sin(a) * RT * q)), v=Vector((math.cos(a) * g.uniform(.02, .10) + .05, -g.uniform(.10, .34), math.sin(a) * g.uniform(.02, .10) + .10)), w=Vector(g.normal(0, 7, 3)), r=Vector(g.uniform(0, TAU, 3))))
            s.cop[i] = L
        s.objets = [s.mv, s.so, s.froid, s.retour] + list(s.past.values()) + [s.rais[i] for i in s.cibles] + [c["o"] for L in s.cop.values() for c in L]

    def anime(s, f):
        # la mèche : arrive en 9 images, perce en 12, reste 2, repart en 8 ; entre deux trous elle attend hors du cadre
        i = min(s.cibles, key=lambda k: abs(f - (s.cibles[k] - 2))); t = s.cibles[i]; u = f - t
        y = -.42 + (.416) * ease(u, -24, -13, "smooth") + .017 * ease(u, -13, 0, "linear" if False else "smooth") - (.433) * ease(u, 2, 11, "smooth"); c = centre(i); s.mv.location = (c.x, y, c.z); s.mv.rotation_euler = (0, f * TAU / 11., 0); s.mv.location += Vector((.00012 * math.sin(f * 2.1), 0, .00012 * math.cos(f * 2.7)))
        for k, t in s.cibles.items():
            s.past[k].location = centre(k) if f < t - 6 else Vector((0, 5, 0)); e = ease(f, t + 2, t + 7); s.rais[k].scale = (max(.001, min(1, e * 2)),) * 1 + (max(.001, e), max(.001, min(1, e * 2)))
            for q in s.cop[k]:
                h = max(0., (f - q["t"]) / 24.); vis = f >= q["t"] and h < 1.1; q["o"].scale = (1, 1, 1) if vis else (1e-4,) * 3; a = 3.2; z = (1 - math.exp(-a * h)) / a; q["o"].location = q["p"] + q["v"] * z * 1.7 + G * (h - z) / a * .9; q["o"].rotation_euler = tuple(q["r"] + q["w"] * h)
        cle(rai.t, f / 24., f)


def stations(L):
    def ou(f):
        p = L[0][2]
        for (a0, d0, p0), (a1, d1, p1) in zip(L, L[1:]):
            if f >= d0: p = p0 + (p1 - p0) * ease(f, d0, a1, "smooth")
        return p
    return ou


def milieu(j, dz=.0065):
    n = NOTE[j]; return Vector(((n["tx"] + n["tw"] / 2) / 1000, 0, n["ty"] / 1000 + dz))
