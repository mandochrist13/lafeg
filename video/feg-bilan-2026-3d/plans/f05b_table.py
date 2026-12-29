"""f05b_table : la même fiche, à la même place, sur la table de réunion, le jour. Au fond un ventilateur tourne normalement, des gens travaillent.
Images 1 à 80 (72 + 8). Première image : jumelle de la dernière de f05_prise. Aucune baisse de lumière : le courant est là."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f04_commun import *; import f03_commun as S3
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = Vector((0, .35, ZT + .0002)); SO = E("SOL", (19., 22., 26.))
P = [(-1, 1.86, "modern_arm_chair_01", "etudiante", .36, .10, None), (1, 1.62, "okoume", "marchande", .33, -.14, None), (1, 2.42, "SchoolChair_01", "homme_chemise", .34, -.08, None), (-1, 2.66, "dining_chair_02", "conseiller", .34, .10, None)]
R = table_jour(P, SO)
F = fiche(); pose_fiche(F, O); cable_fiche(O)
z = ZT + .0002; S3.eau_claire()
S3.pile((.44, 1.66, z), -1.5, 3, 3); S3.pile((-.44, 1.88, z), 1.5, 3, 5); S3.verre_eau((-.26, 1.42, z), .6); S3.carafe((-.10, 1.70, z)); mi = S3.micro((.30, 1.30, z), math.pi - .4, False, "micro_a")
reflecteur(O, (-.20, -.34, .16), (-.02, -.01, .02), E("REF", (.55,))[0])                    # débouche le devant de la fiche, à contre-jour
VE = ventilateur((.40, 3.35, 0), .10, 1.06, .225, (.86, .88, .86))
from bl_gens import personne
W_ = personne("homme_chemise", (-1.70, 2.6, 0), rz=math.pi, lampe=0, res="2k")["vide"]
if not os.environ.get("PASSANT"):      # retiré le 29 décembre : son ombre couvrait toute la table un tiers de seconde et se lisait comme une coupure de courant, sous « réforme de la SEEG »
    W_.hide_render = True
cam = camera(30, 9.)
def animate(f):                                                            # hélice : trois lobes fondus par la vitesse, dont le dessin dérive lentement (effet de roue de film) ; à ce pas-là il reste le même que l'on calcule toutes les images ou une sur quatre
    W_.location = (-1.70, 2.62 - 3.45 * (f - 1) / 71., .012 * abs(math.sin(f * .30))); cle(VE["tour"], -f * .075, f); VE["tete"].rotation_euler = (math.radians(-6), 0, math.radians(14 * math.sin((f - 20) * .030)))
    t = ease(f, 5, 70, "smooth"); pose(cam, O, lerp(CAM_FICHE[0], (.030, -.188, .062), t), lerp(CAM_FICHE[1], (.024, .0, .032), t), 30, focus=(-.030, -.016, .020), shake=.25 * ease(f, 5, 15), f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
run("f05b_table", 80, animate, [cam, W_, VE["tete"]], bounces=(6, 3, 3, 4, 12))
