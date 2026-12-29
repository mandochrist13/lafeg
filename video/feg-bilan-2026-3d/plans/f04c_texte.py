"""f04c_texte : « Autour de la table, les entreprises ont dit ce qu'elles vivaient vraiment. L'administration a écouté. Le texte a été corrigé. Parce qu'ils étaient là. »
Une feuille au soleil, vue de tout près ; deux autres glissent à côté d'elle, venues de chaque bord de la table ; la pointe d'un crayon de menuisier rouge entre, barre quelques mots, pose un signe d'insertion et le répète dans la marge ; puis la caméra recule entre deux épaules et découvre celles et ceux qui sont assis autour, de dos, devant la mer.
Images 1 à 284 (276 + 8). Tous les instants sont dans f04c_temps.py ; la page et le chemin de la pointe viennent de f04c_image.py (à relancer si l'on change un instant du crayon)."""
import sys, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f04_commun import *; import f03_commun as S3; from f04c_temps import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = Vector((.0, -2.28, ZT + .0002)); LAST = 284
# ------------------------------------------------------------------ la salle : cinq personnes au bout de la table, d'autres plus loin, toutes de dos
P = [(-1, -1.42, "GreenChair_01", "jeune", .36, .30, None), (1, -1.30, "gallinera_chair", "conseillere", .36, -.30, None), (-1, -.40, "dining_chair_02", "homme_chemise", .34, .20, None), (1, -.20, "painted_wooden_chair_01", "marchande", .34, -.22, None), (-1, .75, "modern_arm_chair_01", "conseiller", .36, .14, None), (1, .95, "SchoolChair_01", "maman", .34, -.14, None)]
R = table_jour(P, E("SOL", (19., 15.5, 26.))); z = ZT + .0002
Q = [("maman", (-.45, -3.34), -.04, "okoume", ("bloc", "table"), 9., (.0, -1.9)), ("homme_chemise", (.47, -3.36), .07, "plastic_monobloc_chair_01", ("table", "bloc"), 11., (.0, -1.9)), ("ancien", (-1.12, -2.74), -.62, "dining_chair_02", ("croise", "croise"), 7., (-.1, 1.5)), ("etudiante", (1.14, -2.72), .62, "SchoolChair_01", ("table", "table"), 9., (.1, 1.8))]
PRES = []
for i, (q, (x, y), rz, ch, mn, bu, re_) in enumerate(Q): c = S3.siege(ch, (x, y, 0), rz); e = S3.assis(q, (x, y + .02, 0), rz, regard=re_, buste=bu, mains=mn); PRES.append((e, c))
GENS = S3.vivants(R["gens"] + [e for e, _ in PRES])
# ------------------------------------------------------------------ les feuilles
PA, INS = page(O, "page"); PB, _ = page(O, "page_b", coins=(2., 5.), teinte=(.70, .745, .755), retourne=True, trait=False, dessous=0); PC, _ = page(O, "page_c", coins=(6., 1.), teinte=(.82, .70, .50), trait=False, retourne=True, dessous=1)
S3.eau_claire(); S3.verre_eau((-.34, -1.86, z), .55); S3.pile((.44, -1.34, z), -1.45, 3, 4); S3.pile((-.44, -.62, z), 1.5, 3, 6); S3.carafe((.12, -.95, z)); S3.porte_nom("", (.40, -.72, z), 1.35, blanc=True, nom="carton_a"); S3.porte_nom("", (-.40, -1.02, z), -1.35, blanc=True, nom="carton_b")
# ------------------------------------------------------------------ le crayon
CR = crayon(); TR = json.load(open(os.path.join(LIB, "f04", "trajet.json"))); TF, TP = np.array(TR["f"]), np.array(TR["p"])
def pointe(f): x, y, h = (float(np.interp(f, TF, TP[:, i])) for i in range(3)); return Vector((x, y, h + 1e3 * float(relief_page(x, y)) + .05)) * 1e-3
def tient_ou_tombe(f):
    """tenu, il écrit ; lâché (TS), il tombe à plat sur sa face large, rebondit à peine et reste là, rouge, à côté du mot corrigé"""
    w = math.sin(min(f, TS) * .9) * .012; tenir(CR, O + pointe(min(f, TS)) + Vector((0, 0, .0012)), (.58 + w, -.17 + .03 * math.sin(min(f, TS) * .37), .80), math.radians(6 * math.sin(min(f, TS) * .31)))
    if f > TS:
        q0, p0 = CR.rotation_euler.to_quaternion(), CR.location.copy(); u = clamp((f - TS) / (TP_ - TS)); l = 0.
        for f0, n, h in ((TP_, 3.2, 5.), (TP_ + 3.2, 1.9, 1.4)):
            if 0 < f - f0 < n: v = (f - f0) / n; l = math.radians(h * 4 * v * (1 - v))
        z = Vector((.955 * math.cos(l), -.297 * math.cos(l), -.003 + math.sin(l))).normalized(); y = Vector((0, 0, 1)); y = (y - z * y.dot(z)).normalized(); q1 = Matrix((y.cross(z), y, z)).transposed().to_quaternion(); CR.rotation_euler = q0.slerp(q1, u ** 2.1).to_euler("XYZ", CR.rotation_euler); CR.location = p0.lerp(O + Vector((.096, -.007, .0059)), u ** 1.4)
cam = camera(45, 11.); dof = cam.data.dof
LA = [(1, (-.062, -.262, .057)), (60, (-.046, -.259, .060)), (118, (-.022, -.250, .076)), (163, (.004, -.236, .112)), (R0, (.014, -.231, .119))]      # au ras de la feuille, puis un peu plus haut pour voir le trait
CA = [(1, (-.016, .030, .014)), (60, (-.010, .030, .013)), (118, (.0, .020, .006)), (163, (.016, .008, .0)), (R0, (.027, .006, .0))]
# le recul : un seul geste, sans à-coup. Le chemin est une courbe douce entre les deux épaules, puis au-dessus ; l'éloignement (logarithme de la distance) n'a qu'une bosse de vitesse, départ lent, longue arrivée ; l'objectif s'ouvre avec lui ;
# et c'est la place du trait rouge dans l'image qui guide l'inclinaison : la feuille corrigée descend d'un seul mouvement vers le bas du cadre pendant que la table et les gens entrent par le haut. Contrôle sans Blender : epreuves/f04_essais/recul2.py
def _bosse(a, b): u = np.linspace(0, 1, 1601); v = u ** a * (1 - u) ** b; p = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; return u, p / p[-1]
_E, _I = _bosse(1.8, 2.6), _bosse(1.8, 3.2); _P0, _P1, _T0, _T1 = (np.array(v) for v in (LA[-1][1], (.0, -3.22, .855), (-.02, -2.9, 1.20), (-.005, -2.9, .36)))
_t = np.linspace(0, 1, 2001)[:, None]; _P = (2 * _t ** 3 - 3 * _t ** 2 + 1) * _P0 + (_t ** 3 - 2 * _t ** 2 + _t) * _T0 + (3 * _t ** 2 - 2 * _t ** 3) * _P1 + (_t ** 3 - _t ** 2) * _T1; _s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]
_loi = lambda f, b: float(np.interp((f - R0) / (R1 - R0), *b)); _K = .5; MARQUE = np.array((.003, .004, .0)); XY1 = (.0005, -.1127)                                                 # place finale du trait dans l'image (fractions de la largeur depuis le centre, y vers le haut)
def objectif(f): return 45. * (28. / 45.) ** _loi(f, _E)
def recul(f): return (_K * ((_s[-1] + _K) / _K) ** _loi(f, _E) - _K) / _s[-1]              # part du chemin parcourue
def _angles(v): v = np.asarray(v, float) / np.linalg.norm(v); return math.atan2(v[0], v[1]), math.asin(v[2])
def _place(loc, cible, fx): (la, ta), m = _angles(np.array(cible) - np.array(loc)), MARQUE - np.array(loc); z = np.array((math.sin(la) * math.cos(ta), math.cos(la) * math.cos(ta), math.sin(ta))); x = np.array((math.cos(la), -math.sin(la), 0.)); return fx * float(m @ x) / float(m @ z), fx * float(m @ np.cross(x, z)) / float(m @ z)
XY0 = _place(LA[-1][1], CA[-1][1], 45. / 36)
def trajet(f):
    if f <= R0: return Vector(spline(LA, f)), Vector(spline(CA, f))
    l = recul(f) * _s[-1]; loc = np.array([np.interp(l, _s, _P[:, i]) for i in range(3)]) + np.array((0, -.010, .003)) * ease(f, R1 - 14, LAST + 30, "linear"); g = _loi(f, _I); fx = objectif(f) / 36
    a, b = ((XY0[i] + (XY1[i] - XY0[i]) * g) / fx for i in (0, 1)); la, el = _angles(MARQUE - loc); ta = math.asin(math.sqrt((1 + a * a + b * b) / (1 + b * b)) * math.sin(el)) - math.atan(b); la -= math.atan2(a, math.cos(ta) - b * math.sin(ta))      # la caméra vise de façon que le trait soit à la place voulue
    return Vector(loc), Vector(loc + np.array((math.sin(la) * math.cos(ta), math.cos(la) * math.cos(ta), math.sin(ta))))
def animate(f):
    S3.balance(GENS, f)
    for e, c in PRES[:2]:                                                # les deux dossiers les plus proches : hors champ pendant le gros plan (la caméra est à leur place), ils entrent quand elle recule
        for o in (e, c):
            for q in [o] + list(o.children_recursive): q.hide_render = f < R0 + 1; q.keyframe_insert("hide_render", frame=f)
    a = ease(f, *GL1, "out"); PB.location = O + Vector((lerp(-.62, -.236, a), lerp(.02, .045, a), 0)); PB.rotation_euler = (0, 0, math.radians(lerp(21., 9., a)))
    b = ease(f, *GL2, "out"); PC.location = O + Vector((lerp(.70, .246, b), lerp(-.01, .062, b), .0004)); PC.rotation_euler = (0, 0, math.radians(lerp(-24., -8., b)))
    CR.hide_render = f < TE; CR.keyframe_insert("hide_render", frame=f); tient_ou_tombe(f)
    cle(INS, float(np.clip((f - TB0) / (TM1 - TB0), 0, 1.02)) if f >= TB0 else -.05, f)
    loc, cib = trajet(f); p = recul(f) if f > R0 else 0.; le = objectif(f); d0 = (loc - Vector((.004, .004, 0))).length; fo = d0 if f <= R0 else lerp(d0, (loc - Vector((.0, -.62, .10))).length, ease(p, .45, .85))
    dof.aperture_fstop = lerp(11., 2.8, ease(p, .02, .45)); dof.keyframe_insert("aperture_fstop", frame=f); pose(cam, O, loc, cib, le, focus=fo, shake=.16, f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
run("f04c_texte", LAST, animate, [cam, PB, PC, CR] + [e for e, *_ in GENS], bounces=(6, 3, 3, 5, 12))
