"""f07_points : « De mes papiers… De mes économies… De mes copeaux… De mes idées… puis Kimba Connect. » Un seul travelling, cinq dates, cinq trous percés sur les mots."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f07_commun import *
LAST = 381; I = lambda t: int(round(t * 24)) + 1
# trou → image où la mèche a traversé : unique (2,3 s), investir (5,45), responsabilité (8,65), avenir (12,3), Connect (13,45) — calé sur feg26/montage/edl.py
P = Planche([8, 11, 17, 15, 20, 25, 27, 30, 45, 26, 33, 55], {12: I(2.30), 19: I(5.45), 29: I(8.65), 52: I(12.25), 37: I(13.50)}, notes="crayon_avant.png")
N = [milieu(k) for k in range(5)]; V = stations([(1, I(2.80), N[0]), (I(4.15), I(6.0), N[1]), (I(7.35), I(9.9), N[2]), (I(11.3), I(12.45), N[3]), (I(13.45), 9999, N[4])]); cam = camera(75, 5.6)
def animate(f):
    c = V(f); k = (f - 1) / (LAST - 1.); P.anime(f); aim(cam, c + Vector((-.105 + .030 * math.sin(k * 5.), -.252 + .012 * math.sin(k * 9.), -.050 + .008 * math.sin(k * 7.))), c + Vector((.004, 0, -.001)), lens=75, focus=c + Vector((0, 0, -.006)), shake=.12, f=f)
if __name__ == "__main__": run("f07_points", LAST, animate, [cam] + P.objets, bounces=(6, 3, 3, 3, 16))
