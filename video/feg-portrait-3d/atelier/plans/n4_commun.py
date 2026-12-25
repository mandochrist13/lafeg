"""Plan n4 « Mika Services » : mesures, rythme et caméra, communs à n4.py (Blender), n4_fini.py (finition) et au mixage du son. Python + numpy seulement.
Repère : x vers la droite de l'image, y vers le fond (le rouleau vient de +y vers nous), z vers le haut, en mètres. z = 0 : enrobé compacté. Image f = 1 + 24 t."""
import math
import numpy as np

LAST = 77; FIN = (LAST-1)/24                       # 3,167 s
# ------------------------------------------------------------------ rouleau
R, L = .70, 2.10                                    # rayon et largeur du cylindre
X0 = .26                                            # axe du rouleau, un peu à droite de l'objectif
V = 1.00                                            # m/s, constant (3,6 km/h)
YF = .47                                            # axe du cylindre à la dernière image : il passe à notre droite, bord gauche à 36 cm de l'objectif
def seconde(f): return (f-1)/24
def y_axe(f): return YF+V*(FIN-seconde(f))
def angle(f): return V*(FIN-seconde(f))/R           # roule sans glisser
# ------------------------------------------------------------------ nuit : lampes (position en m, couleur). La première est le projecteur du chantier, à la place du soleil de n3 (0,69 ; 0,25 du cadre à l'image 1)
CLE = np.array([8.6, 15.4, 7.05]); C_CLE = (1., .86, .66)              # mât à quatre têtes, derrière le rouleau, à droite
LOIN = np.array([-5.2, 47., 7.2]); C_LOIN = (1., .80, .56)            # second mât, au bout de la route finie : reflet long sur l'enrobé mouillé
FROID = np.array([-2.7, -5.6, 4.7]); C_FROID = (.74, .87, 1.)          # projecteur froid, à gauche derrière nous : il éclaire le nom
PHARES = [np.array([-5.86, 24.7, 1.33]), np.array([-7.65, 23.9, 1.33])]; C_PHARES = (1., .84, .62)      # phares du camion-benne
def ciel_nuit(z):
    """couleur du ciel de nuit selon la hauteur (sinus), commune à l'éclairage et à la finition"""
    z = np.clip(np.asarray(z, float), 0, 1)[..., None]; return np.array([.030, .050, .098])+(np.array([.090, .118, .165])-np.array([.030, .050, .098]))*np.exp(-z/.16)
# ------------------------------------------------------------------ voix (secondes du plan)
VOIX = dict(puis=.15, mika=.32, services=1.05, hydrocarbures=(1.59, 2.31), btp=(2.37, 2.59), blanc=3.1)


def smooth(t): t = min(1., max(0., t)); return t*t*t*(t*(6*t-15)+10)
def pchip(keys, f):
    """interpolation cubique monotone : ni rebond ni à-coup"""
    x = np.array([k[0] for k in keys], float); y = np.array([k[1] for k in keys], float)
    if f <= x[0]: return float(y[0])
    if f >= x[-1]: return float(y[-1])
    h = np.diff(x); d = np.diff(y)/h; m = np.zeros(len(x))
    for i in range(1, len(x)-1):
        if d[i-1]*d[i] > 0: a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
    i = int(np.clip(np.searchsorted(x, f)-1, 0, len(h)-1)); t = (f-x[i])/h[i]
    return float(y[i]*(2*t**3-3*t**2+1)+m[i]*h[i]*(t**3-2*t**2+t)+y[i+1]*(-2*t**3+3*t**2)+m[i+1]*h[i]*(t**3-t**2))


# ------------------------------------------------------------------ caméra : posée au ras de l'enrobé ; elle regarde le nom, puis baisse les yeux vers le bitume et attend
FOCALE = 20.; OUVERTURE = 1.2
def camera(f):
    """position, tangage (degrés, + vers le haut), lacet (degrés, + vers la droite) : posée au ras de l'enrobé, elle regarde le nom, baisse les yeux sur les grains en se rangeant sur la voie finie, puis suit l'acier qui passe à droite"""
    t = seconde(f); x = pchip([(-.3, -.70), (.6, -.72), (1.4, -.86), (2.3, -1.13), (3.4, -1.15)], t); y = pchip([(-.3, -.98), (0, -.95), (1.2, -.78), (2.3, -.05), (2.8, 0), (3.4, 0)], t); z = pchip([(-.2, .150), (.8, .145), (1.9, .092), (2.4, .10), (3.2, .13)], t)
    return (x, y, z), pchip([(-.2, 10.6), (.4, 11.6), (1.38, 18.), (2.02, 4.5), (2.30, 8.), (2.68, 15.), (3.2, 18.)], t), pchip([(-.1, 10.), (.6, 10.), (1.4, 12.), (1.95, 15.), (2.375, 24.), (2.72, 36.), (3.2, 40.)], t)
def point(f):
    """distance de mise au point : le nom, puis les grains, puis l'acier qui passe"""
    t = seconde(f); nom = lambda q: y_axe(1+24*q)-.26-camera(1+24*q)[0][1]
    return nom(t) if t < 1.40 else pchip([(1.40, nom(1.40)), (1.80, .74), (2.10, .60), (2.40, .74), (2.62, .60), (2.80, .46), (3.2, .40)], t)
def obturateur(f):
    """temps de pose, en part d'image : 0,40 puis plus bref quand l'acier remplit le cadre, pour que les gouttes restent lisibles"""
    return pchip([(1.40, .34), (1.80, .22), (2.45, .14)], seconde(f))
def diaphragme(f): return pchip([(1.35, 1.3), (1.85, 2.2), (2.6, 2.8)], seconde(f))
def gyro(f):
    """éclat du gyrophare : un tour par seconde, jamais éteint"""
    return 3.+30.*max(0., math.cos(math.pi*(seconde(f)-.55)))**12
def tremble(f):
    """vibration du compacteur, plus forte à l'approche : décalages (x, z) en mètres et rotations en radians"""
    r = np.random.default_rng(400+f); d = max(.25, y_axe(f)-camera(f)[0][1]); a = min(1., .42/d)
    return r.normal(0, 1, 5)*a*np.array([.0020, .0008, .0034, .0024, .0018])
