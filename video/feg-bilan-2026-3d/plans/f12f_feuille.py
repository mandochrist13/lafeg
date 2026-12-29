"""f12f_feuille.py : trois formulaires et trois figurines de bois ; ils se rejoignent, toc, toc, et les trois feuilles n'en font plus qu'une. Instants : f12f_feuille_temps.py. Voir f12f_feuille.md"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
reset()
from f12f_feuille_commun import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
O = OE; R = etabli_nuit(O, joints=(-.205, -.062, .094, .238), sciure_n=0, lampe=E("LAMPE", (.47, .42, .33, 34.)), vise=E("VISE", (.02, .0, .01)), cone=E("CONE", (38.,))[0], fen=E("FEN", (4.5,))[0], plafond=E("PLAF", (.90,))[0], loin=E("LOIN", (1.,))[0], fond=E("FOND", (14.,))[0])
# sciure : rien sur le chemin des feuilles (elle passerait au travers), sinon au fond des rainures
sciure(O, 11000, [(x, .0011) for x in (-.205, -.062, .094, .238)], [(-.16, .20, .05, 900), (.22, .16, .05, 900)], vides=[(x, y, .021) for x in np.arange(-.195, .196, .026) for y in np.arange(-.105, .106, .026)], taille=(.62, .50)); sciure(O - Vector((0, 0, .0010)), 9000, [(x, .0005) for x in (-.062, .094)], etendue=(.001, .001), centre=(3., 3.), graine=5, nom="sciure_rainure", taille=(.55, .45))
b = Bois(19)
for x in (-.53, .53): b.piece((.262, 1.60, .065), (O.x + x, O.y + .35, O.z - .0330), 1, .0021, 3)
b.objet("plateau_plus", bpy.data.materials["bois_etabli"])
S = feuilles(); V = [ouvrier(i) for i in range(3)]
un_ruban(O, .165, .190, 160., 5, .62); un_ruban(O, -.215, .150, 20., 9, .55); un_ruban(O, .245, -.03, 80., 12, .5)
c = crayon(); c.rotation_euler = (math.radians(90), 0, math.radians(68)); c.location = Vector(O) + Vector((.155, .118, .0040))
rasant(O, E("PC", (.30, .75, .30)), (.0, .0, .03), E("CONTRE", (10.,))[0], 44., coul=(1., .70, .40), nom="contre", r=.016)
reflecteur(O, E("PR", (-.40, -.45, .40)), (.0, .0, .03), E("CARTON", (2.,))[0], (.40, .30), (1., .72, .45), "carton")
cam = camera(40, E("OUV", (8.,))[0]); C0, V0, C1, V1 = E("CA", (.0, -.326, .292)), E("VA", (.0, .002, .014)), E("CB", (.0, -.306, .232)), E("VB", (.0, -.003, .015))


def animate(f):
    pose_tout(O, S, V, f); t = ease(f, -14, DERNIERE + 4, "smooth"); t0 = ease(1, -14, DERNIERE + 4, "smooth"); t = (t - t0) / (1 - t0); pose(cam, O, lerp(C0, C1, t), lerp(V0, V1, t), 40, focus=(.0, -.002, .040), shake=.2, f=f)


run("f12f_feuille", DERNIERE, animate, [cam, S["A"], S["B"], S["C"], *V], blur=E("FLOU", (.5,))[0], before=sans_memoire, bounces=(5, 3, 3, 2, 6))
