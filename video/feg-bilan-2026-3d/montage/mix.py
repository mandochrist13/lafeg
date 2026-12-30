"""mix.py [--sortie montage/mix.wav] [--sans-musique] : bande son de « Apportez votre chaise » (48 kHz stéréo, −16 LUFS, crête vraie ≤ −1,5 dBTP) : voix (edl.py) + musique montée (musique.flac) + sons vrais posés sur les gestes + balafon (une note par trou, 40 notes pour les 40 recommandations, une pluie de notes pour les 71 points).
Outils : b3d/son3/outils.py. Sons : feg26/son/sons/<nom>.wav, à défaut ceux du film précédent. GESTES : instants relevés dans les images (secondes dans le plan)."""
import sys, os, json, argparse, time
F = "/tmp/claude-0/s/484716051818/scratchpad/feg26"; B = "/tmp/claude-0/s/484716051818/scratchpad/b3d"; HM = F + "/montage"; sys.path[:0] = [HM, B + "/son3"]
import outils; ANCIENS = outils.SONS; outils.SONS = F + "/son/sons"
from outils import *
import pyloudnorm as pyln
from edl import PLANS, VOIX, VOISINE, JA, JB, debuts
T0 = time.time(); ap = argparse.ArgumentParser(); ap.add_argument("--sortie", default=HM + "/mix.wav"); ap.add_argument("--lufs", type=float, default=-16.); ap.add_argument("--sans-musique", action="store_true"); ap.add_argument("--voix", default=HM); ap.add_argument("--pistes", default=HM + "/pistes"); A = ap.parse_args()
D, DUR = debuts(); AJOUT = D["f13_dernier"][0] - 102.542; V1 = lambda t: t if t < 102.54 else t + AJOUT      # quatre mesures ajoutées après f12_juin (version 2), une dans f12_juin (version 3), une pour la Déclaration de Libreville (version 4) ; V1(t) = où tombe maintenant l'instant t de la version 1, qui avait f13 à 102,542 s
M = Table(DUR); g = np.random.default_rng(7); P = lambda p, t: D[p][0] + t; FIN = lambda p: D[p][0] + D[p][1]; SR = outils.SR
G = dict(json.load(open(HM + "/gestes.json"))) if os.path.exists(HM + "/gestes.json") else {}
def phrase(debut):
    """début et fin (s dans le film) de la phrase dite qui commence ainsi"""
    q = [(P(p, r), P(p, r) + b - a) for p, r, a, b, x in VOIX if x.startswith(debut)]; assert len(q) == 1, (debut, q); return q[0]
def ge(nom, defaut): return G.get(nom, defaut)                             # instant relevé, sinon celui de la fiche


def sn(nom, a=0., d=None, vieux=None):
    """un son de ce film ; à défaut (vieux) un son du film précédent ou de la bibliothèque"""
    if os.path.exists("%s/%s.wav" % (outils.SONS, nom)): return son(nom, a, d)
    if vieux:
        q = "%s/%s.wav" % (ANCIENS, vieux)
        if os.path.exists(q): UTIL.add(os.path.relpath(q, outils.H)); x = lit(q); return x[int(a * SR):int((a + d) * SR)] if d else x[int(a * SR):]
        MANQUE.append(nom + " (remplacé par %s)" % vieux); return son(vieux, a, d)
    MANQUE.append(nom); return np.zeros((SR, 2))
MARQUES = {k: v for f_ in ("atelier", "dehors", "v2") if os.path.exists("%s/sons-%s.json" % (outils.SONS, f_)) for k, v in json.load(open("%s/sons-%s.json" % (outils.SONS, f_))).items()}
def marque(nom, cle, defaut): return MARQUES.get(nom, {}).get(cle, defaut)      # repères relevés dans le son par le preneur de son (traversée du bois, début de coupe…)
DOUX = 6500                                                                # l'aigu de la perceuse, adouci (premier ordre)
def perce(t, i, niv, nom="", avant=.56):
    """une morsure de mèche : elle touche le bois `avant` s plus tôt, la TRAVERSÉE tombe à l'instant t"""
    q = "perceuse-perce-%d" % i; tr = marque(q, "traversee", .5); a_ = max(0, tr - avant); x = sn(q, a_, None, "metal-barre-bois"); M.pose(fade(filt(x, None, DOUX, 1), .03, .05), t, niv, tr - a_, nom)
# ================================================================ balafon, marimba : vraies lames, accordées sur la musique
MUS = json.load(open(HM + "/musique.json")) if os.path.exists(HM + "/musique.json") else dict(tonique=62, temps=[0, 1])      # tonique (midi) et temps de la musique montée
TO = MUS["tonique"]; NOTES = {k: {int(a): b for a, b in v.items()} for k, v in json.load(open(ANCIENS + "/notes/notes.json")).items()}
def note(ins, midi, doux=1., tenue=None, chute=.35):
    f = 440 * 2 ** ((midi - 69) / 12); k = min(NOTES[ins], key=lambda m: abs(np.log2(NOTES[ins][m] / f))); x = pitch(lit("%s/notes/%s_%s.wav" % (ANCIENS, ins, k)), f / NOTES[ins][k]); EN_COURS.append("notes/" + ins)
    if doux < 1: x = filt(x, None, 900 + 7000 * doux ** 1.6, 1)
    return fade(x[:int(tenue * SR)] if tenue else x, .0005, min(chute, len(x) / SR * .6))
def lame(t, midi, niv, p=0., salle_=.28, longue=2.2, nom="", ins="balafon_soft", net=1., graine=5):
    """une lame de bois frappée, dans une petite pièce ; doublée d'une marimba une octave dessous quand elle est grave"""
    x = note(ins, midi, net); y = pan(x, p)
    if midi < 72: b = pan(note("marimba", midi - 12, .8, 1.8, .9), p * .5) * db(-9); n = max(len(x), len(b)); z = np.zeros((n, 2)); z[:len(y)] += y; z[:len(b)] += b; y = z
    M.pose(salle(y, longue, salle_, 3200, .012, 44 if ins == "balafon_soft" and midi == 74 else graine), t, niv, .012, nom, "effets", .1)      # le ré aigu est si court qu'on entend surtout la salle : celle-ci résonne sur la note, l'autre résonnait 15 centièmes trop bas
TB = np.array(MUS["temps"]); SOUS = np.unique(np.concatenate([a_ + (b_ - a_) * np.arange(4) / 4 for a_, b_ in zip(TB, TB[1:]) if b_ - a_ < 1.5]))
def cale(t, tol=.13): i = int(np.argmin(np.abs(SOUS - t))); return float(SOUS[i]) if abs(SOUS[i] - t) <= tol else t      # quart de temps le plus proche de la musique, à trois images près
TROUS_ = [57, 62, 64, 69, 71]                                              # les cinq trous de la planche : la ré mi la si ; le premier et le dernier : ré5, la note seule du morceau
# ================================================================ plan par plan
a, b = P("f01_meche", 0), FIN("f01_meche")
M.lit(filt(sn("perceuse-tourne", 0, None, "treuil"), None, DOUX, 1), a, P("f03_salle", 0) - .02, -34, .15, .04, [(0, -8), (1.25, -5), (1.35, 1), (3.0, 0), (3.4, -4), (5.0, -7), (11.5, -6), (12.6, -2), (14.7, -2), (15.2, -6), (16, -7)], "la perceuse tourne")
c_ = ge("f01_creve", 1.27); s_ = marque("perceuse-mord", "sortie", 2.45) - .25; M.pose(fade(filt(sn("perceuse-mord", s_ - c_, None, "metal-raclage"), None, DOUX, 1), .05, .1), c_, -25.5, c_, "la mèche mord le bois, de l'autre côté, et crève la planche"); e_ = marque("perceuse-perce-1", "traversee", .91); M.pose(fade(sn("perceuse-perce-1", 0, None, "objet-outils-bois")[int((e_ - .015) * SR):], .006, .09), c_, -22, .015, "le bois éclate"); M.pose(sn("copeaux", 0, None, "objet-outils-bois"), c_ + .01, -26.5, None, "les éclats retombent")
lame(ge("f01_rai", 3.20), 62, -18.5, .12, .34, 3.2, "le premier rai de lumière : une note seule, le bois d'abord"); lame(ge("f01_rai", 3.20) + .004, 74, -25, .12, .34, 3.)
for i, (q, m) in enumerate(zip([x for x in TB if 3.3 < x < 16], [62] * 4 + [64] * 4 + [66] * 4)): lame(q + g.normal(0, .009), m, np.interp(i, [0, 3, 11], [-23, -24.5, -26]) + g.normal(0, .8), .10, .30, 2.8, "le balafon double la note du morceau" if i == 0 else "")
M.lit(sn("nuit-loin", 0, None, "foret-tutu"), 2.4, P("f03_salle", 0), -40, 1.5, .05, [(2.4, 0), (5.0, 0), (5.1, 4), (11.5, 4), (11.6, 0)], "la nuit, dehors")
M.lit(son("lampe-bourdonnement"), P("f02_nuit", 0), P("f03_salle", 0), -47, .05, .05, None, "l'ampoule")
M.pose(sn("voiture-passe", 0, None, "piste-pneus-gravier"), P("f02_nuit", ge("f02_phares", 5.4)), -31, marque("voiture-passe", "attaque", 1.3), "une voiture passe, ses phares balaient le mur", fen=.3)
x_ = filt(sn("perceuse-mord", 0, None, "metal-raclage"), None, DOUX, 1); o_ = marque("perceuse-mord", "sortie", 2.45) - .25 - (ge("f02b_sortie", 3.917) - ge("f02b_contact", 1.917)); i_, k_ = int(1.05 * SR), int(.10 * SR); w_ = np.linspace(0, np.pi / 2, k_)[:, None]
j_ = i_ + int(o_ * SR); x_ = np.concatenate([x_[:i_], x_[i_:i_ + k_] * np.cos(w_) + x_[j_:j_ + k_] * np.sin(w_), x_[j_ + k_:]])      # l'effort est raccourci au milieu : il finit quand la mèche sort du bois
M.pose(x_, P("f02b_perce", ge("f02b_contact", 1.9)), -27.5, .0, "la mèche entre dans la planche"); M.pose(sn("copeaux", 0, None, "objet-outils-bois"), P("f02b_perce", 2.7), -31, None, "les copeaux tombent"); lame(cale(P("f02b_perce", ge("f02b_contact", 1.75))), 57, -24, .05, .3, 2.6, "la mèche touche : sa note")
M.pose(sn("copeau-pose", 0, None, "papier-envol"), P("f02b_perce", ge("f02b_copeau", 3.62)), -30, None, "un grand copeau saute")
a, b = P("f03_salle", 0), FIN("f03_salle")
M.lit(sn("salle-jour", 2, None, "salle-rumeur"), a, b, -35, .03, .03, [(a, 0), (P("f03_salle", 7), 0), (P("f03_salle", 8.3), -7), (b, -9)], "rumeur de la réunion"); M.lit(sn("mer-salle", 0, None, "mer-loin"), a, b, -42, .03, .03, None, "la mer")
M.pose(sn("papiers", 0, None, "papier-pile"), P("f03_salle", 2.1), -34, None, "papiers"); M.pose(son("objet-verre-bois"), P("f03_salle", 4.3), -33, None, "un verre")
for i, t in enumerate(ge("f03_voyants", [5.2, 5.48, 5.76, 6.04, 6.32])): M.pose(pan(sn("voyant" if i % 2 == 0 else "voyant-2", 0, None, "micro-touche"), -.3 + .12 * i), P("f03_salle", t), -32, None, "voyant %d" % (i + 1)); lame(cale(P("f03_salle", t), .10), [62, 64, 66, 69, 71, 74][i % 6], -29, -.3 + .12 * i, .3, 2., "", "marimba", .8)
M.pose(sn("copeau-pose", 0, None, "papier-feuille"), P("f03_salle", ge("f03_copeau", 8.6)), -29, None, "le copeau se pose devant la FEG")


def atelier(p, d=None): t = P(p, 0); f = t + d if d else FIN(p); M.lit(sn("nuit-loin", 3, None, "foret-tutu"), t, f, -38, .02, .02, None, ""); M.lit(son("lampe-bourdonnement", 2), t, f, -46, .02, .02, None, "")
def reunion(p, niv=-37): t = P(p, 0); M.lit(sn("salle-jour", 5 + 3 * len(M.ev) % 9, None, "salle-rumeur"), t, FIN(p), niv, .02, .02, None, ""); M.lit(sn("mer-salle", 1, None, "mer-loin"), t, FIN(p), -41, .02, .02, None, "")
atelier("f04_charniere"); M.pose(sn("charniere", 0, None, "loquet"), P("f04_charniere", ge("f04_choc", 3.3)), -25, None, "la charnière se referme"); reunion("f04b_mer", -40)
def petit_bois(r, bas=None, haut=None, d=.36): return filt(pitch(sn("cale-2", 0, d), r), bas, haut, 1)      # deux petits bois qui se touchent, plus graves ou plus aigus
for i, q in enumerate(ge("f04_coups", [])): M.pose(salle(petit_bois(.52, None, 1700), 1.3, .45, 1500, .015, 3 + i), P("f04_charniere", q), (-31, -30, -28)[i], None, "à côté, un coup de marteau : la charnière tremble" if i == 0 else "")
for i, q in enumerate(ge("f04c_tombe", [])): M.pose(petit_bois((2.1, 2.3, 2.45)[i], 700, None, .16), P("f04c_texte", q), (-33, -39, -43)[i], None, "le crayon retombe" if i == 0 else "")
for i, q in enumerate(ge("f06_bac", [])): M.pose(petit_bois(.72, None, 2600), P("f06_cale", q), (-30, -35)[i], None, "le bac s'assoit sur la cale" if i == 0 else "")
t = P("f04c_texte", 0); M.lit(sn("salle-jour", 9, None, "salle-rumeur"), t, FIN("f04c_texte"), -37, .02, .03, [(t, 0), (t + 5.8, -2), (t + 8.2, -14), (t + 10.3, -12), (t + 11.5, -6)], "la réunion se tait"); M.lit(sn("mer-salle", 4, None, "mer-loin"), t, FIN("f04c_texte"), -41, .02, .03, None, "")
M.pose(sn("crayon-trait", 0, None, "papier-pliage"), P("f04c_texte", ge("f04c_trait", 6.45)), -29.5, None, "le crayon barre une ligne"); M.pose(sn("crayon-ecrit", 0, None, "papier-feuille"), P("f04c_texte", ge("f04c_ecrit", 7.25)), -30.5, None, "et corrige")
for i, q in enumerate(ge("f04c_feuilles", [.8, 2.7])): M.pose(pan(son("papier-feuille"), -.4 + .8 * i), P("f04c_texte", q), -34, None, "une feuille glisse vers les autres")
atelier("f05_prise"); M.pose(sn("prise", 0, None, "objet-outils-bois"), P("f05_prise", ge("f05_pose", .12)), -26, None, "la fiche"); reunion("f05b_table"); atelier("f06_cale"); M.pose(sn("cale", 0, None, "objet-outils-bois"), P("f06_cale", ge("f06_pose", .40)), -26, marque("cale", "pose", .397), "la cale"); reunion("f06b_table"); M.pose(sn("cale", 0, .36, "objet-outils-bois"), P("f06b_table", ge("f06b_touche", 1.0)), -31, None, "la seconde cale monte sur la première"); M.pose(sn("cale-2", 0, None, "objet-ceramique-bois"), P("f06b_table", ge("f06b_pose", 1.92)), -25, None, "à deux, elles font la bonne hauteur")
atelier("f07_points"); t = P("f07_points", 0); M.lit(filt(sn("perceuse-tourne", 4, None, "treuil"), None, DOUX, 1), t, FIN("f07_points"), -41, .6, .5, None, "la perceuse")
for i, q in enumerate((2.30, 5.45, 8.65, 12.25, 13.50)): perce(t + q, (1, 3, 2, 4, 1)[i], -28, "trou %d" % (i + 1)); lame(cale(t + q + (.18 if i in (1, 2) else 0)), TROUS_[i], -21, .1 + .06 * i, .30, 2.8, "sa note")      # trous 2 et 3 : la note attend la lumière
atelier("f08_mur"); M.pose(sn("telephone-pose", 0, None, "objet-outils-bois"), P("f08_mur", ge("f08_clac", 3.5)), -22, None, "le téléphone se cale parmi les outils")
for p in ("f09_guide", "f10_cv", "f11_salles"): atelier(p)
for i, q in enumerate(ge("f09_touches", [2.1, 3.5])): M.pose(sn("toucher", 0, None, "micro-touche"), P("f09_guide", q), -32, None, "un doigt sur l'écran")
M.pose(sn("tablier", 0, None, "pas-couloir"), P("f10_cv", ge("f10_arrive", 2.6)), -33, None, "quelqu'un arrive et se met au travail", fen=.3); M.pose(sn("toucher", 0, None, "micro-touche"), P("f11_salles", ge("f11_bouton", 2.3)), -29, None, "réserver")
r1, r2 = sn("rabot", 0, 1.78, "papier-envol"), sn("rabot-2", .55, 1.42, "papier-envol"); r2 = r2 * db(niveau(r1[-SR:], .4) - niveau(r2[:SR], .4)); c_ = int(.28 * SR); w_ = np.linspace(0, 1, c_)[:, None]; r1[-c_:] = r1[-c_:] * np.cos(w_ * np.pi / 2) + r2[:c_] * np.sin(w_ * np.pi / 2)
M.pose(filt(np.concatenate([r1, r2[c_:]]), None, 5200, 1), P("f11_salles", ge("f11_rabot", 3.8)), -27, marque("rabot", "debut_coupe", .257), "un seul long coup de rabot", fen=.3)      # la belle passe dure 2,7 s à l'image : deux vrais coups raccordés
M.pose(filt(sn("rabot-2", 0, None, "papier-envol"), None, 2600, 1), P("f11_salles", ge("f11_passe", 1.46)), -37, marque("rabot-2", "debut_coupe", .328), "derrière, il rabote", fen=.3)
t = P("f12_juin", 0); T2, T3, T4 = t + JA, t + JB, P("f12g_declaration", 0); M.lit(sn("salle-jour", 0, None, "salle-rumeur"), t, FIN("f12g_declaration"), -33, .03, .03, [(t, 0), (T2, 0), (T2 + .02, -5), (T3, -5), (T3 + .02, 0), (T4 - .02, 0), (T4 + .02, -4)], "le Haut Conseil : beaucoup de monde"); M.lit(sn("mer-salle", 2, None, "mer-loin"), t, FIN("f12g_declaration"), -42, .03, .03, None, "")
for x_ in (-.12, .12): M.pose(pan(sn("voyant", 0, None, "micro-touche"), x_), t + ge("f12a_voyants", 1.95) + .02 * (x_ > 0), -30, None, "deux voyants ensemble")
q = cale(t + ge("f12a_voyants", 1.95)); lame(q, 62, -24, -.1, .3, 2.4, "deux notes ensemble", "marimba"); lame(q, 69, -24, .1, .3, 2.4, "", "marimba")
M.pose(sn("rapport-glisse", 0, None, "papier-pile"), T2 + ge("f12b_rapport", 1.0), -24, marque("rapport-glisse", "arret", .69), "le rapport glisse et s'arrête")
for i, q in enumerate(ge("f12b_nuits", [3.04, 3.63, 4.21])): M.pose(sn("jour-passe"), T2 + q, -31, .42, "une nuit passe", fen=.2); lame(cale(T2 + q, .10), [66, 69, 71][i], -27, -.4 + .4 * i, .35, 2., "la date change : 23, 24, 25 juin" if i == 0 else "", "marimba", .7)
E = json.load(open(B + "/plans/f12_eclats.json")) if os.path.exists(B + "/plans/f12_eclats.json") else None
def eclats():
    """les 40 éclats des voyants (5 vagues de 8 micros, de gauche à droite) : [(seconde dans f12c, vague 0-4, micro 0-7)]"""
    if E is None: return [(.80 + 1.7 * k / 39, k // 8, k % 8) for k in range(40)]
    return [((q["image_f12c"] - 1) / 24, q["vague"] - 1, q["micro"] - 1) for q in E["eclats"]]
GA = [57, 59, 62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86]                  # si la ré mi fa♯ : juste partout
for k, (q, v_, m) in enumerate(eclats()): lame(T3 + q, [57, 59, 62, 64, 69, 71, 74, 76, 81, 83, 86, 88][v_ + m], -30 + 4 * k / 39, -.6 + 1.2 * m / 7, .28, 1.6, "quarante notes pour quarante recommandations" if k == 0 else "", "marimba" if k % 3 else "balafon_soft", .9)
g1, g2 = ge("f12g_glisse", [.17, 1.04]); M.pose(pan(sn("feuille-glisse-2", 0, None, "papier-feuille"), -.10), T4 + g1, -29, None, "la Déclaration sort de dessous le rapport du forum"); M.pose(sn("feuille-aligne", 0, None, "papier-pile"), T4 + g2, -31, marque("feuille-aligne", "attaque", None), "elle s'arrête dans la lumière"); lame(cale(T4 + g2), 57, -25, .1, .32, 2.8, "sa note")
# ---- les mesures : les jouets de bois du menuisier ; chaque chose arrivée sonne une des notes des recommandations
t = P("f12d_route", 0); atelier("f12d_route"); SO, AR = ge("f12d_sortie", 2.6), ge("f12d_arret", 6.2)
M.pose(fade(sn("jouet-roule", 0, SO + .12, "glisse-bois"), .06, .12), t, -29, 0., "un petit camion de bois roule sur la feuille"); d_ = max(0., SO - 3 * .6545); M.pose(fade(filt(sn("jouet-roule", d_, min(4. - d_, AR - SO + .05), "glisse-bois"), None, 2600, 1), .10, .90), t + SO - .03, -30.5, 0., "il quitte la feuille : les roues de bois continuent"); M.pose(fade(filt(sn("jouet-sciure", 0, AR - SO + .05, "copeaux"), None, 3200, 1), .10, .90), t + SO - .03, -35, 0., "dans la sciure")      # d_ : trois tours de roue plus tôt, donc en phase
M.pose(sn("jouet-arret", 0, None, "objet-outils-bois"), t + AR, -26, marque("jouet-arret", "attaque", None), "il s'arrête à Libreville"); lame(cale(t + SO), 62, -25, -.2, .32, 2.6, "la route continue pour de vrai : sa note"); lame(cale(t + AR), 64, -23, .15, .32, 2.6, "arrivé : la note suivante")
t = P("f12e_bateau", 0); atelier("f12e_bateau"); Q_ = ge("f12e_quai", 3.2); M.pose(fade(filt(sn("vague-copeaux", 0, None, "copeaux"), None, 3500, 1), .08, .3), t + .05, -32, 0., "une mer de copeaux"); M.pose(sn("quai", 0, None, "charniere"), t + Q_, -25, marque("quai", "attaque", None), "le petit cargo touche le quai"); lame(cale(t + Q_), 69, -23, .1, .32, 2.6, "arrivé par la mer : sa note")
t = P("f12f_feuille", 0); atelier("f12f_feuille")
for i, q in enumerate(ge("f12f_glisse", [.90, 1.25, 1.55])): M.pose(pan(sn("feuille-glisse-%d" % (i + 1), 0, None, "papier-feuille"), -.35 + .35 * i), t + q, -31, None, "les feuilles glissent l'une vers l'autre" if i == 0 else "")
for i, q in enumerate(ge("f12f_tocs", [1.45, 1.95])): M.pose(sn("toc-%d" % (i + 1), 0, None, "cale-2"), t + q, -26, marque("toc-%d" % (i + 1), "attaque", None), "les contrôleurs se rejoignent : toc, toc" if i == 0 else ""); lame(cale(t + q, .10), (66, 69)[i], -27, -.15 + .3 * i, .3, 2., "", "marimba", .8)
q = ge("f12f_une", 3.05); M.pose(sn("feuille-aligne", 0, None, "papier-pile"), t + q, -26, marque("feuille-aligne", "attaque", None), "trois feuilles n'en font plus qu'une"); lame(cale(t + q), 71, -23, 0, .34, 2.8, "sa note, la plus haute")
atelier("f13_dernier"); t = P("f13_dernier", 0); M.lit(filt(sn("perceuse-tourne", 6, None, "treuil"), None, DOUX, 1), t, t + 6.62, -38.5, .1, .14, None, "la perceuse, une dernière fois"); M.pose(fade(sn("perceuse-arret", 0, None, "treuil"), .10, .3), t + 6.48, -34.5, 0., "le moteur s'arrête"); L13 = ge("f13_lumiere", 5.16); perce(t + 5.0, 3, -26, "le dernier trou")
lame(cale(t + L13), 62, -19, 0, .36, 3.4, "sa note : la même qu'au début"); lame(cale(t + L13) + .004, 74, -24, 0, .36, 3.4)
t = P("f14_lampe", 0); C = ge("f14_clic", 2.1); M.lit(sn("nuit-loin", 0, None, "foret-tutu"), t, FIN("f15_gabon"), -38, .05, .3, [(t, 0), (t + C, 0), (t + C + .5, 5), (t + C + 3, 3), (FIN("f15_gabon") - 8, 0), (FIN("f15_gabon"), -4)], "il ne reste que la nuit"); M.lit(son("lampe-bourdonnement"), t, t + C + .02, -44, .02, .02, None, ""); M.pose(sn("chainette", 0, None, "interrupteur-lampe"), t + C, -25, None, "la chaînette : clic")
t = P("f15_gabon", 0); M.pose(sn("torche", 0, None, "interrupteur-lampe"), t + .45, -30, None, "la petite lampe du téléphone"); lame(t + .50, 62, -19, -.1, .42, 3.6, "un point, tout seul : la même note qu'au début"); lame(t + .505, 74, -24, -.1, .42, 3.6)
Q = json.load(open(HM + "/points.json"))[1:]; h0 = min(q["y"] for q in Q); h1 = max(q["y"] for q in Q); der = -1
for k, q in enumerate(Q):                                                  # une pluie de lames : plus le point est haut sur la carte, plus la note est haute ; à gauche ce qui est à gauche
    s_ = q["s"] + g.uniform(0, 1 / 24); deg = int(round((1 - (q["y"] - h0) / (h1 - h0)) * 12)); grain = s_ - der < .034; der = s_
    lame(t + s_, GA[deg], (-33 if grain else -27) + 3 * k / len(Q), -.85 + 1.7 * q["x"], .34, 2.4, "la pluie de points" if k == 0 else "", ("balafon_soft", "marimba", "kalimba")[k % 3], .9)
for m_, q, n_ in ((50, 0, -22), (57, .03, -25), (62, .06, -25), (66, .09, -26)): lame(MUS.get("grand_accord", t + 6.74) + q, m_, n_, 0, .4, 3.6, "le pays entier : le grand accord" if q == 0 else "", "marimba")
lame(cale(t + 13.5), 69, -29, 0, .4, 3., "et la FEG ?", "marimba", .7)
t = P("f17_table", 0); M.lit(sn("salle-soir", 0, None, "salle-rumeur"), t, FIN("f17_table") + .9, -34, .05, 1.2, None, "une grande tablée, le soir"); a_ = marque("chaise-glisse", "arret", 1.146); x_ = sn("chaise-glisse", 0, None, "objet-outils-bois"); n_ = niveau(x_, .2); i_ = int((a_ - .03) * SR); k_ = int(.03 * SR); c1, c2 = x_[:i_ + k_].copy(), x_[i_:].copy(); c1[-k_:] *= np.linspace(1, 0, k_)[:, None]; c2[:k_] *= np.linspace(0, 1, k_)[:, None]
M.pose(c1, t + ge("f17_arrivee", 6.2), -30 + niveau(c1, .2) - n_, a_, "la chaise glisse", fen=.2); M.pose(c2, t + ge("f17_arrivee", 6.2), -20 + niveau(c2, .2) - n_, .03, "et prend sa place", fen=.2)
t = P("f18_charles", 0); M.lit(sn("mer-salle", 3), t, FIN("f18_charles"), -40, .1, .1, None, "la mer, le soir")
t = P("f19_place", 0); M.lit(sn("matin", 0, None, "oiseaux-matin"), t, FIN("f19_place") + .02, -36, .3, .06, None, "le matin"); M.lit(sn("salle-jour", 3, None, "salle-rumeur"), t, FIN("f19_place"), -41, .3, .3, None, ""); M.pose(sn("voyant", 0, None, "micro-touche"), t + ge("f19_voyant", 5.8), -28, None, "votre micro s'allume"); lame(cale(t + ge("f19_voyant", 5.8)), 69, -26, 0, .3, 2.4, "", "marimba"); M.pose(sn("chaise-craque", 0, None, "objet-outils-bois"), t + ge("f19_assis", 8.35), -28, None, "on s'assoit", fen=.2)
# ---- la nuit du réveillon : l'atelier, le quartier au loin, la lampe qui écrit 2027
t = P("f21_voeux", 0); L21 = ge("f21_lampe", 1.30); AUBE = FIN("f21_voeux"); M.lit(sn("nuit-loin", 5, None, "foret-tutu"), t, AUBE + .35, -38, .10, .7, None, "la nuit du réveillon"); M.pose(sn("torche", 0, None, "interrupteur-lampe"), t + L21 - .02, -27, None, "clic : la petite lampe")
if os.path.exists(outils.SONS + "/fete-loin.wav"): M.lit(sn("fete-loin"), t, AUBE + .35, -36.5, .6, 1.2, None, "le quartier fait la fête, au loin")
if os.path.exists(outils.SONS + "/feux-loin.wav"):
    x_ = sn("feux-loin"); C_ = marque("feux-loin", "bouquets", []); N_ = marque("feux-loin", "coups", []) + marque("feux-loin", "doubles", []); B_ = ge("f21_feux", [])
    if C_ and B_:                                                          # un coup sourd par bouquet vu dans la fenêtre, un peu en retard sur la lumière, comme tout ce qui est loin
        for i, q in enumerate(B_): c_ = C_[i % len(C_)]; suiv = min([v_ for v_ in N_ if v_ > c_ + .4] or [len(x_) / SR]); M.pose(pan(fade(x_[int(max(0, c_ - .05) * SR):int(min(suiv - .05, c_ + 3.) * SR)], .02, .6), -.35), t + q + .55, -28, .05, "un feu d'artifice, au loin" if i == 0 else "", fen=.4)
    else: M.lit(x_, t, AUBE + .3, -37, .1, 1.5, None, "un feu d'artifice, très loin")
    if B_ and os.path.exists(outils.SONS + "/feux-clairs.wav"):            # la même chose par la fenêtre : le claquement et la pluie d'or, ce qu'un téléphone laisse passer
        y_, K_ = sn("feux-clairs"), marque("feux-clairs", "bouquets", [])
        for i, (q, c_) in enumerate(zip(B_, K_)): suiv = min([v_ for v_ in K_ if v_ > c_ + .4] or [len(y_) / SR]); M.pose(fade(y_[int(max(0, c_ - .05) * SR):int(min(suiv - .05, c_ + 3.) * SR)], .02, .6), t + q + .55, -32 if 9 < q < 9.6 else -29, .05, "sa pluie d'or" if i == 0 else "", fen=.4)      # celui du grand accord : plus doux, Charles reprend la parole juste après
for m_, q, n_ in ((50, 0, -23), (57, .03, -25), (62, .06, -24), (66, .09, -26), (69, .12, -27), (74, .15, -27)): lame(MUS["accord_2027"] + q, m_, n_, -.2 + .08 * (q / .03), .42, 3.6, "2027 s'allume : tous les points d'un coup" if q == 0 else "", "marimba")
for i, q in enumerate(ge("f21_textes", [2.4, 7.9, 9.4])): lame(cale(t + q), (69, 71, 74, 69, 71, 74)[i % 6], -30, .1, .4, 2.6, "les mots s'écrivent" if i == 0 else "", "marimba", .7)
# deux joueurs sur le même balafon, comme dans les orchestres de xylophones du pays : la main grave en trois-trois-deux, la main aiguë dans les trous ; un accord du morceau par temps ; ils s'effacent pour la voisine et s'éteignent avant la dernière seconde
AC_ = [(62, 69, 66), (62, 66, 69), (57, 64, 69), (57, 69, 71), (62, 66, 69), (62, 66, 69), (62, 66, 71), (57, 62, 66)] + [(62, 69, 66), (62, 66, 71), (64, 69, 71), (57, 69, 71), (57, 64, 69), (62, 66, 69), (62, 66, 69), (57, 61, 64), (62, 66, 69), (62, 66, 69), (62, 64, 69), (62, 66, 69)]; TF = [x for x in TB if x > MUS["accord_2027"] - .1]
DOS = ([0] + [x_ + 1 / 3 for x_ in (1.0, 1.7, 1.9, 3.3, 3.5, 4.4, 5.3, 5.5, 7.4, 7.7, 8.8, 9.0, 9.5, 9.75, 14.3, 14.6, 15.6, 15.9, 16.8, 17.1, 18.6, 20.6)], [-29, -28, -28, -32, -32, -29, -28.5, -29, -35, -35, -31, -30, -26, -27, -33, -33, -27.5, -27, -31, -30, -25.5, -27, -35])      # niveau selon l'instant du plan : plus bas sous chaque phrase, plus présent dans les trous
for k, (b_, e_) in enumerate(zip(TF, TF[1:])):
    if k >= len(AC_): break
    for s_ in range(4):
        q, c_ = k % 2 * 4 + s_, AC_[k]; t_ = b_ + (e_ - b_) * s_ / 4 + g.normal(0, .006); n_ = np.interp(t_ - t, *DOS) + g.normal(0, .7)
        if q in (0, 3, 6): lame(t_, c_[{0: 0, 3: 1, 6: 2}[q]], n_ + .5, -.22, .34, 2.4, "le balafon de fête, à deux" if k == 0 and s_ == 0 else "", "balafon_soft", .9)
        else: lame(t_, {1: c_[1] + 12, 2: c_[2] + 12, 4: c_[1] + 12, 5: c_[0] + 24, 7: c_[2] + 12}[q], n_ - 1.5, .24, .34, 2.2, "", "balafon_soft", .9)
lame(TF[len(AC_)], 74, -31, 0., .42, 3.2, "", "marimba", .8)
for t0_, notes_, n_ in ((MUS["accord_2027"], (74, 81, 86, 90), -29.5), (MUS["accord_reponse"], (74, 81, 86), -33), (MUS["accord_final"], (74, 78, 81, 86, 90), -28.5), (TF[len(AC_)] + .02, (86,), -37)):      # un éclat de petites cloches quand 2027 s'allume, et au dernier accord
    for i, m_ in enumerate(notes_): lame(t0_ + .05 * i, m_, n_ - .6 * i, .1 + .08 * i, .45, 3.4, "des petites cloches" if i == 0 and t0_ == MUS["accord_2027"] else "", "handchimes", .9)
# ---- le matin, la page du président : c'est la fin du film (version 4)
t = P("f20_president", 0); M.lit(sn("matin", 0, None, "oiseaux-matin"), t - .25, DUR, -37, .9, 1.6, [(t, 0), (t + 12.5, 0), (t + 14, -2)], "le jour s'est levé")
for m_, q, n_ in ((50, 0, -25), (57, .03, -27), (62, .06, -26), (66, .09, -28)): lame(MUS["accord_mur"] + q, m_, n_, -.1 + .06 * (q / .03), .40, 3.4, "le soleil gagne le mur" if q == 0 else "", "marimba")
for q, m_ in ((14.75, 69), (15.45, 71)): lame(cale(t + q), m_, -30, .1, .4, 2.6, "les mots s'écrivent" if m_ == 69 else "", "marimba", .7)
for m_, q, n_ in ((50, 0, -24), (57, .03, -26), (62, .06, -25), (66, .09, -27), (69, .12, -28), (74, .15, -28)): lame(MUS["fin_accord"] + q, m_, n_, -.2 + .08 * (q / .03), .44, 4.2, "le dernier accord du film" if q == 0 else "", "marimba")
for i, m_ in enumerate((74, 78, 81, 86, 90)): lame(MUS["fin_accord"] + .05 * i, m_, -28.5 - .6 * i, .1 + .08 * i, .45, 3.8, "", "handchimes", .9)
# ================================================================ les dates posées sur les images (version 3) : quand le point d'or s'arrête, une petite note, celle que la musique joue à cet instant (ré, mi ou fa dièse) ; rien là où un geste a déjà la sienne
import etiquettes as ETQ
NOTE_ = {"2": 78, "3": 76, "4": 76, "5a": 74, "5b": 76, "6": 76, "7": 74, "9": 76, "11": 74, "13": 76, "14": 76, "16": 76, "17": 74}
for i_, e_ in enumerate(getattr(ETQ, "plan_de", None) and ETQ.ETI or []):
    if e_["n"] in NOTE_: lame(cale(ETQ.plan_de(i_)["t0"] + .42, .10), NOTE_[e_["n"]], -31, {"g": -.35, "d": .35}.get(e_["cale"][0], 0.), .36, 2.4, "une date se pose sur l'image" if e_["n"] == "2" else "", "marimba", .7)
# ================================================================ voix
mt = pyln.Meter(SR); w = lit(A.voix + "/voix.wav")[:M.n]; w = np.pad(w, ((0, M.n - len(w)), (0, 0))); w *= db(-17. - mt.integrated_loudness(w)); v = lit(A.voix + "/voisine.wav")[:M.n]; v = np.pad(v, ((0, M.n - len(v)), (0, 0)))
i_ = int((P("f21_voeux", 0) - .5) * SR); v1, v2 = v.copy(), v.copy(); v1[i_:] = 0; v2[:i_] = 0; v1 = salle(filt(filt(v1, 180, 3000, 2), None, 3600, 1), .7, .18, 1800, .006, 9)[:M.n]; v1 *= db(-19.5 - niveau(v1, .4)); v2 = salle(filt(filt(v2, 170, 5200, 1), None, 6500, 1), .6, .14, 2400, .006, 9)[:M.n]; v2 = v2 * db(-16.5 - niveau(v2, .4)) if np.abs(v2).max() > 0 else v2; v = v1 + v2; cle = w + v * db(5); cle2 = w + v1 * db(5) + v2; del v1, v2      # cle2 : la réplique du dernier soir compte pour ce qu'elle est (comptée plus forte, la musique lui laissait trop peu de place)
#     # la voisine : derrière le mur, sourde, mais on la comprend ; à la fenêtre, le dernier soir, plus proche
# ================================================================ musique
mu = np.zeros((M.n, 2))
if not A.sans_musique and os.path.exists(HM + "/musique.flac"): mu = lit(HM + "/musique.flac")[:M.n]; mu = np.pad(mu, ((0, M.n - len(mu)), (0, 0)))
niv = lambda y, d: -.691 + 10 * np.log10(signal.fftconvolve((pondere(y) ** 2).sum(1), np.ones(int(d * SR)) / int(d * SR), "same").clip(0)[::480] + 1e-12)
if np.abs(mu).max() > 0:                                                    # le morceau va de −43 à −10 LUFS : on le ramène vers la courbe voulue (niveau sans voix), lentement, en gardant ses élans
    AV, A7, AR, AF, FA, F20 = MUS["accord_mur"], MUS["accord_2027"], MUS["accord_reponse"], MUS["accord_final"], MUS["fin_accord"], P("f20_president", 0)
    CIBLE = [(V1(t_), v_) for t_, v_ in [(0, -28.5), (4.6, -28.5), (5.4, -31), (15.5, -30), (18, -27.5), (32, -27), (47, -26.5), (68, -26), (83, -25.5), (85.5, -23.5), (89.5, -23.5), (91, -24.7), (102, -24.5)]] + [(106, -24.5), (110.5, -24.5), (112, -23.5), (V1(102.6) - 1.5, -23.5)] + [(V1(t_), v_) for t_, v_ in [(103.5, -24.5), (109, -24), (112.1, -21), (116.8, -26), (119.0, -21), (120.6, -17), (121.0, -14.5), (122.4, -15.5), (124.0, -18.5), (128.3, -19), (128.8, -16), (132, -18), (134.5, -20.5), (137, -22), (141, -24), (144.5, -25), (149, -24)]] + [(A7 - 3.9, -24), (A7 - 1.6, -21.5), (A7 - .4, -21), (A7, -15), (A7 + 1.6, -16.5), (A7 + 4., -20), (AR - .4, -20.5), (AR, -17.5), (AR + 2.5, -20.5), (AF - .6, -20.5), (AF, -17), (AF + 2.2, -20.5), (F20, -23), (F20 + 1.5, -24), (AV - .8, -24), (AV, -17), (AV + 2., -18.5), (FA - .6, -19), (FA, -16), (DUR, -20)]      # version 4 : la nuit du réveillon, puis la page du président ; rien n'est dit après AV : la musique porte le logo, l'invitation et la fin
    tt = np.arange(M.n // 480 + 1) * .01; src = niv(mu, 4.)[:len(tt)]; src = np.pad(src, (0, len(tt) - len(src)), "edge"); q_ = np.interp(tt, *zip(*CIBLE)) - src; z_ = src > -60; q_ = np.interp(tt, tt[z_], q_[z_]).clip(-9, 15)
    k_ = np.exp(-.5 * (np.arange(-300, 301) / 110.) ** 2); q_ = np.convolve(np.pad(q_, 300, "edge"), k_ / k_.sum(), "valid"); mu = mu * db(np.interp(np.arange(M.n) / SR, tt, q_))[:, None]
    for a_ in (MUS["grand_accord"], MUS["accord_table"], A7, AR, AV, FA): i_, j_ = int((a_ - .05) * SR), int((a_ + 1.1) * SR); lo = filt(mu[i_ - SR:j_ + SR], None, 90)[SR:SR + j_ - i_]; mu[i_:j_] -= lo * (.40 * np.hanning(j_ - i_) ** .3)[:, None]      # les coups graves : adoucis
    sous_ = np.interp(np.arange(len(niv(mu, 1.2))) * .01, [0, V1(118.5), V1(119.5), V1(123.5), V1(125), V1(134), V1(137), A7 - 1., A7, AF + 2.5, F20, DUR], [-26, -26, -22.5, -22.5, -24, -24, -26, -26, -23.5, -23.5, -26, -26])      # sous la voix, la musique vise -26 LUFS ; moins bas au grand accord et devant la table, où elle porte l'image
    red = np.clip(niv(mu, 1.2) - sous_, 1., 11.) * np.maximum(parle(cle, avance=.22), 0); red = suiveur(red, .16, .80); mu = mu * db(-np.interp(np.arange(M.n), np.arange(len(red)) * 480, red))[:, None]
def creux(pts, r):
    """gain (dB) en creux : [(début, fin, dB)], bords adoucis sur r secondes"""
    tt_ = np.arange(M.n) / SR; e = np.zeros(M.n)
    for a_, b_, d_ in pts: i_, j_ = max(0, int((a_ - .01) * SR)), int((b_ + .01) * SR); e[i_:j_] += d_ * np.clip(np.minimum((tt_[i_:j_] - a_) / r, (b_ - tt_[i_:j_]) / r), 0, 1)
    return db(e)[:, None]
ph = lambda x, av, ap_, d: (phrase(x)[0] - av, phrase(x)[1] + ap_, d)
if np.abs(mu).max() > 0: mu = mu * creux([ph("Tous les points", .19, .16, -3.5), ph("c’est un pays", .29, .25, -5), (phrase("à réserver")[0] - .17, phrase("Du temps rendu")[1] + .16, -3), ph("des outils", .18, .15, -2), ph("Plus de mille", .14, .11, -3), ph("et chacune", .19, .15, -3)], .15)
if np.abs(mu).max() > 0:                                                    # juin et la fin (version 3) : la musique s'écarte davantage, d'un seul geste par groupe de phrases
    mu = mu * creux([(phrase("En juin, avec")[0] - .30, phrase("le Conseil des ministres approuvait")[1] + .25, -3), (phrase("Son président")[0] - .30, phrase("Son président")[1] + .25, -1.5), (phrase("Puis son forum")[0] - .30, phrase("et ses quarante")[1] + .25, -2.5), (phrase("pour garantir")[0] - .35, phrase("pour garantir")[1] + .25, -3), (phrase("De notre table")[0] - .30, phrase("et bonne année")[1] + .25, -3), (phrase("Une chaise de plus")[0] - .35, phrase("pour garantir")[1] + .30, -4.5),
                     (phrase("Une chaise de plus")[0] - .35, phrase("Une chaise de plus")[1] + .25, -3), (phrase("Rendez-vous en 2027")[0] - .35, phrase("Rendez-vous en 2027")[1] + .25, -4)], .28)
BRUITS = [ph("Puis son forum", .10, .04, -3), ph("et ses quarante", .10, .10, -5.5), ph("pour garantir", .15, .15, -3), ph("Tous les points", .19, .16, -4), (phrase("Le tout sans")[0] - .06, phrase("Du temps rendu")[1] + .16, -4)]
# version 4 : le dernier accord s'éteint tout seul, sa salle est déjà dans musique.flac (montage/musique.py) ; en remettre une ici faisait un palier, puis une chute
amb, fx = baisse(filt(M.bus["ambiances"], 26), cle, 4.), baisse(filt(M.bus["effets"], 26) * creux(BRUITS, .06), cle, 2.5, .06, .30, .03); M.bus.clear(); tout = amb + fx + mu; GAIN = [gains_voix(amb, tout, cle2, 10., .08, .05), gains_voix(fx, tout, cle2, 6., .0, .06), gains_voix(mu, tout, cle2, 7., .10, .09, .40)]; amb, fx, mu = (degage(x, q) for x, q in zip((amb, fx, mu), GAIN)); del tout, GAIN, cle, cle2
# ================================================================ sortie
vo = w + v; del w, v; mix = vo + amb + fx + mu; gain = A.lufs - mt.integrated_loudness(mix)
for _ in range(3): y, _r = limiteur(mix * db(gain), -1.7); gain += A.lufs - mt.integrated_loudness(y)
y, reduc = limiteur(mix * db(gain), -1.7); y = fade(y, .002, .55); sf.write(A.sortie, y, SR, subtype="PCM_24"); os.makedirs(A.pistes, exist_ok=True)
for n_, x in (("voix", vo), ("musique", mu), ("effets", fx), ("ambiances", amb)): sf.write("%s/%s.wav" % (A.pistes, n_), x * db(gain), SR, subtype="PCM_24")
json.dump(dict(gain=gain, evenements=sorted([e for e in M.ev if e["nom"]], key=lambda e: e["t"]), sons=sorted(UTIL)), open(A.pistes + "/evenements.json", "w"), ensure_ascii=False, indent=1)
import resource; print("mémoire au plus : %d Mo" % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)); print("durée %.3f s | intégré %.2f LUFS | crête vraie %.2f dBTP | gain %.1f dB | limiteur au plus %.1f dB | %d sons posés | %.0f s de calcul" % (len(y) / SR, mt.integrated_loudness(y), crete_vraie(y), gain, reduc, len(M.ev), time.time() - T0)); print("sons absents ou remplacés :", "; ".join(sorted(set(MANQUE))) or "aucun")
for p, _ in PLANS: s = slice(int(D[p][0] * SR), int(FIN(p) * SR)); print("%-14s %6.2f" % (p, D[p][0]), "  ".join("%s %6.1f" % (q, niveau_moyen(x[s]) + gain) for q, x in (("voix", vo), ("amb", amb), ("effets", fx), ("musique", mu), ("total", mix))))
