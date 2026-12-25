"""Plan 5, partie commune à p5.py (Blender) et p5_fini.py (finition) : mesures, calendrier des lumières, trajet de la caméra. Mètres et images (24 i/s).
Repère : mur de bois dans le plan y = 0, x vers la droite, z vers le haut, caméra du côté y < 0 ; centre de l'image finale en (0, 0, 0)."""
import math
LAST = 138
CAP1, CAP2 = .125, .250                                               # hauteur des capitales : ALAIN-CLAUDE, KOUAKOUA
BASE1, BASE2 = .3275, -.0275                                          # lignes de base
EP, RECUL, BISEAU = .034, .036, .0009                                 # épaisseur du laiton, distance au mur, arêtes
LOGO_L, LOGO_Z, LOGO_EP, LOGO_RECUL = .3487, -.1425, .013, .017       # logo : largeur, bord haut (0,30 m de haut avec le globe et le sigle), épaisseur, distance au mur
NOM1, NOM2, NOM_L = "ALAIN-CLAUDE", "KOUAKOUA", 2.04                  # largeur de KOUAKOUA en mètres (contrôlée par p5.py)
PANNEAU_L, PANNEAU_H, JOINT, JOINT_X, JOINT_Z = 2.50, 1.25, .005, 1.25, -.085      # panneaux de 2,50 x 1,25 m, joints creux de 5 mm ; un joint horizontal passe entre le nom et le logo
# ---------------------------------------------------------------- calendrier, calé sur la voix mesurée dans son/voix.wav (le plan commence à 18,75 s ; image = (s-18,75)*24+1)
# « Alain » 18,7 → 25 · « -Claude » 25,7 → 33,5 · « Koua- » 34 → 38,3 · « -koua » 40 → 45 · « Un nom qui suffit » 57,5 → 77 (« suffit » vers 68) · « à lui-même » 77,6 → 91,7
# TOUTES les lettres s'allument pendant que la voix dit le nom : sans le dernier A on lirait un autre patronyme. ON1, ON2 et LOGO_ON sont lus par son/mix.py.
MONTEE = 4.5                                                          # images pour qu'une lettre atteigne son plein régime
ON1 = [18.0+1.35*i for i in range(6)]+[26.0+.95*i for i in range(6)]  # ALAIN- puis CLAUDE : images 19 à 33
ON2 = [32.6, 34.0, 35.4, 36.8, 38.4, 39.8, 41.2, 42.5]                # KOUAKOUA : images 33 à 47, dernier A plein à 47
ENFLE = (62.0, 80.0)                                                  # « suffit » : le halo de toutes les lettres enfle et sa seule lumière révèle la pièce
LOGO_ON, NL = (92.0, 97.0), 6                                         # premier et dernier allumage du logo, de gauche à droite ; plein à 102, puis plus rien ne change
PASSAGE = (-3.0, 24.0)                                                # reflet chaud qui entre par la gauche et court sur les tranches (une lumière passe dehors)
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def smooth(t): t = clamp(t); return t*t*t*(t*(6*t-15)+10)
def lerp(a, b, t): return a+(b-a)*t
def keys(K, f):
    """valeur lissée entre des repères (image, nombre) : Hermite à pentes monotones, sans dépassement."""
    if f <= K[0][0]: return K[0][1]
    if f >= K[-1][0]: return K[-1][1]
    i = next(k for k in range(len(K)-1) if K[k][0] <= f <= K[k+1][0]); s = [(K[k+1][1]-K[k][1])/(K[k+1][0]-K[k][0]) for k in range(len(K)-1)]
    def m(j):
        if j in (0, len(K)-1) or s[j-1]*s[j] <= 0: return 0.
        a, b = K[j][0]-K[j-1][0], K[j+1][0]-K[j][0]; return 3*(a+b)/((2*b+a)/s[j-1]+(b+2*a)/s[j])
    h = K[i+1][0]-K[i][0]; t = (f-K[i][0])/h
    return K[i][1]*(2*t**3-3*t*t+1)+m(i)*h*(t**3-2*t*t+t)+K[i+1][1]*(3*t*t-2*t**3)+m(i+1)*h*(t**3-t*t)
def allume(f, f0, montee=MONTEE, pic=.18, repos=3.2):
    """intensité d'une lampe : montée douce, léger dépassement, puis régime."""
    if f <= f0: return 0.
    return smooth((f-f0)/montee)*(1+pic*math.exp(-(max(0., f-f0-montee)/repos)**2))
def souffle(f): return smooth((f-ENFLE[0])/(ENFLE[1]-ENFLE[0]))
def lampe(ligne, i, f): return allume(f, (ON1 if ligne == 1 else ON2)[i])*(1+E_NOM*souffle(f))
def lampe_logo(u, f): return smooth((f-LOGO_ON[0]-(LOGO_ON[1]-LOGO_ON[0])*u)/5.)      # u : 0 à gauche, 1 à droite
def reflet_logo(f): return smooth((f-LOGO_ON[0])/(LOGO_ON[1]+5.-LOGO_ON[0]))
def allumees(f): return (.35*sum(min(1., allume(f, k, pic=0.)) for k in ON1)/len(ON1)+.65*sum(min(1., allume(f, k, pic=0.)) for k in ON2)/len(ON2))    # part de lumière déjà donnée par le nom
def lavis(f): return .10*allumees(f)+.90*souffle(f)                   # lumière du nom qui s'étale sur le bois
def piece(f): return .31*allumees(f)+.69*souffle(f)                   # la pièce éclairée par le nom, que le laiton et le vernis reflètent
E_NOM = .18                                                           # sur « suffit », le halo monte d'un cinquième ; c'est surtout son étendue qui grandit (lavis)
def expo(f): return lerp(2.2, 1., smooth((f-25)/23))*lerp(1., .92, souffle(f))      # l'œil s'habitue : un diaphragme de plus dans la pénombre du début
def passage(f):
    """→ position (x, y, z) et force de la lumière qui passe, de gauche à droite."""
    t = (f-PASSAGE[0])/(PASSAGE[1]-PASSAGE[0]); return (lerp(-1.9, 1.75, clamp(t)**1.3), -1.15, .62), smooth(t/.10)*(1-smooth((t-.72)/.28)) if 0 < t < 1 else 0.
# tenue : images après HOLD1 recomposées à partir de couches de lumière (voir p5.py), fondues avec les images calculées de HOLD0 à HOLD1
HOLD0, HOLD1 = 52, 56
def poids(f):
    p = {"nuit": 1., "nom": lampe(1, 0, f), "lavis": lavis(f), "piece": piece(f), **{"logo%d" % k: lampe_logo((k+.5)/NL, f) for k in range(NL)}, "logo_face": reflet_logo(f)}
    return {k: v*expo(f) for k, v in p.items()}
# ---------------------------------------------------------------- caméra : coupe franche ; gros plan presque dans le plan du mur, à l'arrêt, puis recul et rotation jusqu'à la vue de face ; immobile à partir de FIXE
LENS, FSTOP, FIXE, CAM_Z = 50., 2.8, 64, -.30                         # à la fin, l'œil est 30 cm sous le centre de l'image : on voit le dessous des lettres
D0, D2 = .50, NOM_L/.70*LENS/36                                       # distance au nom : départ, fin (KOUAKOUA = 70 % de la largeur)
def camera(f):
    """→ position, point visé, mise au point (point), roulis, bougé."""
    e = keys([(1, 0), (9, .032), (18, .185), (27, .48), (35, .76), (42, .905), (50, .975), (FIXE, 1)], f)
    d = math.exp(lerp(math.log(D0), math.log(D2), e)); phi = math.radians(keys([(1, 76), (10, 74), (21, 57), (29, 32), (37, 11), (45, 1.6), (HOLD0, 0)], f))
    tx = keys([(1, -.655), (14, -.625), (23, -.42), (31, -.19), (39, -.04), (HOLD0-1, 0)], f); tz = keys([(1, .395), (14, .385), (25, .285), (34, .10), (43, .015), (HOLD0-1, 0)], f); ty = -(RECUL+EP)
    el = math.radians(keys([(1, 3.0), (16, 2.), (33, -2.6), (HOLD0-1, math.degrees(math.asin(CAM_Z/D2)))], f))
    loc = (tx-d*math.sin(phi)*math.cos(el), ty-d*math.cos(phi)*math.cos(el), tz+d*math.sin(el))
    fx = keys([(1, -.52), (9, -.56), (17, -.735), (23, -.52), (31, .10), (38, 0)], f); fz = keys([(1, .39), (29, .37), (39, .1)], f)
    return loc, (tx, ty, tz), (fx, ty, fz), math.radians(keys([(1, -1.2), (17, -.9), (39, 0)], f)), keys([(1, .5), (30, .45), (50, .20), (FIXE, 0)], f)
