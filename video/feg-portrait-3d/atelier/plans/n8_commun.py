"""Plan n8 « La maquette » : ce que partagent la préparation, la scène, la finition et le mixage du son. Python pur, sans dépendance.
Trois vues coupées sur les mots, même glissé de gauche à droite. Unités : mètres de maquette (1/1000 : 1 m réel = 1 mm)."""
import math
LAST = 107
VUES = {"a": (1, 30), "b": (31, 69), "c": (70, 107)}
# ---------------------------------------------------------------- instants (seconde du plan ; image = seconde x 24 + 1) : lus par le mixage
T_COUPES = (30/24, 69/24)                                                 # coupes : images 31 et 70
T_PINCE = 2.33                                                            # la dernière pièce de l'échangeur touche ses appuis, sur « Gaulle »
T_OUVRE, T_SORT = 2.42, 2.85                                              # la pince s'ouvre ; elle est sortie du cadre
F_POSE = 57                                                               # image du contact
F_FLOU = 92                                                               # la caméra finit de descendre au ras de l'eau, la mise au point se perd
K = .001                                                                  # échelle 1/1000
SITE = {"a": (0.0, 0.0), "b": (6.0, 0.0), "c": (12.0, 0.0)}             # place de chaque maquette dans la scène
def vue(f): return "a" if f <= 30 else "b" if f <= 69 else "c"
def pas(x, a, b): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def doux(t): t = min(1, max(0, t)); return t*t*t*(t*(6*t-15)+10)
PINCE_ANGLE, PINCE_DEVERS = -21.8, 31.0                                    # inclinaisons de la pince sur la verticale (degrés) : le long du tablier (vers la gauche), en travers (vers le fond) ; à l'image elle monte presque droit et ses deux branches se voient
def pince(f):
    """geste de la vue B : (pièce, pince), chacun (le long du tablier, en travers, hauteur en mm, lacet, tangage en degrés), et l'ouverture des pointes (mm, de chaque côté)."""
    t = min(1.0, max(0.0, (f-28)/(F_POSE-28))); r = (1-t)**2.3; v = 1-pas(f, 47, F_POSE-.5); tr = lambda k, a: a*v*(math.sin(f*1.9+k)+.6*math.sin(f*3.1+2*k))      # approche qui ralentit, main qui tremble un peu
    pc = (13.0*r+tr(1, .10), -5.0*r+tr(2, .09), 46.0*(1-t)**1.6+tr(3, .07)*min(1, 40*r), 7.0*r+tr(4, .25), 3.5*r+.5*pas(f, 50, 54)*(1-pas(f, 55.5, F_POSE)))
    if f <= F_POSE: return pc, pc, 0.0
    m = max(0.0, f-59.4)/9.6; h = 96.0*m**1.7; return (0, 0, 0, 0, 0), (h*math.tan(math.radians(PINCE_ANGLE))*.9, h*math.tan(math.radians(PINCE_DEVERS))*.9, h, 0, 0), .55*pas(f, 57.6, 59.6)+1.9*pas(f, 60.4, 66)
# ---------------------------------------------------------------- caméras : position, cible, focale, ouverture, point de netteté (mètres de maquette, repère du site)
PIROGUE = ((-622.3, 352.0), -108.0, 11.5)                                # position (m réels), cap, longueur : celle du plan 4 à sa première image
P4_P0, P4_CAP, P4_FOC, P4_HORIZON = (-.790, .470, .011), 118.0, 50.0, .60
def camera(f, v=None):
    """v : vue imposée (hors de ses images, son mouvement se prolonge : le flou de mouvement reste juste aux coupes)."""
    v = v or vue(f); a, b = VUES[v]; t = (f-a)/(b-a)
    if v in "ab":
        c = CAM[v]; cap, el, D = math.radians(c["cap"]), math.radians(c["el"]), c["D"]; av = (math.sin(cap), math.cos(cap)); dr = (math.cos(cap), -math.sin(cap)); g = c["gliss"]*(t-.5); m = c.get("suit", .55)*g      # la cible suit en partie : la caméra glisse et pivote à peine
        C = c["vise"]; p = (C[0]-av[0]*D*math.cos(el)+dr[0]*g, C[1]-av[1]*D*math.cos(el)+dr[1]*g, C[2]+D*math.sin(el)); q = (C[0]+dr[0]*m, C[1]+dr[1]*m, C[2])
        P = PLAQUES[v]; d0 = math.dist(p, (P["c"][0], P["c"][1], .006)); d1 = math.dist(p, c["net"]); return dict(p=p, q=q, foc=c["foc"], n=c["n"][0]+(c["n"][1]-c["n"][0])*pas(f, *c["bascule"]), roulis=0.0, net=d0+(d1-d0)*pas(f, *c["bascule"]))      # la mise au point va du nom gravé à la maquette
    # vue C : même glissé lent vers la droite, puis la caméra plonge au ras de l'eau, exactement au point de vue du plan 4
    e = _avance(f); s = 1-e; cap = math.radians(P4_CAP-3.4*s); dr = (math.cos(math.radians(P4_CAP)), -math.sin(math.radians(P4_CAP)), 0); av = (math.sin(math.radians(P4_CAP)), math.cos(math.radians(P4_CAP)), 0)
    p = tuple(P4_P0[i]-dr[i]*.048*s-av[i]*.125*s+(0, 0, .082)[i]*s for i in range(3)); ass = math.atan((P4_HORIZON-.5)*670/1600*36/P4_FOC)-math.radians(10.0)*s
    q = (p[0]+math.sin(cap)*math.cos(ass), p[1]+math.cos(cap)*math.cos(ass), p[2]+math.sin(ass)); m = pas(f, 86, 105); return dict(p=p, q=q, foc=P4_FOC, n=18.0*(30/18)**m, net=(.345+.075*pas(f, 74, 84))*(.15/.42)**m, roulis=0.0)
def _vit(f): return .34+1.5*pas(f, 80, 94) if f < 94 else 1.84*(1-pas(f, 93, 107.5))
def _avance(f, _t={}):
    """part du chemin faite (0 à 1) : intégrale de la vitesse ci-dessus."""
    if not _t:
        x = 0.0
        for i in range(0, 371): _t[i] = x; x += _vit(70+i/10+.05)/10
    g = max(0.0, (f-70)*10); i = min(369, int(g)); u = min(1.0, g-i); return (_t[i]*(1-u)+_t[i+1]*u)/_t[370] if f > 70 else (f-70)*_vit(70)/_t[370]
CAM = {"a": dict(vise=(.012, -.006, .002), cap=34, el=17.5, D=.50, foc=85, n=(11.0, 16.0), gliss=.030, net=(.006, .012, .003), bascule=(11, 22)),
       "b": dict(vise=(.004, .000, .004), cap=322, el=16.0, D=.56, foc=85, n=(11.0, 18.0), gliss=.034, net=(.003, -.008, .009), bascule=(47, 56))}
DETAIL = dict(c=(-0.5592, 0.4674), cap=108.0)                                 # vue C, petite maquette de détail au 1/200 : coin avant droit du socle, cap de lecture ; hors du champ de l'image 107
# plaques de laiton gravées : centre (m de maquette), cap de lecture, nom puis ligne d'état, longueur, largeur (m), inclinaison (degrés)
PLAQUES = {"a": dict(c=(-.0500, -.0800), cap=34, txt=("CARREFOUR ACAÉ", "LIVRÉ"), L=.060, l=.0128, inc=42),
           "b": dict(c=(.0662, -.1000), cap=322, txt=("ÉCHANGEUR DU CAMP DE GAULLE", "EN CHANTIER"), L=.081, l=.0172, inc=42),
           "c": dict(c=(-0.5521, 0.5029), cap=108.0, txt=("FRONT DE MER", "EN CHANTIER"), L=.054, l=.0130, inc=56)}
GRAVURE = dict(cap=.00290, etat=.80, espace=(1.10, 1.28), blanc=.16)          # même modèle pour les trois : hauteur des capitales du nom (m), taille de la ligne d'état par rapport au nom, écart entre les lettres (nom, état), blanc entre les deux lignes (part de la largeur de la plaque)
def lueur(f):
    """vue C : part de la lampe restée loin à gauche ; elle s'éteint pendant la descente."""
    return 1-pas(f, 86, 100)
def fondu(f):
    """part de la première image du plan 4 (la vraie ville) dans les dernières images : 0 jusqu'à 97, presque tout à la 107e (le plan 4 continue le mouvement)."""
    return pas(f, 97, 108.0) if vue(f) == "c" else 0.0
