"""Réglages communs au plan n10 (Blender, finition, son) : soleil, mât, drapeau, trajectoire de caméra. Sans dépendance à Blender."""
import math
import numpy as np
LAST = 153
EL, AZ = math.radians(26), math.radians(155)                       # soleil du matin : même côté que dans p1, plus haut
SUN = (math.cos(EL)*math.cos(AZ), math.cos(EL)*math.sin(AZ), math.sin(EL))
TOP, Z1 = 58.0, 98.0                                                # plateforme et couronnement de la forteresse (p1)
MAT = (9.0, 8.0)                                                    # axe du donjon et du mât
Z_DONJON = 128.0                                                    # pied des merlons du donjon
L, H = 10.0, 7.5                                                    # drapeau (3:4)
Z_BAS = 131.9; Z_HAUT = Z_BAS+H; Z_MAT = Z_HAUT+.75                  # bas et haut du guindant, tête du mât
VENT = math.radians(23)                                             # direction du drapeau
T_RAFALE = 4.30                                                     # seconde où la rafale atteint le guindant ; le drapeau est ouvert vers 4,9 s
# image, position, point visé, focale
CLES = [(-26, (-33.0, -87.0, 95.5), (0.0, 0.0, 104.0), 36), (1, (-26.5, -80.5, 99.5), (2.5, 2.0, 108.5), 36), (40, (-13.0, -64.5, 110.5), (6.5, 7.0, 121.5), 37), (84, (3.5, -41.5, 122.3), (10.6, 8.0, 131.4), 38.5), (122, (11.7, -29.0, 128.0), (12.8, 8.6, 133.7), 40), (153, (13.6, -25.4, 129.3), (13.2, 8.7, 133.9), 40), (185, (14.4, -23.6, 129.9), (13.3, 8.7, 134.0), 40)]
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
CIEL = "kloppenheim_06_puresky"                                      # ciel visible (finition) ; l'éclairage vient de rustig_koppie_puresky (soleil à 28°), sans son disque
ROT_CIEL = 170.0; TEINTE_CIEL = (1.20, 1.0, .82); F_CIEL = 1.0; F_SOLEIL = 6.0; C_SOLEIL = (1.0, .80, .58)
ROT_VUE = 90.0; F_VUE = 1.0; TEINTE_VUE = (1.0, 1.0, 1.0); EXPO = 0.0
