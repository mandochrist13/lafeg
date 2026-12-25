"""Plan n4 « Mika Services » : mesures, rythme et caméra, communs à n4.py (Blender), n4_fini.py (finition) et au mixage du son. Python + numpy seulement.
Repère : x vers la droite de l'image, y vers le fond (le rouleau vient de +y vers nous), z vers le haut, en mètres. z = 0 : enrobé compacté. Image f = 1 + 24 t."""
import math
import numpy as np

LAST = 77; FIN = (LAST-1)/24                       # 3,167 s
# ------------------------------------------------------------------ rouleau
R, L = .70, 2.10                                    # rayon et largeur du cylindre
X0 = .26                                            # axe du rouleau, un peu à droite de l'objectif
V = 1.00                                            # m/s, constant (3,6 km/h)
YF = .395                                           # axe du cylindre à la dernière image : l'acier touche l'objectif
def seconde(f): return (f-1)/24
def y_axe(f): return YF+V*(FIN-seconde(f))
def angle(f): return V*(FIN-seconde(f))/R           # roule sans glisser
# ------------------------------------------------------------------ soleil
AZ, EL = math.radians(-36.5), math.radians(13.5)     # azimut depuis l'axe de visée (négatif : à gauche), hauteur
SOLEIL = np.array([math.sin(AZ)*math.cos(EL), math.cos(AZ)*math.cos(EL), math.sin(EL)])
# ------------------------------------------------------------------ voix (secondes du plan)
VOIX = dict(puis=.32, mika=.60, services=1.52, hydrocarbures=(1.52, 2.31), btp=(2.49, 2.70), noir=2.95)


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
    """position, tangage (degrés, + vers le haut), lacet (degrés, + vers la droite) : elle glisse au ras du bitume vers la machine, s'arrête, puis lève les yeux sur l'acier"""
    t = seconde(f); y = pchip([(-.3, -1.38), (0, -1.20), (1.15, -.47), (1.85, -.11), (2.45, 0), (3.4, 0)], t); z = pchip([(-.2, .150), (.4, .150), (1.8, .085), (2.4, .090), (3.2, .105)], t)
    return (0., y, z), pchip([(-.2, 10.6), (.55, 12.2), (1.20, 16.0), (1.90, 5.0), (2.14, 11.), (2.46, 29.), (2.72, 44.), (2.95, 52.), (3.2, 54.)], t), pchip([(0, 1.0), (3.2, .5)], t)
def point(f):
    """distance de mise au point : le nom, puis le bitume, puis l'acier qui entre dans la zone nette"""
    t = seconde(f); nom = lambda q: y_axe(1+24*q)-.26-camera(1+24*q)[0][1]
    return nom(t) if t < 1.12 else pchip([(1.12, nom(1.12)), (1.60, .72), (2.02, .56), (2.40, .62), (2.60, .46), (2.80, .30), (3.2, .14)], t)
def obturateur(f):
    """temps de pose, en part d'image : 0,40 puis plus bref quand l'acier remplit le cadre, pour que les gouttes restent lisibles"""
    return pchip([(1.10, .34), (2.45, .12)], seconde(f))
def diaphragme(f): return pchip([(1.05, 1.3), (1.75, 2.2), (2.6, 2.8)], seconde(f))
def tremble(f):
    """vibration du compacteur, plus forte à l'approche : décalages (x, z) en mètres et rotations en radians"""
    r = np.random.default_rng(400+f); d = max(.25, y_axe(f)-camera(f)[0][1]); a = min(1., .42/d)
    return r.normal(0, 1, 5)*a*np.array([.0012, .0004, .0016, .0011, .0009])
