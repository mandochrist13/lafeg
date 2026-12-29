"""f13_dernier : « Et le 24 décembre, le Gouvernement et la FEG ont signé un accord-cadre, ouvert à toutes les entreprises. » Le dernier trou : la mèche arrive sur « signé », la lumière sort sur « ouvert »."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f07_commun import *
LAST = 184; I = lambda t: int(round(t * 24)) + 1
P = Planche([21, 26, 33, 36, 37, 15, 16, 20, 27, 34, 38, 39, 46, 40, 44, 49, 8, 12, 11], {31: I(5.0)}, force=.105, n=44)
C = milieu(5); cam = camera(75, 5.6)
def animate(f):
    P.anime(f); a = ease(f, 1, I(4.6), "smooth"); b = ease(f, I(4.9), LAST + 20, "smooth"); so = ease(f, I(5.05), I(5.75), "smooth"); P.so.data.energy = 6 + 9 * so; cle(P.f_fond, 2.3 + 2.4 * so, f); cle(rai.k, .055 + .095 * so, f)
    c = C + Vector((-.012 + .012 * a, 0, .002)); aim(cam, c + Vector((-.100 + .012 * a - .040 * b, -.235 + .014 * a - .085 * b, -.046 - .016 * b)), c + Vector((.004 + .016 * b, 0, -.001 + .004 * b)), lens=75, focus=c + Vector((0, 0, -.006)), shake=.12, f=f)
run("f13_dernier", LAST, animate, [cam] + P.objets, bounces=(6, 3, 3, 3, 16))
