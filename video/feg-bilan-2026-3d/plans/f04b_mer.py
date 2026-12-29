"""f04b_mer : la même charnière, fermée, à la même place, sur la table de réunion, le jour. Derrière, la mer ; le point quitte le laiton pour l'horizon, où un porte-conteneurs avance très lentement.
Images 1 à 71 (63 + 8). Première image : jumelle de la dernière de f04_charniere. Le point part vers le large à 18, le navire se dessine sur « la mer » (images 28 à 32), net dès 35."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); t0 = time.time(); from f04_commun import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = OT + Vector((0, 0, .0002)); R = table_jour(soleil=E("SOL", (19., 17., 26.))); polarise()
C = charniere(); pose_charniere(C, O, ouvert=0., **CHARN); V = [pose_vis(O, .078, -.040, 205, 38), pose_vis(O, .098, -.012, 160, 123), pose_vis(O, .062, .052, 20, 88)]
multiplie(["laiton"], E("LAITON", (.80, .64, .42)), rasante=(.86, .67, .40)); drapeau(O, -.80, 1.05, .40, .004, .56, tache=(*E("TACHE", (.075, .115, .16, .095, 1.6)),), filet=(-.42, .20, .24, .50, E("FILET", (7.,))[0]))          # sous le ciel, laiton et bois renverraient du blanc : un carton dégradé leur donne autre chose à refléter
multiplie(["table_belle"], E("BOIS", (.90, .73, .57)))                                                                     # la baie toute proche refroidit le bois : on lui rend sa chaleur
MER = (18, 42)                                              # le point quitte le laiton et arrive au large : le navire se dessine sur « la mer » (dit de 22 à 32), net dès 35
D = 860.; NX, V_ = E("NX", (-60.,))[0], 7.; NA = porte_conteneurs((O.x + NX, D, -15.))
cam = camera(27, 5.6)
def animate(f):
    NA.location = (O.x + NX + V_ * f / 24., D, -15. + .10 * math.sin(f * .05)); t = ease(f, 4, 60, "smooth"); p = ease(f, *MER, "smooth")
    pose(cam, O, lerp(CAM_CHARN[0], (.010, -.236, .060), t), lerp(CAM_CHARN[1], (.012, .0, .040), t), 27, focus=1 / lerp(1 / .243, 1 / 1.6, p), shake=.25 * ease(f, 4, 14), f=f)
print("INFO decor %.1f s" % (time.time() - t0), flush=True)
run("f04b_mer", 71, animate, [cam, NA], bounces=(6, 3, 3, 4, 10))
