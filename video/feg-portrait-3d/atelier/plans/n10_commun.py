"""Réglages communs au plan n10 (Blender, finition, son) : soleil, mât, drapeau, trajectoire de caméra. Sans dépendance à Blender."""
import math
import numpy as np
LAST = 153
EL, AZ = math.radians(26), math.radians(163)                       # soleil du matin : même côté que dans p1, plus haut
SUN = (math.cos(EL)*math.cos(AZ), math.cos(EL)*math.sin(AZ), math.sin(EL))
TOP, Z1 = 58.0, 98.0                                                # plateforme et couronnement de la forteresse (p1)
MAT = (9.0, 8.0)                                                    # axe du donjon et du mât
Z_DONJON = 128.0                                                    # pied des merlons du donjon
L, H = 10.0, 7.5                                                    # drapeau (3:4)
Z_BAS = 131.3; Z_HAUT = Z_BAS+H; Z_MAT = Z_HAUT+.55                  # bas et haut du guindant, tête du mât
VENT = math.radians(21)                                             # direction du drapeau
T_RAFALE = 3.90                                                     # seconde où la rafale atteint le guindant ; le drapeau est grand ouvert à l'image 112 (« souveraineté », 4,59 s)
# image, position, point visé, focale
CLES = [(-26, (-33.0, -87.0, 95.5), (0.0, 0.0, 102.66), 36), (1, (-26.5, -80.5, 99.5), (2.5, 2.0, 105.77), 36), (20, (-20.3, -73.04, 104.64), (4.44, 4.51, 110.19), 36.1), (39, (-13.0, -63.5, 110.8), (6.5, 7.0, 119.0), 36.7), (59, (-4.34, -51.29, 117.12), (8.67, 7.83, 127.36), 37.6), (80, (3.5, -39.5, 122.6), (10.7, 8.0, 131.85), 39), (115, (11.4, -25.6, 128.2), (13.0, 8.6, 134.0), 42.3), (153, (13.0, -22.2, 129.3), (13.5, 8.7, 134.3), 43), (185, (13.7, -20.6, 129.8), (13.6, 8.7, 134.4), 43)]
def _sp(j, f):
    """courbe cubique d'Hermite à pas non uniforme par les clés"""
    T = [k[0] for k in CLES]; V = [np.asarray(k[j], float) for k in CLES]; n = len(T); i = min(n-2, max(0, next((q for q in range(n-1) if f <= T[q+1]), n-2)))
    def tan(q):
        if q == 0: return (V[1]-V[0])/(T[1]-T[0])
        if q == n-1: return (V[-1]-V[-2])/(T[-1]-T[-2])
        a, b = T[q]-T[q-1], T[q+1]-T[q]; return ((V[q]-V[q-1])/a*b+(V[q+1]-V[q])/b*a)/(a+b)
    h = T[i+1]-T[i]; t = (f-T[i])/h; return V[i]*(2*t**3-3*t**2+1)+tan(i)*h*(t**3-2*t**2+t)+V[i+1]*(-2*t**3+3*t**2)+tan(i+1)*h*(t**3-t**2)
def camera(f): return _sp(1, f), _sp(2, f), float(_sp(3, f))
# lumière
CIEL = "kloppenheim_06_puresky"                                      # ciel visible (finition) : nuages du matin éclairés du même côté ; l'éclairage vient de rustig_koppie_puresky (soleil à 28°), sans son disque
ROT_CIEL = 162.0; TEINTE_CIEL = (1.08, 1.0, .92); F_CIEL = 2.1; F_SOLEIL = 8.0; C_SOLEIL = (1.0, .80, .58)
ROT_VUE = 158.5; F_VUE = .86; TEINTE_VUE = (.95, 1.0, 1.07); EXPO = .35
# relief lointain : une vallée noyée de brume, deux îlots boisés, trois crêtes ; réglé dans le repère de la caméra finale (cap en degrés, distance en mètres)
OEIL = (12.0, -24.0)
def _bruit1(x, graine):
    x = np.asarray(x, float); i = np.floor(x); t = x-i; t = t*t*(3-2*t); h = lambda k: (np.sin(k*127.1+graine*74.7)*43758.5453) % 1.0
    return h(i)*(1-t)+h(i+1)*t
def crete(cap, graine, o=5): return sum(_bruit1(cap/(15.0/2.1**k), graine+k*3)*.50**k for k in range(o))/sum(.50**k for k in range(o))
EXPO_D = .05                                                         # exposition propre au drapeau
