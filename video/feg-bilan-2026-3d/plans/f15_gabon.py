"""f15_gabon : la nuit. Un point de lumière sur le mur ; le téléphone recule, les points se multiplient : le Gabon. Puis la caméra descend : c'était le dossier d'une chaise.
Un seul plan pour « Un point, tout seul, ça ne dit rien. … Tous les points ensemble, c'est un pays. Voilà ce que je fabriquais : une chaise. Et la FEG ? »
Le premier point est celui de Libreville (trou 8). Tout est vrai : une seule petite lampe, un dossier percé, un mur."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from ch_outils import *; from ch_atelier import *; import ch_planche as CP
LAST = 354; I = lambda t: int(round(t * 24)) + 1
A = atelier(outils=False); A["ampoule"].data.energy = 0; A["filament"].default_value = 0; A["fenetre"].data.energy = 34
bois = okoume("okoume_huile"); C = chaise(4, None, bois); X, Y, Z = CHAISE; C["vide"].location = (X, Y, Z); H = .452
dos = CP._crayon(okoume("okoume_dossier", True), 1.2); C["dossier"].data.materials[0] = dos
T = telephone(ECRANS + "membre_film.png", (0, 3120), 0.); c = cale(); py = Y - .135; c.location = (X, py, H); T["vide"].matrix_world = Matrix.Translation((X, py, H + .012)) @ Matrix.Translation((0, -.0062, 0)) @ Matrix.Rotation(math.radians(-9), 4, "X") @ Matrix.Translation((0, 0, .1467 / 2))
bpy.context.view_layer.update(); L1 = Vector(T["vide"].matrix_world @ T["torche"]) + Vector((0, .004, 0))
P8 = Vector(C["vide"].location) + dossier_pose(*CP.TROUS[8]); P0 = Vector(C["vide"].location) + dossier_pose(0, 0); u1 = (L1 - P0); d1 = u1.length; u1 = u1.normalized(); d0 = .046


def lampe(nom, e, demi=30., blend=.30):
    sp = bpy.data.lights.new(nom, "SPOT"); sp.energy, sp.color, sp.shadow_soft_size, sp.spot_size, sp.spot_blend = e, (1., .90, .76), .0022, math.radians(2 * demi), blend; return link(bpy.data.objects.new(nom, sp))
la, lb = lampe("lampe", 60), lampe("lampe_chaise", 60 * .05)             # la même lampe : le mur, et la chaise (toute proche) à part, pour tenir l'exposition
KC = bpy.data.collections.new("chaise_"); KD = bpy.data.collections.new("chaise_b")
for K, etat, l in ((KC, "EXCLUDE", la), (KD, "INCLUDE", lb)):
    for o in C["pieds"] + C["ceinture"] + C["vis"] + [C["assise"], C["dossier"], c]: K.objects.link(o)
    l.light_linking.receiver_collection = K
    for q in K.collection_objects: q.light_linking.link_state = etat
nr = material("cache", (0, 0, 0), 1.); ca = link(quads("cache", [[(X - .5, Y + .262, .918), (X + .5, Y + .262, .918), (X + .5, Y + .34, 1.5), (X - .5, Y + .34, 1.5)]], nr))      # coupe la lumière qui passerait par-dessus le dossier
for q in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"): setattr(ca, "visible_" + q, False)
e = area(tuple(T["vide"].matrix_world @ Vector((0, -.012, 0))), tuple(T["vide"].matrix_world @ Vector((0, -1, 0))), .06, .10, (.9, 1., .95), "lueur", 170, .13); e.visible_camera = False
cam = camera(24, 4.); g = np.random.default_rng(3); PH_ = g.uniform(0, 6, (3, 3))
print("INFO torche", [round(v, 3) for v in L1], "trou 8", [round(v, 3) for v in P8], "distance", round(d1, 3), flush=True)


def tremble(f, k): return sum(math.sin(f / 24. * w + PH_[k][i]) * a for i, (w, a) in enumerate(((3.1, .5), (7.3, .3), (13.7, .2))))
def animate(f):
    x_ = min(1., max(0., (f - I(3.05)) / 24. / 4.15)); r = .62 * x_ * x_ * (3 - 2 * x_) + .38 * (x_ - math.sin(TAU * x_) / TAU); d = d0 * (d1 / d0) ** r; b = P8 + (P0 - P8) * ease(r, 0, 1, "smooth"); main = 1 - ease(f, I(6.2), I(7.3), "smooth")
    p = b + u1 * d + Vector((tremble(f, 0) * .0016, 0, tremble(f, 1) * .0016)) * main * min(1., d / .10 + .25); v = (b - p).normalized()
    on = 0. if f < I(.45) else 1. + .35 * math.exp(-(f - I(.45)) / 5.)
    for l, k in ((la, 150.), (lb, 5.)): l.location = p; l.data.spot_size = math.radians(2 * (15.5 + 14.5 * ease(r, .0, .55, "smooth"))); l.data.keyframe_insert("spot_size", frame=f); l.rotation_mode = "XYZ"; l.rotation_euler = v.to_track_quat("-Z", "Y").to_euler(); l.data.energy = k * on
    q = ease(f, I(9.6), I(12.5), "smooth"); w = (f - 1) / (LAST - 1.); k = q ** 1.25
    aim(cam, Vector((.10 - .16 * w, -.86 - .05 * w, 1.50)) * (1 - q) + Vector((-.16, -3.08, 1.60)) * q, Vector((0, 2.40, 1.56)) * (1 - k) + Vector((0, 2.40, .66)) * k, lens=24, focus=(0, 2.40 * (1 - q) + .95 * q, 1.5 - .7 * q), shake=.10, f=f)
if __name__ == "__main__": run("f15_gabon", LAST, animate, [cam, la, lb], bounces=(5, 3, 2, 2, 8), before=lambda d: note_ecrans(d, {"tel": T}, LAST))
