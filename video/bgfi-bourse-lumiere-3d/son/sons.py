"""sons.py [nom…] : prépare les sons vrais du film (coupe, nettoie, accorde) depuis les enregistrements libres téléchargés dans dl/, et les écrit dans sons/. Sans nom : tout refaire.
Chaque recette dit d'où vient le son ; sons/sons.json garde la source pour LICENCES-SON.md."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
attend_memoire()
DL = os.path.normpath(H + "/../dl"); os.makedirs(SONS, exist_ok=True); FJ = SONS + "/sons.json"; J = json.load(open(FJ)) if os.path.exists(FJ) else {}
ORDRE = {"C": 0, "Cd": 1, "D": 2, "Dd": 3, "E": 4, "F": 5, "Fd": 6, "G": 7, "Gd": 8, "A": 9, "Ad": 10, "B": 11}
def ecrit(nom, x, source, fait, crete_=-3.0):
    x = x * db(crete_ - crete(x)); sf.write(SONS + "/" + nom + ".wav", x, SR, subtype="PCM_24"); J[nom] = dict(source=source, fait=fait, duree=round(len(x) / SR, 2)); print("%-26s %5.2f s  attaque %.3f  niveau max %.1f  moyen %.1f" % (nom, len(x) / SR, attaque(x), niveau(x), niveau_moyen(x)))
def source(nom):
    d = DL + "/son3_" + nom; return lit(d + "/" + next(f for f in sorted(os.listdir(d)) if f.startswith("original")))
# ---------------------------------------------------------------- notes d'instruments (Versilian Community Sample Library, CC0) : lames de marimba et de balafon, languette de kalimba, vibraphone
JEU = {"marimba": ("vcsl_lames", 75), "balafon_soft": ("vcsl_lames", 130), "kalimba": ("vcsl_lames", 120), "vibraphone_soft": ("vcsl_graves", 90), "vibraphone_bowed": ("vcsl_graves", 120), "tubularbells": ("vcsl_graves", 90), "handchimes": ("vcsl_graves", 110)}
def juste(x, attendu):
    """hauteur réelle de la note, au centième de demi-ton"""
    m = x.mean(1); i = int((attaque(x, .2) + .03) * SR); y = m[i:i + int(.6 * SR)]; y = np.pad(y, (0, max(0, 4800 - len(y)))); F = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 19)); f = np.fft.rfftfreq(1 << 19, 1 / SR); s = np.where((f > attendu * .94) & (f < attendu * 1.065))[0]; return float(f[s[np.argmax(F[s])]])
def notes():
    N = {}
    for ins, (dos, bas) in JEU.items():
        d = DL + "/son3_" + dos; N[ins] = {}
        for p in sorted(os.listdir(d)):
            m = re.match(ins + r"__([A-G]d?)(\d)\.wav$", p)
            if not m: continue
            midi = ORDRE[m[1]] + 12 * (int(m[2]) + 2); at = 440 * 2 ** ((midi - 69) / 12); x = lit(d + "/" + p); f = juste(x, at)
            if abs(12 * np.log2(f / at)) > .7: continue
            i = max(0, int((attaque(x, .12) - .012) * SR)); x = filt(x[i:], bas if at > 160 else 45, None, 4 if at > 160 else 2)
            if ins == "marimba": x = filt(x, min(at * .55, 400), None, 4)                           # le studio gronde sous les notes aiguës, jouées très doucement
            x = fade(x[:int(9 * SR)], .001, min(.4, len(x) / SR * .3)); o = "%s_%d" % (ins, midi); sf.write(SONS + "/notes/" + o + ".wav", x * db(-6 - crete(x)), SR, subtype="PCM_24"); N[ins][midi] = round(f, 2)
    json.dump(N, open(SONS + "/notes/notes.json", "w"), indent=0); print({k: sorted(v) for k, v in N.items()})
R = {"notes": notes}
def recette(f): R[f.__name__.replace("_", "-")] = f; return f
# ---------------------------------------------------------------- nettoyage
def debruit(x, ref, force=14.0, n=2048):
    """retire le fond régulier d'une vieille bande : `ref` = un passage où il est seul ; force = baisse la plus grande (dB)"""
    pas_ = n // 4; w = np.sqrt(np.hanning(n + 1)[:n]); g_ = db(-force); y = np.zeros((len(x) + 2 * n, 2)); from scipy.ndimage import uniform_filter
    for c in (0, 1):
        r = np.stack([np.abs(np.fft.rfft(ref[i:i + n, c] * w)) ** 2 for i in range(0, max(1, len(ref) - n), pas_)]); N = np.median(r, 0) / .69; X_ = np.pad(x[:, c], (n, n)); I = range(0, len(X_) - n, pas_); S = np.stack([np.fft.rfft(X_[i:i + n] * w) for i in I]); P = uniform_filter(np.abs(S) ** 2, (3, 5)); G = np.maximum(1 - 2.2 * N / np.maximum(P, 1e-20), 0) ** .7; G = uniform_filter(np.maximum(G, g_), (3, 3))
        for k, i in enumerate(I): y[i:i + n, c] += np.fft.irfft(S[k] * G[k]) * w / 2
    return y[n:n + len(x)]
def ex(nom, a, d, lo=None, hi=None, ordre=4): x = source(nom)[int(a * SR):int((a + d) * SR)]; return filt(x, lo, hi, ordre)
def colle(*c):
    """superpose des morceaux : (son, instant s, dB)"""
    y = np.zeros((max(int(t * SR) + len(x) for x, t, _ in c), 2))
    for x, t, q in c: i = int(t * SR); y[i:i + len(x)] += x * db(q)
    return y
def egal(x, q=-3.0): return x * db(q - crete(x))
def biblio(p): return lit(os.path.join(BIBLIO, p))
# ---------------------------------------------------------------- A01, A02 : la mer, le ponton, la lanterne, la maison
@recette
def eau_ponton(): x = ex("eau-ponton", 14, 76, 105, 9500); ecrit("eau-ponton", fade(x, .05, .05), ["eau-ponton"], "coupé, grave de la bande retiré")
@recette
def ponton_craque():
    c = debruit(ex("quai-tromso", 38.86, 1.16, 95, 5200), ex("quai-tromso", 33.2, 1.6, 95, 5200), 14); c = suit(fade(pitch(c, .94), .05, .30), [(0, -4), (.25, 0), (.8, 0), (1.2, -8)]); k = debruit(ex("eau-barque-bois", 8.38, .40, 80, 3500), ex("eau-barque-bois", 7.0, .35, 80, 3500), 12)
    ecrit("ponton-craque", colle((egal(fade(k, .003, .15), -9), 0, 0), (egal(c), .03, 0)), ["quai-tromso", "eau-barque-bois"], "un coup sourd du bois sur l'eau, puis le gémissement d'un vrai quai de bois ; fond retiré")
@recette
def lanterne_clic(): x = ex("clics-metal", 4.33, .55, 200); ecrit("lanterne-clic", fade(pitch(x, 1.12), .001, .2), ["clics-metal"], "un seul déclic, un peu plus aigu")
@recette
def lanterne_flamme():
    x = pitch(ex("gaz-jets", 2.34, 1.8, 190, 2400), 1.30); x = suit(x, [(0, -14), (.07, 0), (.14, -1), (.32, -11), (.7, -22), (1.3, -44)]); ecrit("lanterne-flamme", fade(x, .06, .3), ["gaz-jets"], "le départ de la flamme seul, rendu petit et mou (plus aigu, sans grave), éteint en une seconde")
@recette
def maison_loin(): x = ex("yaounde", 23, 9, 200, 2600); ecrit("maison-loin", fade(x, .1, .1), ["yaounde"], "voix d'un quartier de Yaoundé, assourdies (de l'autre côté du seuil)")
# ---------------------------------------------------------------- A05 à A07 : la coque, les flotteurs, le diesel, la chaîne
@recette
def etrave(): x = ex("etrave-legere", 18, 40, 105, 9500); ecrit("etrave", fade(x, .05, .05), ["etrave-legere"], "coupé, grave de la bande retiré")
@recette
def flotteur(): x = debruit(ex("eau-barque-bois", 8.86, .55, 80, 4200), ex("eau-barque-bois", 7.0, .4, 80, 4200), 14); ecrit("flotteur", fade(x, .003, .2), ["eau-barque-bois"], "un choc creux sur l'eau")
@recette
def diesel(): x = np.concatenate([ex("diesel-ralenti", 1.7, 5.0, 45, 7000)]); ecrit("diesel", x, ["diesel-ralenti"], "coupé, bouclé")
@recette
def diesel_bord(): ecrit("diesel-bord", ex("bateau-gros", 5, 30, 42, 1200), ["bateau-gros"], "coupé, assourdi (moteur sous le plancher)")
@recette
def chaine_legere(): x = debruit(ex("chaine-main", 2.75, 2.6, 180, 9000), ex("chaine-main", 14.9, .9, 180, 9000), 10); ecrit("chaine-legere", suit(fade(pitch(x, .84), .01, .5), [(0, 0), (.9, -2), (2.2, -12), (3.1, -24)]), ["chaine-main"], "coupé, un peu plus grave, éteint doucement")
# ---------------------------------------------------------------- A08, A09 : la cloche du transmetteur d'ordres, la porte de verre, le loquet
CLOCHE = [(0, 0), (.12, -1.5), (.6, -9), (1.4, -22), (2.2, -40)]                 # claire et courte
@recette
def cloche_1():
    x = debruit(ex("transmetteur", 60.10, 2.4, 620), ex("transmetteur", 57.2, 1.2, 620), 18); x = x[frappe(x):]; x = pitch(x, 1975.5 / 2027.5); ecrit("cloche-1", suit(fade(x, .0006, .5), CLOCHE), ["transmetteur"], "vrai transmetteur d'ordres de navire : un coup de cloche, fond retiré, raccourci, accordé sur le si de la musique")
@recette
def cloche_2():
    x = debruit(ex("transmetteur", 60.30, 2.2, 420), ex("transmetteur", 57.2, 1.2, 420), 18); x = x[frappe(x):]; x = pitch(x, 1480 / 2027.5); ecrit("cloche-2", suit(fade(x, .0006, .6), CLOCHE), ["transmetteur"], "la même cloche une quarte plus bas (fa dièse) : la deuxième note du transmetteur")
def frappe(x):
    """échantillon du coup de marteau : la plus forte montée au-dessus de 3 kHz, moins 4 ms"""
    m = np.abs(signal.sosfiltfilt(signal.butter(2, 3000, "hp", fs=SR, output="sos"), x.mean(1))); e = np.convolve(m, np.ones(240) / 240, "same"); d = e[240:] / (e[:-240] + e.max() * .05); i = int(np.argmax(d)) + 240; print("   frappe à %.3f s (x%.1f)" % (i / SR, d.max())); return max(0, i - int(.006 * SR))
@recette
def porte_verre():
    p_ = debruit(ex("porte-vitree", 9.10, .95, 90, 7000), ex("porte-vitree", 8.4, .5, 90, 7000), 16); p_ = fade(pitch(p_, 1.7), .001, .3); v = pitch(biblio("objet-verre-bois/objet-verre-bois_pret_3.wav"), .92); v = filt(v, 1100); i = int((attaque(p_) - attaque(v)) * SR) / SR; ecrit("porte-verre", fade(colle((egal(p_, -4), 0, 0), (egal(v, -9), max(0, i), 0)), .001, .15), ["porte-vitree", "audio/objet-verre-bois"], "une porte vitrée rendue petite (plus aiguë), avec un tintement de verre au même instant")
@recette
def loquet(): x = ex("loquet", .300, .37, 150); ecrit("loquet", fade(pitch(x, 1.12), .001, .10), ["loquet"], "le claquement seul, un peu plus aigu")
# ---------------------------------------------------------------- A10 : l'optique ; A12 : le portique ; A13 : la corne ; A14 : le navire
@recette
def optique():
    a = pitch(ex("manege-2", .4, 12.4, 150, 9000, 2), 1.30); b = biblio("montre-mecanisme/montre-mecanisme_pret.wav"); b = filt(pitch(b, 1.22), 420, 5200); n = min(len(a), len(b)); a = filt(a, 200, None, 2); ecrit("optique", egal(a[:n], -3) + egal(b[:n], -3) * db(-12), ["manege-2", "audio/montre-mecanisme"], "la rotation régulière d'un vieux manège, plus aiguë et sans grave, et le bruissement d'un mouvement de montre pour les billes")
@recette
def treuil(): x = ex("pont-roulant", 64, 56, 48, 7000); ecrit("treuil", x, ["pont-roulant"], "vrai pont roulant d'usine, levage régulier ; la vitesse de lecture suit celle de la charge à l'image")
@recette
def cable(): x = ex("poulie-chaine", 5.05, 1.9, 160, 6500); ecrit("cable", suit(fade(pitch(x, .80), .25, .8), [(0, -6), (.4, 0), (2.3, -10)]), ["poulie-chaine"], "chaîne qui passe dans une poulie, plus grave")
@recette
def corne():
    x = source("corne-echo"); f = 228.0; a = x[int(.06 * SR):int(1.62 * SR)]; q = x[int(3.22 * SR):int(6.9 * SR)]; k = int(.18 * SR); u = np.linspace(0, 1, k)[:, None]; y = np.concatenate([a[:-k], a[-k:] * np.cos(u * np.pi / 2) + q[:k] * np.sin(u * np.pi / 2), q[k:]]); y = pitch(y, 164.81 / f); y = suit(salle(filt(y, 60, 1500), 3.6, .50, 1300, .09, 8), [(0, 0), (2.0, 0), (3.5, -9), (5.5, -26), (7.5, -50)])[:int(7.5 * SR)]; ecrit("corne", fade(y, .02, 1.2), ["corne-echo"], "raccourcie avec son écho naturel, accordée sur le mi de la basse, éloignée (aigus retirés, écho du port)")
@recette
def navire(): x = pitch(ex("salle-machines", .8, 8.7, 45, 600), .52); ecrit("navire", filt(x, 30, 300), ["salle-machines"], "salle des machines d'un bateau, une octave plus bas et sourde : une masse derrière la vitre")
# ---------------------------------------------------------------- A14, A16 : le tableau à volets, claquement par claquement
def claquements():
    """vrais claquements isolés (languette de cuir d'une roue de loterie) ; 70 ms chacun"""
    x = filt(source("roue-fortune")[int(11.8 * SR):int(16.6 * SR)], 480, None, 2); m = np.abs(signal.sosfiltfilt(signal.butter(2, 1500, "hp", fs=SR, output="sos"), x.mean(1))); e = np.convolve(m, np.ones(480) / 480, "same"); L, i = [], 0
    while i < len(e) - int(.10 * SR):
        j = i + int(np.argmax(e[i:i + int(.14 * SR)]))
        if e[j] > e.max() * .28 and e[j] >= e[max(0, j - 2400):j + 2400].max(): d = max(0, j - int(.010 * SR)); L.append(egal(fade(x[d:d + int(.075 * SR)], .002, .045), -3)); i = j + int(.09 * SR)
        else: i += int(.05 * SR)
    return L
def cascade(cle, graine):
    """le tableau à volets de l'image, volet par volet : gestes.json donne l'instant où chaque volet claque, sa place, et s'il est le dernier de sa case ; le fichier commence 10 ms avant le premier claquement"""
    C = claquements(); g = np.random.default_rng(graine); L = json.load(open(H + "/gestes.json"))[cle]; t0 = L[0][0] - .010; y = np.zeros((int((L[-1][0] - t0 + .35) * SR), 2))
    nets = [t for t, _, q in L if q]; fort = set(nets[::4]) | {nets[-1]}              # l'oreille détache un claquement sur quatre ; les autres font le bruissement
    for t, x, dernier in L:
        if not dernier and g.random() < .45: continue
        z = C[g.integers(len(C))]; f = dernier and t in fort; z = pitch(z, g.uniform(1.0, 1.25) if f else g.uniform(1.4, 2.2)); z = fade(z[:int((.055 if f else .028) * SR)], .001, .030 if f else .012); z = pan(z, x) * db(g.uniform(2, 5) if f else g.uniform(-15, -8) if dernier else g.uniform(-26, -11)); k = max(0, int((t - t0 - .010) * SR)); y[k:k + len(z)] += z[:len(y) - k]
    return y
VOLETS = "aucun enregistrement libre d'un vrai tableau à volets n'a été trouvé : cascade montée volet par volet, aux instants de l'image, avec de vrais claquements de languette de cuir (roue de loterie)"
@recette
def volets_45(): ecrit("volets-45", cascade("volets_45", 3), ["roue-fortune"], VOLETS)
@recette
def volets_phase2(): ecrit("volets-phase2", cascade("volets_phase2", 5), ["roue-fortune"], VOLETS)
@recette
def volets_100(): ecrit("volets-100", cascade("volets_100", 9), ["roue-fortune"], VOLETS)
# ---------------------------------------------------------------- A17, A18 : le matin
@recette
def oiseaux_matin(): x = ex("lubumbashi", 2, 26, 1500, 9500); x = debruit(x, x, 9); ecrit("oiseaux-matin", fade(x, .1, .1), ["lubumbashi"], "oiseaux du matin à Lubumbashi, graves et rumeur de la ville retirés")
@recette
def mer_loin(): x = ex("ressac", 5, 50, 110, 3200); ecrit("mer-loin", fade(x, .1, .1), ["ressac"], "ressac calme, assourdi")
if __name__ == "__main__":
    os.makedirs(SONS + "/notes", exist_ok=True)
    for n in (sys.argv[1:] or list(R)): R[n]()
    json.dump(J, open(FJ, "w"), ensure_ascii=False, indent=1)
