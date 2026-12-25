"""n2_commun.py : mesures de la montre (mm) et lois du temps du plan n2, lues par la scène, les textures, la finition et le mixage du son.
Seconde du plan t = (image - 1) / 24. Aucune dépendance : importable partout."""
import math
IPS, DERNIERE = 24, 113
sec = lambda f: (f-1)/IPS
img = lambda t: t*IPS+1

# ---------------------------------------------------------------- mesures (mm), repère de la montre : x vers III, y vers XII, z hors du cadran
RC = 25.5                       # rayon visible du cadran
FY = -13.4                      # centre de la fenêtre de l'année (sous le centre, à la place du VI)
RI, RO = 6.95, 8.3              # bague perlée : rayons intérieur et extérieur
PAS, RT = 3.2, 6.5              # largeur d'un tambour, rayon d'un tambour
FENTE = (6.42, 2.22, .5)        # demi-largeur, demi-hauteur, rayon des coins de la fente
HC = 3.4                        # hauteur d'un chiffre

# ---------------------------------------------------------------- instants (secondes du plan)
BATTEMENTS = [.0, .2, .4, .6, .8, 1.0, 1.2]     # tic-tac : 18 000 alternances à l'heure, 5 par seconde ; le dernier est l'arrêt
ARRET, RETOUR, CLIC = 1.2, 1.36, 3.85          # la trotteuse s'arrête ; les aiguilles repartent à l'envers ; 1959 s'encliquette, tout s'arrête
ANNEES = [(1.44, 2026), (1.62, 2025), (1.77, 2024), (1.90, 2023), (2.02, 2021.4), (2.20, 2016), (2.40, 2006.5), (2.60, 1995), (2.80, 1983.2),
          (2.98, 1973), (3.10, 1967.2), (3.21, 1963), (3.35, 1962), (3.50, 1961), (3.67, 1960), (CLIC, 1959)]


def _pchip(P):
    """interpolation cubique monotone (Fritsch-Carlson), sans dépassement"""
    X, Y = [p[0] for p in P], [float(p[1]) for p in P]; n = len(P); h = [X[i+1]-X[i] for i in range(n-1)]; d = [(Y[i+1]-Y[i])/h[i] for i in range(n-1)]; m = [0.0]*n
    for i in range(1, n-1):
        if d[i-1]*d[i] > 0: a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
    m[0], m[-1] = d[0]*.6, d[-1]
    def g(x, der=False):
        if x <= X[0]: return 0.0 if der else Y[0]
        if x >= X[-1]: return 0.0 if der else Y[-1]
        i = max(k for k in range(n-1) if X[k] <= x); t = (x-X[i])/h[i]
        if der: return ((6*t*t-6*t)*Y[i]+(3*t*t-4*t+1)*h[i]*m[i]+(6*t-6*t*t)*Y[i+1]+(3*t*t-2*t)*h[i]*m[i+1])/h[i]
        return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*Y[i+1]+(t**3-t*t)*h[i]*m[i+1]
    return g


_an = _pchip(ANNEES)
def lisse(x, a=0.0, b=1.0): x = min(1.0, max(0.0, (x-a)/(b-a))); return x*x*(3-2*x)
def lisse5(x, a=0.0, b=1.0): x = min(1.0, max(0.0, (x-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)


def annee(t):
    """année affichée, continue : 1962,5 = à mi-chemin entre 1963 et 1962. Lente : chaque tambour s'arrête dans son cran puis saute ; rapide : il file."""
    y = _an(t); v = abs(_an(t, True)); k = 1-lisse(v, 9, 24); n = math.ceil(y-1e-9); p = n-y; q = n-lisse(p, .34, 1.0); y = y+(q-y)*k
    if t > CLIC: s = t-CLIC; y -= .075*math.exp(-s/.050)*math.sin(s*2*math.pi/.125)          # petit rebond du cliquet
    return y


def tambours(y):
    """positions des quatre tambours (milliers, centaines, dizaines, unités), en chiffres : retenue mécanique, un tambour n'avance que pendant que le précédent passe entre 9 et 0"""
    u = y % 10; q = math.floor(y/10+1e-9); c = max(0.0, u-9); d = (q+c) % 10; q2 = math.floor(q/10+1e-9); c2 = max(0.0, d-9) if c > 0 else 0.0; s = (q2+c2) % 10; q3 = math.floor(q2/10+1e-9); c3 = max(0.0, s-9) if c2 > 0 else 0.0
    return (q3+c3) % 10, s, d, u


# ---------------------------------------------------------------- aiguilles : 10 h 09 au départ, 1 h 50 à l'arrivée, soit 8 h 19 en arrière ; la grande tourne exactement 12 fois plus vite que la petite, la trotteuse 60 fois plus vite que la grande
H0 = 10*60+9.0; DUREE = 8*60+19.0; S0 = 20.0           # minutes au départ ; minutes remontées ; seconde affichée à l'image 1
_vit = lambda x: lisse5(x, 0, .42)*(1-lisse5(x, .55, 1.0))
_N = 2000; _cum = [0.0]
for _i in range(_N): _cum.append(_cum[-1]+_vit((_i+.5)/_N))
def chemin(t):
    """0 → 1 entre RETOUR et CLIC : départ lourd, plateau, freinage"""
    x = min(1.0, max(0.0, (t-RETOUR)/(CLIC-RETOUR)))*_N; i = min(_N-1, int(x)); return (_cum[i]+(_cum[i+1]-_cum[i])*(x-i))/_cum[-1]
def aiguilles(t):
    """angles (radians, sens horaire depuis XII) de la petite, de la grande et de la trotteuse"""
    if t < RETOUR:
        n = sum(1 for b in BATTEMENTS[1:] if t >= b); last = BATTEMENTS[n]; s = S0+.2*n-.2*math.exp(-(t-last)/.012)*(n > 0)+.045*math.exp(-(t-last)/.022)*math.sin((t-last)*2*math.pi/.05)*(n > 0); m = H0
    else: s = None; m = H0-DUREE*chemin(t)
    if s is None: s = S0+1.2-60*DUREE*chemin(t)
    return math.radians(m*.5), math.radians(m*6), math.radians(s*6)


# ---------------------------------------------------------------- la lumière : « heure » en jours, qui recule. u = partie fractionnaire : 0 lever, JOUR coucher, puis la nuit
JOUR = .64; NUITS = 3
U0, U1 = .30, .060              # heure au départ (matinée), à l'arrivée (juste après une aube : soleil bas et doré)
_VL = [(1.36, 0.0), (1.62, .10), (1.90, .42), (2.20, 1.05), (2.52, 1.86), (2.85, 2.55), (3.15, 2.96), (3.45, 3.17), (3.85, 3.24), (4.71, 3.245)]
_li = _pchip(_VL)
def heure(t): return U0+NUITS-(_li(t) if t < 4.71 else _VL[-1][1])*(NUITS+U0-U1)/_VL[-1][1]
