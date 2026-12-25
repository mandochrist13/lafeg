"""Réglages communs au plan n10b « Le pays » (Blender, finition, préparation, son). numpy seulement.

Repère : x le long de la côte (vers la droite), y vers la terre, z au-dessus de la mer moyenne. Mètres. Le film va de l'image 1 (0 s) à l'image 153 (6,333 s).
La porte de la forteresse est au large, face à la plage. Le vol est droit (cap +y) : on avance vers la terre, on monte, on bascule.
Image finale : 180 x 75 m vus à la verticale, le haut de l'image vers la terre ; forêt pour y > +12,6, sable entre les deux, mer pour y < -12,6."""
import math, os
import numpy as np
RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); DON = os.path.join(RACINE, "lib", "n10b")
LAST, FPS, FOC, CAPTEUR = 153, 24.0, 24.0, 36.0
B = 12.6                                                            # demi-largeur de la plage
Y0, Z0, V0 = -145.0, 46.0, 5.6                                      # départ : recul côté mer, hauteur, vitesse
D0, OEIL = 4.9, 2.10                                                # à l'image 1 : distance de l'appareil au bord extérieur du seuil, hauteur au-dessus des dalles (le bord du seuil reste sous la mer : les trois bandes se voient dès la porte)
LUI_X, LUI_Y = -.17, .30                                            # lui, dans le repère de p2.py : un peu à gauche de l'axe, dans l'épaisseur de la muraille
X_PORTE, Y_FACE, Z_SEUIL = -.72, Y0+D0, Z0-OEIL                     # axe de la porte, face extérieure de la muraille, seuil (repère du monde)
OUV = .46                                                           # ouverture de la passe « porte » : lui très flou, la porte un peu
F_PORTE = 17                                                        # dernière image où la porte peut se voir
EL, AZ = math.radians(47.0), math.radians(160.0)                    # soleil : de côté, en haut à gauche de l'image finale
SUN = np.array([math.cos(EL)*math.cos(AZ), math.cos(EL)*math.sin(AZ), math.sin(EL)])
CIEL_ROT = 165.8                                                    # le soleil du ciel photographié tombe à l'azimut AZ
F_SOLEIL, C_SOLEIL = 9.5, (1.0, .885, .74)


# ------------------------------------------------------------------ côte : droite, le long de x
def cote(x): x = np.asarray(x, float); return 0.0*x, 0.0*x
def vers_mer(x, y):
    """distance signée au bord moyen de l'eau, > 0 côté terre"""
    return np.asarray(y, float)+B
PENTE = 1/7.5
def profil(v):
    """altitude du sable selon la distance au bord de l'eau : pente, berme, puis plat"""
    v = np.asarray(v, float); z = v*PENTE; h = 1.75
    return np.where(z < h-.5, z, h-.5*np.exp(-(z-(h-.5))/.5))+np.clip(v-24, 0, 12)*.05


# ------------------------------------------------------------------ mouvement
TV = 18*670/1600/FOC                                                # tangente du demi-champ vertical
def doux(u): u = min(1.0, max(0.0, u)); return u*u*u*(u*(6*u-15)+10)
def aire(u): return 0.0 if u <= 0 else .5+(u-1) if u >= 1 else u**6-3*u**5+2.5*u**4      # intégrale de doux
def course(t, v0, a, b, D, v1=0.0):
    """distance parcourue : vitesse v0, élan entre les instants a, freinage entre les instants b jusqu'à v1 ; la vitesse de croisière est calculée pour avoir parcouru D à la fin du freinage"""
    pa, pb = (lambda t: (a[1]-a[0])*aire((t-a[0])/(a[1]-a[0]))), (lambda t: (b[1]-b[0])*aire((t-b[0])/(b[1]-b[0]))); T = b[1]
    vm = (D-v0*T+v0*pa(T)-v1*pb(T))/(pa(T)-pb(T)); return v0*t+(vm-v0)*pa(t)-(vm-v1)*pb(t)
def seconde(f): return (f-1)/FPS
def bouge(t, k, w): return math.sin(t*w+k)+.5*math.sin(t*w*2.17+2.3*k)+.25*math.sin(t*w*4.31+5.1*k)
def etat(f):
    """position, assiette, écart de cap, roulis (radians) à l'image f (réelle). L'assiette fait monter le milieu de la plage dans l'image, sans retour, jusqu'au centre."""
    t = seconde(f); y = Y0+course(t, V0, (.12, 1.75), (2.35, 4.52), -Y0); z = Z0+course(t, 0.0, (.42, 2.10), (2.7, 4.60), 120.0-Z0, .5); s = .44*(1-doux((t-.30)/4.15))
    ass = -(math.atan2(z, -y)-math.atan(s*TV)); k = 1-doux((t-3.0)/1.45)
    p = np.array([0.0, y, z])+np.array([bouge(t, .7, 1.9)*1.3, bouge(t, 3.9, 1.6), bouge(t, 5.2, 1.3)])*.05*(.25*min(1, t/.4)+.75*doux((t-.5)/.9))*(.25+.75*k)
    return p, min(ass+math.radians(.10)*k*bouge(t, 2.7, 2.6), math.radians(-5)), math.radians(.13)*(k+.10)*bouge(t, 1.0, 2.3), math.radians(.42)*k*bouge(t, 6.3, 1.7)
def matrice(f):
    """caméra → monde (4x4), convention de Blender : la caméra regarde -Z, le haut est +Y"""
    p, a, c, r = etat(f); cc, sc, ca, sa = math.cos(math.pi/2+c), math.sin(math.pi/2+c), math.cos(a), math.sin(a)
    av = np.array([cc*ca, sc*ca, sa]); dr = np.array([sc, -cc, 0.0]); ha = np.cross(dr, av)
    dr, ha = dr*math.cos(r)+ha*math.sin(r), ha*math.cos(r)-dr*math.sin(r)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = dr, ha, -av, p; return M
O_PORTE = np.array([X_PORTE, Y_FACE-2.70, Z_SEUIL-.16])             # origine du repère de p2.py dans le monde (mêmes axes)
def matrice_porte(f):
    """la même caméra dans le repère de p2.py (la porte est calculée là, à part)"""
    M = matrice(f); M[:3, 3] -= O_PORTE; return M
def cam(f, w=1600, h=670): return {"matrix": matrice(f).tolist(), "fx": FOC/CAPTEUR, "shift": [0, 0], "res": [w, h]}
