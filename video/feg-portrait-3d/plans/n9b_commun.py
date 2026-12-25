"""n9b_commun.py : mesures et calendrier du plan n9b (« 258 »), lus par n9b_pages.py (feuilles), n9b_textures.py (impression), n9b.py (Blender), n9b_fini.py (finition) et le mixage du son.
Repère du livre : origine à la gorge (là où commence la dernière page), x vers la droite, y vers le haut de la page (vers la salle), z perpendiculaire au plateau du pupitre. Mètres, images (24 i/s, plan numéroté à partir de 1)."""
import math, random
LAST, FPS = 77, 24
NB = 258                                                              # nombre de feuilles : une par recommandation
W, H, EP = .240, .160, 1.15e-4                                        # page (format à l'italienne), épaisseur d'une feuille de 100 g/m²
DOS = NB * EP                                                         # largeur du dos : 29,7 mm
K0 = 155                                                              # première feuille mobile (les précédentes sont posées avant l image 1) ; en dessous, la pile de gauche ne bouge pas
IMG = lambda s: s * FPS + 1                                           # seconde du plan → image
F_POSE = 23.6                                                         # la page 258 touche le plateau : 0,94 s, à la fin du mot « huit »
F_DERNIER = 11.8                                                      # la feuille 257 part ; 258 se découvre
F_LAMPE = (46.0, 67.0)                                                # la lampe chauffe sur « 2026 » (1,93 → 2,75 s)
TENUE = 34                                                            # à partir de cette image, plus rien ne bouge que l'appareil


PAQUETS = [(6, .52, 1.75), (10, .70, 1.80), (12, .74, 1.80), (13, .72, 1.75), (14, .72, 1.70), (13, .66, 1.65), (15, .70, 1.65), (14, .66, 1.6), (16, .72, 1.6), (15, .66, 1.6), (17, .7, 1.6), (17, .7, 1.6), (20, .7, 1.6)]
SEULES = [1.55, 1.28, 1.08, .92]                                      # intervalles entre les dernières feuilles : 253, 254, 255, 256, 257 partent une à une
def lachers():
    """image à laquelle chaque feuille quitte la pile de droite {numéro: image}. Le souffle les prend par paquets (nombre, durée du départ, trou avant le paquet suivant) : dans chaque trou, le grand numéro de la feuille de tête se lit un instant (211, 224, 236, 246), puis une à une jusqu'à la 257."""
    al = random.Random(9); T, f, k = {NB - 1: F_DERNIER}, F_DERNIER, NB - 1
    for x in SEULES: k -= 1; f -= x; T[k] = f
    f -= 1.55
    for n, duree, trou in PAQUETS:
        x = [al.uniform(.35, 1.) * (2.2 if i in (0, n - 2) else 1.) for i in range(n - 1)]; x = [v * duree / sum(x) for v in x]
        for i in range(n):
            k -= 1
            if k < K0: return T
            T[k] = f; f -= x[i] if i < n - 1 else trou
    return T


def smooth(t): t = max(0., min(1., t)); return t * t * t * (t * (6 * t - 15) + 10)


def _decal():
    """petit décalage de chaque feuille dans la pile (m), par cahiers : la tranche n'est jamais tout à fait plane"""
    a, D, c, n = random.Random(41), {}, 0., 0
    for k in range(NB + 2):
        if n <= 0: c, n = a.gauss(0, 1.0e-4), a.randint(4, 17)
        D[k] = c + a.gauss(0, 4.5e-5); n -= 1
    D[NB] = -1.0e-4; return D
DECAL = _decal()


def vue(f):
    """caméra dans le repère du pupitre : (position, point visé, roulis en degrés, avancement 0..1). Déjà en marche à la coupe, elle avance de 8 cm et se pose."""
    t = (f - 1) / (LAST - 1); e = min(1., (smooth(.16 + .84 * t) - smooth(.16)) / (1 - smooth(.16))); L = lambda a, b: a + (b - a) * e
    d, az, el, c = L(.925, .845), math.radians(L(10.5, 8.)), math.radians(L(43.5, 44.)), (L(.062, .078), L(.019, .020), 0.)
    return (c[0] + d * math.sin(az) * math.cos(el), c[1] - d * math.cos(az) * math.cos(el), d * math.sin(el)), c, L(-3.6, -3.), e
