"""Plan 3 « Mika Transports » : mesures, vitesse, relief de la piste, soleil et instants, partagés par la scène (n3.py), la finition (n3_fini.py) et le mixage du son.
Repère du camion : x vers la droite, y vers l'avant, z vers le haut, origine au sol sous l'essieu arrière. Repère du monde : le camion avance vers +Y."""
import math
import numpy as np
LAST, FPS = 138, 24
# ---------------------------------------------------------------- soleil de l'aube, presque dans l'axe, un peu à droite de la piste
SUN_AZ, SUN_EL = 17.0, 6.2
SUN = (math.sin(math.radians(SUN_AZ))*math.cos(math.radians(SUN_EL)), math.cos(math.radians(SUN_AZ))*math.cos(math.radians(SUN_EL)), math.sin(math.radians(SUN_EL)))
# ---------------------------------------------------------------- mesures du camion (m)
R_ROUE = .525; EMPAT = 4.83                                            # pneu 10.00-20, empattement
X_EXT, X_INT = 1.065, .745                                             # plans milieux des pneus jumelés
PLATEAU, LARG = 1.25, 1.225                                            # dessus du plancher, demi-largeur
RID = (1.25, 1.858)                                                    # bas et haut de la ridelle
SECT = ((-1.45, .50), (.58, 3.70))                                     # deux panneaux de ridelle : MIKA | TRANSPORTS
# ---------------------------------------------------------------- avance : départ arrêté (la roue prend la place du cercle immobile qui finit n2), premier tour sur « débute », accélération sous 1,5 m/s²
DEPART, PASSAGE, YFIN = 4.0, 41., 26.16                                 # image du démarrage, passage de vitesse, position à la dernière image (la vue finale en dépend)
def _acc(f):
    """accélération (m/s²) : l'embrayage prend en douceur, le camion tire, l'élan retombe un instant au changement de vitesse."""
    f = np.asarray(f, float); m = np.clip((f-DEPART)/6, 0, 1); return 1.47*m*m*(3-2*m)*(1-.80*np.exp(-((f-PASSAGE)/3.2)**2))
_T = np.arange(-400, LAST+60, .25); _V = np.concatenate([[0], np.cumsum((_acc(_T[1:])+_acc(_T[:-1]))*.5*.25/FPS)])
def vitesse(f):
    """m/s à l'image f (fractionnaire ou négative : le camion est à l'arrêt avant DEPART)."""
    return np.interp(f, _T, _V)
_Y = np.concatenate([[0], np.cumsum((_V[1:]+_V[:-1])*.5*.25/FPS)]); _Y += YFIN-np.interp(LAST, _T, _Y)
def avance(f): return np.interp(f, _T, _Y)                             # position Y de l'essieu arrière (m)
def image_a(y): return np.interp(y, _Y, _T)                            # image à laquelle l'essieu arrière passe en y
# ---------------------------------------------------------------- relief : piste de latérite, ornières, tôle ondulée, talus
def vnoise(x, y, f, seed):
    x, y = np.asarray(x, float)*f, np.asarray(y, float)*f
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-xi, y-yi; u, v = u*u*(3-2*u), v*v*(3-2*v)
    h = lambda a, b: (np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453) % 1.0
    return (h(xi, yi)*(1-u)+h(xi+1, yi)*u)*(1-v)+(h(xi, yi+1)*(1-u)+h(xi+1, yi+1)*u)*v
def fbm(x, y, f, seed, o=4): return sum(vnoise(x, y, f*2**k, seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def lis(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def axe(y):
    """abscisse de l'axe de la piste : droite sous le camion, puis elle tourne doucement vers la lumière."""
    y = np.asarray(y, float); return np.where(y > 42, .00088*(y-42)**2, 0)*1.0+.25*np.sin(y*.045)*lis(y, 36, 60)
EAU_Z = -.112                                                          # niveau de l'eau dans les flaques
FLAQUES = [(-2.25, 2.3, .62, .95), (-2.75, 6.6, .55, 1.5), (-2.1, 11.5, .5, 1.1), (-2.6, 17.5, .7, 1.7), (2.5, 23.5, .55, 1.4), (-.95, 37.6, .36, 1.5), (.98, 42.5, .40, 2.1), (.02, 47.5, .55, 1.3), (-.98, 53., .44, 2.6), (.90, 60., .46, 3.0), (-.4, 69., .95, 2.4), (1.1, 79., .8, 3.6), (-1.0, 90., .8, 4.0)]
def flaque(q, x, y):
    """0..1 : creux des flaques (ellipses au bord irrégulier) ; q = distance à l'axe."""
    w = np.zeros(np.broadcast(q, y).shape); d = .55*(fbm(x, y, 1.7, 31, 3)-.5)
    for fx, fy, ax, ay in FLAQUES:
        r = np.hypot((q-fx)/ax, (y-fy)/ay); w = np.maximum(w, lis(1.42-r+d, 0, 1.05))
    return w
def sol(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); q = x-axis_(y); a = np.abs(q)
    bombe = .05*(1-(np.clip(a, 0, 3.4)/3.4)**2)
    orn = -.085*np.exp(-(np.abs(a-.92)/.40)**4)*(.75+.5*vnoise(x, y, .22, 3))                      # ornières au pas du camion
    bourre = .035*np.exp(-((a-1.52)/.16)**2)*(.4+1.2*vnoise(x, y, .9, 5))+.03*np.exp(-(q/.30)**2)*(.3+1.4*vnoise(x, y, .8, 6))
    tole = .013*np.sin(y*2*math.pi/.66+1.5*np.sin(q*.9)+2.2*vnoise(x, y, .25, 7))*lis(vnoise(x, y, .10, 8), .38, .62)*np.exp(-(a/2.6)**6)
    nid = -.11*lis(vnoise(x, y, .27, 9), .72, .92)*np.exp(-(a/2.9)**4)
    grain = .045*(fbm(x, y, 1.1, 11, 4)-.5)+.018*(fbm(x, y, 5.5, 15, 3)-.5)
    piste = bombe+orn+bourre+tole+nid; w = flaque(q, x, y); piste = piste*(1-w)-.150*w
    g, d = lis(-q, 3.1, 4.6), lis(q, 3.7, 5.3)                                                     # fossé puis talus à gauche ; à droite le terrain descend
    fosse = -.22*np.exp(-((q+4.0)/.55)**2)-.12*np.exp(-((q-4.7)/.6)**2)
    talus = g*(.75*lis(-q, 4.2, 7.5)+np.clip(-q-6, 0, 90)*.13+1.2*(fbm(x, y, .11, 21, 4)-.5))
    vallon = d*(.16-1.6*lis(q, 7.5, 16)-24*lis(q, 10, 62)+1.1*(fbm(x, y, .13, 25, 4)-.5)+15*lis(q, 60, 190)*(fbm(x, y, .011, 27, 3)-.35))
    return piste*(1-g)*(1-d)+fosse+talus+vallon+grain
def axis_(y): return axe(y)
def appui(x, y, demi=.13):
    """hauteur du sol sous un pneu : le pneu, souple, s'appuie sur la moyenne haute des points de contact."""
    d = np.linspace(-demi, demi, 5); return float(np.mean([sol(x+dx, y+dy) for dx in (-.09, 0, .09) for dy in d])+.006)
# ---------------------------------------------------------------- instants utiles au mixage (images du plan)
SONS = {"moteur": 1, "depart": 5, "vitesse": 41, "ridelle": 57, "futs": 76, "bouteilles": 108}
def rayon(q):
    """hauteur (m au-dessus de la piste) du rayon de soleil qui frôle le bas du flanc droit, à la distance q de l'axe : tout ce qui dépasse met le camion à l'ombre."""
    return .35+np.maximum(np.asarray(q, float)-1.23, 0)/math.sin(math.radians(SUN_AZ))*math.tan(math.radians(SUN_EL))
# ---------------------------------------------------------------- caméra : (image, position, point visé) dans le repère du camion ; mise au point ; diaphragme
FOCALE = 27
CLES = [(1, (3.28, 0., .545), (1.06, 0., .513)), (34, (3.18, .14, .64), (1.06, .14, .60)), (55, (4.30, -1.02, 1.62), (1.22, .82, 1.46)), (80, (4.12, -.98, 2.06), (1.22, .95, 1.62)), (98, (2.62, .66, 2.50), (.62, 2.42, 1.94)), (111, (2.05, 1.42, 2.47), (.70, 3.76, 2.115)), (123, (1.97, 1.72, 2.38), (1.363, 4.35, 2.19)), (135, (1.94, 1.92, 2.30), (2.077, 4.617, 2.200))]
FOY = [(1, 2.20), (36, 2.12), (55, 3.45), (80, 3.45), (98, 2.30), (111, 1.75), (123, 1.80), (135, 3.4)]; OUV = [(1, 3.6), (58, 4.8), (97, 4.0), (138, 4.5)]
