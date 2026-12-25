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
ARRET, RETOUR, CLIC = 1.2, 1.36, 3.765          # la trotteuse s'arrête ; les aiguilles repartent à l'envers ; 1959 s'encliquette, tout s'arrête
T_REPART = (4.15, 4.483)                      # 1959 est là, le temps repart : la trotteuse refait deux pas en avant (visibles aux images 101 et 109)
RAYON = (3.80, 4.40)                           # un rayon de soleil doux glisse sur l'année, de gauche à droite, et reste
ANNEES = [(1.44, 2026), (1.62, 2025), (1.77, 2024), (1.90, 2023), (2.02, 2021.4), (2.20, 2016), (2.39, 2006.5), (2.58, 1995), (2.76, 1983.2),
          (2.92, 1973), (3.04, 1967.2), (3.15, 1963), (3.28, 1962), (3.42, 1961), (3.585, 1960), (CLIC, 1959)]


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
M0 = 10*60+9.0; S0 = 20.0; FIN = 60+49+21.9/60           # minutes au départ (hors secondes) ; seconde affichée à l'image 1 ; heure d'arrivée, en minutes (trotteuse à 21,9 s : entre IIII et V, à droite de la fenêtre)
_vit = lambda x: lisse5(x, 0, .42)*(1-lisse5(x, .55, 1.0))
_N = 2000; _cum = [0.0]
for _i in range(_N): _cum.append(_cum[-1]+_vit((_i+.5)/_N))
def chemin(t):
    """0 → 1 entre RETOUR et CLIC : départ lourd, plateau, freinage"""
    x = min(1.0, max(0.0, (t-RETOUR)/(CLIC-RETOUR)))*_N; i = min(_N-1, int(x)); return (_cum[i]+(_cum[i+1]-_cum[i])*(x-i))/_cum[-1]
def _pas(q): return 0.0 if q < 0 else .2-.2*math.exp(-q/.012)+.045*math.exp(-q/.022)*math.sin(q*2*math.pi/.05)      # un battement : saut sec d'un cinquième de seconde, minuscule rebond
def aiguilles(t):
    """angles (radians, sens horaire depuis XII) de la petite, de la grande et de la trotteuse ; une seule variable, l'heure en secondes, donc rapports exacts 1 : 12 : 720"""
    if t < RETOUR: n = sum(1 for b in BATTEMENTS[1:] if t >= b); q = t-BATTEMENTS[n]; s = S0+.2*n-(.2*math.exp(-q/.012)-.045*math.exp(-q/.022)*math.sin(q*2*math.pi/.05))*(n > 0)
    else: a = M0*60+S0+1.2; s = a+(FIN*60-a)*chemin(t)-M0*60+sum(_pas(t-r) for r in T_REPART)
    m = M0+s/60; return math.radians(m*.5), math.radians(m*6), math.radians(m*360)


# ---------------------------------------------------------------- la lumière : l'heure, comptée en jours, recule. u = partie fractionnaire : 0 lever, JOUR coucher, puis la nuit jusqu'à 1
JOUR, NUITS = .62, 3
U0, U1 = .475, .555             # heure au départ (après-midi, comme la fin de p3) ; à l'arrivée (juste avant un coucher : soleil bas et doré)
_VL = [(1.36, 0.0), (1.60, .07), (1.90, .40), (2.20, 1.02), (2.52, 1.80), (2.85, 2.50), (3.10, 2.92), (3.36, 3.14), (3.62, 3.235), (3.83, 3.25)]
_li = _pchip(_VL)
def heure(t): return U0+NUITS-_li(t)*(NUITS+U0-U1)/_VL[-1][1]
def ciel_brut(t):
    """les heures telles que les compte l'horloge, sans adoucissement ; état de la lumière à l'instant t : azimut du soleil (degrés, négatif = à gauche de la caméra), hauteur, force du soleil, jour (0 à 1), chaleur (0 blanc, 1 orange)"""
    u = heure(t) % 1.0; x = u/JOUR; b = lambda a: math.sin(math.pi*min(1.0, max(0.0, a)))
    az = 62-124*min(1.15, x) if x < 1.4 else 62-124*(u-1)/JOUR; so = lisse(x, .0, .10)*(1-lisse(x, .92, 1.0)); j = lisse(x, -.02, .20)*(1-lisse(x, .84, 1.06)) if x < 1.3 else 0.0
    return {"u": u, "x": x, "az": az, "el": 15+27*b(x), "soleil": so, "jour": j, "chaud": 1-b(x)**.7 if x <= 1 else 1.0}
# Le défilé des jours berce au lieu de clignoter. DEFILE vaut 0 jusqu'à l'image 43, 1 des images 49 à 82, 0 à partir de l'image 88 : hors de là, la lumière est exactement celle de ciel_brut.
FONDU = 3.2                     # demi-durée (images) de la moyenne qui étale levers et couchers
CRETE = .42                     # force du soleil au plus fort des jours qui filent (1 hors du défilé)
def defile(t): f = img(t); return lisse(f, 43, 49)*(1-lisse(f, 82, 88))
def ciel(t):
    """lumière du plan : ciel_brut, dont le défilé étale les levers et les couchers et abaisse les pointes. « lune » (0 à 1) : part de la nuit claire. « cen » et « file » : place et parcours pendant la pose de l'ombre de la fenêtre (m) ;
    dans le défilé, elle glisse sur un seul vantail, sans que le montant ni le bord de la fenêtre ne coupent le soleil d'une image à l'autre"""
    p, c = defile(t), ciel_brut(t); av, ap = ciel_brut(t-.5/IPS)["az"], ciel_brut(t+.5/IPS)["az"]; d = (ap-av if abs(ap-av) < 40 else 0)*.5; c["lune"], c["cen"], c["file"] = p, -.0046*c["az"], -.0046*d
    if p > 0:
        n, s, w = 12, dict.fromkeys(("soleil", "jour", "chaud"), 0.0), 0.0
        for i in range(-n+1, n):
            q = math.cos(math.pi*i/(2*n))**2; b = ciel_brut(t+i/n*FONDU*p/IPS); w += q
            for k in s: s[k] += q*b[k]
        c.update({k: v/w for k, v in s.items()}); c["soleil"] *= 1+(CRETE-1)*p
        cote = -.155 if img(t) < 51 else .155; c["cen"] += (cote-.0016*c["az"]-c["cen"])*p; c["file"] += (-.0016*d-c["file"])*p
    return c
def ciel_b(t):
    """état de la lumière à l'instant t : azimut de l'astre (degrés, négatif = à gauche de la caméra : il passe toujours de gauche à droite, donc la tache de lumière va de droite à gauche), hauteur, force du soleil,
    force de la lune, jour (0 à 1), chaleur (0 blanc, 1 orange), course (0 à 1) de l'astre dans sa journée ou sa nuit à rebours"""
    u = heure(t) % 1.0; b = lambda a: math.sin(math.pi*min(1.0, max(0.0, a)))
    if u <= JOUR: x = u/JOUR; r = {"soleil": lisse(x, .0, .10)*(1-lisse(x, .92, 1.0)), "lune": 0.0, "jour": b(x)**.7, "el": 15+27*b(x), "chaud": 1-b(x)**.7}
    else: x = (u-JOUR)/(1-JOUR); r = {"soleil": 0.0, "lune": b(x)**.8, "jour": 0.0, "el": 30+15*b(x), "chaud": 1.0}
    return {"u": u, "nuit": u > JOUR, "x": x, "az": 62-124*x, "course": 1-x, **r}
