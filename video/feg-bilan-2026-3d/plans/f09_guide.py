"""f09_guide (images 1-120, + 8 → 128) : « Un Guide numérique : une loi à vérifier, une banque à trouver. »
Le téléphone debout dans sa cale, sur l'établi, parmi les copeaux ; l'ardoise dit « Guide numérique » ; derrière, flou, le menuisier travaille. La caméra s'approche jusqu'à lire l'écran."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f09_commun import *
from bl_gens import personne
from f09_gens_noms import tablier, au_rabot
LAST = 128; A = atelier(outils=True); X, Y, RZ = -2.28, -.10, math.radians(-90 - 8)
mur_outils(A); ampoule_en(A, (2.12, .10, 1.75)); A["ampoule"].data.energy = 58; A["fenetre"].data.energy = 11
T = telephone(ECRANS + "film_fin.png", None, 0.); c = cale(); M = pose_tel(T, c, X, Y, RZ); C = M.translation
ra = math.radians(-90 - 12); chute(X + .052, Y + .186, H0, ra); ar = ardoise("guide", (X + .040, Y + .186, H0 + .028), ra, 13, .135)
sciure_eclats((X - .02, Y + .04), .38, [(X, Y, .052), (X + .03, Y + .14, .03), (X + .04, Y + .19, .03), (X + .04, Y + .24, .03)], 5, bornes=(-2.90, -2.13, -1., 1.2))
for i, (x, y, cap, r0, r1, tours, queue, lg) in enumerate(((.045, -.098, 122, .0235, .0140, 1.45, .080, .0200), (.112, -.200, 62, .0200, .0125, 1.30, .070, .0180), (.108, .070, -66, .0160, .0105, 1.35, .060, .0150), (.138, -.105, 80, .0150, .0100, 1.20, .055, .0140))): ruban_pose(X + x, Y + y, cap, 40 + i, r0=r0, r1=r1, tours=tours, queue=queue, larg=lg)      # quelques copeaux de rabot, fins, en boucle
HX, HA = (1.62, .56), -math.pi / 2 - .72; h = personne("menuisier_rabot", (*HX, 0), HA, 0, "2k"); tablier(h, large=.205); au_rabot(h); treteaux((2.16, .16), .80 - math.pi / 2 + .05, L=1.7, l=.50)      # de trois quarts dos, il rabote un panneau sur ses tréteaux
PM, PD = (bpy.data.collections.new(n_) for n_ in ("menuisier_sans_ampoule", "menuisier_lampe_douce"))      # l'ampoule est à 40 cm de sa tête : crâne, col et épaule, brûlés en blanc, se confondaient avec le mur éclairé ; peau, cheveux et chemise ne reçoivent plus que 12 % de l'ampoule (même remède que le jeune de f10_cv) : tête sombre sur corps sombre, comme dans f10. Le mur, les outils, l'établi et l'ampoule elle-même ne changent pas
for o_ in h["vide"].instance_collection.all_objects:
    if o_.data and (o_.data.name.split(".")[0] in ("corps", "chemise", "col") or o_.name.startswith("cheveux")): PM.objects.link(o_); PD.objects.link(o_)
for o_ in bpy.data.objects:
    if o_.name.startswith("ciseau3_lame"): PM.objects.link(o_); PD.objects.link(o_)      # le reflet de l'ampoule dans cette lame, collé à sa tête, faisait un rond crème
A["ampoule"].light_linking.receiver_collection = PM
for q_ in PM.collection_objects: q_.light_linking.link_state = "EXCLUDE"
ad = A["ampoule"].copy(); ad.data = ad.data.copy(); ad.name = "ampoule_visage"; ad.data.energy = 58 * float(os.environ.get("PV", .12)); link(ad); ad.light_linking.receiver_collection = PD; ad.visible_camera = False; print("INFO peau, cheveux et chemise du menuisier", [o_.name for o_ in PM.objects], flush=True)
l1 = area(tuple(M @ Vector((0, -.012, 0))), tuple(M @ Vector((0, -1, 0))), .06, .30, (.93, .97, 1.), "lueur", 170, .13); l1.visible_camera = False
k1 = area((X + 1.05, Y + .10, 1.62), (X, Y + .03, .95), .10, 9., (1., .66, .34), "contre", 60); k1.visible_camera = False; k1.visible_glossy = False      # même direction que l'ampoule, plus près : liseré sur la cale, l'ardoise et les copeaux
cam = camera(40, 2.8)
P0, P1 = Vector((X - .455, Y + .060, .958)), Vector((X - .182, Y + .045, .974)); T0, T1 = Vector((X, Y + .066, .972)), Vector((X, Y + .0215, .9745))
def coup(f, T=31., A=.21):
    """coups de rabot : pousse en 0,6 T, revient plus vite"""
    u = (f / T) % 1.; return A * (smooth(u / .60) if u < .60 else 1 - smooth((u - .60) / .40))


def animate(f):
    t = .92 * smooth(clamp((f - 5) / 75)) + .08 * (f - 1) / 127; p = P0.lerp(P1, t); q = T0.lerp(T1, t); aim(cam, p, q, focus=tuple(C), shake=.35, f=f)
    v = coup(f); h["vide"].location.x = HX[0] - math.sin(HA) * v; h["vide"].location.y = HX[1] + math.cos(HA) * v
run("f09_guide", LAST, animate, [cam, h["vide"]], bounces=(5, 3, 3, 3, 8), before=lambda d: (note_ecrans(d, {"tel": T}, LAST), note_point(d, cam, LAST)))
