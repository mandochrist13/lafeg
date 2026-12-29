"""r_feux.py : feux-loin (un feu d'artifice très loin dans la ville, entendu de l'atelier fermé) et fete-loin (la rumeur d'une fête de quartier)"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons/v2")
from base2 import *
from scipy.signal import fftconvolve
CO = DL + "artifice-colares/original.flac"; S_CO = "« Fireworks - 2019 - Colares, Portugal » (radio aporee, aporee_42325_48260)"; A_CO = "Carlos Santos"; P_CO = IA + "aporee_42325_48260"
BOUQUETS = [(f - 1) / 24 for f in (8, 84, 218, 246, 306)]; RETARD = .55      # f21_voeux_commun.py : départ de chaque bouquet ; le son arrive toujours 0,55 s après la lumière
def coup(a, d, bas=32, queue=.5): x = filt(lis(CO, a - .05, a + d), bas, None, 2)[n_(.03):]; return fade(x, .012, min(queue, d * .6))
def murs(x, f=330, f2=1300): return filt(filt(x, None, f, 1), None, f2, 2)      # un mur, une fenêtre fermée et beaucoup d'air : les graves passent, les aigus presque pas
def ville(x, g, sec=1.9, part=.30):
    """les façades renvoient le coup : cinq à sept échos de plus en plus sourds, puis une traîne diffuse"""
    y = np.concatenate([x, np.zeros((n_(3.0), 2))]); z = y.copy(); t = 0.0
    for k in range(int(g.integers(5, 8))): t += g.uniform(.07, .24); pose(z, filt(x, None, 420 / (1 + .35 * k), 1), t, -4.5 - 2.6 * k + g.normal(0, 1), g.uniform(-.5, .5))
    return salle(z, sec, part, 700, .06, int(g.integers(1, 99)))
JO = DL + "artifice-joburg/original.mp3"; S_JO = "« Linden, Randburg, South Africa - New Year 2017 » (radio aporee, aporee_34483_39643)"; A_JO = "Neville Smithers"; P_JO = IA + "aporee_34483_39643"
def reel(a, d=1.25):
    """un coup lointain de la nuit du nouvel an à Johannesburg, avec sa vraie traîne de ville ; le fond (insectes, rumeur) est retiré"""
    q = lambda u, w: filt(filt(lis(JO, u, w), 45, None, 2), None, 2600, 3); x = debruit(q(a - .35, a + d + .1), q(42.0, 43.6), 22, 2048); x = x[n_(.32):n_(.35 + d)]; return fade(x, .012, .45)
def crepite(a, b, v, sec):
    x = filt(lis(CO, a, b), 300, None, 2); x = suit(x, [(0, -14), (.22, 0), ((b - a) * .6, -2), (b - a, -22)]); x = fade(reech(x, v), .08, .4); x = filt(filt(x, None, 1000, 1), None, 2200, 2); return unite(salle(np.concatenate([x, np.zeros((n_(1.5), 2))]), sec, .28, 900, .03, 9))
def feux():
    D = 16.0; n = n_(D); g = np.random.default_rng(31); y = np.zeros((n + n_(5), 2)); B = [round(b + RETARD, 2) for b in BOUQUETS]
    # instant, prise de Johannesburg (s), relecture, prise de Colares (s) qui donne du corps, relecture, niveau, côté (la fenêtre est à gauche)
    C = sorted([(B[0], 31.36, .88, 2.12, .78, -5.5, -.30), (2.35, 29.76, .92, 4.60, .84, -12.0, -.12), (B[1], 74.17, .84, 10.0, .74, -2.0, -.20), (7.80, 118.02, .92, 13.10, .82, -11.0, -.30), (B[2], 8.16, .80, 17.43, .70, 0.0, -.30), (B[3], 116.79, .90, 8.62, .82, -4.5, -.18), (B[4], 103.23, .84, 19.72, .75, -2.5, -.26), (14.55, 82.80, .94, 5.85, .85, -12.5, -.10)])
    def cal(x, m=.03): e = np.abs(x).max(1); i = int(np.argmax(e >= .30 * e.max())); return x[max(0, i - n_(m)):] if i >= n_(m) else np.concatenate([np.zeros((n_(m) - i, 2)), x])
    for t, a, v, c, w, q, p in C:
        r = cal(unite(murs(reech(reel(a), v), 420, 1500))); k = cal(unite(murs(reech(coup(c, 1.1), w)))); m = max(len(r), len(k)); z = np.zeros((m, 2)); z[:len(r)] += r; z[:len(k)] += k * db(-5); L = ville(unite(z), g, 1.8, .22); L[:m] += .35 * unite(z); pose(y, unite(cal(L)), t - .03, q, p)
    pose(y, crepite(55.45, 56.25, .90, 1.2), B[1] + .42, -21, -.15); pose(y, crepite(60.05, 61.25, .90, 1.2), B[3] + .50, -19, -.25)      # deux crépitements étouffés, dans la traîne d'un coup
    y = borne(large(y[:n], .8), 20); y = egal(y, [(25, -14), (45, -2), (80, 1), (250, 0), (600, 0), (1200, -3), (2500, -12), (5000, -40), (12000, -60)]); y = fade(y, .05, 1.0); T = [round(c[0], 2) for c in C]
    ecrit("feux-loin", y, S_JO + " ; " + S_CO, A_JO + " ; " + A_CO, PDM, P_JO + " ; " + P_CO, "huit coups lointains de la nuit du nouvel an à Johannesburg, pris un à un avec leur vraie traîne de ville, fond d'insectes et de rumeur retiré, relus 6 à 20 % plus lentement ; dessous, 5 dB plus bas, huit coups d'un feu de village (Colares) pour le corps ; le tout coupé doucement au-dessus de 330 à 420 Hz (l'air, le mur, la fenêtre fermée), avec quelques renvois de façades faits du coup lui-même et une traîne de réverbération ; deux crépitements étouffés (Colares) ; aucune voix, aucune musique, aucun sifflement. Posé au début du plan, cinq coups tombent 0,55 s après les cinq bouquets de f21_voeux (images 8, 84, 218, 246, 306) ; rien ne tombe entre 5,3 et 7,8 s (la réplique de la voisine)", attaque_=T[0], coups=T, plus_forts=[B[2], B[1], B[4]], bouquets=B, crepitements=[[round(B[1] + .5, 2), round(B[1] + 1.25, 2)], [round(B[3] + .6, 2), round(B[3] + 1.8, 2)]])
SO = DL + "essai-usc-soiree/original.mp3"; S_SO = "« Medium party crowd in large living room » (SSE Library: CROWDS)"; P_SO = IA + "SSE_Library_CROWDS"
def fete():
    """une fête entendue de très loin : deux passages de la même fête, à deux vitesses, superposés (plus aucune phrase ne tient), et par-dessus quelques cris de joie de la rue ; peu de réverbération, sinon la foule devient du vent"""
    D = 16.0; n = n_(D); g = np.random.default_rng(41); loin = lambda x: filt(filt(filt(x, 200, None, 2), None, 1200, 1), None, 2300, 2)
    def bande(a, b, v): x = reech(loin(lis(SO, a, b)), v); x = boucle(x, n, 1.0) if len(x) < n else x[:n]; return nrms(borne(x, 15), 0)
    y = bande(39.0, 58.0, 1.0) + bande(22.0, 40.0, 1.055)[:, ::-1] * db(-4) * (1 + .2 * lisse(n, g, .5))[:, None]
    q = loin(debruit(filt(lis(JO, 66.0, 75.9), 260, None, 2), filt(lis(JO, 42.0, 43.6), 260, None, 2), 12)); q = fade(nrms(borne(q, 12), 0), 1.2, 2.0); pose(y, q, 2.2, -8, -.25)
    y = salle(np.concatenate([y, np.zeros((n_(.5), 2))]), .9, .15, 1400, .03, 7)[:n]; y = egal(y, [(60, -30), (150, -12), (260, -3), (500, 0), (900, 0), (2600, -4), (4000, -20), (6000, -60)]); y = borne(large(y, .9), 15); y = fade(y, 1.2, 1.8)
    ecrit("fete-loin", y, S_SO + " ; " + S_JO, USC + " ; " + A_JO, "CC0 1.0 (USC) ; domaine public, Public Domain Mark 1.0 (Neville Smithers)", P_SO + " ; " + P_JO, "une vraie fête dans une maison, deux passages superposés (l'un relu 5,5 % plus vite : plus aucune phrase ne tient), et entre 2,2 et 12 s les cris de joie d'une rue de Johannesburg la nuit du nouvel an, 8 dB plus bas ; coupé doucement au-dessus de 1200 Hz (la fenêtre fermée), à peine d'air autour ; montée de 1,2 s, sortie de 1,8 s ; 16 s et non 14, parce que le plan fait 15,5 s", attaque_=0.0, cris=[2.2, 12.1])
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
