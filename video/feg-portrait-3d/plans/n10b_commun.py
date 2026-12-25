"""Réglages communs au plan n10b « Le pays » (Blender, finition, préparation, son). numpy seulement.

Repère : x le long de la côte, y vers la terre, z au-dessus de la mer moyenne. Mètres. Le film va de l'image 1 (0 s) à l'image 153 (6,333 s).
Image finale : 180 x 75 m vus à la verticale, le haut de l'image vers la terre ; forêt pour y > +12,6, sable entre les deux, mer pour y < -12,6."""
import math, os
import numpy as np
RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); DON = os.path.join(RACINE, "lib", "n10b")
LAST, FPS, FOC, CAPTEUR = 153, 24.0, 24.0, 36.0
B = 12.6                                                            # demi-largeur de la plage
T_POSE = 4.50                                                       # « souveraineté » (4,59 s) : les trois bandes sont de niveau à l'image 110
X_PORTE, Y_PORTE, Z_SEUIL = -74.0, 34.0, 60.35                      # face extérieure de la porte, son axe, son seuil
F_PORTE = 16                                                        # dernière image où la porte ou son parapet peut se voir
EL, AZ = math.radians(47.0), math.radians(154.0)                    # soleil : derrière l'appareil au départ, un peu côté terre ; en haut à gauche de l'image finale
SUN = np.array([math.cos(EL)*math.cos(AZ), math.cos(EL)*math.sin(AZ), math.sin(EL)])

CIEL_ROT = 171.8                                                    # le soleil du ciel photographié tombe à l'azimut AZ
F_SOLEIL, C_SOLEIL = 9.5, (1.0, .885, .74)


# ------------------------------------------------------------------ côte
XC, RC, XCAP = 150.0, 2300.0, 2350.0                                # droite jusqu'à XC, puis une baie (rayon RC) fermée par un cap
def cote(x):
    """décalage de la ligne de côte (m) et sa pente, loin devant"""
    x = np.asarray(x, float); d = np.clip(x-XC, 0, None); return -d*d/(2*RC), -d/RC
def vers_mer(x, y):
    """distance signée au bord moyen de l'eau, > 0 côté terre"""
    c, p = cote(x); return (np.asarray(y, float)+B-c)/np.sqrt(1+p*p)
PENTE = 1/7.5
def profil(v):
    """altitude du sable selon la distance au bord de l'eau : pente, berme, puis plat"""
    v = np.asarray(v, float); z = v*PENTE; h = 1.75
    return np.where(z < h-.5, z, h-.5*np.exp(-(z-(h-.5))/.5))+np.clip(v-24, 0, 12)*.05


# ------------------------------------------------------------------ mouvement
def quint(t, t0, t1, p0, p1, v0=0.0, v1=0.0):
    """polynôme de degré 5 : position et vitesse données aux deux bouts, accélérations nulles ; prolongé en ligne droite"""
    if t <= t0: return p0+v0*(t-t0)
    if t >= t1: return p1+v1*(t-t1)
    T = t1-t0; s = (t-t0)/T; h = s*s*s*(s*(6*s-15)+10)
    return p0+(p1-p0)*h+v0*T*(s-6*s**3+8*s**4-3*s**5)+v1*T*(-4*s**3+7*s**4-3*s**5)
def seconde(f): return (f-1)/FPS
def bouge(t, k, w):
    return math.sin(t*w+k)+.5*math.sin(t*w*2.17+2.3*k)+.25*math.sin(t*w*4.31+5.1*k)
V0 = 26.0                                                           # vitesse d'élan à la porte (m/s)
def etat(f):
    """position, cap, assiette, roulis (radians) à l'image f (réelle)"""
    t = seconde(f)
    x = quint(t, .50, 4.70, X_PORTE+.5, 0.0, V0, 0.0)
    y = quint(t, .55, 4.55, Y_PORTE, 0.0)
    z = quint(t, .35, 4.66, Z_SEUIL+1.75, 120.0, 0.0, .5)
    cap = quint(t, .95, T_POSE+.03, 0.0, 90.0)
    ass = quint(t, .10, T_POSE, -1.5, -90.0)
    roul = -3.2*math.exp(-((t-2.7)/.85)**2)                          # l'appareil s'incline dans le virage
    k = 1-.72*quint(t, 3.4, 4.7, 0.0, 1.0)                           # micro-bougé, plus calme à la fin
    cap += .10*k*bouge(t, 1.0, 3.1); ass = max(-90.0, ass+.09*k*bouge(t, 2.7, 2.6)) if t < 4.4 else ass; roul += .12*k*bouge(t, 6.3, 2.2)*quint(t, 6.5, 6.6, 1.0, 1.0)
    p = np.array([x, y, z])+np.array([bouge(t, .7, 1.9), bouge(t, 3.9, 1.6), bouge(t, 5.2, 1.3)])*.05*k*min(1, max(0, (t-.4)/.5))
    return p, math.radians(cap), math.radians(ass), math.radians(roul)
def matrice(f):
    """caméra → monde (4x4), convention de Blender : la caméra regarde -Z, le haut est +Y"""
    p, c, a, r = etat(f); cc, sc, ca, sa = math.cos(c), math.sin(c), math.cos(a), math.sin(a)
    av = np.array([cc*ca, sc*ca, sa]); dr = np.array([sc, -cc, 0.0]); ha = np.cross(dr, av)
    dr, ha = dr*math.cos(r)+ha*math.sin(r), ha*math.cos(r)-dr*math.sin(r)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = dr, ha, -av, p; return M
T_PORTE = np.array([[0, 1, 0, X_PORTE-2.70], [-1, 0, 0, Y_PORTE], [0, 0, 1, Z_SEUIL-.16], [0, 0, 0, 1.0]])     # repère de p2.py → monde
def matrice_porte(f):
    """la même caméra dans le repère de p2.py (la porte est calculée là, à part)"""
    return np.linalg.inv(T_PORTE)@matrice(f)
def cam(f, w=1600, h=670): return {"matrix": matrice(f).tolist(), "fx": FOC/CAPTEUR, "shift": [0, 0], "res": [w, h]}
