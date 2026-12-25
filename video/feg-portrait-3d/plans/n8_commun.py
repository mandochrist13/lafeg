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
    # vue C : glissé vers la droite et descente jusqu'au point de vue du plan 4
    e = doux((f-(a-14))/(b-(a-14))); e0 = doux(14/(b-a+14)); e = (e-e0)/(1-e0); s = 1-e; cap = math.radians(P4_CAP-2.6*s); dr = (math.cos(math.radians(P4_CAP)), -math.sin(math.radians(P4_CAP))); av = (math.sin(math.radians(P4_CAP)), math.cos(math.radians(P4_CAP)))
    p = tuple(P4_P0[i]-(dr+(0,))[i]*.075*s-(av+(0,))[i]*.030*s+(0, 0, .083)[i]*s for i in range(3)); ass = math.atan((P4_HORIZON-.5)*670/1600*36/P4_FOC)-math.radians(10.6)*s
    q = (p[0]+math.sin(cap)*math.cos(ass), p[1]+math.cos(cap)*math.cos(ass), p[2]+math.sin(ass)); m = pas(f, F_FLOU-2, b); return dict(p=p, q=q, foc=P4_FOC, n=9.0, net=.47*(1-m)+.150*m, roulis=0.0)
CAM = {"a": dict(vise=(.012, -.016, .002), cap=34, el=33, D=.50, foc=85, n=8.0, gliss=.030, net=(.008, -.018, .002)),
       "b": dict(vise=(.004, .004, .005), cap=322, el=20, D=.62, foc=85, n=10.0, gliss=.036, net=(.004, -.010, .008))}
def rayon_flou(f, w=1600):
    """rayon (pixels) du disque de flou d'un point à l'infini, pour la vue C (la fenêtre)."""
    c = camera(f); u = c["net"]; F = c["foc"]*.001; return .5*(F/c["n"])*F/(u-F)/.036*w if isinstance(u, float) else 0.0
