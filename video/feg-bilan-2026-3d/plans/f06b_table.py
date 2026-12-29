"""f06b_table : la même cale, à la même place, sur la table de réunion, entre deux cartons de nom sans texte. Une seconde cale, à peine plus haute, arrive en glissant et monte sur la pente de la première : à deux, elles font un bloc droit, à la bonne hauteur.
Images 1 à 80 (72 + 8). Première image : jumelle de la dernière de f06_cale. La seconde cale entre à 9, touche vers 20, est en place à 39 (1,6 s)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f04_commun import *; import f03_commun as S3
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = Vector((0, .55, ZT + .0002)); P = [(-1, 1.95, "modern_arm_chair_01", "ancien", .36, .10, None), (1, 1.72, "okoume", "conseiller", .33, -.14, None), (1, 2.55, "SchoolChair_01", "maman", .34, -.08, None), (-1, 2.74, "dining_chair_02", "homme_chemise", .34, .10, None)]
R = table_jour(P, E("SOL", (19., 13., 26.)))
K1 = cale_un(O); K2 = cale_deux(O); z = ZT + .0002
for k, x, y, r in (("carton_a", -.225, .46, -.80), ("carton_b", .290, .49, -.92)): S3.porte_nom("", O + Vector((x, y, 0)), r, blanc=True, l=.170, h=.060, nom=k)      # de part et d'autre, le papier au soleil
S3.eau_claire(); S3.pile((.44, 1.76, z), -1.5, 3, 3); S3.pile((-.44, 1.96, z), 1.5, 3, 5); S3.verre_eau((.28, 1.50, z), .6); S3.carafe((-.40, 1.42, z))
cam = camera(30, 6.3)
def reste(f):
    if f < 9: return 300.
    if f < 33: return 300. - (300. - 11.) * ease(f, 9, 33, "out")
    return 11. * (1 - ease(f, 33, 39, "smooth"))
def animate(f):
    pose_cale_deux(K2, O, reste(f), lacet=3. * (1 - ease(f, 11, 29, "out"))); K2.scale = (1, 1, 1); c = ease(f, 21, 25, "out"); K1.location = O + Vector((XC - .0010 * c, YC, 0))
    t = ease(f, 5, 70, "smooth"); pose(cam, O, lerp(CAM_CALE[0], (.018, -.240, .038), t), lerp(CAM_CALE[1], (.016, .0, .028), t), 30, focus=(-.012, YC - .012, .010), shake=.22 * ease(f, 5, 15), f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
run("f06b_table", 80, animate, [cam, K1, K2], blur=E("FLOU", (.5,))[0], before=sans_memoire, bounces=(6, 3, 3, 4, 12))
