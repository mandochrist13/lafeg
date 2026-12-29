"""r_papier.py : feuille-glisse-1 à 3, feuille-aligne, toc-1, toc-2 (les formulaires et les figurines de bois tourné)"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons/v2")
from base2 import *
PL = A48 + "papier-pliage/704523_11070759-hq.mp3"; S_PL = "« paper folding and unfolding » (Freesound 704523)"; A_PL = "lawrencefish"; P_PL = "https://freesound.org/people/lawrencefish/sounds/704523/"
PI = A48 + "papier-pile/182889_1362440-hq.mp3"; S_PI = "« Paper Shuffle and Stack » (Freesound 182889)"; A_PI = "moose13088"; P_PI = "https://freesound.org/people/moose13088/sounds/182889/"
BC, CB = R_["baguettes-courtes"], R_["cuillere-bol"]; P1 = IA + "Red_Library_Foley_Props_1"; S_BC, S_CB = "« Wooden Sticks »", "« Wooden Spoon and Bowl »"; S_BG, S_CR = "« Scrape or Sweep Wood Surface »", "« Wood Foley - Hollow Flat Surface »"
BOIS = -13
def geste(D, monte, tenue, fin, creux=0.0):
    """vitesse d'une feuille poussée : départ franc, allure, arrêt net sans claquer"""
    t = np.arange(n_(D)) / SR; a = np.clip(t / monte, 0, 1); a = .5 - .5 * np.cos(np.pi * a); d = np.clip((D - fin - t) / max(1e-3, D - fin - tenue), 0, 1); d = np.where(t < tenue, 1, d ** 1.25); return a * d
def glisse(nom, papier, v, bois, vb, D, monte, tenue, fin, seed, poseg, eq, clair):
    g = np.random.default_rng(seed); n = n_(D); x = filt(lis(PL, papier[0], papier[1]), 180, None, 2); x = sans_tics(x, 180, .30, 1.6); x = reech(x, v) if v != 1 else x
    e = np.sqrt(gaussian_filter1d((x ** 2).mean(1), .035 * SR)); x = x / np.maximum(e, e.max() * db(-16))[:, None]; x = x[n_(.03):]                      # la matière seule, le geste est refait dessous
    x = boucle(x, n, .12) if len(x) < n else x[:n]; w = geste(D, monte, tenue, fin); x = nrms(x, 0)
    haut = nrms(filt(x, clair, None, 1), 0); bas_ = nrms(filt(x, None, clair, 1), 0); p = (bas_ * (w ** 1.0)[:, None] + haut * db(-4) * (w ** 1.7)[:, None])               # plus la feuille va vite, plus elle est claire
    b = sans_tics(pris("balaye", bois[0], bois[1], RY, 200, 14, vb), 150, .35, 1.25); b = nivelle_(b); b = boucle(b, n, .1) if len(b) < n else b[:n]; b = nrms(filt(b, 220, 1500, 2), 0) * (w ** .9)[:, None]
    y = p + b * db(BOIS); y = y * (1 + .10 * lisse(n, g, 18))[:, None]; y = np.concatenate([np.zeros((n_(.010), 2)), y, np.zeros((n_(.05), 2))])
    if poseg: q = unite(fade(cale(filt(lis(PI, 22.52, 22.62), 220, 3500, 2), .002, .3), .001, .05)); pose(y, q * np.abs(y).max(), .010 + D - fin - .02, poseg)
    y = egal(y, eq); y = borne(large(y, .6), 14.5); return fade(y[:n_(D + .01)], .002, .03)
def nivelle_(x): e = np.sqrt(gaussian_filter1d((x ** 2).mean(1), .05 * SR)); return x / np.maximum(e, e.max() * db(-14))[:, None]
from scipy.ndimage import gaussian_filter1d
CLAIR = [(100, -30), (300, -14), (700, -4), (1500, 0), (4000, 2), (9000, 1), (14000, -3)]; MOYEN = [(100, -30), (300, -10), (700, -2), (1500, 1), (4000, 1), (9000, -2), (14000, -7)]; CHAUD = [(100, -26), (300, -7), (700, 0), (1500, 1), (4000, 0), (9000, -4), (14000, -9)]
def feuilles():
    src = S_PL + ", " + S_BG; au = A_PL + " ; " + USC; pg = P_PL + " ; " + P2; L = "une feuille qu'on fait glisser à plat (%s s), débarrassée de ses petits craquements, le geste refait (départ franc, arrêt net), plus claire quand elle va plus vite ; dessous, un bois frotté, très sourd, 13 dB plus bas : l'établi"
    y = glisse("1", (48.20, 48.55), 1.0, (1.0, 2.2), 1.3, .59, .05, .20, .03, 1, None, MOYEN, 2600); ecrit("feuille-glisse-1", y, src, au, CC0, pg, L % "48,20 à 48,55" + " ; la plus courte et la plus vive", attaque_=.010, arret=.56)
    y = glisse("2", (49.05, 49.50), .92, (3.0, 4.4), 1.15, .74, .10, .32, .04, 2, None, CHAUD, 2300); ecrit("feuille-glisse-2", y, src, au, CC0, pg, L % "49,05 à 49,50" + " ; relue 8 % plus lentement : plus lente, plus grave", attaque_=.010, arret=.70)
    y = glisse("3", (69.40, 70.20), 1.0, (4.9, 6.4), 1.45, .88, .15, .46, .05, 3, -17, CLAIR, 3000); ecrit("feuille-glisse-3", y, src + ", " + S_PI, au + " ; " + A_PI, CC0, pg + " ; " + P_PI, L % "69,40 à 70,20" + " ; la plus longue : elle prend son élan, puis touche les autres d'un tout petit bord à la fin", attaque_=.010, arret=.84)
def aligne():
    """trois feuilles tapées d'un coup sec : trois tranches de papier ensemble (3 et 7 ms d'écart), l'établi dessous, un souffle de papier qui se tasse"""
    y = np.zeros((n_(.6), 2)); t = .012
    def tape(a, v, bas=180, d=.14, q=.08): return unite(fade(cale(reech(filt(lis(PI, a - .03, a + d), bas, None, 2), v), .002, .3), .001, q))
    pose(y, tape(5.116, 1.0, 180, .20, .10), t, 0, .05); pose(y, tape(36.814, 1.0), t + .003, -9, -.12); pose(y, tape(43.94, .95), t + .007, -14, .12); pose(y, creuse(4.21, .10, 1.30, .06), t + .001, -22)
    s = nivelle_(filt(lis(PL, 48.20, 48.52), 500, None, 2)); s = unite(suit(s[:n_(.26)], [(0, -60), (.03, 0), (.10, -8), (.25, -40)])); pose(y, s, t + .012, -21); pose(y, tape(0.440, 1.1, 400, .08, .05), t + .098, -20, -.05)
    y = egal(y, [(90, -14), (180, -4), (400, 0), (1500, 1), (4000, 1), (9000, -1), (14000, -5)]); y = borne(y, 20); ecrit("feuille-aligne", fade(cale(y, .010, .30)[:n_(.40)], .001, .12), S_PI + ", " + S_PL + ", " + S_CR + "", A_PI + " ; " + A_PL + " ; " + USC, CC0, P_PI + " ; " + P_PL + " ; " + P4, "trois tranches de papier tapées sur une table (5,12, 36,81 et 43,94 s), posées à 0, 3 et 7 ms : un seul coup sec ; un rien de bois creux dessous (l'établi) ; les feuilles se tassent aussitôt après, 20 dB plus bas")
def toc(nom, a, v, corps, vc, seed, fait):
    """deux petites figurines de bois tourné, pleines, qui se touchent : un seul contact, clair et court ; le papier et l'établi les amortissent"""
    y = np.zeros((n_(.45), 2)); t = .012
    c = lambda f, s, r, bas, d=.075, q=.045: unite(fade(cale(reech(filt(lis(f, s - .03, s + d), bas, None, 2), r), .002, .35), .0008, q))
    pose(y, c(BC, a, v, 500), t, 0, .06); pose(y, c(CB, corps, vc, 350, .08, .04), t, -4, -.06); pose(y, creuse(1.455, .07, 1.45, .04), t + .0005, -14)
    y = egal(y, [(150, -16), (350, -5), (800, 0), (2500, 1), (6000, 0), (12000, -3)]); ecrit(nom, fade(cale(y, .010, .35)[:n_(.30)], .001, .10), S_BC + ", " + S_CB + ", " + S_CR, USC, CC0, P1 + " ; " + P4, fait)
def tocs():
    toc("toc-1", 1.789, 1.50, 6.024, 2.05, 1, "deux baguettes de bois dur (1,79 s) et une cuillère de bois sur un bol (6,02 s), relues 1,50 et 2,05 fois plus vite pour la taille des figurines ; un rien de bois creux (l'établi) 14 dB plus bas ; un seul contact")
    toc("toc-2", 1.789, 1.335, 10.382, 1.80, 2, "la même paire de baguettes et un autre coup de cuillère (10,38 s), relus 1,335 et 1,80 fois plus vite : deux demi-tons au-dessous de « toc-1 »")
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
