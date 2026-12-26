"""A12 « La levée » (52,00 → 58,25 s, 150 images) : un portique lève 1 612 lampes devant un grand mur bleu nuit ; leur lumière monte et fait lire le mur.
Un seul calcul par image, cinq groupes de lumières (lampes : ce qu'on voit briller dans la grappe ; chaud : ce qu'elle éclaire, sauf le mur ; mur : ce qu'elle éclaire sur le mur ; froid : la nuit ; etoile : l'éclat du phare), séparés et réglés en finition (bf_debruit.py, bf_a12_fini.py).
Essais : LEGER=1 (moins de lampes) ; SANS=charge,portique,gens (enlève des morceaux)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from bf_quai import *
from bf_portique import *
import n7_foule as NF                                                                        # jamais « import * » : n7_foule a aussi une fonction charge()
import bf_a12_commun as P
from bf_debruit import separer
s = reset(); LEGER = os.environ.get("LEGER"); SANS = os.environ.get("SANS", "").split(","); val = lambda k, d: float(os.environ.get(k, d))
quai(y1=.9, humide=val("HUMIDE", .85)); rail(8.75, -27., -.4); deja = set(s.objects); mur()
for t, z, h in P.TXT.values(): o = lettres(t, K.LATO_G if t[0] == "L" else K.TENOR, h, (P.XT, 0, z), espace=1.10 if t[0] == "L" else 1.02); o.name = "lettres"; print("INFO", t, "%.2f m" % largeur(o))
MUR = [o for o in s.objects if o not in deja]                                                # le mur et ses lettres ont leur propre lumière chaude : la finition y fait monter le bord de lumière, net jusqu'au contour des objets
if "portique" not in SANS: portique(-17., 8.75, P.CY, 11.)
GENS = []
if "gens" not in SANS:
    mats, tissu = NF.matieres()
    for i, ((var, x, y, rz, ta), gi, ca, ha, ba) in enumerate(zip(P.OUVRIERS, ((.80, .20, .010), (.52, .60, .030)), ((.60, .58, .52), (.72, .42, .015)), ((.030, .045, .080), (.10, .095, .085)), ((.022, .026, .036), (.020, .024, .040)))):
        o = NF.personne(var, "ouvrier%d" % i, mats, tissu, False); GENS.append(NF.semer("ouvrier_%d" % i, [o], [(0, 0, 0)], [math.pi - rz], [ta], [0], {"c_haut": [ha], "c_bas": [ba], "c_gilet": [gi], "c_casque": [ca], "c_peau": [(.075, .042, .027)]})); GENS[-1].location = (x, y, 0)
C = charge(1612 if not LEGER else 710); FA = {"arriere": .60, "gauche": 1.5, "droite": .45}; L = lumieres(C, val("WATTS", 60), FA, decor=liens("sauf_mur", sauf=MUR)); LM = lumieres(C, val("WATTS", 60), FA, decor=liens("mur_seul", seul=MUR), jeu=.035); E = eclairer_charge(C, val("DEDANS", 42), val("DEVANT", 14))
nuit(val("NUIT", .060)); lune = area((-23, -13, 13), (-3, 0, 3.4), 6, val("LUNE", 420), (.50, .68, 1.0), "lune"); ph = sun((-.52, .74, .42), val("ETOILE", 1.6), tuple(K.BLANC), .5, "etoile")
feux = [C["lampes"], bpy.data.objects["lampes_modele"]] + [o for o in ((C["fanal"]["flamme"], C["fanal"]["feu"]) if C["fanal"] else ()) if o]
separer({"chaud": L + E, "mur": LM, "lampes": feux, "froid": [lune], "etoile": [ph]}, "froid")
cam = camera(32, 2.8)
def animate(f):
    t = P.T(f); p, c, foc, net = P.camera(t)
    for i, o in enumerate(GENS): o.rotation_euler = P.souffle(t, i)
    aim(cam, p, c, lens=foc, focus=net, shake=.35, f=f); poser_charge(C, (P.CX, P.CY, P.z_charge(t)), P.balance(t), rz=P.tourne(t), poulie=P.POULIE)
def avant(d): s.render.image_settings.color_depth = "16"
run("bf_a12", P.N, animate, [cam, C["vide"]] + C["cables"] + GENS, before=avant, bounces=(4, 1, 2, 4, 8), clamp_indirect=4.)
