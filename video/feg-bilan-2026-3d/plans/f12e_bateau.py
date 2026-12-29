"""f12e_bateau : l'établi, la nuit. Un petit cargo de bois glisse sur une mer de copeaux ; sur son pont, à la place des conteneurs, trois cales et la charnière de laiton de f04, dressée comme une voile. Il accoste contre une grosse cale et s'arrête avec un petit choc.
Images 1 à 103 (95 + 8). Choc : CHOC dans f12e_bateau_temps.py."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f12e_bateau_commun import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = OE; R = etabli_nuit(O, joints=(-.205, -.062, .094, .238), sciure_n=9000, tas=[(.0, .02, .10, 2600), (X_QUAI + .13, -.09, .035, 900)], lampe=E("LAMPE", (.62, .62, .52, 112.)), vise=(.0, .0, .01), cone=60., fen=E("FEN", (6.,))[0], plafond=E("PLAF", (.90,))[0], loin=E("LOIN", (1.,))[0], fond=E("FOND", (14.,))[0])
b = Bois(19)                                                             # deux planches de plus à gauche et à droite : la mer ne s'arrête pas au bord du cadre
for x in (-.53, -.80, .53): b.piece((.262, 1.60, .065), (O.x + x, O.y + .35, O.z - .0330), 1, .0021, 3)
b.objet("plateau_plus", bpy.data.materials["bois_etabli"])
B = bateau(); quai(O); M = mer(O, DERNIERE)
q, VOLET = lueur("reflet_volet", (1., .60, .28), E("VOLET", (.80,))[0], *E("TV", (1.05, .74)), 1.25); q.location = O + Vector(E("PV", (-.24, -.74, .66))); q.rotation_euler = (q.location - O - Vector((.0, .02, .06))).to_track_quat("Z", "Y").to_euler()      # ce que reflète la lame dressée
outil("small_oil_can_01", O, -.42, .86, 40)
R["ampoule_loin"].location = O + Vector(E("SOL", (.98, 1.95, .235))); rasant(O, E("PC", (.42, 1.05, .34)), (-.02, .0, .0), E("CONTRE", (48.,))[0], 44., coul=(1., .70, .40), nom="contre", r=.016)      # le soleil bas : l'ampoule du fond, et la lampe basse qui rase la mer dans son axe
reflecteur(O, (-.42, -.62, .42), (.0, .0, .03), E("CARTON", (.9,))[0], (.40, .30), (1., .70, .42), "carton")      # carton blanc hors champ, à gauche : il rend un peu de la lampe au flanc du cargo
cam = camera(30, E("OUV", (4.5,))[0]); C0, V0, C1, V1 = E("CA", (-.078, -.385, .070)), E("VA", (-.096, .0, .047)), E("CB", (.076, -.356, .062)), E("VB", (.058, .0, .047))


def animate(f):
    pose_bateau(B, O, f); t = ease(f, -22, CHOC + 12, "smooth"); t0 = ease(1, -22, CHOC + 12, "smooth"); t = (t - t0) / (1 - t0); x = x_bateau(min(f, CHOC)); pose(cam, O, lerp(C0, C1, t), lerp(V0, V1, t), 30, focus=(x + .01, -.012, .045), shake=.25, f=min(f, 90))


run("f12e_bateau", DERNIERE, animate, [cam, B, B["lame"], B["cale1"]], blur=E("FLOU", (.5,))[0], before=sans_memoire, bounces=(5, 3, 3, 2, 6))
