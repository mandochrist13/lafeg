"""Plan n8 « La maquette » : ce que partagent la préparation, la scène, la finition et le mixage du son. Python pur, sans dépendance.
Trois vues coupées sur les mots, même glissé de gauche à droite. Unités : mètres de maquette (1/1000 : 1 m réel = 1 mm)."""
import math
LAST = 107
VUES = {"a": (1, 30), "b": (31, 69), "c": (70, 107)}
# ---------------------------------------------------------------- instants (images du plan ; seconde du plan = (image - 1) / 24) : lus par le mixage
F_LAMPE = {"a": 5, "b": 33, "c": 72}                                      # déclic : première image où la lampe éclaire
MONTEE = (.10, .48, .84, 1.0)                                             # l'ampoule chauffe en quatre images
F_FLOU = 92                                                               # la caméra finit de descendre au ras de l'eau, la mise au point se perd
K = .001                                                                  # échelle 1/1000
SITE = {"a": (0.0, 0.0), "b": (6.0, 0.0), "c": (12.0, 0.0)}             # place de chaque maquette dans la scène
def vue(f): return "a" if f <= 30 else "b" if f <= 69 else "c"
def pas(x, a, b): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def doux(t): t = min(1, max(0, t)); return t*t*t*(t*(6*t-15)+10)
def lampe(f):
    """intensité de la lampe de la vue en cours, 0 à 1."""
    v = vue(f); i = int(math.floor(f-F_LAMPE[v])); return 0.0 if i < 0 else MONTEE[i] if i < len(MONTEE) else 1.0
# ---------------------------------------------------------------- caméras : position, cible, focale, ouverture, point de netteté (mètres de maquette, repère du site)
PIROGUE = ((-622.3, 352.0), -108.0, 11.5)                                # position (m réels), cap, longueur : celle du plan 4 à sa première image
P4_P0, P4_CAP, P4_FOC, P4_HORIZON = (-.790, .470, .011), 118.0, 50.0, .60
def camera(f):
    v = vue(f); a, b = VUES[v]; t = (f-a)/(b-a)
    if v in "ab":
        c = CAM[v]; cap, el, D = math.radians(c["cap"]), math.radians(c["el"]), c["D"]; av = (math.sin(cap), math.cos(cap)); dr = (math.cos(cap), -math.sin(cap)); g = c["gliss"]*(t-.5); m = c.get("suit", .55)*g      # la cible suit en partie : la caméra glisse et pivote à peine
        C = c["vise"]; p = (C[0]-av[0]*D*math.cos(el)+dr[0]*g, C[1]-av[1]*D*math.cos(el)+dr[1]*g, C[2]+D*math.sin(el)); q = (C[0]+dr[0]*m, C[1]+dr[1]*m, C[2])
        n = c["net"]; return dict(p=p, q=q, foc=c["foc"], n=c["n"], net=n, roulis=0.0)
    # vue C : même glissé lent vers la droite, puis la caméra plonge au ras de l'eau, exactement au point de vue du plan 4
    e = _avance(f); s = 1-e; cap = math.radians(P4_CAP-1.6*s); dr = (math.cos(math.radians(P4_CAP)), -math.sin(math.radians(P4_CAP)), 0); av = (math.sin(math.radians(P4_CAP)), math.cos(math.radians(P4_CAP)), 0)
    p = tuple(P4_P0[i]-dr[i]*.048*s-av[i]*.125*s+(0, 0, .082)[i]*s for i in range(3)); ass = math.atan((P4_HORIZON-.5)*670/1600*36/P4_FOC)-math.radians(10.0)*s
    q = (p[0]+math.sin(cap)*math.cos(ass), p[1]+math.cos(cap)*math.cos(ass), p[2]+math.sin(ass)); m = pas(f, 86, 105); return dict(p=p, q=q, foc=P4_FOC, n=18.0*(30/18)**m, net=.42*(.15/.42)**m, roulis=0.0)
def _vit(f): return .34+1.5*pas(f, 80, 94) if f < 94 else 1.84*(1-pas(f, 93, 107.5))
def _avance(f, _t={}):
    """part du chemin faite (0 à 1) : intégrale de la vitesse ci-dessus."""
    if not _t:
        x = 0.0
        for i in range(0, 371): _t[i] = x; x += _vit(70+i/10+.05)/10
    g = max(0.0, (f-70)*10); i = min(369, int(g)); u = min(1.0, g-i); return (_t[i]*(1-u)+_t[i+1]*u)/_t[370] if f > 70 else (f-70)*_vit(70)/_t[370]
CAM = {"a": dict(vise=(.010, -.024, .002), cap=34, el=34, D=.52, foc=85, n=16.0, gliss=.030, net=(.000, -.040, .003)),
       "b": dict(vise=(.014, -.012, .005), cap=322, el=21, D=.70, foc=85, n=20.0, gliss=.036, net=(.026, -.040, .006))}
# plaques de laiton gravées : centre (m de maquette), cap de lecture, lignes, longueur, largeur (m), inclinaison (degrés), hauteur du pied
PLAQUES = {"a": dict(c=(-.034, -.069), cap=34, txt=("CARREFOUR ACAÉ",), L=.066, l=.0135, inc=24),
           "b": dict(c=(.080, -.112), cap=322, txt=("ÉCHANGEUR DU CAMP DE GAULLE", "PROJET"), L=.104, l=.0200, inc=26),
           "c": dict(c=(-.5425, .4562), cap=116.4, txt=("FRONT DE MER",), L=.054, l=.0130, inc=30)}
def fondu(f):
    """part de la première image du plan 4 (la vraie ville) dans les dernières images : 0 jusqu'à 98, 1 à la 107e."""
    return pas(f, 98, 107.0) if vue(f) == "c" else 0.0
