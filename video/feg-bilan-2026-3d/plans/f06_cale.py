"""f06_cale : l'établi, la nuit. Une petite caisse à outils bancale, un pied en l'air ; une cale glisse dessous et s'arrête : trop mince, il reste un jour de lumière.
Images 1 à 45 (39 + 6). La dernière image est la jumelle de la première de f06b_table (même cale, même place)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f04_commun import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = OE; R = etabli_nuit(O, joints=(-.215, -.085, .070, .226), sciure_n=11000, tas=[(.10, .08, .045, 1200), (-.02, .16, .05, 700)], lampe=E("LAMPE", (.62, -.14, .46, 62.)), fen=E("FEN", (14.,))[0], loin=E("LOIN", (2.,))[0]); rasant(O, (-.20, .62, .42), (-.11, .235, 0), E("RAS", (48.,))[0], 34., nom="contre")
K = cale_un(O); B = caisse(court=HTOT * 1e-3); outils_du_bac(B); PX, PY = XC + .046, YC - .026
un_ruban(O, .172, .175, 158, 2, .82, tours=1.0, r0=.031, r1=.022, queue=.125); outil("hand_plane_no4", O, .36, .80, 15)
cam = camera(30, 6.3)
def animate(f):
    g = ease(f, 3, 17, "out"); K.location = O + Vector((XC - .19 * (1 - g), YC - .006 * (1 - g), 0)); K.rotation_euler = (0, 0, math.radians(4 * (1 - g)))
    b = .0052 * abs(math.sin(.37 * (f - 15))) * math.exp(-(f - 15) / 7.) if 15 < f < 38 else 0.; B.location = O + Vector((PX, PY, -b)); B.rotation_euler = (b / .17, b / .30, 0)      # le bac boite : le pied trop court descend vers la cale sans jamais la toucher, puis remonte
    t = ease(f, 1, 34, "smooth"); pose(cam, O, lerp((.036, -.334, .038), CAM_CALE[0], t), lerp((.024, .0, .027), CAM_CALE[1], t), 30, focus=(-.012, YC - .012, .010), shake=.22, f=min(f, 36))
run("f06_cale", 45, animate, [cam, K, B], blur=E("FLOU", (.5,))[0], before=sans_memoire, bounces=(5, 3, 3, 2, 6))
