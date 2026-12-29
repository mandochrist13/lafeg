"""r_clairs.py : feux-clairs (les mêmes cinq bouquets que feux-loin, entendus par la fenêtre ouverte : le claquement et la pluie d'or qui crépite) — la couche que laisse passer un haut-parleur de téléphone"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons/v2")
import base2; base2.MIENS.add("feux-clairs")
from r_feux import *
def clairs():
    D = 16.0; n = n_(D); y = np.zeros((n + n_(5), 2)); B = [round(b + RETARD, 2) for b in BOUQUETS]; g = np.random.default_rng(52)
    # le claquement : les mêmes prises de Johannesburg que dans feux-loin, gardées claires (300 à 2600 Hz) ; niveau et côté de chaque bouquet
    for t, a, v, q, p in zip(B, (31.36, 74.17, 8.16, 116.79, 103.23), (.96, .93, .90, .97, .94), (-5., -2., 0., -4., -2.), (-.30, -.20, -.30, -.18, -.26)):
        r = filt(reech(reel(a), v), 300, None, 1); e = np.abs(r).max(1); i = int(np.argmax(e >= .3 * e.max())); r = r[max(0, i - n_(.02)):]; r = salle(np.concatenate([nrms(borne(r, 14), 0), np.zeros((n_(1.2), 2))]), 1.6, .30, 1500, .05, int(g.integers(1, 99))); pose(y, r, t - .02, q, p)
    # la pluie d'or : deux crépitements du feu de Colares, à cinq vitesses différentes, une demi-seconde après le coup
    for k, (t, q, p) in enumerate(zip(B, (-7., -3., 0., -5., -3.), (-.30, -.15, -.30, -.10, -.26))):
        a, b = ((60.05, 61.25), (55.45, 56.25))[k % 2]; x = filt(lis(CO, a, b), 700, None, 2); x = suit(x, [(0, -16), (.18, 0), ((b - a) * .55, -3), (b - a, -24)]); x = fade(reech(x, (.80, .72, .74, .84, .78)[k]), .06, .5); x = filt(x, None, 5200, 2)
        x = salle(np.concatenate([nrms(borne(x, 16), 0), np.zeros((n_(1.2), 2))]), 1.3, .30, 2600, .03, 9 + k); pose(y, x, t + .38, q - 3, p)
    y = borne(large(y[:n], .8), 18); y = egal(y, [(150, -20), (300, -3), (800, 0), (2500, 0), (4500, -5), (7000, -24), (12000, -50)]); y = fade(y, .03, 1.0)
    ecrit("feux-clairs", y, S_JO + " ; " + S_CO, A_JO + " ; " + A_CO, PDM, P_JO + " ; " + P_CO, "la couche claire de « feux-loin » : les cinq mêmes coups de Johannesburg, gardés entre 300 et 2 600 Hz, et, une demi-seconde après chacun, un crépitement du feu de Colares relu 16 à 28 % plus lentement (700 à 5 200 Hz), avec une courte traîne ; mêmes instants que « feux-loin » : les deux se posent ensemble au début du plan", attaque_=B[0], bouquets=B)
if __name__ == "__main__": clairs()
