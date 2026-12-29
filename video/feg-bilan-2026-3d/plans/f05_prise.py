"""f05_prise : l'établi, la nuit. La fiche électrique de la perceuse, débranchée, vient d'être posée sur le bois : elle roule un rien et s'arrête. La perceuse attend, floue, derrière.
Images 1 à 45 (39 + 6). La dernière image est la jumelle de la première de f05b_table."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f04_commun import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = OE; R = etabli_nuit(O, joints=(-.185, -.075, .118, .262), sciure_n=11000, tas=[(.13, .10, .040, 1200), (-.12, .11, .035, 700)], lampe=E("LAMPE", (.66, .60, .58, 92.)), fen=E("FEN", (9.,))[0])
F = fiche(); c = cable_fiche(O)
reteinte(outil("Drill_01", O, -.02, .52, 200), .80, .50, .75); m1 = meche("meche_a", 14.6, 104., 30., 46.); pose_meche(m1, O, .205, .175, 118, 7.3); m2 = meche("meche_b", 8., 88., 20., 34.); pose_meche(m2, O, .185, .205, 102, 4.)
un_ruban(O, -.165, .215, 35, 3, .95, tours=1.5, r0=.023, r1=.012, queue=.075, larg=.024); un_ruban(O, .235, .33, 148, 1, .86); outil("cross_pein_hammer", O, .40, .80, 35, 90, 0, .013)
cam = camera(30, 9.)
def animate(f):
    r = 9. * math.exp(-(f - 1) / 7.) * math.cos(.62 * (f - 1)); pose_fiche(F, O, roulis=22 + r)
    t = ease(f, 1, 38, "smooth"); pose(cam, O, lerp((.030, -.222, .071), CAM_FICHE[0], t), lerp((.026, .0, .032), CAM_FICHE[1], t), 30, focus=(-.030, -.016, .020), shake=.25, f=min(f, 38))
run("f05_prise", 45, animate, [cam, F], blur=E("FLOU", (.5,))[0], before=sans_memoire, bounces=(5, 3, 3, 2, 6))
