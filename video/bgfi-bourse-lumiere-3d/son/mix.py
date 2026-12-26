"""mix.py [--sortie mix.wav] : bande son de « Le port, la nuit » (96,0 s, 48 kHz stéréo, −16 LUFS, crête vraie ≤ −1,5 dBTP).
Voix (jamais retouchée, sauf niveau) + musique montée (musique.flac) + sons vrais posés sur les gestes de l'image (gestes.json, relevé par gestes.py dans les plans eux-mêmes).
Écrit aussi les pistes séparées (pistes/voix, musique, effets, ambiances : leur somme redonne le mixage avant limiteur) et la liste des événements (pistes/evenements.json) lue par controle.py.
Les niveaux sont des niveaux ressentis (LUFS) : la voix parle vers −17, un effet net vers −26, un effet discret vers −34, un fond vers −40."""
import sys, os, json, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
attend_memoire()
import pyloudnorm as pyln
sys.path.insert(0, H + "/../plans")
import bf_commun as K
T0 = time.time(); ap = argparse.ArgumentParser(); ap.add_argument("--sortie", default=H + "/mix.wav"); ap.add_argument("--lufs", type=float, default=-16.0); ap.add_argument("--solo", default="", help="effets seuls : n'écrit que la piste demandée"); A = ap.parse_args()
DUR = 96.0; G = json.load(open(H + "/gestes.json")); M = Table(DUR); g = np.random.default_rng(7); D = {k: v[0] for k, v in K.PLANS.items()}; F = {k: v[0] + v[1] for k, v in K.PLANS.items()}
VOIX_ = "/home/user/lafeg/video/bgfi-bourse-lumiere/assets/voice/"
# ================================================================ instruments vrais : une lame, une languette, accordées sur la musique (si mineur)
NOTES = json.load(open(SONS + "/notes/notes.json"))
def note(ins, midi, doux=1.0, tenue=None, chute=.35):
    """note vraie la plus proche, relue à la hauteur juste ; doux = 0 (feutré) … 1 (net) ; tenue = durée gardée (s)"""
    f = 440 * 2 ** ((midi - 69) / 12); k = min(NOTES[ins], key=lambda m: abs(np.log2(NOTES[ins][m] / f))); x = pitch(lit("%s/notes/%s_%s.wav" % (SONS, ins, k)), f / NOTES[ins][k]); EN_COURS.append("notes/" + ins)
    if doux < 1: x = filt(x, None, 900 + 7000 * doux ** 1.6, 1)
    return fade(x[:int(tenue * SR)] if tenue else x, .0005, min(chute, len(x) / SR * .6))
PENTA = [59, 62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86]                       # si ré mi fa♯ la : juste sur tous les accords de la musique jusqu'à 30 s
def etoile(t, basse, haut, niv, nom):
    """l'éclat de l'étoile : une note grave et ronde (lame de marimba dans le grave, maillet doux) et un halo de vibraphone, très doux, une quinte ou une dixième au-dessus"""
    b = note("marimba", basse, 1, 3.6, 1.6); h = suit(note("vibraphone_soft", haut, .55, 3.2, 1.8), [(0, -14), (.05, -3), (3.2, -6)]); n = max(len(b), len(h)); x = np.zeros((n, 2)); x[:len(b)] += b; x[:len(h)] += h * db(-11); M.pose(salle(filt(x, 48), 3.2, .30, 2200, .03, 3), t, niv, .014, nom, fen=.25)
# ================================================================ A01 (0 → 5,75) la mer tout près, le ponton
M.lit(filt(son("eau-ponton"), 90, 7000), 0, D["a02"] + .5, -37, .25, .9, [(0, -9), (1.9, -8), (2.25, -2), (2.7, 2.5), (3.6, 1), (4.5, -3), (5.75, -6)], "eau contre le ponton")      # presque rien avant 2,2 s : l'image ne montre que des étoiles ; c'est le ponton qui révèle la mer
M.pose(salle(place(son("ponton-craque"), G["ponton"][1]), 1.6, .16, 2600), G["ponton"][0], -27, None, "le ponton craque")
etoile(1.80, 47, 66, -24, "étoile, éclat (si)"); etoile(4.80, 50, 66, -27, "étoile, éclat (ré)")
# ================================================================ A02 (5,75 → 9,75) la lanterne s'allume ; la maison au loin
tl, pl = G["lanterne"]
M.pose(salle(pan(son("lanterne-clic"), pl), .8, .12, 3500), tl - .02, -30, None, "lanterne : le déclic")
M.pose(salle(pan(son("lanterne-flamme"), pl), .9, .10, 3500), tl + .06, -29, None, "lanterne : la flamme prend")
M.pose(salle(pan(note("kalimba", 66, .8, 2.6, 1.2), pl), 1.8, .28, 2600), tl + .16, -28, .012, "notre lampe : sa note (fa dièse)")
etoile(7.80, 47, 66, -22, "étoile, éclat sur « épargne »")
M.lit(filt(son("maison-loin"), 180, 2600), D["a02"], D["a03"] + .5, -43, .8, .9, None, "vie de maison, au loin")
M.lit(filt(son("eau-ponton", 60), 90, 4500), D["a02"], D["a03"] + 9.6, -41, .6, .8, [(5.75, 0), (9.6, 0), (10.2, 2.5), (12.2, 2.5), (12.8, -1), (17, -4), (19.35, -9)], "eau calme, la baie")
# ================================================================ A03 (9,75 → 19,5) seule, puis toute la rive : chaque lampe est une note de bois
def lampe(t, x, dist, midi, niv, ins, nom=""):
    loin = np.clip((dist - 280) / 900, 0, 1); y = note(ins, midi, .95 - .55 * loin, 1.5 if ins == "marimba" else None); y = salle(pan(filt(y, 120), x * .85), 2.0, .22 + .30 * loin, 2800 - 900 * loin, .015 + .02 * loin, 5); M.pose(y, t, niv - 5 * loin, .012 if ins != "marimba" else .016, nom)
lampe(G["lampe2"][0], G["lampe2"][1], 300, 71, -26, "marimba", "deuxième lampe (si)")
L = np.array(G["lampes"]); L = L[L[:, 0] > 12.6]; dernier, choisies = 12.44, []
for t, x, dist, force in L[L[:, 0] < 17.36]:
    ecart = np.interp(t, [12.8, 13.6, 15.0, 17.3], [.26, .22, .15, .105])
    if t - dernier >= ecart * g.uniform(.75, 1.25): choisies.append((t, x, dist, force)); dernier = t
prec = -1
for i, (t, x, dist, force) in enumerate(choisies):
    k = int(np.clip(round((x + 1) / 2 * (len(PENTA) - 3) + g.normal(0, .8) + np.interp(t, [12.8, 17.4], [-.5, 1.6])), 0, len(PENTA) - 1)); k = k + (1 if k < len(PENTA) - 1 else -1) if k == prec else k; prec = k
    lampe(t, x, dist, PENTA[k], np.interp(t, [12.8, 15.6, 15.8, 16.3, 16.5, 16.85, 17.0, 17.4], [-31, -31, -40, -40, -35, -34, -28, -30]) + g.uniform(-2.0, 1.0), "balafon_soft" if (i % 3 == 1 and PENTA[k] > 60) else "marimba", "lampe %d" % (i + 1) if i % 6 == 0 else "")
for k, (t, x) in enumerate(G["usine"]): M.pose(salle(pan(filt(pitch(son("lampe-disjoncteur"), 1.0 - .035 * k), 70, 5200), x), 1.5, .22, 2200, .03, 6), t, -29 + (k == 0) * 2, None, "usine : contacteur %d" % (k + 1))
m = [q for q in G["mats"] if abs(q[1]) <= 1]; tm = np.array([q[0] for q in m]); RT = [59, 62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88, 90]
for k, midi in enumerate(RT): i = int(round(k / (len(RT) - 1) * (len(m) - 1))); lampe(tm[i], m[i][1], 420, midi, -32 + 4.0 * np.sin(np.pi * min(1, k / 11)), "marimba", "la route : montée" if k == 0 else "")
for k in range(5): M.pose(salle(pan(filt(pitch(son("interrupteur-lampe_pret_%d" % (k % 3 + 1)), .82 + .07 * k), 180, 5000), G["logements"][1] + .10 * (k - 2)), 1.2, .25, 2600), 18.52 + .055 * k, -31, None, "les logements" if k == 0 else "")
for midi, q in ((59, 0), (66, -2), (74, -3)): lampe(18.54, .15, 380, midi, -31 + q, "marimba")
def souffle(a, b, pts, bas, haut, niv, ouv, nom, src="vent-altitude", depart=0.0):
    x = boucle(filt(son(src, depart), 70), int((b - a) * SR)); x = balaye(x, [(t - a, o) for t, o in ouv], bas, haut); M.lit(x, a, b, niv, .05, .08, pts, nom)
souffle(19.05, 21.4, [(19.05, -26), (19.40, -4), (19.85, 0), (20.12, -7), (20.6, -15), (21.4, -26)], 350, 2600, -26, [(19.05, 0), (19.8, 1), (20.6, .3), (21.4, .1)], "on traverse le nuage")
# ================================================================ A04 (19,5 → 26) le vide d'en haut ; six files ; la chute vers l'étoile
M.lit(filt(son("vent-atacama", 5), 60, 700), 19.4, 25.9, -45, .8, .1, None, "le vide, très haut")
for k, ((t, x), midi) in enumerate(zip(G["files"], (59, 62, 64, 66, 69, 71))): lampe(t, x, 420, midi, -27, "marimba", "file %d : première lampe" % (k + 1))
b = note("marimba", 47, 1, 3.0, 1.5); h = note("vibraphone_soft", 74, .5, 2.6, 1.4); x = np.zeros((max(len(b), len(h)), 2)); x[:len(b)] += b; x[:len(h)] += h * db(-10); M.pose(salle(pan(x, -.25), 2.8, .28, 2200), G["titre_bvmac"], -25, .014, "titre BVMAC", fen=.25)
n = int(1.10 * SR); u = np.linspace(0, 1, n); x = vitesse(filt(son("vent-altitude", 2), 90), .65 + 1.55 * u ** 2.2); x = balaye(x, [(0, 0), (.45, .10), (.75, .4), (.99, 1)], 260, 7500); M.lit(x, 24.98, 24.98 + n / SR, -21, .12, .045, [(24.98, -30), (25.3, -19), (25.6, -10), (25.85, -2.5), (25.985, 0), (26.02, -3)], "la chute vers l'étoile")
M.pose(filt(son("souffle-grave-6"), 32, 420), 25.86, -23, None, "la chute, le grave")
def rang(ts, x0, x1, niv, notes_, nom):
    for k, t in enumerate(ts):
        u = k / (len(ts) - 1); M.pose(salle(pan(filt(pitch(son("interrupteur-lampe_pret_%d" % (k % 3 + 1)), .95 + .25 * u + g.uniform(-.03, .03)), 300, 6000), x0 + (x1 - x0) * u), 1.0, .2, 3000), t, niv - 5 + 2 * u, None, nom if k == 0 else "")
    for j, midi in enumerate(notes_): i = int(round(j / (len(notes_) - 1) * (len(ts) - 1))); lampe(ts[i], x0 + (x1 - x0) * j / (len(notes_) - 1), 300, midi, niv + 1, "marimba")
# ================================================================ A05 (26 → 31,5) l'entrée du port ; on freine à 30,4
M.lit(filt(son("etrave"), 110, 6500), 25.98, 31.6, -29, .06, .25, [(26.0, 2), (26.6, 0), (30.2, 0), (30.45, 2.5), (30.9, -1), (31.5, -7)], "eau contre la coque")
for t, x, r, n in ((27.02, -.45, .62, -30), (28.36, .30, .55, -31), (30.02, -.15, .68, -30)):
    M.pose(salle(pan(pitch(son("flotteur"), r / .62), x), 1.0, .15, 2400), t, n, None, "flotteurs" if t < 28 else "")
for q, n, nt, nom in ((sorted(G["panneau"]), -30, (62, 69), "le panneau s'allume (5 lampes)"), (sorted(G["facade"]), -29, (59, 66, 71), "la capitainerie s'allume (11 lampes)")): rang([t for t, _ in q], q[0][1], q[-1][1], n, nt, nom)
# ================================================================ A06 (31,5 → 37) l'étoile est un phare ; le bateau pilote passe
etoile(31.80, 47, 66, -24, "étoile : c'est un phare")
P = np.array(G["bateau"]); n = int(6.6 * SR); t0 = 31.35; tt = t0 + np.arange(n) / SR; px = np.clip(np.interp(tt, P[:, 0], P[:, 1]), -1, 1) * .8; dist = np.interp(tt, P[:, 0], P[:, 2]); die = boucle(filt(son("diesel"), 45, 2400), n); die = pan(die, px) * (66 / dist)[:, None] ** 1.5
die = salle(die, 1.4, .18, 1800)[:n]; M.lit(die, t0, t0 + n / SR, -27, 1.4, .45, [(31.35, -6), (33.0, -2), (36.4, 1), (37.0, 0)], "bateau pilote, diesel doux")
M.lit(filt(son("eau-port", 3), 120, 5000), 31.4, 39.5, -42, .4, .3, None, "l'eau du port")
rang(G["corniche"], -.35, .45, -35, (66, 71, 74, 78), "le nom s'allume (15 lampes)"); rang(G["ligne"], -.35, .45, -34, (62, 66, 71), "la ligne s'allume (18 lampes)")
# ================================================================ A07 (37 → 39,5) à bord ; le port s'ouvre
M.lit(filt(son("diesel-bord"), 40, 700), 36.95, 39.6, -30, .12, .2, None, "à bord, le moteur")
M.pose(salle(pan(filt(son("lampe-disjoncteur"), 90, 5000), G["feux_verts"][1]), 1.2, .2, 2600), G["feux_verts"][0], -27, None, "les feux passent au vert")
M.pose(salle(pan(son("chaine-legere"), G["feux_verts"][1]), 1.4, .25, 2600), G["passe_ouvre"] + .06, -28, None, "la ligne de flotteurs s'ouvre", fen=.3)
# ================================================================ A08 (39,5 → 42,75) le transmetteur d'ordres
for k, t in enumerate(G["aiguilles"][:4:2] if len(G["aiguilles"]) >= 4 else (39.98, 42.18)): M.pose(salle(pan(son("montre-encliquetage_pret_%d" % (k + 1)), -.1), .7, .12, 3500), t + .02, -25, None, "aiguilles : départ %d" % (k + 1))
for k, (t, q) in enumerate(G.get("arrivees", [])):
    if abs(t - G["coups"][0]) > .1 and abs(t - G["coups"][1]) > .04: M.pose(salle(pan(pitch(son("montre-encliquetage_pret_3"), 1.12), -.05), .7, .12, 3500), t, -27, None, "aiguille %s : arrivée" % q)
for k, t in enumerate(G["coups"]):
    x = son("cloche-%d" % (k + 1))
    M.pose(salle(pan(x, .05), 1.3, .16, 5200, .012, 9), t, (-22, -22)[k], None, "transmetteur : coup de cloche %d" % (k + 1))
# ================================================================ A09 (42,75 → 45) le casier
M.pose(salle(pan(son("porte-verre"), .05), .7, .12, 4500), G["porte_verre"], -24, None, "petite porte de verre")
M.pose(salle(pan(son("loquet"), .08), .7, .12, 4500), G["loquet"], -23, None, "loquet")
# ================================================================ A10 (45 → 49,5) l'optique tourne sur ses billes
M.lit(filt(son("optique"), 60, 5200), 44.95, 49.5, -26, .25, .35, [(45, -4), (46.3, 0), (46.8, 2), (47.4, 0), (49.1, -1), (49.5, -10)], "l'optique tourne")
etoile(46.80, 43, 66, -21, "étoile : l'éclat fort, de tout près")
# ================================================================ A11 (49,5 → 52) la carte
M.pose(salle(son("papier-pliage_pret_1"), .6, .10, 4500), 49.56, -29, None, "le blanc devient papier", fen=.2)
M.pose(salle(pan(son("papier-feuille"), .1), .6, .10, 4500), 50.52, -29, None, "la lumière glisse sur la carte", fen=.2)
# ================================================================ A12 (52 → 58,25) la levée
V = np.array(G["levee"]); n = int(6.6 * SR); v = np.interp(51.98 + np.arange(n) / SR, V[:, 0], np.clip(V[:, 1] / V[:, 1].max(), .02, 1)); v = signal.sosfiltfilt(signal.butter(1, 3, "lp", fs=SR, output="sos"), v)      # le moteur suit la vitesse de la charge à l'image : hauteur et force
M.lit(vitesse(filt(son("treuil"), 45, 3600), .42 + .66 * v) * (db(-9) + (1 - db(-9)) * v)[:, None], 51.98, 58.5, -25, .10, .5, None, "le treuil du portique")
M.pose(salle(filt(son("lampe-disjoncteur"), 60, 3500), 1.6, .25, 2000), 52.02, -27, None, "le treuil démarre")
for t, x, n in ((54.98, .15, -27), (57.05, .25, -30)): M.pose(salle(pan(son("cable"), x), 1.8, .28, 2200), t, n, None, "câbles et poulies" if t < 56 else "")
b = note("marimba", 45, 1, 3.0, 1.4); h = note("vibraphone_soft", 69, .5, 2.6, 1.4); x = np.zeros((max(len(b), len(h)), 2)); x[:len(b)] += b; x[:len(h)] += h * db(-10); M.pose(salle(x, 2.6, .28, 2200), G["grande_ligne"], -23, .014, "la grande ligne s'allume (la)", fen=.25)
M.pose(salle(filt(son("lampe-gymnase"), 90, 4200), 1.8, .3, 2200), G["grande_ligne"] - .03, -26, None, "la grande ligne : contacteur")
# ================================================================ A13 (58,25 → 61,5) vingt étoiles de laiton, rang par rang
for t, midi, x in zip(G["etoiles_laiton"], (69, 73, 76, 81), (-.15, -.05, .05, .15)): M.pose(salle(pan(note("handchimes", midi, .75, 1.5, 1.0), x), 1.6, .24, 3600), t, -25.5, .012, "vingt étoiles : rang %d" % (1 + [69, 73, 76, 81].index(midi)))
M.pose(son("corne"), G["corne"], -27, None, "corne de navire, au loin", fen=.4)
# ================================================================ A14 (61,5 → 69,5) la salle de veille ; le navire ; le tableau à volets
M.lit(filt(son("bureau-calme"), 70, 1500), 61.4, 79.35, -50, .3, .15, None, "la salle de veille")
M.lit(filt(son("navire"), 28, 160), 61.6, 72.35, -33, 1.6, .5, [(61.6, -8), (63.3, 0), (68.5, 1), (69.5, 3), (72.3, 0)], "la masse du navire")
M.pose(salle(son("volets-45"), .9, .14, 5200), G["volets_45"][0][0], -26, .010, "le tableau à volets (45,32)", fen=.2, seuil=.02)
# ================================================================ A15 (69,5 → 72,25) vingt-quatre hublots
HUB = [62, 64, 66, 69, 71, 74, 71, 74, 76, 78, 81, 83, 66, 69, 71, 74, 76, 78, 74, 76, 78, 81, 83, 86]
for k, (t, x) in enumerate(G["hublots"]): lampe(t, x, 300, HUB[k], -33 + 2 * (k == 23) + g.uniform(-1, .5), "balafon_soft" if k % 2 else "marimba", "hublot %d" % (k + 1) if k in (0, 11, 23) else "")
M.lit(filt(son("eau-port", 6), 150, 4000), 69.4, 72.3, -41, .2, .2, None, "l'eau le long de la coque")
# ================================================================ A16 (72,25 → 79,25) la même fenêtre, à l'aube
M.lit(filt(son("foret-aube-atwea"), 500, 3800), 72.2, 79.3, -33, 1.2, .1, None, "premiers oiseaux, derrière la vitre")
M.pose(salle(son("volets-phase2"), .9, .14, 5200), G["volets_phase2"][0][0], -27, .010, "volets : PHASE 2", fen=.2, seuil=.02); M.pose(salle(son("volets-100"), .9, .14, 5200), G["volets_100"][0][0], -27, .010, "volets : 100,836", fen=.2, seuil=.02)
M.lit(filt(pitch(son("treuil", 20), .72), 45, 480), 73.6, 79.3, -36, .8, .1, None, "la grappe descend, dehors")
# ================================================================ A17, A18 (79,25 → 86) la montée ; tout se tait à l'arrêt de l'étoile (84,18)
souffle(79.2, 82.4, [(79.2, -20), (79.45, -2), (79.9, 0), (80.6, -7), (82.4, -20)], 300, 3600, -24, [(79.2, 0), (79.8, 1), (81, .3)], "la montée : l'air", "vent-altitude", 3)
M.lit(filt(son("oiseaux-matin"), 700, 8500), 79.3, 84.3, -29, .5, 1.1, [(79.3, -3), (80.4, 0), (82.5, 0), (84.2, -7)], "oiseaux du matin")
M.lit(filt(son("mer-loin"), 100, 2600), 80.0, 84.4, -34, 1.2, 1.2, None, "la mer, de loin")
# ================================================================ voix
w = np.zeros((M.n, 2)); PHR = []; FADER = dict(L01=-1.0)                      # dB : la première phrase sort du silence, elle paraît plus forte
for q, t in K.VOIX.items():
    x = lit(H + {"L09b": "/L09b_plus.wav", "L03": "/L03_pause.wav"}[q] if q in ("L09b", "L03") else VOIX_ + q + ".wav"); i = int(round(t * SR)); x = x[:M.n - i]; w[i:i + len(x)] += x * db(FADER.get(q, 0)); PHR.append((q, t, t + len(x) / SR))
mt = pyln.Meter(SR); w *= db(-17.0 - mt.integrated_loudness(w))             # aucun autre réglage : ni filtre, ni compression, ni salle
# ================================================================ musique : elle respire entre les phrases, elle porte le final
mu = lit(H + "/musique.flac")[:M.n]; mu = np.pad(mu, ((0, M.n - len(mu)), (0, 0)))
mu = suit(mu, [(0, 0), (9.5, 0), (10.0, -8), (12.2, -8), (12.6, 0), (19.5, 0), (25.4, 0), (26.0, -1), (31.4, -1), (31.8, -3), (52, -3.5), (61, -4), (61.8, -5), (72.5, -5), (73.8, -6), (81.8, -6), (82.6, -5), (85.4, -4), (86.0, -3), (94, -3)])
niv = lambda y, d: -.691 + 10 * np.log10(signal.fftconvolve((pondere(y) ** 2).sum(1), np.ones(int(d * SR)) / int(d * SR), "same").clip(0)[::480] + 1e-12)
red = np.clip(niv(mu, 1.2) - (-17.0 - 9.0), 1.0, 11.0) * np.maximum(parle(w, avance=.10), 0); red = suiveur(red, .10, .55); mu = mu * db(-np.interp(np.arange(M.n), np.arange(len(red)) * 480, red))[:, None]
mu = suit(mu, [(0, 0), (38.0, 0), (38.25, -3), (38.9, -3), (39.2, 0), (80.2, 0), (80.45, -2.5), (81.0, -2.5), (81.3, 0), (94, 0)])      # « 2006 » et « 10 % » : deux mots dits doucement, la musique s'écarte un peu plus
# ================================================================ la voix passe devant : baisse générale légère, puis dégagement bande par bande, juste ce qu'il faut
amb, fx = baisse(filt(M.bus["ambiances"], 26), w, 4.0), baisse(filt(M.bus["effets"], 26), w, 2.5, .06, .30, .03); tout = amb + fx + mu
GA, GF, GM = gains_voix(amb, tout, w, 10.0, .08, .05), gains_voix(fx, tout, w, 6.0, .0, .06), gains_voix(mu, tout, w, 7.0, .10, .09, .40); amb, fx, mu = degage(amb, GA), degage(fx, GF), degage(mu, GM)
print("place faite à la voix (dB au plus, par bande) :", {n_: [round(float(b_.max()), 1) for b_ in G_] for n_, G_ in (("ambiances", GA), ("effets", GF), ("musique", GM))})
# ================================================================ sortie
mix = w + amb + fx + mu; gain = A.lufs - mt.integrated_loudness(mix)
for _ in range(3): y, _r = limiteur(mix * db(gain), -1.7); gain += A.lufs - mt.integrated_loudness(y)
y, reduc = limiteur(mix * db(gain), -1.7); y = fade(y, .002, .20); sf.write(A.sortie, y, SR, subtype="PCM_24"); os.makedirs(H + "/pistes", exist_ok=True)
for n_, x in (("voix", w), ("musique", mu), ("effets", fx), ("ambiances", amb)): sf.write("%s/pistes/%s.wav" % (H, n_), x * db(gain), SR, subtype="PCM_24")
json.dump(dict(gain=gain, phrases=PHR, evenements=sorted([e for e in M.ev if e["nom"]], key=lambda e: e["t"]), tous=sorted(M.ev, key=lambda e: e["t"]), sons=sorted(UTIL)), open(H + "/pistes/evenements.json", "w"), ensure_ascii=False, indent=1)
print("durée %.3f s | intégré %.2f LUFS | crête vraie %.2f dBTP | gain %.1f dB | limiteur au plus %.1f dB | %d notes et effets | %.0f s de calcul" % (len(y) / SR, mt.integrated_loudness(y), crete_vraie(y), gain, reduc, len(M.ev), time.time() - T0)); print("sons remplacés faute de mieux :", sorted(set(MANQUE)) or "aucun")
for k_ in K.PLANS: s = slice(int(D[k_] * SR), int(F[k_] * SR)); print("%-4s %6.2f" % (k_, D[k_]), "  ".join("%s %6.1f" % (q, niveau_moyen(x[s]) + gain) for q, x in (("voix", w), ("amb", amb), ("effets", fx), ("musique", mu), ("total", mix))))
