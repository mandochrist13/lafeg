"""jouet_camion_vue : le camion seul, de près, sur l'établi la nuit (essai de matière et de forme). Images 1 à 4 : trois quarts avant, profil au ras du bois, trois quarts arrière, plongée."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from jouet_camion import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = OE; R = etabli_nuit(O, sciure_n=9000, lampe=E("LAMPE", (.62, .34, .52, 80.)), fen=E("FEN", (12.,))[0], plafond=.9, loin=2.)
e, roule = camion(); e.location = O + Vector((.0, .0, .0002)); un_ruban(O, .20, .20, 153, 2, .84, tours=1.0, r0=.031, r1=.022, queue=.125)
cam = camera(35, 11.)
VUES = {1: ((.17, -.27, .105), (.004, .0, .034), 35), 2: ((.00, -.34, .045), (.0, .0, .036), 35), 3: ((-.20, -.25, .14), (-.012, .0, .036), 35), 4: ((.02, -.26, .27), (.0, .0, .03), 35)}
def animate(f): l, c, k = VUES[int(clamp(f, 1, 4))]; pose(cam, O, l, c, k, focus=(.01, -.026, .035)); roule(.013 * f)
run("jouet_camion_vue", 4, animate, [cam, e] + roule.objets, bounces=(5, 3, 3, 2, 6))
