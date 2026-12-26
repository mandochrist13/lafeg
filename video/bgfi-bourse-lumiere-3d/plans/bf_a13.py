"""A13 « Vingt étoiles » (58,25 → 61,50 s, 78 images) : vingt étoiles de laiton dans le granit du quai, et une ligne de texte.
UNE seule image calculée ; huit groupes de lumières (nuit, étoile, cinq places de la grappe, lampe douce) séparés et mélangés en finition (bf_a13_fini.py) ; la petite avancée de l'appareil y est refaite aussi."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from bf_quai import *
import bf_quai as BQ, bf_a13_commun as P
from bf_debruit import separer
s = reset(); val = lambda k, d: float(os.environ.get(k, d)); rng = np.random.default_rng(8)
# ---------------------------------------------------------------- pavés : une grille simple qui continue de tous côtés ; une longue bande de trois dalles porte le texte
MO, JO = P.mots(); j = .0045; R, plats = [], []; y0 = P.RANGS[0] - P.PAVE / 2
for i in range(-5, 9):                                                               # rangées, de y0 - 5 pavés jusqu'au bord ; i = -1 : la bande du texte
    if i == -1:
        ya, yb = y0 - P.PAVE * .92, y0; X = [-P.PAVE * 5.5 - .9, -1.70] + JO + [1.70, P.PAVE * 5.5 + .9]
        for a, b in zip(X[:-1], X[1:]): R.append((a + j, b - j, ya + j, yb - j)); plats.append(len(R) - 1)
        continue
    ya = y0 + i * P.PAVE if i >= 0 else y0 - P.PAVE * .92 + (i + 1) * P.PAVE; yb = ya + P.PAVE
    if ya >= P.Y_BORD - .05: break
    yb = min(yb, P.Y_BORD)
    for c in range(-7, 8):
        xa = (c - .5) * P.PAVE + (0 if 0 <= i <= 3 or i > 3 else P.PAVE / 2 * (i % 2)); e = j * rng.uniform(.7, 1.5); R.append((xa + e, xa + P.PAVE - e, ya + e, yb - e))
        if 0 <= i <= 3 and -2 <= c <= 2: plats.append(len(R) - 1)
g1, g2 = BQ._champ(11, 1.9, 2, 14, 9.), BQ._champ(12, 1.4, 20, 160, 9.)
tache = lambda x, y, cx, cy, rx, ry: np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)); FL = ((-1.95, 3.30, .50, .34), (1.98, 4.42, .26, .24), (-2.25, 4.62, .62, .34), (.62, 2.36, .60, .20))
def creux(x, y):
    """eau (appelée dalle par dalle : x, y sont les points d'une seule dalle). La pierre sèche du milieu vers les bords, chaque dalle à son rythme ; les joints gardent un liseré humide, irrégulier ; l'eau libre reste dans les flaques, à bord net. Pas de grandes taches douces : elles faisaient des ombres de feuillage"""
    a, b, c, d = x.min(), x.max(), y.min(), y.max(); e = np.minimum(np.minimum(x - a, b - x), np.minimum(y - c, d - y)); s = math.sin(round(a, 2) * 12.9898 + round(c, 2) * 78.233) * 43758.5453; dal = s - math.floor(s) - .5; dal = -.62 if c < P.Y_T + .05 < d else dal; lis = np.exp(-(e / np.clip(.021 + .020 * g2(x, y), .006, .075)) ** 2) * np.clip(.50 + .55 * g1(x * 1.7 + 3, y * 1.7), 0, 1.1)
    return np.clip(.185 + .035 * g1(x, y) + .17 * dal + .24 * lis + .52 * sum(tache(x, y, u, v, p * 1.25, q * 1.25) for u, v, p, q in FL), 0, .60)
flaque(-3.2, 3.2, 1.9, P.Y_BORD, lambda x, y: -.0052 + .0060 * np.clip(sum(tache(x, y, *q) for q in FL) * 1.25 + .10 * g1(x * 2, y * 2), 0, 1) ** .8)
paves(R, plats=set(plats), creux=creux)
sable = memo("sable_joint", lambda: material("sable_joint", (.050, .043, .034), .9)); q = N_(sable); ob = q.n("ShaderNodeTexCoord").outputs["Object"]; q.met(q.p.inputs["Base Color"], q.mel(q.bruit(ob, 60., 5., .7), (.014, .012, .010), (.085, .074, .058))); b = q.n("ShaderNodeBump", Height=q.f("ADD", q.f("MULTIPLY", q.bruit(ob, 14., 4., .6), .006), q.f("MULTIPLY", q.bruit(ob, 260., 3., .7), .0016)), Strength=1., Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); mesh("sable", [(-6, 0, -.0085), (6, 0, -.0085), (6, P.Y_BORD + .3, -.0085), (-6, P.Y_BORD + .3, -.0085)], [(0, 1, 2, 3)], sable)
def redresse(o, c):
    """couchées au sol, les lettres loin du milieu semblent penchées (29° au bord) : on écarte leur tête, X' = X (1 + c (y - ligne de base)) ; c = .243 les mettrait tout droit, .15 garde un peu de la perspective des dalles"""
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); M = np.array(o.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; V[:, 0] *= 1 + c * (V[:, 1] - P.Y_T); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.update(); n = o.name; bpy.data.objects.remove(o); return link(bpy.data.objects.new(n, me))
if not os.environ.get("NUE"):                                                        # NUE=1 : la même dalle sans laiton ; la finition la montre là où un rang n'est pas encore allumé
    etoiles_laiton(P.ETOILES, P.RAYON, P.ALLONGE)
    for m, x, w in MO: o, l = texte_laiton(m, K.LATO_G, P.CORPS, (x, P.Y_T), P.ALL_T, espace=P.ESP); print("INFO", m, "%.3f m (prévu %.3f)" % (l, w))
    for o in [o for o in s.objects if o.type == "FONT"]: redresse(o, val("REDRESSE", .22))
# ---------------------------------------------------------------- rive du quai, eau, bollard, cordage
paves([(-6.1 + i * 1.46 + .005, -6.1 + (i + 1) * 1.46 - .005, P.Y_BORD + .006, P.Y_BORD + .66) for i in range(9)], 9, (), lambda x, y: .30 + .16 * g1(x, y), "rive", granit("granit_rive", 1.), ray=.030)
box("mur_quai", (13, .5, 3), (0, P.Y_BORD + .39, -1.55), material("mur_quai", (.03, .032, .034), .8))
ea = material("eau", (.004, .008, .012), .06); q = N_(ea); ob = q.n("ShaderNodeTexCoord").outputs["Object"]; b = q.n("ShaderNodeBump", Height=q.f("ADD", q.f("MULTIPLY", q.bruit(q.ech(ob, (.8, 1.5, 1.)), 1.0, 4., .55), .16), q.f("MULTIPLY", q.bruit(q.ech(ob, (3.4, 6., 1.)), 1., 3., .5), .022)), Strength=1., Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); mesh("eau", [(-60, P.Y_BORD + .5, -1.75), (60, P.Y_BORD + .5, -1.75), (60, 90, -1.75), (-60, 90, -1.75)], [(0, 1, 2, 3)], ea)
bx, by = 1.98, P.Y_BORD - .13; bollard((bx, by, 0), .3, .92); t = np.linspace(0, 1, 260); an = -2.2 + t * math.tau * 2.35; CO = np.stack([bx + (.205 + .012 * t) * np.cos(an), by + (.205 + .012 * t) * np.sin(an), .065 + .165 * t], 1)
dep = np.array([[bx + .9, by + .62, .30], [bx + 2.2, by + 1.9, .75], [bx + 5., by + 5., 1.9]]); u = np.linspace(0, 1, 60)[:, None]; fin = CO[-1]; Bz = lambda a, b_, c, d_: (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b_ + 3 * u * u * (1 - u) * c + u ** 3 * d_; tg = CO[-1] - CO[-2]; tg = tg / np.linalg.norm(tg)
cordage(np.concatenate([CO, Bz(fin, fin + tg * .25, dep[0] - (dep[1] - dep[0]) * .3, dep[0])[1:], Bz(dep[0], dep[0] + (dep[1] - dep[0]) * .3, dep[1], dep[2])[1:]]), .036)
q0 = CO[0]; u = np.linspace(0, 1, 90)[:, None]; tr = Bz(np.array([3.10, 3.30, .034]), np.array([2.45, 3.80, .034]), np.array([1.55, 4.40, .034]), np.array([q0[0] - .10, q0[1] - .24, .040])); tr[:, 0] += .030 * np.sin(np.linspace(0, 9, 90)); cordage(np.concatenate([tr, Bz(tr[-1], tr[-1] + (tr[-1] - tr[-3]) * 3, q0 - (CO[1] - CO[0]) * 14, q0)[1:]]), .036, nom="cordage_sol")
# ---------------------------------------------------------------- lumières
def panneau_grappe(i, loc, watts):
    """la grappe vue de loin : un grand panneau chaud dont l'émission dessine les rangs de lampes (visible dans le laiton et les flaques)"""
    o = area(loc, (0, 3.6, .2), 5.2, watts, CH, "grappe%d" % i, 180, 2.74); o.visible_camera = False; l = o.data; l.use_nodes = True; nt = l.node_tree; N, L = nt.nodes, nt.links; em = next(n for n in N if n.type == "EMISSION"); g = N.new("ShaderNodeNewGeometry"); se = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Parametric"], se.inputs[0])
    def m(op, a, b=0.):
        n = N.new("ShaderNodeMath"); n.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: L.new(v, n.inputs[k])
        return n.outputs[0]
    pic = lambda x, n, w: m("EXPONENT", m("MULTIPLY", m("POWER", m("DIVIDE", m("SUBTRACT", m("FRACT", m("MULTIPLY", x, float(n))), .5), w), 2.), -1.)); L.new(m("ADD", m("MULTIPLY", m("MULTIPLY", pic(se.outputs[0], 21, .22), pic(se.outputs[1], 7, .17)), 6.4), .25), em.inputs["Strength"]); return o
from bf_portique import CH
nuit(val("NUIT", .060)); lune = area((-9, 9, 11), (0, 3.6, 0), 5, val("LUNE", 620), (.50, .68, 1.0), "lune"); lune.visible_glossy = False; ph = sun((-.36, .82, .45), val("ETOILE", 2.2), tuple(K.BLANC), .5, "etoile")
G = [panneau_grappe(i, g[1:], val("WATTS", 900)) for i, g in enumerate(P.GRAPPE)]; doux = area((-1.6, -1.5, 3.4), (0, 3.2, 0), 1.6, val("DOUX", 60), CH, "doux")
separer(dict({"nuit": [lune], "etoile": [ph], "doux": [doux]}, **{"c%d" % i: [o] for i, o in enumerate(G)}), "nuit")
cam = camera(P.FOC / P.MARGE, 3.2); th = math.radians(P.VISE)
def animate(f): aim(cam, P.CAM, (P.CAM[0], P.CAM[1] + 10 * math.cos(th), P.CAM[2] - 10 * math.sin(th)), lens=P.FOC / P.MARGE, focus=P.NET)
def avant(d):
    if os.environ.get("NUE"): s.render.image_settings.color_depth = "16"                 # la dalle sans laiton ne sert qu'à boucher : fichier deux fois plus petit
run("bf_a13", P.N, animate, [cam], before=avant, bounces=(4, 2, 3, 2, 4), clamp_indirect=6.)
