"""Plan 4 : ce que partagent la préparation (p4_prep.py), la scène (p4.py), la finition (p4_fini.py) et le mixage. Numpy seulement.
Repère local en mètres : origine au début sud du boulevard du front de mer, x vers l'est, y vers le nord, z au-dessus de la mer."""
import math, os
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); LIB = os.path.join(RACINE, "lib"); DON = os.path.join(LIB, "p4_donnees")
LAST = 108
# ---------------------------------------------------------------- instants des lumières, en images du plan (image = 1 + (t - 14,25) x 24) ; le mixage lit ces valeurs
F_CHANTIERS = [8, 23, 38]                                               # trois chantiers s'allument, du plus proche au plus lointain
F_FENETRES = (42.0, 74.0)                                               # les fenêtres s'éveillent par petits groupes
F_ALLUME, F_FIN = 74.0, 91.0                                            # « se dessine » : les lampadaires du boulevard, de gauche à droite
# ---------------------------------------------------------------- repère
LON0, LAT0 = 9.44615, 0.383925
KX, KY = 111319.5*math.cos(math.radians(LAT0)), 110574.0
def xy(lon, lat): return (np.asarray(lon, float)-LON0)*KX, (np.asarray(lat, float)-LAT0)*KY
RT = 2*6371000*7/6                                                     # courbure de la Terre, réfraction comprise : z baisse de r²/RT
# ---------------------------------------------------------------- caméra : au ras de l'eau, face au levant
P0, CAP, FOC = (-790.0, 470.0, 11.0), 118.0, 50.0                      # cap 118 : la place Georges Damas Aléka (81 à 101°) et son monument restent hors champ, à gauche
P0 = np.array(P0); LATERAL, AVANCE = 11.0, 5.0                          # déplacement total (m) : vers la droite, vers l'avant
HORIZON = .60                                                           # hauteur de l'horizon dans l'image (0 en haut)
def camera(f):
    """→ position (3), cap (degrés, 0 = nord, + vers l'est), assiette (degrés), roulis (degrés)"""
    t = (f-1)/(LAST-1); a = math.radians(CAP); n = lambda k, w: math.sin(f*w+k)+.5*math.sin(f*w*2.17+2.3*k)+.25*math.sin(f*w*4.31+5.1*k)
    p = P0+np.array([math.cos(a), -math.sin(a), 0])*LATERAL*(t-.5)+np.array([math.sin(a), math.cos(a), 0])*AVANCE*(t-.5)+np.array([0, 0, .10*n(.4, .05)-.4*t])
    ass = math.degrees(math.atan((HORIZON-.5)*670/1600*36/FOC)); return p, CAP+.030*n(1.0, .06), ass+.022*n(2.7, .055), .05*n(6.3, .04)
def axes(cap, ass, rou):
    a, p, r = (math.radians(v) for v in (cap, ass, rou))
    F = np.array([math.sin(a)*math.cos(p), math.cos(a)*math.cos(p), math.sin(p)]); R = np.array([math.cos(a), -math.sin(a), 0.0]); U = np.cross(R, F)
    return F, R*math.cos(r)+U*math.sin(r), U*math.cos(r)-R*math.sin(r)
def matrice(f):
    p, cap, ass, rou = camera(f); F, R, U = axes(cap, ass, rou); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R, U, -F, p; return M
C0 = P0.copy()
# ---------------------------------------------------------------- ciel : aube ; soleil levant vers 113° fin décembre, lueur au tiers droit de l'image
CIEL = "syferfontein_0d_clear_puresky"; CIEL_AZ = 124.0                # azimut de la lueur dans l'image d'origine
LEVANT = 117.0; CIEL_ROT = LEVANT-CIEL_AZ                              # degrés, convention « Mapping » de Blender
CIEL_FORCE, CIEL_TEINTE = 1.0, (.80, .95, 1.22)
# ---------------------------------------------------------------- grilles des données préparées : x0, x1, y0, y1, pas (m)
GRILLES = {"pres": (-520, 700, -560, 860, .4), "moyen": (-700, 4300, -2600, 1900, 2.0), "loin": (-3000, 9800, -3900, 6000, 20.0)}
VU_AZ = (CAP-math.degrees(math.atan(18/FOC))-2.5, CAP+math.degrees(math.atan(18/FOC))+2.5)      # azimuts modélisés autour de la position moyenne de la caméra
REMBLAI = [(-420, 380), (-420, 540), (-300, 540), (-262, 400)]         # esplanade gagnée sur la mer : promenade et pelouses
# ---------------------------------------------------------------- mâts (génériques) : x, y, hauteur
MATS = [(1210, -330, 52), (640, 420, 40)]
# ---------------------------------------------------------------- cocotiers du front de mer, par groupes inégaux (2, 1, 3, 1, 2, 1) : x, y, hauteur (m), inclinaison (°), vers où (°)
PALMIERS = [(-374.0, 428.7, 17.2, 7.0, 205), (-367.6, 421.2, 13.8, 12.0, 250), (-335.0, 393.0, 16.2, 6.0, 150), (-242.7, 312.9, 17.6, 8.0, 230), (-244.1, 307.4, 13.6, 13.0, 200), (-239.9, 300.6, 15.8, 4.0, 60), (-215.3, 245.0, 17.8, 9.0, 215), (-175.4, 142.8, 18.0, 8.0, 165), (-167.2, 129.5, 15.0, 12.0, 240), (-121.0, 54.0, 17.4, 6.0, 200)]
# ---------------------------------------------------------------- pirogue : position à l'image 1, cap (degrés, 0 = est, sens trigonométrique), vitesse (m/s), longueur (m)
PIROGUE = ((-622.3, 352.0), -108.0, 4.4, 11.5)
