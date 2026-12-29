"""f17_commun.py : petits objets de métier du plan f17, faits pour se reconnaître vus d'en haut, même à la taille d'un téléphone. Mètres, posés à la hauteur z de loc.
  panier_mangues(loc, rz)   corbeille tressée ronde, sept mangues
  ananas(loc, rz)           ananas couché, la couronne de feuilles vers +x
  baguette(loc, rz)         pain couché le long de x, trois entailles
  tasse(loc, rz, the=False) tasse blanche et sa soucoupe, café (ou thé)"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from f03_commun import *


def boule(nom, n, k, forme, mat, parent=None, attr_=None):
    """surface fermée : forme(u, a) → (n, k, 3), u de 0 (bout) à 1 (bout), a l'angle ; normales calculées"""
    u = np.linspace(0, 1, n)[:, None]; a = (np.arange(k) * TAU / k)[None]; V = np.stack(np.broadcast_arrays(*forme(u, a)), -1); e = np.concatenate([V[:, -1:], V, V[:, :1]], 1); N = np.cross(np.gradient(e, axis=1), np.gradient(e, axis=0))[:, 1:-1]; N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); c = V.mean((0, 1)); N[0], N[-1] = V[0].mean(0) - c, V[-1].mean(0) - c; N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    F = grille(n, k); s = 1 if ((V - c) * N).sum(-1).mean() > 0 else -1; N = N * s; W = V.reshape(-1, 3); q = F[(n // 2) * k]; F = F if np.cross(W[q[1]] - W[q[0]], W[q[2]] - W[q[0]]) @ N.reshape(-1, 3)[q[0]] > 0 else F[:, ::-1]; o = npmesh(nom, W, F, mat, N.reshape(-1, 3)); o.parent = parent
    if attr_ is not None: attribut(o, attr_[0], np.broadcast_to(attr_[1](u, a), (n, k)).ravel())
    return o


# ------------------------------------------------------------------ corbeille de mangues
def vannerie(nom="vannerie"):
    """fibres blondes en couronnes, et des dents de fibre brune, comme les corbeilles du marché"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = material(nom, (.58, .38, .17), .72, 0., Specular_IOR_Level=.25); a, ra, z = polaire(m); t = math_(m, "SINE", math_(m, "MULTIPLY", a, 74.)); g = noise(m, objco(m), 34, 4, .6); h = math_(m, "ADD", ra, math_(m, "MULTIPLY", z, .9)); d = math_(m, "GREATER_THAN", math_(m, "SINE", math_(m, "ADD", math_(m, "MULTIPLY", a, 11.), math_(m, "MULTIPLY", h, 95.))), .38)
    c = mixc(m, remap(m, t, -.9, .9), (.44, .27, .11), (.72, .50, .25)); c = mixc(m, remap(m, g, .4, .7, 0., .35), c, (.33, .18, .07)); c = mixc(m, math_(m, "MULTIPLY", d, .86), c, (.085, .032, .014)); wire(m, c, "Base Color"); wire(m, bump(m, t, .0016, .7), "Normal"); return m


def peau_mangue(nom="mangue"):
    """du vert au jaune, joue rouge ; chaque fruit un peu différent"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = material(nom, (.80, .36, .03), .34, 0., Specular_IOR_Level=.45, Coat_Weight=.12, Coat_Roughness=.3); co = objco(m); al = N_(m, "ShaderNodeObjectInfo").outputs["Random"]; q = N_(m, "ShaderNodeSeparateXYZ", {0: co}).outputs; g = noise(m, co, 26, 4, .55); f = noise(m, co, 900, 2, .5)
    k = math_(m, "ADD", math_(m, "MULTIPLY", q[0], 9.), math_(m, "ADD", math_(m, "MULTIPLY", g, .8), math_(m, "MULTIPLY", al, .55))); c = mixc(m, remap(m, k, .10, .62), (.20, .27, .022), (.86, .42, .030)); r = math_(m, "ADD", math_(m, "MULTIPLY", q[1], 11.), math_(m, "ADD", math_(m, "MULTIPLY", g, .7), math_(m, "MULTIPLY", al, .30))); c = mixc(m, remap(m, r, .42, .95, 0., .92), c, (.62, .055, .018)); c = mixc(m, math_(m, "MULTIPLY", remap(m, f, .62, .74), .35), c, (.90, .62, .20)); wire(m, c, "Base Color"); return m


def mangue(parent, loc, rot, k=1.):
    def forme(u, a):
        t = math.pi * u; r = np.sin(t) ** .82; x = -np.cos(t) * .053; w = 1 + .10 * np.cos(t); return x, r * w * (.040 * np.cos(a)) + .008 * np.sin(t), r * w * .036 * np.sin(a)
    o = boule("mangue", 26, 32, forme, peau_mangue(), parent); o.location = loc; o.rotation_euler = rot; o.scale = (k,) * 3; n = bpy.data.materials.get("queue") or material("queue", (.10, .055, .025), .8); s = tige("mangue_queue", [(-50, 5, 0), (-55, 5.4, .5), (-60, 7, 1.5)], [2.6, 1.8, 1.6], n, o, 10); return o


def panier_mangues(loc=(0, 0, 0), rz=0., r=.145, h=.070, graine=6):
    e = vide("panier", loc); e.rotation_euler = (0, 0, rz); m = vannerie(); R, Z = r * 1e3, h * 1e3; n = 9; t = np.linspace(0, 1, n * 8 + 1); f = np.linspace(R * .60, R, len(t)) - 12 * np.sin(t * math.pi) * -.6; z = 4 + (Z - 4) * t ** 1.25; o_ = 3.0 * np.abs(np.sin(t * n * math.pi)) ** .8
    P = [(0, 0), (R * .56, 0, 2)] + [(a + b, c) for a, b, c in zip(f, o_, z)]; Q = [(a - 7 - b, c) for a, b, c in zip(f, o_, z)][::-1] + [(R * .52, 7, 2), (0, 7)]; tour("panier_corps", P + Q, m, 120, parent=e, seg=2)
    a = np.linspace(0, TAU, 145); tige("panier_bord", np.stack([(R - 2 + 1.6 * np.sin(a * 36)) * np.cos(a), (R - 2 + 1.6 * np.sin(a * 36)) * np.sin(a), Z + 1 + 1.4 * np.cos(a * 36)], 1), 6.6, m, e, 12)
    g = np.random.default_rng(graine)
    for i in range(5): q = i * TAU / 5 + .3; mangue(e, (.078 * math.cos(q), .078 * math.sin(q), .052 + g.uniform(-.004, .004)), (g.uniform(-.3, .3), g.uniform(-.25, .25), q + H_ + g.uniform(-.35, .35)), g.uniform(.94, 1.08))
    mangue(e, (-.030, .012, .096), (.2, -.15, .7), 1.04); mangue(e, (.040, -.018, .094), (-.25, .2, 2.5), .98); return e


# ------------------------------------------------------------------ ananas
def ananas(loc=(0, 0, 0), rz=0., k=1.):
    e = vide("ananas", loc); e.rotation_euler = (0, 0, rz); e.scale = (k,) * 3; m = bpy.data.materials.get("ananas")
    if m is None: m = material("ananas", (.62, .30, .045), .5, 0., Specular_IOR_Level=.35); y = attr(m, "oeil"); g = noise(m, objco(m), 40, 4, .6); q = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs; c = mixc(m, remap(m, y, .10, .75), (.085, .040, .010), (.74, .36, .045)); c = mixc(m, remap(m, y, .80, 1.), c, (.30, .20, .05)); c = mixc(m, math_(m, "MULTIPLY", remap(m, math_(m, "ADD", q[0], math_(m, "MULTIPLY", g, .06)), .05, .10), .55), c, (.16, .19, .03)); wire(m, c, "Base Color")
    L, R = .165, .056
    def oeil(u, a): i, j = u * 9., a / TAU * 13.; p, q = i + j, i - j; return np.clip(np.minimum(np.abs(np.sin(math.pi * p / 2 * 1.)), np.abs(np.sin(math.pi * q / 2 * 1.))) * 1.5, 0, 1)
    def forme(u, a): t = math.pi * u; r = np.sin(np.clip(t, .06, math.pi - .06)) ** .42 * R * (1 - .10 * u) + .0050 * oeil(u, a) * np.sin(t) ** .3; r = r * np.where((u == 0) | (u == 1), .0, 1.); return (u - .5) * L, r * np.cos(a), r * np.sin(a)
    o = boule("ananas_corps", 76, 130, forme, m, e, ("oeil", oeil)); o.location = (0, 0, R)
    f = bpy.data.materials.get("ananas_feuille")
    if f is None: f = material("ananas_feuille", (.050, .115, .030), .48, 0., Specular_IOR_Level=.4); t = attr(f, "t"); wire(f, mixc(f, remap(f, t, .0, 1.), (.11, .16, .055), (.040, .105, .028)), "Base Color")
    g = np.random.default_rng(3); V, N, F, T = [], [], [], []; n0 = 0
    for i in range(46):
        an = i * 2.39996; ec = .16 + 1.02 * (i / 46) ** .8 + g.uniform(-.08, .08); lg = (.118 - .046 * (i / 46)) * g.uniform(.86, 1.12); s = np.linspace(0, 1, 9); d = ec + .55 * s ** 1.5; x = np.cumsum(np.cos(d)) * lg / 9; q = np.cumsum(np.sin(d)) * lg / 9; w = .0092 * (1 - s) ** .65 * (1 - .25 * np.exp(-s * 9)); r_ = np.array([math.cos(an), math.sin(an)]); C = np.stack([L / 2 - .010 + x, r_[0] * q, r_[1] * q + R], 1); cote = np.array([0, -r_[1], r_[0]]); no = np.stack([np.sin(d), -r_[0] * np.cos(d), -r_[1] * np.cos(d)], 1); W = np.stack([C + cote * w[:, None] + no * w[:, None] * .45, C, C - cote * w[:, None] + no * w[:, None] * .45], 1); V.append(W.reshape(-1, 3)); N.append(np.repeat(no[:, None], 3, 1).reshape(-1, 3)); F.append(grille(9, 3, False) + n0); T.append(np.repeat(s, 3)); n0 += 27
    V = np.concatenate(V); V[:, 2] = np.maximum(V[:, 2], .002); o = npmesh("ananas_couronne", V, np.concatenate(F), f, np.concatenate(N)); o.parent = e; attribut(o, "t", np.concatenate(T)); return e


# ------------------------------------------------------------------ baguette de pain
def baguette(loc=(0, 0, 0), rz=0., L=.40, l=.066, graine=1):
    m = bpy.data.materials.get("croute")
    if m is None: m = material("croute", (.56, .25, .065), .55, 0., Specular_IOR_Level=.3); k = attr(m, "mie"); co = objco(m); g = noise(m, co, 22, 5, .6); f = noise(m, co, 260, 3, .6); c = mixc(m, remap(m, g, .32, .70), (.70, .36, .10), (.42, .155, .034)); c = mixc(m, math_(m, "MULTIPLY", remap(m, f, .55, .75), .35), c, (.86, .62, .34)); c = mixc(m, k, c, (.90, .66, .36)); wire(m, c, "Base Color"); wire(m, bump(m, f, .0012, .5, bump(m, g, .004, .4)), "Normal")
    ph = np.random.default_rng(graine).uniform(0, 1)
    def fente(u, a): v = (u * 5.2 + ph - (a - math.pi / 2) * .42); d = np.abs((v % 1.) - .5); return np.clip(1 - d / .13, 0, 1) ** .8 * (np.sin(a) > .15) * np.clip((u - .07) * 14, 0, 1) * np.clip((.93 - u) * 14, 0, 1) * np.clip((np.sin(a) - .15) * 4, 0, 1)
    def forme(u, a): r = np.clip(4 * u * (1 - u) * 1.9, 0, 1) ** .55; r = r * (1 + .03 * np.sin(u * 19 + graine)) - .10 * fente(u, a) * r; return (u - .5) * L, r * l / 2 * np.cos(a) + .006 * np.sin(u * 4 + graine), r * l * .36 * np.sin(a)
    o = boule("baguette", 90, 48, forme, m, None, ("mie", fente)); o.location = (loc[0], loc[1], loc[2] + l * .34); o.rotation_euler = (0, 0, rz); return o


# ------------------------------------------------------------------ tasse et soucoupe
def tasse(loc=(0, 0, 0), rz=0., the=False):
    m = bpy.data.materials.get("faience") or material("faience", (.76, .73, .67), .22, 0., Specular_IOR_Level=.5); c = "the" if the else "cafe"; b = bpy.data.materials.get(c) or material(c, (.34, .115, .016) if the else (.050, .018, .007), .08, 0.); e = vide("tasse", loc); e.rotation_euler = (0, 0, rz)
    tour("soucoupe", [(0, 0), (40, 0, 2), (70, 9, 20), (73, 12, 1.4), (69, 12.4, 1), (40, 5.4, 12), (0, 4.4)], m, 72, parent=e); tour("tasse_corps", [(0, 5), (23, 5, 3), (25, 9, 3), (39, 34, 22), (41, 62, 6), (39.6, 62.8, .6), (37.4, 60, 3), (35.5, 36, 18), (20, 12, 8), (0, 11)], m, 72, parent=e); tour("tasse_boisson", [(37.2, 53.5, .4), (0, 53.6)][::1], b, 48, parent=e)
    a = np.linspace(-1.25, 1.25, 22); tige("tasse_anse", np.stack([38 + 20 * np.cos(a) - 6, 0 * a, 36 + 18 * np.sin(a)], 1), 3.6, m, e, 12); return e
