"""n9b_commun.py : mesures et calendrier du plan n9b (« 258 »), lus par n9b_pages.py (feuilles), n9b_textures.py (impression), n9b.py (Blender), n9b_fini.py (finition) et le mixage du son.
Repère du livre : origine à la gorge (là où commence la dernière page), x vers la droite, y vers le haut de la page (vers la salle), z perpendiculaire au plateau du pupitre. Mètres, images (24 i/s, plan numéroté à partir de 1)."""
import math, random
LAST, FPS = 77, 24
NB = 258                                                              # nombre de feuilles : une par recommandation
W, H, EP = .240, .160, 1.15e-4                                        # page (format à l'italienne), épaisseur d'une feuille de 100 g/m²
DOS = NB * EP                                                         # largeur du dos : 29,7 mm
K0 = 86                                                               # première feuille mobile ; en dessous, la pile de gauche ne bouge pas
IMG = lambda s: s * FPS + 1                                           # seconde du plan → image
F_POSE = 21.4                                                         # la page 258 touche le plateau : 0,85 s
F_DERNIER = 9.6                                                       # la feuille 257 part ; 258 se découvre
F_LAMPE = (40.0, 62.0)                                                # la lampe chauffe sur « 2026 » (1,70 → 2,78 s)
TENUE = 32                                                            # à partir de cette image, plus rien ne bouge que l'appareil


def lachers():
    """image à laquelle chaque feuille quitte la pile de droite {numéro: image} : dernier départ à F_DERNIER, puis, en remontant le temps, des intervalles de plus en plus courts (de 1 feuille en 1,5 image à 8 ou 9 feuilles par image)."""
    T, f, k = {}, F_DERNIER, NB - 1; al = random.Random(3); g = 1.
    d = [1.5, 1.2, .95, .75, .58, .45, .35, .28, .23, .19, .165, .15, .14, .13]
    while k >= K0:
        T[k] = f; i = NB - 1 - k; g = .72 * g + .28 * math.exp(al.gauss(0, 1.15)); x = d[i] if i < len(d) else .108 * g; f -= x; k -= 1      # par bouffées : jamais deux intervalles égaux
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
