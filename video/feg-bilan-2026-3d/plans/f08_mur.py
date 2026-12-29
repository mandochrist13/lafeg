"""f08_mur : « Et puis elle fabriquait, elle aussi : des outils. » Le panneau d'outils, éclairé en rasant ; une place vide, dessinée au pochoir. Un téléphone arrive par la droite dans sa coulisse de bois, bute, rebondit (clac à 3,5 s, image 85) et s'allume.
Repère du panneau : u vers la droite, v vers le haut (m) depuis son centre ; monde : (x0 - écart, yc - u, zc + v)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f08_commun import *; import f08_temps as K, ch_atelier as _A; from ch_outils import _repere
NOM = "f08_mur"; LAST = 116; TE, TC = K.TE, K.TC; E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians
_A.AMP = Vector((2.97 - E_("LEC", .72), .20 + E_("LU", 1.38), 1.62 + E_("LV", .92))); A = atelier(False, True, 0., False); panneau_outils(A, fond=(.040, .098, .056)); x0, yc, zc, _, _ = A["panneau"]; M_ = lambda u, v, e=0.: Vector((x0 - e, yc - u, zc + v))
brut = okoume("okoume_brut", True); VT = coulisse(A, brut); assombrit("enduit", .5)
# ---- le téléphone : il glisse sur la semelle, adossé au panneau, bute à gauche, bascule sur son coin et retombe
T = telephone("/tmp/claude-0/s/484716051818/scratchpad/feg26/ecrans/platform_tel_long.png", (0, 2532), 0.); B = _repere("-y", "+z"); PEN = Matrix.Rotation(RAD(3.9), 3, "Y"); coin = Vector((-LT / 2, 0, -HT / 2)); T["vide"].rotation_mode = "XYZ"
for m_ in (bpy.data.objects["tel_ecran"].data.materials[0],):              # écran éteint : verre noir (la page est posée en finition, à partir du clac) ; T["ecran"] est la pastille, pas l'écran
    b_ = principled(m_).inputs["Base Color"]
    for l_ in list(b_.links): m_.node_tree.links.remove(l_)
    b_.default_value = (.004, .004, .005, 1)
VERRE = principled(bpy.data.objects["tel_ecran"].data.materials[0]).inputs["Specular IOR Level"]      # allumé, l'écran ne renvoie plus la fenêtre
def tel(f):
    t = min(1., max(0., (f - TE) / (TC - TE))); g = .70 - .885 * t + .185 * t * t; a = f - TC; th = 0.
    for d0, dur, h in ((0., 5.4, 5.6), (5.4, 3.0, 1.7), (8.4, 1.8, .5)):
        if d0 <= a < d0 + dur: z = (a - d0) / dur; th = h * 4 * z * (1 - z)
    if a < 0: th = .22 * math.sin(f * 2.3) * math.sin(f * .9)
    R_ = Matrix.Rotation(RAD(th), 3, (-1, 0, 0)) @ PEN @ B; p = M_(TEL[0] - LT / 2 + max(0., g), VT + .0002, .0145) - R_ @ coin
    return (p if f >= TE - 1 else p + Vector((0, -3., 0))), R_.to_euler("XYZ")
# ---- lumière : l'ampoule rase le panneau depuis le haut à gauche ; la nuit, très faible ; des reflets pour l'acier et le verre
R_a = A["ampoule"].data; R_a.energy, R_a.color, R_a.shadow_soft_size = E_("WATT", 150.), (1., .64, .31), .020; A["fenetre"].data.energy = E_("NUIT", 16.); A["fenetre"].data.color = (.36, .57, 1.)
def carte(nom, p, c, l_, h_, coul, force): m, k = emission(nom, coul, force, False); o = reflet_seul(link(quads(nom, [[(-l_ / 2, -h_ / 2, 0), (l_ / 2, -h_ / 2, 0), (l_ / 2, h_ / 2, 0), (-l_ / 2, h_ / 2, 0)]], m))); viser(o, p, c); return k
c_ = M_(.2, 0.); carte("r_chaud", (.75, 1.75, 2.15), c_, .55, 1.0, (1., .62, .30), 1.5); carte("r_froid", (.55, -2.15, 1.75), c_, .75, 1.1, (.36, .58, 1.), E_("RFROID", .40)); carte("r_haut", (1.3, .4, 2.95), c_, 1.4, .30, (1., .66, .38), .7)
cam = camera(35, 4.5); KW = [(1, 1.95), (30, 1.80), (64, 1.29), (85, .94), (106, .715), (126, .63)]; KU = [(1, .02), (30, .075), (64, .285), (85, .375), (106, .412), (126, .418)]; KV = [(1, .015), (30, .010), (64, -.014), (85, -.030), (106, -.036), (126, -.037)]
def animate(f):
    W, u, v = spline(KW, f), spline(KU, f), spline(KV, f); D = W * 35 / 36; c = M_(u, v); bal = ease(f, 1, 112, "smooth"); aim(cam, c + Vector((-D, .16 * (1 - bal) - .02, .05 * (1 - bal) + .012)), c, lens=35, focus=M_(TEL[0], TEL[1], .02) if f > 60 else c, shake=.12, f=f)
    cle(VERRE, .5 if f <= TC else .06, f); p, r = tel(f); T["vide"].location, T["vide"].rotation_euler = p, r
compteur(); rebonds_simples(); run(NOM, LAST, animate, [cam, T["vide"]], bounces=(5, 3, 3, 3, 6), before=lambda d: note_ecrans(d, {"tel": T}, LAST))
