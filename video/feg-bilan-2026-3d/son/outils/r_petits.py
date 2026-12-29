"""très petits bruits : charniere, prise, toucher, chainette, ampoule, torche, copeaux, copeaux-2, copeau-pose"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from r_bois import *
from r_perceuse import anneau
MP = A48 + "metal-tintement-pierre/145122_71257-hq.mp3"; S_MP = "« thin metal plate against wood, stone and metal » (Freesound 145122)"; P_MP = "https://freesound.org/people/qubodup/sounds/145122/"
CM = D48 + "son3_clics-metal/original.flac"; S_CM = "« Metal clicks; several takes »"; P_ME = "https://archive.org/details/SSE_Library_MECHANICAL"; IN = D48 + "son3_interrupteurs-pas/original.flac"; S_IN = "« Footsteps; turning off several light switches »"
CH = D48 + "son3_chaine-main/original.flac"; S_CH = "« Foley Chains »"; IL = A48 + "interrupteur-lampe/643561_9129912-hq.mp3"; S_IL = "« Metallic Twist Lamp On and Off » (Freesound 643561)"; P_IL = "https://freesound.org/people/el_boss/sounds/643561/"
RT = A48 + "papier-pile/R19-09-Putting_Objects_onto_Wooden_Table.wav"; S_RT = "« Putting Objects onto Wooden Table »"; PP = A48 + "papier-envol/686705_9123734-hq.mp3"; S_PP = "« Paper falling on the ground 01 » (Freesound 686705)"; P_PP = "https://freesound.org/people/Janijs/sounds/686705/"; LB = A48 + "lampe-bourdonnement/320871_1218676-hq.mp3"
def bref(f, a, b, bas, v=1.0, queue=.05, avant=.003, seuil=.35):
    x = filt(lis(f, max(0, a - .05), b + .02), bas, None, 2)[n_(.05 - .012):]; x = cale(x, .003 if avant is None else avant, seuil)[:n_(b - a)]; return unite(fade(pitch(x, v) if v != 1 else x, .001, queue))
def charniere():
    """laiton sur laiton : l'arête touche, puis le plat (9 ms), l'établi dessous, deux rebonds de plus en plus serrés"""
    y = np.zeros((n_(.70), 2)); t = .012
    for d, g, v, p in ((0, 0, 1.0, .05), (.086, -9, 1.04, -.05), (.137, -16, 1.09, .05)):
        pose(y, bref(CM, 6.49, 6.76, 600, 1.22 * v, .14), t + d, g, p); pose(y, bref(MP, 9.59, 9.90, 900, 1.70 * v, .14), t + d + .001, g - 5, -p); pose(y, bref(MP, 10.68, 10.98, 1500, 2.10 * v, .12), t + d + .009, g - 6, p); pose(y, creuse(1.455, .09, 1.35), t + d, g - 17)
    y = egal(y, [(80, -16), (200, -8), (500, -4), (1100, 0), (2500, 1), (5000, 3), (9000, 3), (14000, 0)])
    ecrit("charniere", fade(cale(y, .010, .30)[:n_(.52)], .001, .16), S_CM + " ; " + S_MP + " ; « Wood Foley - Hollow Flat Surface »", USC + " ; qubodup", CC0, P_ME + " ; " + P_MP + " ; " + P4, "un déclic de métal et deux chocs d'une plaque de métal mince, remontés de 3 à 13 demi-tons pour la taille d'une charnière (l'arête, puis le plat 9 ms après), un rien de bois creux dessous (l'établi) ; deux rebonds à 86 et 137 ms, 9 et 16 dB plus bas", rebonds=[.096, .147])
def prise():
    """la fiche touche le bois, bascule, puis le câble se couche. Refaite le 29 décembre : l'ancienne matière (« Putting Objects onto Wooden Table ») venait du son de tournage d'un film, et le troisième contact du câble claquait"""
    y = np.zeros((n_(.95), 2)); t = .012
    def o(a, b, v, bas, haut, i=.003, q=.06): x = filt(lis(OUT, a, b), bas, haut, 2); return unite(fade(cale(fade(pitch(x, v), i, .004), .012, .35), .001, q))      # fondu AVANT le calage : aucun départ coupé net
    def met(a, b, bas, v, q): return unite(fade(cale(fade(pitch(filt(lis(MP, a, b), bas, None, 2), v), .003, .004), .012, .35), .001, q))
    e = -.012
    pose(y, o(26.150, 26.290, 1.28, 150, 9000), t + e + .012, 0, .08); pose(y, o(28.380, 28.500, 1.22, 150, 7000), t + e + .078, -7, .1)
    pose(y, met(9.570, 9.70, 2600, 1.9, .05), t + e + .012, -21, .08); pose(y, met(10.660, 10.78, 3000, 2.0, .05), t + e + .078, -25, .1)
    for d, a, b, v, g, c in ((.205, 15.470, 15.570, .92, -11, -.12), (.268, 15.625, 15.725, .97, -15, -.18), (.345, 15.767, 15.860, 1.05, -19, -.2)): pose(y, o(a, b, v, 80, 2600), t + e + d + .012, g, c)
    pose(y, unite(fade(filt(lis(PP, 34.235, 34.50), 300, 3200, 2), .06, .14)), t + .20, -24, -.12)
    y = egal(y, [(70, -12), (150, -2), (300, 0), (1000, 0), (4000, 1), (9000, 0)])
    ecrit("prise", fade(cale(y, .010, .30)[:n_(.72)], .003, .2), S_OUT + " ; " + S_MP + " ; " + S_PP, A_OUT + " ; qubodup ; Janijs", "CC BY 4.0 (BathroomCrooner) ; CC0 1.0 (qubodup, Janijs)", P_OUT + " ; " + P_MP + " ; " + P_PP, "deux petits outils posés sur une table de bois, remontés de quatre demi-tons (la fiche, en deux temps), deux touches de métal mince très faibles (les broches), puis le câble : trois contacts mous d'un même outil qui se couche et un frottement de papier presque muet", cable=.215)
def toucher():
    """la pulpe du doigt sur le verre : mou, court, un rien de verre ; deux touches différentes"""
    for nom, (a0, b0), v, g, (c, d), fait in (("toucher", (4.235, 4.36), 1.25, -20, (8.20, 8.24), "des doigts qui prennent un verre (4,24 à 4,36 s), remontés de quatre demi-tons"), ("toucher-2", (7.145, 7.26), 1.12, -22, (11.315, 11.355), "des doigts qui prennent un verre (7,15 à 7,26 s), remontés de deux demi-tons")):
        y = np.zeros((n_(.30), 2)); t = .010; x = filt(lis(VB, a0, b0), 110, 2600, 2); x = unite(fade(pitch(x, v), .004, .05)); e = np.abs(x).max(1); k = int(np.argmax(e > .5)); x = x[max(0, k - n_(.006)):]
        q = np.arange(len(x)) / SR; x = x * np.where(q < .012, 1, np.exp(-(q - .012) / .013))[:, None]; pose(y, unite(fade(x, .002, .01)), t - .006, 0); pose(y, bref(VB, c, d, 1200, 1.0, .025), t, g)
        ecrit(nom, fade(cale(y, .010, .30)[:n_(.20)], .002, .08), S_VB, "SpliceSound", CC0, P_VB, fait + ", assourdis au-dessus de 2600 Hz, chute rapide, avec un rien de contact de verre %d dB plus bas" % -g)
def chainette():
    """les billes de la chaînette glissent, le déclic sec de la douille, la chaînette remonte et se calme"""
    y = np.zeros((n_(1.0), 2)); t = .150; r = (12.35, 12.6)
    tir = pris(CH, 2.97, 3.14, (2.3, 2.48), 2200, 12, 1.25); pose(y, suit(unite(fade(tir, .02, .02)), [(0, -14), (.1, -6), (.14, -8)]), t - .138, -11, .05)
    pose(y, bref(IN, 4.44, 4.60, 500, 1.0, .08), t, 0); pose(y, bref(IL, 3.63, 3.72, 700, .9, .05), t + .001, -8, .04); pose(y, creuse(13.86, .06, 1.4), t, -20)
    for d, a, b, g, p in ((.075, 7.92, 8.03, -17, .1), (.20, 13.80, 13.86, -20, -.05), (.30, 14.19, 14.24, -24, .1), (.385, 14.31, 14.36, -29, -.1)): pose(y, unite(fade(pris(CH, a, b, r, 2500, 12, 1.3), .004, .03)), t + d, g, p)
    y = egal(y, [(150, -10), (400, -2), (1000, 0), (5000, 0), (12000, 1)])
    ecrit("chainette", fade(y[:n_(.80)], .002, .2), S_CH + ", « Wood Foley - Hollow Flat Surface », " + S_IN + " ; " + S_IL, USC + " ; el_boss", CC0, P4 + " ; " + P_ME + " ; " + P_IL, "une chaîne de bruiteur remontée de quatre demi-tons et coupée sous 2200 Hz (les petites billes) pendant 0,14 s, le déclic sec d'un interrupteur de lampe et la bascule métallique d'une douille ensemble, puis quatre tintements qui s'éteignent", attaque_=.150)
def accord(x):
    """période exacte (en échantillons, fractionnaire) du bourdonnement, par corrélation sur 1 s"""
    m = filt(x, 80, 900, 2).mean(1); r = m[:n_(1)]; best = max((float(np.dot(r, m[d:d + n_(1)])), d) for d in range(n_(2) - 480, n_(2) + 480)); return best[1] / round(best[1] / 480)
def ampoule():
    """le chant d'une ampoule sur un courant à 50 Hz : 100 Hz et ses multiples (enregistrement américain à 60 Hz ralenti d'autant)"""
    x = pitch(lis(LB, 60, 76), 50 / 59.92); P = accord(x); N = 8; z = sum(np.roll(x, int(round(k * P)), 0) for k in range(N)) / N; d = int(N * P) + 480; z = z[d:-480]; w = x[d:-480]
    z = sans_tics(egal(z, [(30, -40), (50, -30), (75, -24), (100, -13), (200, -7), (300, -3), (500, 2), (1000, 7), (2000, 9), (3500, 8), (6000, 0), (12000, -14)]), 500, .5, 2.2); w = sans_tics(egal(w, [(60, -40), (150, -20), (400, -6), (1500, 0), (4000, -2), (9000, -10)]), 200, .5, 2.0)
    x = large(z, .5) + w * rms_(z) / rms_(w) * db(-6); y = anneau(x, n_(10) - 480, n_(.5)); print("période", round(P, 3), "boucle", len(y) / SR)
    ecrit("ampoule", y, "« electrical_hum_01 » (Freesound 320871)", "joedeshon", CC0, "https://freesound.org/people/joedeshon/sounds/320871/", "bourdonnement électrique ralenti de 60 à 50 Hz (le courant du Gabon) : il chante donc à 100 Hz et ses multiples, comme une ampoule ; le souffle est réduit en moyennant 8 périodes successives ; 50 Hz presque retiré ; boucle parfaite de 10 s ; à poser très bas", attaque_=0.0, boucle=True)
def torche():
    """le petit déclic d'un téléphone"""
    y = np.zeros((n_(.2), 2)); pose(y, bref(IN, 2.27, 2.36, 900, 1.5, .03), .008, 0); y = filt(y, 700, 7000, 1); pose(y, unite(filt(baguette(46.56, .03, 1.3), 300, 3000, 1)), .009, -14)
    ecrit("torche", fade(cale(y, .010, .30)[:n_(.12)], .001, .05), S_IN + ", « Wood Sticks - Foley »", USC, CC0, P_ME + " ; " + P2, "un interrupteur remonté de sept demi-tons, raccourci à 60 ms, graves et aigus retirés ; à poser presque inaudible")
T_BOIS = [(0.945, .03), (11.81, .03), (12.02, .03), (17.10, .05), (21.46, .025), (46.56, .03), (48.15, .04), (34.48, .04), (66.82, .05), (49.31, .04), (23.27, .02)]; T_PAP = [(55.636, .03), (60.603, .04), (60.374, .03), (55.695, .05), (55.225, .03), (60.45, .05)]
def eclats_(graine, dur, nb, papier, lourd):
    """une petite pluie : quelques éclats de bois d'abord, puis des copeaux de plus en plus légers"""
    g = np.random.default_rng(graine); y = np.zeros((n_(dur + .5), 2)); T = np.sort(np.concatenate([[0], np.minimum(g.gamma(1.5, dur / 5.2, nb - 1) + .02, dur - .06)]))
    for i, t in enumerate(T):
        p = g.uniform(-.35, .35); q = -(16 * (t / dur) + g.uniform(0, 9)) if i else 0
        if i and g.random() < papier: a, d = T_PAP[g.integers(len(T_PAP))]; x = bref(PP, a, a + d, 700, g.uniform(.85, 1.25), d * .6); q -= 2
        else: a, d = T_BOIS[g.integers(len(T_BOIS))]; x = bref(U["baguettes"], a, a + d, 600, g.uniform(1.35, 2.1) if i else 1.3, d * .6)
        pose(y, x, .010 + t, q, p)
        pose(y, creuse(13.86, .05, g.uniform(1.1, 1.6), .03), .010 + t, q - (7 if i < lourd else 13), p)
    for t, a, b, q in ((.05, 55.22, 55.47, -19), (.05 + dur * .42, 60.35, 60.66, -23)): pose(y, unite(fade(filt(lis(PP, a, b), 900, None, 2), .03, .08)), t, q, g.uniform(-.2, .2))
    return y
def copeaux():
    for nom, gr, nb, pa, lo, egl, mot in (("copeaux", 21, 17, .35, 5, [(100, -10), (300, 0), (800, 1), (2500, 0), (5000, -2), (9000, -3)], "dix-sept petites chutes : éclats de bois d'abord"), ("copeaux-2", 8, 13, .62, 2, [(100, -12), (300, -1), (800, 1), (2500, 0), (5000, -1), (9000, -1)], "treize petites chutes, surtout des copeaux légers")):
        y = eclats_(gr, .88, nb, pa, lo); ecrit(nom, fade(cale(egal(y, egl), .010, .30)[:n_(1.05)], .001, .15), "« Wood Sticks - Foley », « Wood Foley - Hollow Flat Surface » (USC) ; " + S_PP, USC + " ; Janijs", CC0, P2 + " ; " + P4 + " ; " + P_PP, mot + " (petits bois secs remontés de 5 à 13 demi-tons), puis des touches de papier très fin pour les copeaux qui s'enroulent ; deux frôlements de papier dessous")
PE = A48 + "papier-envol/389442_5103176-hq.mp3"; S_PE = "« Paper Throw Into Air(fuller) 2 » (Freesound 389442)"; P_PE = "https://freesound.org/people/RossBell/sounds/389442/"
def copeau_pose():
    """un grand copeau blond se pose : un souffle de papier, il se détend, plus rien"""
    y = np.zeros((n_(.7), 2)); f = lambda P_, a, b, bas, v, i, o: unite(fade(pitch(filt(lis(P_, a, b), bas, 9000, 2), v), i, o))
    pose(y, f(PE, 1.108, 1.215, 500, 1.05, .008, .05), .004, 0, .05); pose(y, f(PP, 34.235, 34.44, 700, 1.1, .03, .10), .062, -5, -.1); pose(y, f(PP, 16.87, 17.03, 900, .95, .02, .08), .175, -14, .12)
    y = egal(y, [(150, -20), (450, -6), (900, 0), (4000, 1), (9000, 0)]); ecrit("copeau-pose", fade(cale(y, .010, .25)[:n_(.42)], .002, .12), S_PE + " ; " + S_PP, "RossBell ; Janijs", CC0, P_PE + " ; " + P_PP, "une feuille qui retombe (contact mou), son froissement léger qui se détend, une dernière touche très faible ; aucun clic ; à poser très bas", attaque_=.010)
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
