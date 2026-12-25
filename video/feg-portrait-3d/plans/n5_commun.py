"""Plan n5 « Lambaréné » : ce que partagent la préparation (n5_prep.py), la scène (n5.py), la finition (n5_fini.py) et le mixage. Numpy seulement.
Repère local en mètres : origine à la pointe amont de l'île (la fourche), x vers l'est, y vers le nord, z au-dessus de la mer. Le fleuve est à 21 m."""
import math, os
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); LIB = os.path.join(RACINE, "lib"); DON = os.path.join(LIB, "n5_donnees")
LAST = 122; EAU = 21.0
# ---------------------------------------------------------------- instants (images du plan ; image = seconde x 24 + 1), lus aussi par le mixage
F_LAMBARENE = 41.6                                                      # 1,69 s : la brume se déchire
F_DECOUVRE = 72.8                                                       # 2,99 s : tout est visible
F_CRETE, F_PAYSAGE = 72, 26                                              # couche des cimes : images 1 à 72 ; paysage : à partir de l'image 26 (caché par la brume avant)
# ---------------------------------------------------------------- repère
LON0, LAT0 = 10.2316, -.6859
KX, KY = 111319.5*math.cos(math.radians(LAT0)), 110574.0
def xy(lon, lat): return (np.asarray(lon, float)-LON0)*KX, (np.asarray(lat, float)-LAT0)*KY
# ---------------------------------------------------------------- soleil : fin d'après-midi de la petite saison sèche (fin décembre), ouest-sud-ouest
SAZ, SEL = 246.0, 12.9
def vers(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), math.sin(e)])
SUN = vers(SAZ, SEL)
# ---------------------------------------------------------------- caméra : hélicoptère, cap au sud-ouest
FOC = 30.0
FIN = np.array([1575.0, 1130.0, 345.0]); CAP = 235.5; COURSE = 300.0; VIT = .58                  # position finale, cap, distance parcourue, part de la vitesse moyenne gardée à la fin
AV = np.array([math.sin(math.radians(CAP)), math.cos(math.radians(CAP)), 0.0]); DR = np.array([AV[1], -AV[0], 0.0])           # vers l'avant, vers la droite
def pas(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def avance(f):
    """distance parcourue (m) à l'image f : vite au-dessus des cimes, puis de plus en plus posé"""
    t = (f-1)/(LAST-1); return COURSE*(VIT*t+(1-VIT)*(1-(1-t)**2) if t <= 1 else 1+VIT*(t-1))
def camera(f):
    """→ position (3), cap (degrés, 0 = nord, + vers l'est), assiette (degrés), roulis (degrés)"""
    t = (f-1)/(LAST-1); n = lambda k, w: math.sin(f*w+k)+.5*math.sin(f*w*2.17+2.3*k)+.25*math.sin(f*w*4.31+5.1*k)
    s = avance(f); p = FIN-AV*(COURSE-s)+np.array([0, 0, 6.0*(1-t)**2-2.0+.25*n(.4, .06)])
    b = pas(f, 20, 88); return p, CAP+2.2*(1-pas(f, 1, 100))+.05*n(1.0, .07), (1.0-.045*(f-1))*(1-b)-10.2*b+.045*n(2.7, .062), -1.3*(1-pas(f, 6, 96))+.08*n(6.3, .05)
def axes(cap, ass, rou):
    a, p, r = (math.radians(v) for v in (cap, ass, rou))
    F = np.array([math.sin(a)*math.cos(p), math.cos(a)*math.cos(p), math.sin(p)]); R = np.array([math.cos(a), -math.sin(a), 0.0]); U = np.cross(R, F)
    return F, R*math.cos(r)+U*math.sin(r), U*math.cos(r)-R*math.sin(r)
def matrice(f):
    p, cap, ass, rou = camera(f); F, R, U = axes(cap, ass, rou); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R, U, -F, p; return M
def cam(f): return {"matrix": matrice(f).tolist(), "fx": FOC/36, "shift": [0, 0]}
DEBUT = FIN-AV*COURSE
# ---------------------------------------------------------------- ciel
CIEL = "table_mountain_1_puresky"; CIEL_ROT = 106.6                      # le soleil de la photo (12,9° de haut) est amené à l'azimut SAZ
# ---------------------------------------------------------------- grilles des données : x0, x1, y0, y1, pas (m)
GRILLES = {"ville": (-4200, 2800, -4400, 3000, 2.0), "fleuve": (-4200, 5400, -4600, 6600, 5.0), "loin": (-21000, 6000, -19000, 9000, 14.0)}
# ---------------------------------------------------------------- ponts (carte) : deux bouts, x y
PONTS = [((-474, -1152), (-149, -1426)), ((-1398, 390), (-1333, -88))]

# ---------------------------------------------------------------- bateaux : genre, position à l'image 73, cap (degrés), vitesse (m/s) ; dessinés à la finition
BATEAUX = [("pirogue", (815.0, 672.0), 226.0, 5.0), ("pirogue", (420.0, 590.0), 72.0, 3.8), ("pirogue", (60.0, 330.0), 262.0, 4.2), ("bac", (-190.0, 430.0), 188.0, 2.4)]
def bateaux(f):
    """→ genre, x, y, cap (radians), vitesse"""
    return [(g, x+math.sin(math.radians(c))*v*(f-73)/24, y+math.cos(math.radians(c))*v*(f-73)/24, math.radians(c), v) for g, (x, y), c, v in BATEAUX]
# ---------------------------------------------------------------- vol d'aigrettes au-dessus du fleuve, 230 m devant l'appareil (dessiné à la finition)
VOL = dict(depart=60, dist=262.0, droite=-66.0, bas=-86.0, cap=330.0, v=16.5, n=13)
def aigrettes(f):
    """→ positions (n, 3), cap (radians), battements (n) : angle des ailes ; vide avant le départ"""
    V = VOL
    if f < V["depart"]: return None
    r = np.random.default_rng(12); n = V["n"]; c = math.radians(V["cap"]); av, dr = np.array([math.sin(c), math.cos(c), 0]), np.array([math.cos(c), -math.sin(c), 0]); p0 = FIN+AV*V["dist"]+DR*V["droite"]+np.array([0, 0, V["bas"]]); i = np.arange(n); sg = np.where(i % 3 == 0, 1, -1); k = (i+1)//2
    of = -av*(k*2.5+r.normal(0, .5, n))[:, None]+dr*(sg*k*2.1+r.normal(0, .6, n))[:, None]+np.array([0, 0, 1.0])*r.normal(0, .5, n)[:, None]; t = (f-90)/24; w = r.uniform(2.3, 2.9, n); ph = r.uniform(0, 6.28, n); flot = np.sin(t*w[:, None]*1.1+ph[:, None]+np.array([0, 2.0, 4.0]))*np.array([.35, .35, .18])
    return p0+av*V["v"]*t+of+flot, c, .12+.62*np.sin(2*math.pi*w*t+ph)
