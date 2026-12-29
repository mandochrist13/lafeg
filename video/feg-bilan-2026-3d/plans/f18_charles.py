"""f18_charles (images 1-204, + 10 → 214) : « Moi, c'est Charles. Je suis l'exemple, écrit en gris, dans le formulaire de la FEG. (silence) Les rendez-vous, eux, sont vrais. »
Le soir, sur la grande table : le téléphone dans sa cale, un carton de nom vierge, un crayon ; derrière, poussée sous la table, la chaise percée. La caméra avance jusqu'à « Prénom / Ex: Charles » (image 73), tient, puis glisse à gauche du téléphone :
la mise au point passe sur le dossier (image 164), où les dates au crayon se lisent entre les trous.
Repères : on regarde vers +x (le mur de bois), la mer et le soleil sont à gauche (+y). u = vers la droite de l'image = Y0 - y."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f09_commun import *; from f03_commun import *; import ch_planche as CP
from bisect import bisect_right
LAST = 214; rad = math.radians; V_ = lambda k, d: float(os.environ.get(k, d)); Z = TABLE; Y0 = 1.12
R = decor_salle("soir", gens=False, chaises=False, objets=False, plantes=True, rideaux=True, lampes=False); fonce_table((.64, .70, .72), 1.15); fil_table()
L = lambda x, u, z: Vector((x, Y0 - u, z))

# ---------------------------------------------------------------- la chaise percée, poussée sous la table ; ses dates au crayon
def dore(nom, teinte, vernis=0.): return bois_(nom, "okoume_veneer", 1.05, teinte, (.34, .45), vernis, .22, .75, .12, .16, 2.3)      # l'okoumé doré du soir : plus dense et moins rose que le bois brut de l'atelier


CX = .600; C = chaise(4, None, okoume("okoume_huile")); C["vide"].location = (CX, Y0, 0); C["vide"].rotation_euler = (0, 0, -H_); C["dossier"].data.materials[0] = CP._crayon(dore("okoume_dossier", (V_("TR", .47), V_("TV", .240), V_("TB", .128))), 1.7); bpy.context.view_layer.update()
def date(x, z): return C["vide"].matrix_world @ dossier_pose(x, z)
D0 = date(-.055, -.0165); print("INFO dossier", [round(v, 3) for v in D0], flush=True)

# ---------------------------------------------------------------- téléphone, carton de nom vierge, crayon, copeau
XP, UP = .565, .024; T = telephone(ECRANS + "film_membre.png", None, 0.); BC = dore("okoume_cale", (.42, .212, .108), .15); c = cale(mat=BC); M = pose_tel(T, c, XP, Y0 - UP, rad(-90 + 2), Z); EH = .1405; EL = .0653
def sur_ecran(px, py): return M @ Vector(((px / 1500 - .5) * EL, -T["EP"] / 2, (.5 - py / 3227) * EH))
F0 = sur_ecran(560, 2500); print("INFO prenom", [round(v, 3) for v in F0], "haut", round((M @ Vector((0, 0, T["H"] / 2))).z, 3), flush=True)
CA_X, CA_U, CA_R = XP + .030, UP + .125, rad(-90 + V_("CR", 7)); PN = porte_nom("", tuple(L(CA_X, CA_U, Z)), CA_R, blanc=True, l=.128, h=.050, mat=BC)      # le carton attend un nom ; il est à demi dans l'ombre du téléphone
pc_ = PN.matrix_basis @ Vector((-.012, -.0163, .0262)); stylo(tuple(pc_), CA_R + rad(.8), "crayon")      # le crayon, couché sur le rebord de la cale
co = copeau_raccord(mat=copeau_blond("copeau_soir", .46, (.86, .60, .34))); co.scale = (1.2,) * 3; co.location = L(XP + .010, UP - .125, Z + .0142); co.rotation_euler = (0, 0, .5)

# ---------------------------------------------------------------- lumière : le soleil bas, par la grande baie, à gauche
h, a = rad(V_("SH", 10.)), rad(V_("SAZ", 72.)); SD = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); S = R["soleil"]; S.rotation_euler = SD.to_track_quat("Z", "Y").to_euler(); S.data.energy, S.data.color, S.data.angle = V_("SE", 7.5), (1., .70, .43), rad(.8)
R["ciel"][0].default_value = V_("CI", .12); R["ciel"][1].default_value = V_("CI", .12)
dr = link(quads("drapeau", [[(V_("DX", .25), 4.7, 0), (V_("DX1", 2.05), 4.7, 0), (V_("DX1", 2.05), 4.7, 2.9), (V_("DX", .25), 4.7, 2.9)]], material("noir_drapeau", (.01, .01, .01), .9)))      # drapeau : le mur de bois, derrière la chaise, reste dans l'ombre
for q_ in ("camera", "diffuse", "glossy", "transmission"): setattr(dr, "visible_" + q_, False)
l1 = area(tuple(M @ Vector((0, -.012, 0))), tuple(M @ Vector((0, -1, 0))), .06, V_("LU", .028), (.96, .99, 1.), "lueur", 170, .13); l1.visible_camera = False
cam = camera(85, 2.8); cam.data.clip_start = .02

# ---------------------------------------------------------------- caméra : œil, point visé, distance de mise au point, ouverture
#      image  œil (x, u, z)              visé (x, u, z)              ouverture
APPROCHE = ((1, .410), (13, .315), (26, .246), (60, .212), (144, .190)); LOIN, PRES = .905, .190      # distance œil - téléphone (m) : quand la voix dit « Charles » (images 19 à 26), le nom est déjà grand ; ensuite l'avancée ne s'arrête jamais tout à fait
E0, E1 = ((.050, .908), (.050, .8255)), ((UP - .0085, .8110), (UP - .0085, .7885))      # à .905 m et à .190 m : (u, z) de l'œil, (u, z) du point visé
CA = [(144, None, None, 4.0), (188, (D0.x - .405, -.058, .8175), (D0.x, -.058, .7290), 8.0), (LAST, (D0.x - .380, -.059, .8135), (D0.x, -.059, .7285), 8.0)]
OUV = ((1, 3.2), (40, 4.0), (144, 4.0), (188, 8.0), (LAST, 8.0))


def monotone(K, f, depart=None):
    """courbe lisse qui passe par les repères (image, valeurs), sans dépasser ; depart : pente au premier repère (par défaut celle du premier morceau)"""
    F = [k[0] for k in K]; Q = np.array([np.atleast_1d(k[1]) for k in K], float); d = np.diff(Q, axis=0) / np.diff(F)[:, None]; t = np.zeros_like(Q); t[1:-1] = np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / (d[1:] + d[:-1] + 1e-12), 0); t[0] = d[0] if depart is None else depart; t[-1] = d[-1] * .5; f = min(max(f, F[0]), F[-1])
    i = min(max(bisect_right(F, f) - 1, 0), len(F) - 2); q = F[i + 1] - F[i]; u = (f - F[i]) / q; return (1 + 2 * u) * (1 - u) ** 2 * Q[i] + u * (1 - u) ** 2 * q * t[i] + u * u * (3 - 2 * u) * Q[i + 1] + u * u * (u - 1) * q * t[i + 1]


def approche(f):
    D = float(np.exp(monotone([(a, math.log(b)) for a, b in APPROCHE], f)[0])); a, b = LOIN, PRES; w = (a - D) / (a - b); m = lambda i, j: E0[i][j] + (E1[i][j] - E0[i][j]) * w; return np.array([XP - D, m(0, 0), m(0, 1), XP, m(1, 0), m(1, 1)])


def cam_en(f):
    """l'avancée, d'un pas régulier à l'œil (échelle logarithmique de la distance), puis le glissement vers la gauche du téléphone"""
    if f <= CA[0][0]: r = approche(f)
    else: r = monotone([(CA[0][0], approche(CA[0][0]))] + [(k[0], np.array(k[1] + k[2])) for k in CA[1:]], f, approche(CA[0][0]) - approche(CA[0][0] - 1))
    return Vector(r[:3]), Vector(r[3:])


def animate(f):
    p, q = cam_en(f); P, Q = L(*p), L(*q); n = (Q - P).normalized(); a, e = 1 / (F0 - P).dot(n), 1 / (D0 - P).dot(n); k = smooth(clamp((f - 146) / 17)); aim(cam, P, Q, focus=1 / (a + (e - a) * k), shake=.12, f=f)
    cam.data.dof.aperture_fstop = float(np.interp(f, *zip(*OUV))); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


run("f18_charles", LAST, animate, [cam], bounces=(5, 3, 3, 3, 10), before=lambda d: (note_ecrans(d, {"tel": T}, LAST), note_point(d, cam, LAST)))
