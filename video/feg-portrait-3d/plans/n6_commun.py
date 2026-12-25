"""Plan n6 « Une seule bannière », partie commune à n6.py (Blender), n6_fini.py (finition) et au mixage du son : mesures, instants, chutes, caméra.
Mètres et images (24 i/s). Repère : pierre dans le plan y = 0, x vers la droite, z vers le haut, caméra du côté y < 0 ; z = 0 : dessus de la butée, où se pose la première plaque."""
import math
LAST = 153; IPS = 24
sec = lambda f: (f-1)/IPS                                             # image du plan → seconde du plan
img = lambda t: t*IPS+1
# ---------------------------------------------------------------- les neuf plaques, de bas en haut : nom, instant du choc (seconde du plan)
PLAQUES = [("MBA", 1.596), ("LA RUCHE ASSURANCES", 1.915), ("SMITH SERVICES", 2.234), ("GME", 2.553), ("LSA", 2.872), ("TRANS'FORM", 3.191), ("SOLEO", 3.511), ("MIKA SERVICES", 3.830), ("HOLDING ACK", 4.468)]
IMPACTS = [t for _, t in PLAQUES]; N = len(PLAQUES)
LOGO = {"TRANS'FORM": "transform", "SOLEO": "soleo", "MIKA SERVICES": "mika-services", "HOLDING ACK": "holding-ack"}
# ---------------------------------------------------------------- mesures
LARG, HAUT, EPAIS, PAS = .600, .0460, .010, .0463                     # plaque : largeur, hauteur, épaisseur ; pas d'empilement
T_LARG, T_HAUT, T_EPAIS = .672, .146, .013                            # la bannière : plus large que les rails, qu'elle recouvre
DOS = -.0045                                                          # dos des plaques dans la gorge
FACE = DOS-EPAIS                                                      # face des plaques
LEVRE = FACE-.0032                                                    # devant des rails
T_DOS = LEVRE-.0010; T_FACE = T_DOS-T_EPAIS                           # bannière : devant les rails
Z = [k*PAS for k in range(8)]+[8*PAS+.0002]                           # bas de chaque plaque une fois posée
HAUT_TOTAL = Z[8]+T_HAUT
# ---------------------------------------------------------------- rails, pattes, butée, pierre
RAIL_INT, RAIL_EXT = .2905, .3075                                     # bord intérieur de la lèvre, flanc extérieur
PATTES = (.060, .318, .640, 1.00); PATTE_X = .3265                    # altitude et écartement des pattes vissées
BUTEE = (.322, .028, .030)                                            # demi-largeur, hauteur, saillie
COIN = .620                                                           # fin du mur à droite : ensuite, la porte vitrée
JOINT = .0022; RANGS = [(-.815, -.395), (-.395, .025), (.025, .445), (.445, .865), (.865, 1.285)]
COUPES = [(-2.0, -.95, .10, COIN), (-1.48, -.43, COIN), (-1.98, -.98, .09, COIN), (-1.52, -.50, COIN), (-2.0, -.95, .10, COIN)]
PANNEAUX = [(a, b, z0, z1) for (z0, z1), c in zip(RANGS, COUPES) for a, b in zip(c, c[1:])]
PIERRE = (-1.10, .63, -.42, .90)                                      # zone peinte (x0, x1, z0, z1)
COULURES = []                                                         # rails d'inox : aucune coulure de rouille sur la pierre
HUMIDE = (.01, .42)                                                   # la pierre fonce vers le trottoir : début, étendue
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def smooth(t): t = clamp(t); return t*t*t*(t*(6*t-15)+10)
def lerp(a, b, t): return a+(b-a)*t
def keys(K, f):
    """valeur lissée entre des repères (image, nombre) : Hermite à pentes monotones, sans dépassement."""
    if f <= K[0][0]: return K[0][1]
    if f >= K[-1][0]: return K[-1][1]
    i = next(k for k in range(len(K)-1) if K[k][0] <= f <= K[k+1][0]); s = [(K[k+1][1]-K[k][1])/(K[k+1][0]-K[k][0]) for k in range(len(K)-1)]
    def m(j):
        if j in (0, len(K)-1) or s[j-1]*s[j] <= 0: return 0.
        a, b = K[j][0]-K[j-1][0], K[j+1][0]-K[j][0]; return 3*(a+b)/((2*b+a)/s[j-1]+(b+2*a)/s[j])
    h = K[i+1][0]-K[i][0]; t = (f-K[i][0])/h
    return K[i][1]*(2*t**3-3*t*t+1)+m(i)*h*(t**3-2*t*t+t)+K[i+1][1]*(3*t*t-2*t**3)+m(i+1)*h*(t**3-t*t)
# ---------------------------------------------------------------- chutes : la plaque est retenue, lâchée, tombe avec un peu de frottement, frappe, rebondit de 3 mm, se tait
TAU, ACC = .262, 6.0                                                  # durée de la chute (s), accélération (m/s², la graisse des rails en mange un tiers)
H0 = .5*ACC*TAU*TAU                                                   # hauteur de chute : 20,6 cm
GLISSE = {0: (.12, .050, 7.0), 8: (3.70, .120, 5.8)}                  # la première et la dernière glissent d'abord lentement, retenues : (début, vitesse, accélération du lâcher)
H_LACHER = {0: .2211, 8: .200}
def _duree(k):
    _, v, a = GLISSE[k]; h = H_LACHER[k]; return (-v+math.sqrt(v*v+2*a*h))/a
def _file(t):
    """les plaques en attente descendent ensemble, posées sur la première, puis retenues à H0 au-dessus de leur place."""
    t0, v, _ = GLISSE[0]; r = IMPACTS[0]-_duree(0); return max(H0, H_LACHER[0]+v*(r-max(t, t0)))
def chute(k, t):
    """hauteur (m) de la plaque k au-dessus de sa place, avant le choc."""
    s = IMPACTS[k]-t
    if s <= 0: return 0.
    if k in GLISSE:
        t0, v, a = GLISSE[k]; d = _duree(k)
        if s >= d: return H_LACHER[k]+v*min(s-d, IMPACTS[k]-d-t0)     # glissement lent
        u = d-s; return H_LACHER[k]-v*u-.5*a*u*u
    if s >= TAU: return _file(t)
    u = TAU-s; return H0-.5*ACC*u*u
def vitesse(k):
    if k in GLISSE: _, v, a = GLISSE[k]; return v+a*_duree(k)
    return ACC*TAU
REBOND, AMORTI, PERIODE = .0034, .060, .078
def jeu(j, t):
    """ouverture (m) entre la plaque j et ce qui la porte : rebond de son propre choc, puis tressaillements à chaque choc venu d'au-dessus."""
    g = 0.
    for k in range(j, N):
        s = t-IMPACTS[k]-.0035*(k-j)
        if s <= 0: continue
        n = k-j; a = (REBOND if k < 8 else .0042) if n == 0 else (.00085 if k < 8 else .0016)*.72**(n-1); p = PERIODE*(1-.09*min(n, 5)); g += a*math.exp(-s/AMORTI)*abs(math.sin(math.pi*s/p))
    return g
def bas(k, t):
    """altitude du bas de la plaque k à l'instant t."""
    return Z[k]+chute(k, t)+sum(jeu(j, t) for j in range(k+1) if t > IMPACTS[j] and (j == k or t > IMPACTS[k]))
def _h(i, j): x = math.sin(i*127.1+j*311.7+17.3)*43758.5453; return x-math.floor(x)      # hasard fixe 0..1
TRAVERS = 3                                                          # GME : la plaque posée un peu de travers
def h2(i, j): return 2*_h(i, j)-1
def pose(k, t):
    """→ (dx, dy, z du bas, bascule autour de x, tour autour de z, roulis dans le plan) de la plaque k à l'instant t (m, radians)."""
    z = bas(k, t); g = k == 8; mm = .001; dg = math.pi/180
    dx, dy = h2(k, 1)*.35*mm, h2(k, 2)*.30*mm; tx, tz, ry = h2(k, 3)*.16*dg, h2(k, 4)*.05*dg, h2(k, 5)*.035*dg      # chacune posée avec son petit défaut
    if k == TRAVERS: tx, ry, dx = .55*dg, .050*dg, .9*mm                # celle-là est un peu de travers
    if g: tx, tz, ry, dx, dy = .05*dg, -.02*dg, .012*dg, 0., 0.
    s = IMPACTS[k]-t
    if s > 0:                                                         # en l'air : elle ballotte dans son millimètre de jeu
        u = clamp(s/.10); w = 1. if not g else .6; ry += w*u*(.17*dg*h2(k, 6)+.05*dg*math.sin(23*s+k)); tx += w*u*(.30*dg*math.sin(31*s+2*k)+.18*dg*h2(k, 7)); dy += w*u*.35*mm*math.sin(27*s+k*1.7)
    for j in range(k, N):                                             # chocs : elle vibre, d'autant moins qu'elle est loin du choc
        s = t-IMPACTS[j]-.0035*(j-k)
        if s <= 0: continue
        n = j-k; a = (1. if n == 0 else .42*.70**(n-1))*(1. if j < 8 else 1.7); e = math.exp(-s/.075)
        tx += a*.42*dg*e*math.sin(2*math.pi*9.3*s+h2(k, 8+j)); ry += a*.060*dg*e*math.sin(2*math.pi*7.7*s+3*h2(k, 20+j)); dy += a*.22*mm*e*math.sin(2*math.pi*8.4*s+2*h2(k, 40+j)); tz += a*.030*dg*e*math.sin(2*math.pi*6.9*s+3*h2(k, 60+j))
    return dx, dy, z, tx, tz, ry
# ---------------------------------------------------------------- vent dans le palmier (0..1 et phase), éclat de soleil qui court sur le laiton
ECLAT = (4.44, 5.20)                                                  # début et fin du passage, de gauche à droite (il sort du laiton avant d'entrer dans la vitre)
def vent(t): return .55+.25*math.sin(.9*t+.4)+.20*math.sin(2.1*t+1.1)+.55*math.exp(-((t-4.75)/.55)**2)
# ---------------------------------------------------------------- caméra
LENS, FSTOP, CY = 60., 2.8, FACE
K_LARG = [(1, 1.10), (14, 1.035), (30, .87), (41, .81), (80, .80), (92, .885), (100, 1.03), (108, 1.25), (115, 1.405), (122, 1.472), (132, 1.492), (153, 1.482)]      # largeur du cadre au niveau des plaques (m)
K_LACET = [(1, -21.), (20, -19.5), (41, -15.5), (82, -12.0), (100, -10.2), (118, -8.2), (153, -7.4)]     # l'œil est à gauche, du côté du soleil
K_SITE = [(1, 5.0), (41, 3.0), (82, 2.6), (118, 2.2), (153, 2.0)]     # légèrement sous l'horizon du regard
K_X = [(1, -.045), (41, -.005), (82, .0), (100, .025), (119, .058), (153, .062)]
def _suivi(f):
    """altitude visée : au pas de la pile, puis retour au centre du tableau."""
    return keys([(1, .108), (20, .100), (34, .080), (39.3, .066), (47, .084), (54.6, .124), (62.3, .170), (69.9, .216), (77.6, .262), (85.3, .308), (92.9, .346), (100, .371), (104, .366), (108.2, .334), (113, .288), (119, .255), (127, .2440), (153, .2430)], f)
def choc_camera(t):
    """le sol transmet le choc : petite secousse verticale (m) et de roulis (rad)."""
    z = r = 0.
    for k, tk in enumerate(IMPACTS):
        s = t-tk-.01
        if s > 0: a = .00042 if k < 8 else .0024; e = math.exp(-s/(.055 if k < 8 else .085)); z -= a*e*math.sin(2*math.pi*9.0*s); r += a*.16*e*math.sin(2*math.pi*6.5*s+k)
    return z, r
def camera(f):
    """→ position, point visé, largeur du cadre."""
    w = keys(K_LARG, f); d = w*LENS/36; la, si = math.radians(keys(K_LACET, f)), math.radians(keys(K_SITE, f)); dz, r = choc_camera(sec(f)); T = (keys(K_X, f), CY, _suivi(f)+dz)
    return (T[0]+d*math.sin(la)*math.cos(si), T[1]-d*math.cos(la)*math.cos(si), T[2]-d*math.sin(si)), T, w, r
if __name__ == "__main__":                                            # contrôle : python3 plans/n6_commun.py
    print("chute %.1f cm en %.3f s, choc à %.2f m/s ; bannière : choc à %.2f m/s ; hauteur totale %.1f cm" % (100*H0, TAU, vitesse(1), vitesse(8), 100*HAUT_TOTAL))
    for f in list(range(1, 154, 8))+[107, 108, 109]:
        p, T, w, r = camera(f); h = w/2.388; print("%3d %.2fs cadre %.3f x %.3f z %.3f → %.3f" % (f, sec(f), w, h, T[2]-h/2, T[2]+h/2), "bas des plaques :", " ".join("%.0f" % (1000*(bas(k, sec(f)))) for k in range(9)))
