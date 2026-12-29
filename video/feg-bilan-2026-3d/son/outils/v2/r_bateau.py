"""r_bateau.py : vague-copeaux (le tapis de copeaux qui se soulève) et quai (le petit bateau accoste)"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons/v2")
import base2
from r_petits import *
from base2 import *
from scipy.ndimage import gaussian_filter1d
P1, P3 = IA + "Red_Library_Foley_Props_1", IA + "Red_Library_Foley_Props_3"; FB, PA, BR = R_["feuilles-brindilles"], R_["paille"], R_["bruissement"]
def nivelle(x, fen=.10, plafond=18): e = np.sqrt(gaussian_filter1d((x ** 2).mean(1), fen * SR)); return x / np.maximum(e, e.max() * db(-plafond))[:, None]
def colle(f, zones, bas, v=1.0, fen=.10):
    """plusieurs passages d'une prise mis bout à bout, à niveau égal"""
    m = [nivelle(reech(filt(lis(f, a, b), bas, None, 2), v), fen) for a, b in zones]; c = n_(.12); y = m[0]
    for q in m[1:]: w = np.linspace(0, 1, c)[:, None]; y = np.concatenate([y[:-c], y[-c:] * np.sqrt(1 - w) + q[:c] * np.sqrt(w), q[c:]])
    return y
def ouvre(x, fc, pas=.02, larg=1.6):
    """filtre passe-bande dont le centre fc(t) suit la vague : plus elle est haute, plus les copeaux sont clairs"""
    n = len(x); N = 1024; h = N // 4; w = np.sqrt(np.hanning(N + 1)[:N]); f = np.fft.rfftfreq(N, 1 / SR); y = np.zeros((n + 2 * N, 2)); X = np.pad(x, ((N, N), (0, 0)))
    for i in range(0, n + N, h): c = fc(max(0, min(n / SR, (i - N / 2) / SR))); g = 1 / np.sqrt(1 + (np.log2(np.maximum(f, 20) / c) / larg) ** 4); y[i:i + N] += np.fft.irfft(np.fft.rfft(X[i:i + N] * w[:, None], axis=0) * g[:, None], N, axis=0) * w[:, None] / 2
    return y[N:N + n]
def panor(x, p): p = np.clip(p, -1, 1)[:, None]; m = x.mean(1, keepdims=True); s = (x - m) * .6; a = (p[:, 0] + 1) * np.pi / 4; return np.stack([m[:, 0] * np.cos(a), m[:, 0] * np.sin(a)], 1) * 2 ** .5 + s
SOM = 1.85                                                                # sommet de la vague dans le fichier
def vague():
    D = 4.0; n = n_(D); t = np.arange(n) / SR; g = np.random.default_rng(21)
    monte = np.clip(t / SOM, 0, 1); desc = np.clip((t - SOM) / (3.75 - SOM), 0, 1); h = np.where(t < SOM, np.sin(np.pi / 2 * monte) ** 2.2, np.cos(np.pi / 2 * desc) ** 1.7)                        # hauteur de la vague : elle monte, passe, retombe
    p = np.interp(t, [0, .5, SOM, 3.3, 4], [-.62, -.52, 0, .55, .62])
    a = colle(PA, ((7.6, 9.6), (11.8, 13.95)), 500, 1.12); a = boucle(a, n, .3); a = nrms(a, 0)                                               # froissement dense et sec
    b = colle(FB, ((5.62, 7.08), (9.56, 10.58), (14.5, 15.88)), 350, 1.18); b = boucle(b, n, .3); b = nrms(b, 0)                              # copeaux qui plient
    c = lis(BR, 3.0, 3.0 + D * .92 + .1); c = reech(nivelle(filt(c, 180, None, 2), .2), .92); c = nrms(c[:n] if len(c) >= n else boucle(c, n, .3), 0)      # le corps du tapis, plus grave
    y = a * db(-5) + b * db(-3) + c * db(-8) * (h ** .6)[:, None]
    y = ouvre(nrms(y, 0), lambda s: 750 + 2050 * float(np.interp(s, t[::480], h[::480]))); y = nrms(y, 0) * (.012 + .988 * h ** 1.15)[:, None] * (1 + .16 * lisse(n, g, 6))[:, None]
    # des copeaux un à un : quelques-uns quand elle se lève, beaucoup quand elle passe, puis les derniers qui roulent
    K = [unite(fade(reech(filt(lis(FB, q, q + d), 600, None, 2), v), .001, .025)) for q, d in ((14.468, .04), (16.002, .035), (12.44, .045), (13.985, .05), (16.735, .03), (9.235, .06), (5.66, .06)) for v in (1.0, 1.3, 1.65)]
    z = np.zeros((n + n_(.2), 2)); q = .12
    while q < 3.85:
        dens = float(np.interp(q, [0, .7, 1.6, 2.1, 3.0, 3.85], [3, 9, 24, 26, 10, 2.5])); q += g.exponential(1 / dens)
        if q < 3.9: pose(z, K[g.integers(len(K))], q, -4 - g.gamma(1.5, 4.2) + 6 * np.log10(.12 + float(np.interp(q, t[::480], h[::480]))), float(np.clip(np.interp(q, t[::480], p[::480]) + g.normal(0, .18), -.8, .8)))
    y = panor(y, p) + z[:n] * db(7); y = borne(y, 19); y = egal(y, [(80, -30), (200, -10), (450, -1), (1000, 0), (3000, 0), (7000, -1), (12000, -5), (17000, -12)])
    ecrit("vague-copeaux", fade(y, .06, .18), "« Crush Leaves and Twigs », « Straw or Brush Rattles and Crackles », « General Rustling »", USC, CC0, P3 + " ; " + P2 + " ; " + P1, "trois froissements secs (feuilles et brindilles, paille, bruissement) mis à niveau égal et mêlés, qui montent, passent de gauche à droite et retombent ; plus clairs au sommet (0,75 à 2,8 kHz) ; dessus, des copeaux un à un, les derniers roulent jusqu'à 3,8 s", attaque_=SOM, sommet=SOM, retombe=[2.3, 3.8])
def quai():
    """toc doux du bois sur le bois, une petite cale qui suit, puis la charnière de laiton qui tremble : quatre contacts de plus en plus faibles"""
    y = np.zeros((n_(1.0), 2)); t = .012
    doux = lambda x, hz: unite(filt(x, None, hz, 1))
    pose(y, doux(creuse(4.21, .16, 1.05, .10), 2600), t, 0, .04); pose(y, doux(unite(fade(cale(reech(filt(lis(R_["cuillere-bol"], 7.93, 8.06), 160, None, 2), 1.12), .002, .3), .001, .05)), 2400), t + .001, -4, -.05); pose(y, doux(baguette(46.03, .08, 1.0, queue=.05), 3200), t + .002, -12)
    pose(y, doux(baguette(46.56, .05, 1.35, queue=.03), 4500), t + .098, -20, .10); pose(y, unite(fade(pris("balaye", 3.60, 3.78, RY, 500, 14, 1.25), .02, .06)), t + .02, -30, .08)
    for k, (d, g, v, p) in enumerate(((.048, -11, 1.00, .12), (.145, -14, 1.03, .16), (.243, -18, .985, .10), (.338, -23, 1.02, .14))):
        q = .16 if k < 2 else .12
        pose(y, bref(MP, 10.68, 10.98, 1800, 2.05 * v, q), t + d, g, p); pose(y, bref(MP, 9.59, 9.90, 1500, 2.35 * v, q), t + d + .0015, g - 4, p - .1); pose(y, bref(CM, 6.49, 6.76, 1500, 1.45 * v, .10), t + d + .004, g - 7, p)
    y = egal(y, [(70, -16), (140, -3), (300, 0), (900, 0), (2500, 0), (5000, 1), (9000, 0), (14000, -4)])
    ecrit("quai", fade(cale(y, .010, .30)[:n_(.80)], .002, .22), "« Wood Foley - Hollow Flat Surface », « Wooden Spoon and Bowl », « Wood Sticks - Foley », « Scrape or Sweep Wood Surface » ; " + S_MP + " ; " + S_CM, USC + " ; qubodup", CC0, " ; ".join((P4, P1, P2, P_MP, P_ME)), "un choc de bois creux et une cuillère de bois sur un bol, adoucis (coupés au-dessus de 2,5 kHz) : toc doux ; une petite cale qui suit à 98 ms ; puis la charnière : quatre touches d'une plaque de métal mince et d'un déclic, remontées de 6 à 15 demi-tons, à 48, 145, 243 et 338 ms (les battements de la charnière à l'image), de 11 à 23 dB sous le toc", laiton=[.058, .155, .253, .348])
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
