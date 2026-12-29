"""r_jouet.py : le petit camion de bois. Un seul moteur (roule_) fait le bois nu, la sciure, le freinage et l'arrêt, avec les cotes du jouet (plans/jouet_camion.py : roue de 14 mm de rayon, essieux à 112 mm) et la vitesse de l'image (plans/f12d_route_commun.py : 5,6 mm par image, 24 images par seconde)."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons/v2")
from base2 import *
RAYON, V0, EMP = .0140, .0056 * 24, .112                                   # m, m/s, m
TOUR = 2 * np.pi * RAYON / V0                                              # durée d'un tour de roue : 0,655 s
S_WB = "« Wooden Wagon, Wooden Surface »"; S_BG = "« Drag Wood Box on Wood Floor »"; S_BA = "« Wood Sticks - Foley »"; S_FB = "« Crush Leaves and Twigs »"; S_PA = "« Straw or Brush Rattles and Crackles »"; S_BC = "« Wood Foley - Hollow Flat Surface »"; S_MB = "« Rhythmic Wooden Machine Clicks and Slides »"
PW, PM = IA + "Red_Library_Wagons", IA + "Red_Library_Machines_2"; P3 = IA + "Red_Library_Foley_Props_3"
TAPS = [(0.945, .03), (11.81, .03), (12.02, .03), (17.10, .05), (21.46, .025), (46.56, .03), (48.15, .04), (34.48, .04), (66.82, .05), (49.31, .04), (23.27, .02)]
def tap(k, v, bas=300, queue=.02):
    a, d = TAPS[k % len(TAPS)]; x = pris("baguettes", a - .004, a + d, RB, bas, 14, 1.0); x = cale(reech(x, v), .001, .3); return unite(fade(x, .0006, queue))[: n_(.05)]
def lit_boucle(f, a, b, r, n, dec=0.0, xf=.35):
    """un passage relu r fois plus vite, prolongé sur lui-même jusqu'à n échantillons, pris `dec` secondes plus loin"""
    x = reech(lis(f, a, b), r); return boucle(x, n + n_(dec), xf)[n_(dec):]
def deux(f, a, b, r, n, larg=.35):
    """vraie largeur : le milieu vient d'un moment de la prise, le côté d'un autre"""
    L = (b - a) / r; m = lit_boucle(f, a, b, r, n).mean(1); s = lit_boucle(f, a, b, r, n, L * .43).mean(1); return np.stack([m + larg * s, m - larg * s], 1)
BORNE = 1.22
def grele(n, g, dens, sig, v=(1.5, 2.6), bas=500, spread=.25, taps=range(11), gains=None):
    """une grêle de touches minuscules de vrai petit bois : dens(t) par seconde ; c'est le grain du bois sous les roues"""
    y = np.zeros((n + n_(.1), 2)); K = [tap(k, g.uniform(*v), bas) for k in taps for _ in range(3)]; t = 0.0; D = n / SR
    while t < D:
        d = max(1., dens(t)); t += g.exponential(1 / d)
        if t >= D: break
        x = K[g.integers(len(K))]; q = np.exp(np.clip(g.normal(0, sig), -2.2 * sig, BORNE * sig)) * (1 if gains is None else gains(t)); p = g.uniform(-spread, spread); i = n_(t); m = min(len(x), len(y) - i); y[i:i + m] += x[:m] * q * np.array([1 - max(p, 0), 1 + min(p, 0)])
    return y[:n]
def phases(D, vit):
    """phase de roue (tours) au fil du temps, pour une vitesse relative vit(t)"""
    t = np.arange(n_(D)) / SR; return np.cumsum(vit(t)) / SR / TOUR
def essieu(n, ph, g, niv=1.0, clair=6500, motif=((.08, 0, 5, 1.55), (.58, -5, 0, 1.75), (.31, -3, 2, 1.35), (.80, -9, 7, 1.9)), vit=None):
    """le très petit cliquetis des deux essieux : quatre touches par tour, toujours aux mêmes angles, jamais tout à fait pareilles ; renvoie le son et les instants de la touche la plus nette"""
    y = np.zeros((n + n_(.1), 2)); T0 = []
    for (a, q, k, v), p in zip(motif, (.12, -.12, .05, -.05)):
        x = filt(tap(k, v, 700, .015), None, clair, 2); j = 0
        while True:
            c = np.searchsorted(ph, j + a + g.normal(0, .008))
            if c >= n: break
            j += 1; pose(y, x, c / SR, 20 * np.log10(niv) + q + g.normal(0, 1.4) + (0 if vit is None else 14 * np.log10(max(vit(c / SR), .05))), p)
            if q == 0: T0.append(round(c / SR + .001, 3))
    return y[:n], T0
def bois_nu(D, g, vit=lambda t: np.ones_like(np.asarray(t, float)), gr=1.0, cl=1.0, fr=1.0, r=2.75):
    """le camion sur l'établi nu : corps du roulement (vraies roues de bois sur du bois, ramenées à la taille du jouet), grain, frottement, essieux"""
    n = n_(D); t = np.arange(n) / SR; v = vit(t); ph = phases(D, vit)
    a = deux(R_["wagon-bois-bois"], .35, 18.8, r, n); a = egal(filt(a, 170, None, 3), [(150, -14), (250, -3), (450, 1), (800, 2), (1500, 0), (3000, -2), (6000, -4), (12000, -9)])
    mod = 1 + .22 * np.sin(2 * np.pi * (ph + .1)) + .12 * np.sin(2 * np.pi * (2 * ph + .35)) + .07 * np.sin(2 * np.pi * (3 * ph + .7)) + .10 * lisse(n, g, 5); a = nrms(a, 0) * mod[:, None]
    b = grele(n, g, lambda x: 105 * gr * max(.12, float(vit(np.array([x]))[0])), .75, gains=lambda x: 1.); b = egal(nrms(b, 0), [(300, -6), (700, 0), (2500, 0), (6000, -4), (12000, -10)]) * (1 + .30 * np.sin(2 * np.pi * (ph + .55)) + .12 * lisse(n, g, 7))[:, None]
    f = deux(U["boite-glisse"], 13.2, 21.6, 1.9, n, .5); f = nrms(filt(f, 1500, 9000, 2), 0) * (1 + .18 * np.sin(2 * np.pi * (2 * ph + .2)))[:, None]
    c, T = essieu(n, ph, g, vit=vit)
    y = a * db(-3) + b * db(-3.5) * gr + f * db(-17) * fr; y = nrms(y, -24); y = y * (v ** 1.1)[:, None] if np.ptp(v) else y
    return y, c * db(-17.5) * cl, T
from scipy.signal import fftconvolve
from scipy.ndimage import gaussian_filter1d
def nivelle(x, fen=.12, plafond=20):
    """égalise lentement le niveau d'un passage (un geste devient une matière continue)"""
    e = np.sqrt(gaussian_filter1d((x ** 2).mean(1), fen * SR)); return x / np.maximum(e, e.max() * db(-plafond))[:, None]
def table(x, ir): return np.stack([fftconvolve(x[:, c], ir.mean(1))[:len(x)] for c in (0, 1)], 1)
def bol(): return unite(fade(cale(reech(filt(lis(R_["cuillere-bol"], 6.0, 6.06), 250, None, 2), 1.3), .001, .3), .0005, .02))
DOS = dict(corps=-5, bol=-5, creux=-10, grain=-20, gros=-13, frot=-30, mou=-3.0, fmou=1000, fin=-12.5, paille=-19, casse=3, hautf=7000, dcasse=6.0, essm=-3, hgros=5494)
def roulement(D, g, vit=None, ph0=0.0, sciure=None, ess=11.0, mod=.38, dos=None):
    """le camion qui roule. vit(t) : vitesse relative ; sciure(t) : 0 = bois nu, 1 = dans la sciure ; ph0 : phase de roue au départ (tours). Renvoie le son (moyen 0 dB au régime de croisière) et les instants de la touche d'essieu la plus nette"""
    K_ = dict(DOS, **(dos or {})); un = lambda t: np.ones_like(np.asarray(t, float)); vit = vit or un; sciure = sciure or (lambda t: 0 * np.asarray(t, float)); n = n_(D); t = np.arange(n) / SR; v = np.clip(vit(t), 0, 1); s = np.clip(sciure(t), 0, 1); ph = phases(D, vit) + ph0
    w = lambda k, a: np.sin(2 * np.pi * (k * ph + a)); ro = (1 + mod * (w(1, .1) + .4 * w(2, .35) + .22 * w(3, .7)) + .16 * lisse(n, g, 4))[:, None]
    a0 = deux(R_["wagon-bois-bois"], .35, 18.8, 2.75, n + n_(.2), .25)[:n]; a = nrms(filt(a0, 170, None, 3), 0); bl = egal(a, [(200, -10), (400, -4), (800, 0), (2000, 6), (6000, 10), (12000, 8)])
    d1 = lambda x: 60 * max(.1, float(vit(np.array([x]))[0])); gr = nrms(grele(n, g, d1, .9, v=(1.2, 2.2)), 0); go = nrms(filt(grele(n, g, lambda x: .47 * d1(x), 1.0, v=(1.0, 1.8)), None, K_["hgros"], 2), 0); fr = nrms(filt(deux(U["boite-glisse"], 13.2, 21.6, 1.9, n, .5), 1200, 9000, 2), 0)
    y = a * db(K_["corps"]) + nrms(table(bl, bol()), 0) * db(K_["bol"]) + nrms(table(bl, creuse(4.21, .12, 1.12)), 0) * db(K_["creux"]) + gr * db(K_["grain"]) + go * db(K_["gros"]) + fr * db(K_["frot"])
    y = filt(nrms(y, 0) * ro, 165, 9500, 1); mou = filt(y, 150, K_["fmou"], 1) * db(K_["mou"]); y = y * (1 - s)[:, None] + mou * s[:, None]                      # dans la sciure, le bois n'est plus touché franc : il devient sourd
    # ---- la sciure : écrasement fin et continu, copeaux qui cassent
    if s.max() > 0:
        F = R_["feuilles-brindilles"]; m = np.concatenate([fade(lis(F, p, q), .03, .03) for p, q in ((5.62, 7.02), (9.56, 10.58), (15.08, 15.86))]); m = nivelle(filt(m, 500, None, 2), .05); c1 = boucle(reech(m, 1.9), n + n_(.8), .2); fin = np.stack([c1[:n, 0], c1[n_(.8):n_(.8) + n, 0]], 1); mi = fin.mean(1, keepdims=True); fin = mi + (fin - mi) * .5
        fin = nrms(egal(fin, [(300, -30), (900, -10), (1800, -2), (3500, 0), (7000, 1), (12000, -3), (16000, -10)]), 0)
        pa = nivelle(filt(lis(R_["paille"], 7.4, 9.6), 700, None, 2), .05); pa = boucle(reech(pa, 1.7), n, .2); pa = nrms(egal(pa, [(400, -30), (1200, -6), (3000, 0), (8000, 0), (14000, -6)]), 0)
        cr = (1 + .30 * w(1, .3) + .26 * w(2, .05) + .18 * lisse(n, g, 9) + .12 * lisse(n, g, 23))[:, None]; cass = np.zeros((n + n_(.3), 2)); q = 0.0
        KC = [unite(fade(reech(filt(lis(F, p, p + d), 700, None, 2), g.uniform(1.3, 1.9)), .001, .02)) for p, d in ((14.468, .035), (16.002, .03), (12.44, .035), (13.985, .04), (16.735, .025), (9.235, .05), (9.33, .045), (5.66, .05))]
        while True:
            q += g.exponential(1 / K_["dcasse"])
            if q >= D: break
            pose(cass, KC[g.integers(len(KC))], q, -g.gamma(1.6, 4.0), g.uniform(-.35, .35))
        cass = cass[:n]; cass = cass / np.abs(cass).max(); sc = filt(fin * db(K_["fin"]) + pa * db(K_["paille"]), None, K_["hautf"], 1); y = y + (sc * cr + cass * db(K_["casse"])) * (s * np.clip(v, 0, 1) ** .7)[:, None]
    c, T = essieu(n, ph, g, vit=vit); c = filt(c, 320, None, 2); c = c / np.abs(c).max(); cs = filt(c, 320, 2400, 1); y = y * (v ** 1.15)[:, None] + (c * (1 - s)[:, None] + cs * db(K_["essm"]) * s[:, None]) * db(ess); return filt(y, 130, None, 2), T

AU_U, LIC = USC, CC0
SRC = "« Wooden Wagon, Wooden Surface » (vraies roues de bois sur du bois), « Wood Sticks - Foley », « Wooden Spoon and Bowl », « Wood Foley - Hollow Flat Surface », « Drag Wood Box on Wood Floor »"; PSRC = " ; ".join((PW, P2, IA + "Red_Library_Foley_Props_1", P4))
def net(T): return [round(float(t), 3) for t in T]
def bords(x, a=.03, b=.06): return fade(x, a, b)
F_B, F_F, F_A = 62, 127, 149                                               # images de f12d_route_commun.py : bord de la feuille, frein, arrêt
def sec(f): return (f - 1) / 24
SCIURE = dict(mou=-6, fmou=800, fin=-11, casse=4.5)
def jouet_roule():
    y, T = roulement(4.0, np.random.default_rng(58), ess=17.1, mod=.27); y = large(bords(y), .8)
    ecrit("jouet-roule", y, SRC, AU_U, LIC, PSRC, "un vrai chariot à roues de bois roulant sur du bois, relu 2,75 fois plus vite (la taille du jouet), coupé sous 170 Hz et passé dans la résonance d'un établi et d'un petit bois creux frappés ; une grêle légère de touches de baguettes pour le grain ; l'essieu : quatre touches minuscules par tour de roue ; vitesse constante de 13,4 cm par seconde (roue de 14 mm de rayon : un tour toutes les 0,655 s, comme à l'image) ; peut se couper ou se prolonger n'importe où", attaque_=0.0, tour=round(TOUR, 4), essieu=net(T))
def jouet_sciure():
    ph0 = (sec(F_B) / TOUR) % 1; y, T = roulement(4.0, np.random.default_rng(58), sciure=lambda t: np.ones_like(np.asarray(t, float)), ph0=ph0, ess=14.0, mod=.42, dos=SCIURE); y = borne(large(bords(y), .8), 18)
    ecrit("jouet-sciure", y, SRC + ", « Crush Leaves and Twigs », « Straw or Brush Rattles and Crackles »", AU_U, LIC, PSRC + " ; " + P3, "le même camion, même vitesse : le bois est assourdi (coupé au-dessus de 800 Hz), l'essieu aussi ; dessous, un crissement fin et continu (feuilles et brindilles écrasées, égalisées, relues 1,9 fois plus vite) et des copeaux qui cassent de loin en loin ; les roues restent en phase avec « jouet-roule » si on le pose 2,542 s après lui (l'instant où le camion quitte la feuille)", attaque_=0.0, tour=round(TOUR, 4), essieu=net(T), decalage_en_phase=round(sec(F_B), 3))
def arret_(g=None):
    """le petit choc de l'arrêt : la caisse bute sur ses axes, puis les planchettes bougent d'un rien ; attaque à 12 ms"""
    y = np.zeros((n_(.75), 2)); t = .012
    pose(y, creuse(4.21, .11, 1.28, .07), t, -2.5, .04); pose(y, unite(fade(cale(reech(filt(lis(R_["cuillere-bol"], 7.93, 8.02), 200, None, 2), 1.45), .002, .3), .001, .03)), t + .001, -5, -.04); pose(y, baguette(46.03, .07, 1.25, queue=.04), t + .002, -11)
    s = unite(fade(pris("balaye", 3.60, 3.78, RY, 700, 14, 1.7), .02, .05)); pose(y, s, t + .028, -27, .1)
    for d, a, v, q, p in ((.058, 37.73, 1.70, -13, .10), (.092, 46.56, 1.80, -17, -.06), (.128, 48.15, 1.95, -21, .14), (.205, 17.10, 2.0, -25, .02)): pose(y, baguette(a, .05, v, queue=.02), t + d, q, p)
    F = R_["feuilles-brindilles"]; pose(y, unite(fade(reech(filt(lis(F, 10.20, 10.42), 900, None, 2), 1.8), .004, .07)), t - .004, -25)
    return egal(y, [(90, -14), (180, -3), (400, 0), (2500, 0), (6000, 1), (12000, -1)])
def jouet_arret():
    y = arret_(); ecrit("jouet-arret", fade(cale(y, .010, .30)[:n_(.50)], .002, .12), "« Wood Foley - Hollow Flat Surface », « Wooden Spoon and Bowl », « Wood Sticks - Foley », « Scrape or Sweep Wood Surface », « Crush Leaves and Twigs »", AU_U, LIC, " ; ".join((P4, IA + "Red_Library_Foley_Props_1", P2, P3)), "un petit choc de bois creux et une cuillère de bois sur un bol, ensemble (la caisse bute sur ses axes) ; puis quatre touches de baguettes de plus en plus faibles (58, 92, 128 et 205 ms après) : les planchettes liées qui bougent d'un rien ; un souffle de sciure dessous", planchettes=[.068, .102, .138, .215])
def jouet_trajet():
    """en plus de la commande : tout le trajet de f12d_route d'un seul tenant, à poser à la première image du plan"""
    D = 6.95; n = n_(D); im = lambda t: 1 + 24 * np.asarray(t, float); v = lambda t: np.where(im(t) <= F_F, 1.0, np.clip(1 - np.clip((im(t) - F_F) / (F_A - F_F), 0, 1) ** 1.2, 0, 1)); sc = lambda t: np.interp(im(t), [F_B - 1, F_B + 3, 80, 85], [0, .5, .5, 1])
    y, T = roulement(D, np.random.default_rng(58), vit=v, sciure=sc, ess=15.5, mod=.32, dos=SCIURE); y = y * (10 ** (5.0 * sc(np.arange(n) / SR) / 20))[:, None]; y = large(fade(y, .03, .02), .8); a = arret_(); k = sec(F_A); pose(y, a / np.abs(a).max(), k - .012, 13.5); y = borne(y, 19); T = [t for t in T if t < k]
    ecrit("jouet-trajet", y, SRC + ", « Crush Leaves and Twigs », « Straw or Brush Rattles and Crackles », « Scrape or Sweep Wood Surface »", AU_U, LIC, PSRC + " ; " + P3, "les trois sons du camion joués par le même moteur, d'un seul tenant, sur les instants de f12d_route : bois et papier jusqu'à 2,54 s (les roues avant quittent la feuille), à demi dans la sciure jusqu'à 3,38 s (les roues arrière), puis dans la sciure ; il freine à partir de 5,25 s (l'essieu ralentit avec les roues) et s'arrête à 6,17 s, avec le petit choc et les planchettes", attaque_=0.0, tour=round(TOUR, 4), sciure=[round(sec(F_B), 3), round(sec(82), 3)], frein=round(sec(F_F), 3), arret=round(k, 3), essieu=net(T))
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
