"""mix.py [--sortie mix.wav] [--pistes dossier] : bande son du film complet (79,5 s : 78,5 s de plans, puis 1 s de fondu et de noir). Voix (voix.wav ou voix.flac) + musique montée (musique.flac) + sons réels calés sur l'image.
Les instants viennent de montage.json et des plans eux-mêmes (plans/*_commun.py). Temps en secondes du film ; niveaux en dB.
VOIX=dossier : une autre voix et ses instants (variante.py s'en sert) ; SONS=dossier : la bibliothèque de sons."""
import sys, os, argparse, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/../son", H + "/../plans"]
from mixlib import *
from scipy import signal
import soundfile as sf, pyloudnorm as pyln, time; T0_ = time.time()
ap = argparse.ArgumentParser(); ap.add_argument("--sortie", default=H + "/mix.wav"); ap.add_argument("--pistes", default=""); ap.add_argument("--lufs", type=float, default=-16.0); ap.add_argument("--sans-musique", action="store_true"); ap.add_argument("--mesures", default="", help="dossier : chaque effet étiqueté (M.etq) est aussi écrit seul, au niveau du mixage"); A = ap.parse_args()
AU = os.environ.get("SONS", os.path.join(H, "..", "audio")); VX = os.environ.get("VOIX", H); MANQUE = []; UTIL = set()
F = json.load(open(os.environ.get("MONTAGE", H + "/montage.json")))["plans"]; D, n_ = {}, 0
for k_, c_ in F: D[k_] = n_ / 24; n_ += c_
FIN = n_ / 24; QUEUE = 24 / 24; DUR = FIN + QUEUE; FINP = {k_: D[k_] + c_ / 24 for k_, c_ in F}
T = lambda plan, f: D[plan] + (f - 1) / 24                                     # image d'un plan → seconde du film
def son(nom, a=0.0, d=None, repli=None):
    """son préparé de la bibliothèque (nom, ou nom_pret_2 pour une variante) ; `repli` = autre son si celui-ci manque"""
    base = nom.split("_pret")[0]; p = "%s/%s/%s.wav" % (AU, base, nom if "_pret" in nom else nom + "_pret")
    if "_pret" not in nom and not os.path.exists(p): p = p[:-4] + "_1.wav"             # sons livrés en plusieurs variantes numérotées
    if not os.path.exists(p):
        MANQUE.append(nom)
        if repli: return son(repli, a, d)
        return np.zeros((SR // 2, 2))
    UTIL.add(base); x = load(p)
    if a >= len(x) / SR - .5: a = 0.0                                          # départ demandé après la fin du fichier
    return load(p, a, d)
def loop(x, n, x_fade=.6):
    if len(x) < 2400: raise ValueError("son trop court pour être bouclé")
    k = int(min(x_fade, len(x) / SR / 3) * SR); out = x.copy()
    while len(out) < n: a = np.linspace(0, 1, k)[:, None]; out = np.concatenate([out[:-k], out[-k:] * np.sqrt(1 - a) + x[:k] * np.sqrt(a), x[k:]])
    return out[:n]
def seg(x, a, b, fa=.3, fb=.3): return fade(loop(x, int((b - a) * SR)), fa, fb)
def pose(M, bus, x, t, gain, attaque=.05): M.put(bus, x, t - attaque, gain)     # l'attaque du fichier tombe à l'instant t
def suit(x, pts): t = np.arange(len(x)) / SR; return x * db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))[:, None]
def attaque(x):
    """instant (s) du premier son franc d'un fichier"""
    e = np.sqrt(np.convolve(x.mean(1) ** 2, np.ones(96) / 96, "same")); k = np.where(e > e.max() * .30)[0]; return k[0] / SR if len(k) else 0.0
_cache = {}
_ir = {}
def room(x, seconds=2.2, wet=.35, dark=2600, pre=.02, seed=1):
    """même réverbération que mixlib, réponse gardée en mémoire"""
    c = (round(seconds, 2), dark, pre, seed)
    if c not in _ir:
        n = int(seconds * 1.4 * SR); g = np.random.default_rng(seed); t = np.arange(n) / SR; ir = g.normal(size=(n, 2)) * np.exp(-6.9 * t / seconds)[:, None]
        ir = signal.sosfilt(signal.butter(2, dark, "lp", fs=SR, output="sos"), ir, axis=0); ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir]); _ir[c] = ir / np.sqrt((ir ** 2).sum(0))
    ir = _ir[c]; y = np.stack([signal.fftconvolve(x[:, k], ir[:, k]) for k in (0, 1)], 1); y[:len(x)] += x * (1 - wet) / max(wet, 1e-6); return y * wet
_load0 = load
def load(p, a=0.0, d=None, tempo=None):
    """lecture mise en mémoire : un même fichier sert souvent"""
    if p not in _cache: _cache[p] = _load0(p)
    x = _cache[p]; i = int(a * SR); return (x[i:i + int(d * SR)] if d else x[i:]).copy()
def limiter(x, ceiling=-1.5, look=.004, release=.08, B=16):
    """limiteur à anticipation sur la crête vraie, calculé par blocs de 16 échantillons (même réglage que mixlib, bien plus rapide)"""
    n = len(x) // B * B; up = np.abs(signal.resample_poly(x, 4, 1, axis=0)).max(1)[:n * 4].reshape(-1, 4 * B).max(1); c = db(ceiling); need = np.minimum(1, c / np.maximum(up, 1e-9)); L = max(1, int(look * SR / B))
    m = np.lib.stride_tricks.sliding_window_view(np.pad(need, (L, L), constant_values=1), 2 * L + 1).min(1); g = np.empty_like(m); v = 1.0; r = 1 - np.exp(-B / SR / release)
    for i, q in enumerate(m): v = q if q < v else v + (q - v) * r; g[i] = v
    h = np.hanning(2 * L + 1); g = signal.fftconvolve(np.pad(g, (L, L), mode="edge"), h / h.sum(), "valid"); g = np.minimum(g, need); G_ = np.interp(np.arange(len(x)), np.arange(len(g)) * B + B / 2, g)
    lo = np.minimum(np.repeat(g, B), np.pad(G_[:n], (0, 0))); G_[:n] = np.minimum(G_[:n], np.repeat(np.minimum(g, np.minimum(np.roll(g, 1), np.roll(g, -1))) * 1.02, B)); return x * G_[:, None]
def commun(nom, **defaut):
    """valeurs d'un plans/<nom>_commun.py, avec repli sur la fiche"""
    try: m = __import__(nom + "_commun")
    except Exception as e: m = None; print("ATTENTION : %s_commun illisible (%s), valeurs de la fiche" % (nom, e))
    return {k: getattr(m, k, v) if m else v for k, v in defaut.items()}
PH = json.load(open(VX + "/phrases.json")); phrase = lambda debut: next(q for q in PH if q["texte"].startswith(debut))      # instants réels de la voix
def balaye(x, pts, bas, haut):
    """coupe-haut mobile : le son s'ouvre de `bas` à `haut` Hz ; pts = [(seconde, ouverture 0..1)]"""
    k = np.interp(np.arange(len(x)) / SR, [p[0] for p in pts], [p[1] for p in pts])[:, None]; a, b = filt(x, None, bas), filt(x, None, haut); return a * (1 - k) + b * k
BANDES = ((300, 900, 8.0), (900, 2500, 6.5), (2500, 5200, 4.0))                # Hz, Hz, écart voulu entre la voix et les sons (dB)
def bande(x, a, b): return signal.sosfiltfilt(signal.butter(2, [a, b], "bp", fs=SR, output="sos"), x, axis=0)
def gains_voix(x, tout, cle, maxi, avance, attaque_, relache=.24, pas=480):
    """dans chaque bande de la parole, de combien baisser `x` pour que la voix `cle` garde l'écart voulu sur la somme `tout` : juste ce qu'il faut, au plus `maxi` dB, seulement quand elle parle"""
    niv = lambda y, d: 10 * np.log10(signal.fftconvolve((y ** 2).mean(1), np.ones(int(d * SR)) / int(d * SR), "same").clip(0)[::pas] + 1e-12); parle = (niv(cle, .06) > -42).astype(float); la = int(avance * SR / pas); out = []
    parle = np.maximum.reduce([np.roll(parle, -k) for k in range(la + 1)]); a, r = 1 - np.exp(-pas / SR / attaque_), 1 - np.exp(-pas / SR / relache)
    for lo, hi, ecart in BANDES:
        q = np.clip(ecart - (niv(bande(cle, lo, hi), .40) - niv(bande(tout, lo, hi), .12)), 0, maxi) * parle; v, g = 0.0, np.zeros_like(q)
        for i, k in enumerate(q): v += (k - v) * (a if k > v else r); g[i] = v
        out.append(np.interp(np.arange(len(x)), np.arange(len(g)) * pas, g))
    return out
def creuse(x, debut, a, b, lo, hi, baisse, fondu=.15):
    """baisse la bande lo..hi de `baisse` dB entre les secondes a et b du film ; `debut` = instant du premier échantillon de x"""
    t = np.arange(len(x)) / SR + debut; k = np.interp(t, [a - fondu, a, b, b + fondu], [0, 1, 1, 0])[:, None]; return x + (db(-baisse) - 1) * k * bande(x, lo, hi)
def degage(x, gains):
    y = x.copy()
    for (lo, hi, _), g in zip(BANDES, gains): y += bande(x, lo, hi) * (db(-g) - 1)[:, None]
    return y
class MixE(Mix):
    """le même mélangeur, qui garde à part les effets étiquetés quand on veut les mesurer"""
    etq = None
    def put(s, bus, x, t, gain=0.0):
        super().put(bus, x, t, gain)
        if A.mesures and s.etq: super().put("%s|%s" % (s.etq, bus), x, t, gain)
M = MixE(DUR); rng = np.random.default_rng(4)
P1, N1, P2, P3, N2, N3, N4, N5, N6, N7, N8, P4, N9A, N9B, N10, P5 = [D[k] for k, _ in F]; QB, QN = F[13][0], F[14][0]      # versions retenues : n9b ou n9c, n10 ou n10b
# ---------------------------------------------------------------- p1 la forteresse, n1 la pierre : la forêt à l'aube, le vent en altitude
M.put("amb", suit(filt(seg(son("foret-bobiri"), P1, N1 + .35, .05, .30), 120, 9500), [(0, -9), (1.2, -4), (4.2, -1), (5.35, -6)]), P1, 0)
M.put("amb", suit(filt(seg(son("foret-aube-atwea"), P1, N1 + .4, .05, .4), 250), [(0, 0), (5, 0)]), P1, 0)
M.put("amb", suit(filt(seg(son("vent-atlas", 4), P1, P2 + .1, .05, .1), 60, 1400), [(0, -8), (3, -12), (5, -13), (7, -9), (9, -12)]), P1, 0)
pose(M, "fx", filt(pitch(son("souffle-grave-6"), .72), 24, 900), .10, -8, .881 / .72)
M.put("amb", suit(filt(seg(son("foret-aube-atwea", 14), N1, P2 + .02, .3, .02), 300, 6000), [(0, -6), (4, -8)]), N1, 0)
pose(M, "fx", filt(pitch(son("souffle-grave-6"), .62), 22, 700), N1 + .05, -9, .881 / .62)                 # la muraille : une masse
pose(M, "fx", room(filt(pitch(son("metal-tintement-pierre_pret_1"), .5), 90, 1500), 3.0, .6, 1200), N1 + .30, -24, .05 / .5)      # le soleil accroche les lettres
# ---------------------------------------------------------------- p2 la porte : choc de nef, serrure, bois et gonds, puis le vent et le dehors
import p2_commun as K2
cede = T("p2", 20); touche = T("p2", 40); RF = P3 + 1.55
pose(M, "fx", filt(room(pitch(son("porte-choc-nef_pret_2"), .80), 3.0, .45, 1800), 28, 2600), P2 + .02, -8, .06 / .80)
salle = filt(seg(son("bureau-vide"), P2, P3 + .6, .05, .5), 50, 500); M.put("amb", fade(room(salle, 2.8, .5, 900)[:len(salle)], 0, .3), P2, 4)
pose(M, "fx", room(fade(son("porte-serrure_pret_1", .55), .035, .01), 2.4, .35, 2400), cede - .08, -13, .09)
pose(M, "fx", room(filt(son("porte-choc-battant"), 40, 1500), 2.6, .4, 1500), cede, -9, .06)
g = fade(son("porte-grincement-grave_pret_2_grave", 1.9, 3.9), .05, .5); M.put("fx", room(suit(g, [(0, -4), (1.4, 1), (2.6, -2), (3.9, -12)]), 2.6, .30, 2600), cede + .02, -5)
g = fade(filt(son("porte-chateau-entiere", .5, 3.7), 45, 1700), .08, .6); M.put("fx", room(suit(g, [(0, -3), (2.0, -3), (3.7, -14)]), 2.6, .30, 1800), cede + .05, -15)
def eloigne(x, t0):
    y = filt(x, 180, 850); t = t0 + np.arange(len(x)) / SR; k = np.clip((t - P3 - .1) / 1.1, 0, 1)[:, None]; k = k * k * (3 - 2 * k); return x * np.sqrt(1 - k) + y * np.sqrt(k) * .8
M.put("amb", suit(eloigne(filt(seg(son("vent-atacama", 14), cede, RF, .2, .5), 90, 5200), cede), [(0, -30), (1.2, -14), (2.4, -8), (3.3, -4), (4.8, -14)]), cede, 0)
M.put("amb", suit(eloigne(filt(seg(son("foret-bobiri", 14), touche, RF, .5, .5), 300, 8000), touche), [(0, -20), (2.1, -5), (3.6, -14)]), touche, 0)
# ---------------------------------------------------------------- p3 le reflet, puis le bureau
M.put("amb", seg(son("bureau-calme"), P3 + .3, N3 - .02, .9, .02), P3 + .3, 0)
M.put("amb", filt(seg(son("foret-bobiri", 26), P3 + .6, N2 + 1.4, .8, .8), 400, 1500), P3 + .6, -12)
pose(M, "fx", filt(pitch(son("souffle-grave-1"), .9), 40, 1100), T("p3", 16), -14, .79 / .9)
pose(M, "fx", room(pan(fade(filt(son("objet-verre-bois_pret_1"), 200, 7000), .003, .1), .1), .6, .2, 5200), T("p3", 48), -25)
pose(M, "fx", filt(pitch(son("souffle-grave-1"), .8), 40, 700), T("p3", 67), -17, .79 / .8)
pose(M, "fx", room(pan(filt(pitch(son("metal-tintement-pierre_pret_1"), .62), 500, 6500), .25), 2.2, .55, 4200), T("p3", 106), -15, .05 / .62)
# ---------------------------------------------------------------- n2 la montre : elle bat, s'arrête, repart à l'envers, se fige sur 1959
K = commun("n2", ARRET=1.20, RETOUR=1.36, CLIC=3.765); ar, env, clic = N2 + K["ARRET"], N2 + K["RETOUR"], N2 + K["CLIC"]
tic = son("montre-tictac", repli="lampe-disjoncteur"); at = attaque(tic); un = fade(tic[int(max(0, at - .004) * SR):int((at + .12) * SR)], .001, .05)
t = N2 + .15
while t < ar - .05: pose(M, "fx", room(filt(un, 300, 9000), .5, .12, 5000), t, -14, .004); t += .25
t, pas = env, .22                                                            # à l'envers : le battement est retourné et s'emballe, puis ralentit
while t < clic - .03:
    u = (t - env) / (clic - env); pas = .22 * (1 - u) ** 2 + .045 + .22 * max(0, (u - .72) / .28) ** 2; pose(M, "fx", pan(filt(un[::-1], 300, 9000), .5 * np.sin(9 * t)), t, -18 + 5 * np.sin(np.pi * u), .11); t += pas
rem = son("montre-remontoir", repli="chaine-mecanisme"); rem = loop(rem, int((clic - env) * SR)); M.put("fx", suit(filt(fade(rem[::-1], .25, .04), 250, 8000), [(0, -16), (1.4, -7), (clic - env, -11)]), env, 0)
pose(M, "fx", room(filt(son("montre-couvercle", repli="porte-serrure_pret_1"), 180, 9000), 1.6, .25, 4200), clic, 5, attaque(son("montre-couvercle", repli="porte-serrure_pret_1")))
pose(M, "fx", room(filt(pitch(son("metal-plaque-lourde_pret_4"), .60), 60, 1400), 2.2, .5, 1600), clic, -8, .05 / .60)
for i, t in enumerate(commun("n2", T_REPART=(100 / 24, 108 / 24))["T_REPART"]): pose(M, "fx", room(filt(un, 300, 9000), .7, .16, 5200), N2 + t, 1 + 2 * i, .004)      # elle repart, dans le bon sens
# ---------------------------------------------------------------- les trois légendes datées : le compteur de la montre revient, trois fois plus discret (−9,5 dB au déclic ; le roulement, couvert par la voix, l'est un peu moins)
LEG = json.load(open(H + "/legendes.json")) if os.path.exists(H + "/legendes.json") else {k: dict(roulement=a, declic=b, crans=[]) for k, a, b in (("A", 32.42, 33.12), ("B", 37.30, 37.95), ("C", 66.75, 67.25))}
COUV = son("montre-couvercle", repli="porte-serrure_pret_1"); REM = son("montre-remontoir", repli="chaine-mecanisme"); DISCRET = -9.5
for k_ in "ABC":
    M.etq = "legende_" + k_; q = LEG[k_]; a, b = q["roulement"], q["declic"]; x = loop(REM, int((b - a) * SR)); M.put("fx", pan(suit(filt(fade(x, .10, .04), 250, 8000), [(0, -8), ((b - a) * .55, -2), (b - a, -6)]), -.45), a, DISCRET)      # les tambours, à gauche comme la légende
    der_ = -1.0
    for t in q.get("crans", []):                                             # un cran entendu au plus toutes les 45 ms : au-delà, c'est le roulement qui parle
        if t - der_ >= .045 and t < b - .03: pose(M, "fx", pan(filt(un, 300, 9000), -.45), t, -10 + DISCRET, .004); der_ = t
    pose(M, "fx", room(pan(filt(COUV, 180, 9000), -.40), 1.0, .18, 4200), b, 5 + DISCRET, attaque(COUV)); pose(M, "fx", room(pan(filt(pitch(son("metal-plaque-lourde_pret_4"), .60), 60, 1400), -.40), 1.4, .4, 1600), b, -13 + DISCRET, .05 / .60)
M.etq = None
# ---------------------------------------------------------------- n3 le camion sur la piste
K = commun("n3", DEPART=4.0, PASSAGE=41.0, T_GAZ=4.48); dep, vit, L3 = (K["DEPART"] - 1) / 24 + .04, (K["PASSAGE"] - 1) / 24, N4 - N3
cam = son("camion-moteur-proche", repli="camion-moteur" if os.path.exists(AU + "/camion-moteur") else "camion-cote"); x = filt(seg(cam, N3 - .12, N4 + .12, .10, .12), 45, 6000)
q_ = phrase("il débute"); x = creuse(x, N3 - .12, q_["debut"], q_["fin"], 700, 5200, 6)              # le moteur garde son grave et laisse les consonnes à la voix
M.put("amb", suit(x, [(0, -14), (.12 + dep, -9), (dep + .7, -3), (vit + .06, -2.5), (vit + .20, -10), (vit + .60, -6), (4.8, -8), (5.9, -6)]), N3 - .12, 0)      # le moteur s'entend trois images avant la coupe, puis il monte quand la roue part
M.put("amb", suit(filt(seg(son("piste-pneus-gravier"), N3 + dep - .05, N4 + .08, .25, .08), 120, 7500), [(0, -14), (.8, -4), (1.6, -6), (4.0, -10)]), N3 + dep - .05, 0)
M.put("amb", suit(filt(seg(son("camion-cahots-ferraille", repli="chaine-lourde_pret_1"), N3 + dep, N4 + .05, .2, .05), 180, 7000), [(0, -20), (2.4, -10), (5.4, -9)]), N3 + dep, 0)
M.put("amb", filt(seg(son("foret-aube-atwea", 6), N3, N4, .2, .1), 500, 6000), N3, -9)
for dt, gn, p_, v_ in ((K["T_GAZ"] - 1.62, -13, -.3, 2), (K["T_GAZ"], -5, .25, 1), (K["T_GAZ"] + .62, -12, .1, 3)):
    b = fade(filt(son("bouteilles-gaz_pret_%d" % v_), 200, 7000), .002, .2); pose(M, "fx", pan(b, p_), N3 + dt, gn, attaque(b))
# ---------------------------------------------------------------- n4 le rouleau passe à côté de nous ; l'eau touche l'enrobé brûlant, la vapeur emplit tout et devient la brume de n5
r_ = son("rouleau-compacteur-proche", repli="rouleau-compacteur" if os.path.exists(AU + "/rouleau-compacteur") else "camion-cote"); L4_ = N5 - N4; r_ = filt(seg(r_, N4, N5 + .30, .02, .30), 30, 5000)
M.put("fx", pan(suit(r_, [(0, -11), (1.4, -7), (2.0, -5), (2.55, -3), (2.66, 0), (2.85, -2), (L4_, -11), (L4_ + .3, -22)]), np.interp(np.arange(len(r_)) / SR, [0, 1.5, 2.5, 3.2], [.05, .15, .55, .8])), N4, 0)
va = son("vapeur", .17, repli="souffle-grave-1"); VAPEUR, BOUFFEE, BLANC = 1.50, 2.53, 74 / 24; v0 = VAPEUR - .03                 # n4.md : première bouffée au contact du cylindre ; elle roule vers nous ; blanc uni à l'image 75
x = filt(seg(va, N4 + v0, N5 + .7, .03, .6), 700, 11000); M.etq = "vapeur"; M.put("fx", suit(x, [(t_ - v0, g_) for t_, g_ in ((VAPEUR, -7), (VAPEUR + .30, -10), (BOUFFEE - .45, -13), (BOUFFEE + .02, -12), (BOUFFEE + .24, -5), (BLANC, -3), (L4_, -4), (L4_ + .24, -9), (L4_ + .64, -22))]), N4 + v0, 0); M.etq = None
M.put("fx", suit(filt(seg(son("gravier-ecrase", repli="piste-pneus-gravier"), N4 + .6, N5 - .1, .3, .3), 150, 6500), [(0, -14), (1.7, -5), (2.4, -12)]), N4 + .6, 0)
pose(M, "fx", filt(pitch(son("souffle-grave-1"), .9), 40, 1600), N5 - .10, -13, .79 / .9)                  # la vapeur nous enveloppe
# ---------------------------------------------------------------- n5 Lambaréné : de l'air, le fleuve, des oiseaux loin
M.put("amb", suit(filt(seg(son("vent-altitude", repli="vent-atacama"), N5, N6 + .04, .10, .04), 70, 3500), [(0, 3), (1.6, 1), (5, -2)]), N5, 0)
M.put("amb", suit(filt(seg(son("fleuve", repli="eau-port"), N5 + 1.2, N6 + .04, .9, .04), 150, 5000), [(0, -12), (1.8, 3), (3.9, 4)]), N5 + 1.2, 0)
M.put("amb", suit(filt(seg(son("oiseaux-fleuve", repli="foret-tutu"), N5 + .2, N6 + .04, .5, .04), 400, 9000), [(0, -8), (2.5, 0), (4.9, 1)]), N5 + .2, 0)
# un chantier, très loin sur la rive, quand la brume s'ouvre : quelques coups et un moteur, portés par l'eau (jusqu'au 26/12 : une fanfare et une foule de fête ; la légende ne parle plus de fête, mais de chantiers)
RIVE = N5 + 1.783; dur_ = N6 + .04 - RIVE; cz = lambda a, d: son("chantier-poznan", a, d); x = np.zeros((int(dur_ * SR) + 1, 2)); q = fade(cz(2.35, 2.75), .5, .30); x[:len(q)] += q
q = fade(cz(14.85, .95), .30, .10); a_ = int(2.42 * SR); q = q[:len(x) - a_]; x[a_:a_ + len(q)] += q                                         # après la dernière parole, deux coups plus clairs
M.etq = "chantier_rive"; M.put("amb", suit(room(pan(filt(x, 260, 2600, 2), -.22), 2.4, .55, 2100, .05)[:int(dur_ * SR)], [(0, -10), (.60, 2), (2.30, 1), (2.55, -1), (3.24, -1), (3.30, -40)]), RIVE, 0)
M.etq = None
# ---------------------------------------------------------------- n6 huit plaques, puis la neuvième : clac sur les demi-temps
K = commun("n6", IMPACTS=[1.596, 1.915, 2.234, 2.553, 2.872, 3.191, 3.511, 3.830], IMPACT_ENTETE=4.468)
if len(K["IMPACTS"]) > 8: K = dict(K, IMPACT_ENTETE=K["IMPACTS"][8], IMPACTS=K["IMPACTS"][:8])
M.put("amb", filt(seg(son("bureau-calme", 8), N6, N7 + .02, .05, .02), 60, 3000), N6, 1); M.put("amb", filt(seg(son("foret-tutu", 5), N6, N7 + .02, .1, .02), 500, 5000), N6, -12)
pl = [son("metal-plaque-lourde_pret_%d" % i, repli="metal-plaque-lourde") for i in (1, 2, 3, 4)]; ap_ = [attaque(x) for x in pl]
for i, t in enumerate(K["IMPACTS"]):
    k = i % 4; r = 1.10 + .035 * i + .02 * rng.uniform(-1, 1); x = fade(filt(pitch(pl[k], r), 90, 9000), .001, .25); pose(M, "fx", room(pan(x, -.12 + .03 * i), .9, .16, 4200), N6 + t, -9 + .45 * i, ap_[k] / r)
    s_ = fade(filt(son("metal-raclage", .2, .30), 700, 7000), .06, .02); pose(M, "fx", s_, N6 + t - .02, -27, .28)      # la plaque glisse dans ses rails
x = pitch(pl[3], .62); pose(M, "fx", room(filt(x, 28, 6500), 2.6, .32, 2600), N6 + K["IMPACT_ENTETE"], -2, ap_[3] / .62); pose(M, "fx", filt(pitch(son("souffle-grave-1"), .8), 28, 600), N6 + K["IMPACT_ENTETE"] + .02, -9, .79 / .8)
for iv, gn in ((1.26, -17), (1.5, -19)): pose(M, "fx", room(filt(pitch(pl[3], .62 * iv), 120, 5200), 3.0, .55, 3000), N6 + K["IMPACT_ENTETE"] + .03, gn, ap_[3] / (.62 * iv))      # les huit notes finissent en accord
# ---------------------------------------------------------------- n7 mille casques vus du ciel ; le soleil revient, les familles apparaissent ; on descend parmi elles, un enfant fait signe
K = commun("n7", T_SOLEIL=2.60, T_SIGNE=4.90); sol = N7 + K["T_SOLEIL"]; L7 = N8 - N7
M.put("amb", suit(filt(seg(son("vent-altitude", 5, repli="vent-atacama"), N7, N7 + 4.2, .02, 1.2), 70, 3000), [(0, -6), (2.2, -10), (4.2, -22)]), N7, 0)
fo = son("foule-dehors", repli="foret-tutu"); M.put("amb", suit(filt(seg(fo, N7, N8 + .02, .02, .05), 140, 7000), [(0, -12), (1.8, -6), (3.4, 1), (5.2, 1), (6.4, -2)]), N7, 0)
en = son("enfants", repli="foule-dehors"); M.put("amb", suit(filt(seg(en, sol + .2, N8 + .05, .7, .1), 300, 8000), [(0, -10), (1.6, -2), (2.6, 6), (3.6, 4)]), sol + .2, 0)
VIE = N7 + 2.825                                                             # 46,2 s : des enfants au loin, partout autour ; des rires quand la voix se tait ; l'enfant qui fait signe appelle
M.etq = "enfants_cour"; M.put("amb", suit(room(filt(seg(son("ecole-cour", 1.5), VIE, N8 + .05, .6, .10), 260, 3600), 1.4, .30, 3000)[:int((N8 + .05 - VIE) * SR)], [(0, -6), (1.0, -5), (2.4, -4), (2.9, 3), (3.53, 3), (3.60, -40)]), VIE, 0)
M.etq = "rires"; ri = son("enfants-rires"); M.put("amb", room(pan(filt(fade(ri[int(1.55 * SR):int(3.10 * SR)], .02, .15), 320, 3800), -.42), 1.8, .42, 3000), VIE + .28, -3)
M.put("amb", room(pan(filt(fade(ri[int(4.05 * SR):int(4.80 * SR)], .02, .15), 320, 3800), .38), 1.8, .42, 3000)[:int((N8 + .04 - 48.79) * SR)] if N8 > 48.9 else np.zeros((480, 2)), phrase("Près de mille")["fin"] + .06, -6)
M.etq = "appel"; ae = son("enfant-appel"); pose(M, "fx", room(pan(filt(ae, 380, 4200), -.05), 1.6, .30, 3400), N7 + K["T_SIGNE"], -10, attaque(ae))
M.etq = None; pose(M, "fx", filt(pitch(son("souffle-grave-1"), .85), 35, 1800), sol + .45, -12, .79 / .85)               # la lumière balaie le sol
# ---------------------------------------------------------------- n8 la maquette : l'atelier au calme, une lampe qui ronronne ; la pince pose la dernière pièce ; la mer arrive avant l'image
K = commun("n8", T_PINCE=2.33); L8 = P4 - N8
M.put("amb", filt(seg(son("bureau-calme", 3), N8, P4 + .2, .03, .2), 60, 2500), N8, 2)
M.put("amb", suit(filt(seg(son("lampe-bourdonnement"), N8, N8 + 3.0, .05, 1.0), 90, 2600), [(0, -13), (1.3, -17), (3.0, -30)]), N8, 0)
q = son("objet-ceramique-bois_pret_4", .02, .22, repli="objet-verre-bois_pret_1"); pose(M, "fx", room(pan(fade(filt(pitch(q, 2.3), 130, 9000), .001, .04), .18), .5, .16, 5200), N8 + K["T_PINCE"], 5, attaque(q) / 2.3)      # la pièce touche le bois : un seul « toc »
q = son("montre-encliquetage", repli="montre-couvercle"); pose(M, "fx", room(pan(filt(fade(q, .001, .10), 500, 8000), .18), .5, .14, 6000), N8 + K["T_PINCE"] + .012, -4, attaque(q))                              # et s'emboîte
q = son("metal-tintement-pierre_pret_1"); pose(M, "fx", room(pan(fade(filt(pitch(q, 1.7), 900, 11000), .001, .10), .20), .5, .14, 6000), N8 + K["T_PINCE"] + .10, -23, .05 / 1.7)                                # la pince s'ouvre
# ---------------------------------------------------------------- p4 la ville : la mer, un chantier au loin, les lampadaires un par un
import p4_commun as K4
M.put("amb", suit(seg(son("mer-nuit", 3), P4 - 1.6, N9A + .9, 1.5, .8), [(0, -8), (1.6, 2), (6.1, 2), (7.0, -12)]), P4 - 1.6, 0)
M.put("amb", filt(seg(son("chantier-poznan", 8), P4 - .1, N9A + .1, .5, .2), 200, 1500), P4 - .1, -6)
F0, F1 = getattr(K4, "F_ALLUME", 74.0), getattr(K4, "F_FIN", 91.0); L4 = son("lampe-disjoncteur"); G4 = son("lampe-gymnase"); n = 13
for i, f in enumerate(getattr(K4, "F_CHANTIERS", [8, 23, 38])): pose(M, "fx", room(pan(filt(pitch(G4, .92 - .06 * i), 70, 2600 - 500 * i), -.70 + .40 * i), 2.4, .42, 1900), T("p4", f), -14 - 2.5 * i, .06 / (.92 - .06 * i))
for i in range(n):
    u = i / (n - 1); x = pitch(L4 if i % 3 else G4, 1.28 - .30 * u + .05 * rng.uniform(-1, 1)); x = filt(fade(x, .001, .4), 160, 1800 + 7000 * u)
    pose(M, "fx", room(pan(x, -.7 + 1.5 * u), 1.2, .30 - .14 * u, 3000), T("p4", F0 + (F1 - F0) * u ** 1.15), -17 + 2 * u, .06 / 1.2)
# ---------------------------------------------------------------- n9a la salle : rumeur, son micro s'ouvre, le silence ; la voix des entreprises monte du dernier rang jusqu'à lui
K = commun("n9a", F_VOIX=69, F_FIN=93, F_MICRO=95, RANGS=14); sr_ = son("salle-rumeur_pret_2", repli="bureau-vide")
if K["F_MICRO"] < K["F_FIN"]: K = dict(K, F_VOIX=69, F_FIN=93, F_MICRO=95)                                   # ancien réglage du plan (l'onde partait de lui)
TAIT = 65.95 if QB == "n9c" else N9B + .1                                      # le murmure de l'assemblée reste derrière la feuille et s'éteint avant 66 s
M.etq = "murmure"; M.put("amb", suit(filt(seg(sr_, N9A - .05, TAIT, .05, .1), 90, 5000), [(0, -5), (.9, -9), (2.2, -16), (4.5, -18)] + ([(5.2, -6), (6.0, -6), (6.65, -13), (TAIT - N9A + .05, -45)] if QB == "n9c" else [])), N9A - .05, 0)
M.etq = None; mi = son("micro-touche", repli="porte-choc-battant"); pose(M, "fx", room(filt(mi, 70, 5000), 2.8, .45, 2600), N9A + .16, -12, attaque(mi))
R = int(K["RANGS"]) if not hasattr(K["RANGS"], "__len__") else len(K["RANGS"])
for i in range(R):                                                                                          # i = 0 : le dernier rang, loin ; i = R - 1 : le premier, tout près
    u = i / max(1, R - 1); v_ = 1 - u; f = K["F_VOIX"] + (K["F_FIN"] - K["F_VOIX"]) * u ** .8
    for s_ in (-1, 1): x = filt(fade(pitch(L4, 1.30 + .25 * u + .06 * rng.uniform(-1, 1)), .001, .3), 260, 2500 + 5000 * u); pose(M, "fx", room(pan(x, s_ * (.15 + .6 * u * rng.uniform(.6, 1))), 1.2 + 2.0 * v_, .16 + .40 * v_, 3600), T("n9a", f + rng.uniform(-.8, .8)), -27 + 9 * u, .06 / 1.4)
pose(M, "fx", room(filt(pitch(son("souffle-grave-1"), .75), 30, 1200), 2.6, .5, 1200), T("n9a", K["F_MICRO"]), -11, .79 / .75)
pose(M, "fx", room(filt(pitch(son("lampe-gymnase"), 1.05), 90, 7500), 1.8, .24, 4200), T("n9a", K["F_MICRO"]), -13, .06 / 1.05)      # le sien, tout près
# ---------------------------------------------------------------- n9b les pages : un claquement de papier par page, de plus en plus lent ; la dernière se pose
pf = son("papier-feuille"); a_ = attaque(pf); clap = fade(filt(pf[int(max(0, a_ - .003) * SR):int((a_ + .07) * SR)], 500, 11000), .001, .04)
if QB == "n9b":
    K = commun("n9b", F_POSE=23.8, PAGES=None)
    tp = N9B + (K["F_POSE"] - 1) / 24; inst = []
    if K["PAGES"] is not None and hasattr(K["PAGES"], "__len__"): inst = [N9B + (float(f) - 1) / 24 for f in K["PAGES"]]
    else:
        t = tp; e = .17
        while t > N9B - .02: inst.append(t); t -= e; e = max(.012, e * .74)
    for t in inst[:140]: u = np.clip((tp - t) / .8, 0, 1); pose(M, "fx", pan(pitch(clap, 1.0 + .25 * u + .1 * rng.uniform(-1, 1)), .15 * rng.uniform(-1, 1)), t, -16 - 9 * u, .003)
    M.put("fx", suit(filt(fade(loop(pf, int((tp - N9B + .05) * SR)), .01, .1), 900, 9000), [(0, -20), (.5, -24), (.9, -34)]), N9B, 0)
    pose(M, "fx", room(filt(son("papier-pile", repli="objet-ceramique-bois"), 45, 6500), .9, .16, 3500), tp, -10, attaque(son("papier-pile", repli="objet-ceramique-bois")))
else:                                                                        # n9c : la page de titre, puis la longue table ; un souffle entre par la porte et court sur les 258 feuilles ; le pays s'entend dehors
    import n9c_commun as K9                                                     # les repères viennent du plan, sans repli
    K = {k: getattr(K9, k) for k in ("T_REGARD", "T_SOUFFLE", "T_PASSAGE", "T_ELAN")}; g9 = np.random.default_rng(9); so = N9B + K["T_SOUFFLE"]; court = K["T_PASSAGE"] - K["T_SOUFFLE"] + .15; print("n9c :", {k: round(N9B + v, 3) for k, v in K.items()})
    z = np.array([K9.titre(1 + 24 * t - getattr(K9, "DEC", 0))[:, 2].max() for t in np.arange(0, K["T_REGARD"] + .30, 1 / 240)]); e = np.abs(np.gradient(z)); e = np.convolve(e, np.ones(9) / 9, "same"); e = np.interp(np.arange(int(len(e) / 240 * SR)) / SR, np.arange(len(e)) / 240, e / e.max())      # vitesse du coin de la page de titre, image par image
    M.etq = "page"; x = filt(loop(pf[int(.05 * SR):], len(e)), 900, 10000); x = x / np.sqrt(np.convolve((x ** 2).mean(1), np.ones(960) / 960, "same") + 1e-9)[:, None]; M.put("fx", pan(fade(x * (e ** .8)[:, None], .03, .30), .22), N9B, -36)                  # le coin de la page frémit tout près, exactement quand on le voit bouger
    M.etq = "frisson"
    for t in np.sort(g9.beta(2.0, 2.4, 90)) * court: r = 1.05 + .25 * g9.uniform(-1, 1); u = t / court; pose(M, "fx", room(pan(pitch(clap, r), (.15 + .5 * u) * g9.uniform(-1, 1)), 1.7 - .9 * u, .34 - .20 * u, 4200), so + t, -22 + 9 * u + 3 * g9.uniform(-1, 1), .003)
    M.etq = "vent_porte"; M.put("amb", suit(filt(seg(son("vent-atacama", 9), N9B - .05, N10 + .1, .1, .1), 80, 3800), [(0, -22), (K["T_SOUFFLE"], -14), (K["T_SOUFFLE"] + .5, -7), (3.3, -5)]), N9B - .05, 0)
    M.etq = None; M.put("amb", suit(room(filt(seg(son("foret-bobiri", 20), N9B + K["T_REGARD"], N10 + .1, .5, .1), 300, 6000), 1.8, .4, 3000)[:int((N10 + .1 - N9B - K["T_REGARD"]) * SR)], [(0, -22), (1.2, -13), (2.4, -9)]), N9B + K["T_REGARD"], 0)
M.put("amb", room(filt(seg(son("bureau-vide", 4), N9B, N10 + .02, .05, .02), 60, 1500), 2.2, .4, 1400)[:int((N10 - N9B + .02) * SR)], N9B, 1)
if QB == "n9c" and QN == "n10b":                                             # l'appareil accélère vers la porte et la franchit : un souffle d'air et de mer monte, culmine à la coupe, se défait avant « Colas Gabon »
    s0, s1 = max(66.0, phrase("À la tête")["fin"] + .07), phrase("Colas Gabon. Bien")["debut"] - .02; pk = N10 - s0; L_ = s1 - s0
    env_ = lambda n, creux: db(np.interp(np.arange(n) / SR, [0, pk * .45, pk * .80, pk, pk + .09, pk + .20, L_], [-34, creux, -6, 0, -7, -18, -46]))[:, None]
    ai = seg(son("vent-altitude", 6, repli="vent-atacama"), s0, s1, .02, .02); ai = balaye(filt(ai, 140), [(0, 0), (pk, 1), (L_, .2)], 700, 6500); me = balaye(filt(seg(son("mer-nuit", 4.2), s0, s1, .02, .02), 220), [(0, 0), (pk, 1), (L_, .3)], 900, 9000)
    M.etq = "souffle_coupe"; M.put("fx", fade(ai * env_(len(ai), -17), .01, .02), s0, 7); M.put("fx", fade(me * env_(len(me), -13), .01, .02), s0, 9); M.etq = None
# ---------------------------------------------------------------- n10 la forteresse au soleil : le vent, la toile, la rafale
if QN == "n10":
    K = commun("n10", T_RAFALE=4.30); ra = N10 + K["T_RAFALE"]
    M.put("amb", suit(filt(seg(son("vent-altitude", 2, repli="vent-atacama"), N10, P5 + .15, .02, .15), 60, 4500), [(0, -4), (3.4, -5), (4.4, 1), (6.4, -1)]), N10, 0)
    M.put("amb", suit(filt(seg(son("foret-bobiri", 20), N10, P5 + .05, .05, .05), 350, 7000), [(0, -7), (2.5, -14), (6, -18)]), N10, 0)
    dr = son("drapeau", repli="papier-pliage"); M.put("fx", suit(filt(seg(dr, N10 + .5, P5 + .12, .8, .12), 70, 6500), [(0, -22), (1.6, -12), (3.6, -10), (4.0, -3), (5.8, -4)]), N10 + .5, 0)
    dc = son("drapeau-coup", repli="papier-pliage"); pose(M, "fx", room(filt(dc, 45, 7000), 1.6, .18, 3200), ra + .12, -3, attaque(dc)); pose(M, "fx", filt(pitch(son("souffle-grave-6"), .85), 26, 900), ra + .15, -8, .881 / .85)
else:                                                                        # n10b : on sort par la porte ; le vent, la forêt, puis l'océan qui prend toute la place quand les trois bandes se rangent (« souveraineté », 4,33 s dans N10.wav)
    q = phrase("un acte"); tb = q["pose"] - q["coupe"][0] + 4.33 - N10; VAGUE = 1.9                                                  # une vague entière de l'enregistrement monte de 2,1 à 2,9 s
    M.put("amb", suit(filt(seg(son("vent-altitude", 2, repli="vent-atacama"), N10, P5 + .10, .02, .10), 60, 4500), [(0, -13), (.42, -11), (.58, -2), (2.0, 1), (3.5, -7), (4.1, -11), (6.4, -13)]), N10, 0)
    M.put("amb", suit(filt(seg(son("foret-bobiri", 20), N10 + .15, P5 + .05, .3, .05), 350, 8000), [(0, -19), (.30, -17), (.45, -6), (1.6, -7), (3.0, -11), (6, -13)]), N10 + .15, 0)
    M.put("amb", suit(filt(seg(son("mer-nuit", 9), N10, P5 + .08, .05, .08), 70, 7500), [(0, -19), (.42, -17), (.60, -8), (1.9, -1), (tb, 6), (6.1, 7)]), N10, 0)
    VAG = son("mer-nuit"); M.put("amb", suit(fade(filt(VAG[int(VAGUE * SR):int((VAGUE + 2.6) * SR)], 90, 9000), .5, .5), [(0, -8), (.7, 4), (2.4, 0)]), N10 + 4.9 - .55, 0)      # la vague qui se brise au bord, à gauche
    M.put("amb", suit(filt(seg(son("oiseaux-fleuve", 4, repli="foret-tutu"), N10 + 1.0, P5 + .02, .5, .05), 600, 9000), [(0, -22), (3.1, -16), (3.6, -8), (5.2, -9)]), N10 + 1.0, 0)
    M.etq = "souverainete"; pose(M, "fx", filt(pitch(son("souffle-grave-6"), .85), 26, 900), N10 + tb + .05, -8, .881 / .85)
M.etq = None; pose(M, "fx", pan(filt(son("souffle-grave-6"), 40, 3200), np.linspace(-.6, .9, len(son("souffle-grave-6")))), P5 - .03, -13, .881)
# ---------------------------------------------------------------- p5 le nom : un déclic par lettre, le courant qui monte, le dernier A seul, puis le logo
import p5_commun as K5
NUIT = FIN + 10 / 24                                                          # le hall et le courant s'éteignent avec l'image (10 images de fondu), la musique va jusqu'au bout
hall = filt(seg(son("bureau-vide", 8), P5 - .05, NUIT, .05, .8), 60, 1200); M.put("amb", fade(room(hall, 2.2, .45, 1400)[:len(hall)], 0, .30), P5 - .05, 3)
bz = filt(seg(son("lampe-bourdonnement"), T("p5", K5.ON1[0]), NUIT, .3, .9), 70, 3200); M.put("amb", suit(bz, [(0, -14), (1.2, -2), (3.0, -4), (5, -8)]), T("p5", K5.ON1[0]), 0)
lettres = list(K5.ON1) + list(K5.ON2)
for i, f in enumerate(lettres):
    x = pitch(L4, 1.42 + .10 * rng.uniform(-1, 1)); x = filt(fade(x, .001, .45), 220, 7500); u = (i / (len(K5.ON1) - 1)) if i < len(K5.ON1) else (i - len(K5.ON1)) / (len(K5.ON2) - 1)
    pose(M, "fx", room(pan(x, -.5 + u), 1.6, .22, 3600), T("p5", f + 2), -23 + 4 * (i >= len(K5.ON1)) + rng.uniform(-1, 1), .06 / 1.42)
der = T("p5", K5.ON2[-1] + 2); plein = T("p5", getattr(K5, "F_SUFFIT", 68.0))
pose(M, "fx", room(filt(son("lampe-gymnase"), 60, 7000), 2.6, .30, 3000), der, -14, .06)
pose(M, "fx", room(filt(pitch(son("metal-plaque-lourde_pret_4"), .52), 32, 1100), 3.2, .5, 1400), plein, -11, .05 / .52)
pose(M, "fx", filt(pitch(son("souffle-grave-1"), .7), 32, 900), plein + .1, -12, .79 / .7)
for k, f in enumerate(np.linspace(K5.LOGO_ON[0], K5.LOGO_ON[1], 5)): pose(M, "fx", room(pan(filt(fade(pitch(L4, 1.6 - .05 * k), .001, .4), 260, 5200), -.2 + .1 * k), 1.6, .30, 3000), T("p5", f + 2), -29 + k, .06 / 1.6)
# ---------------------------------------------------------------- voix, musique, master
v, sr = sf.read(next(p for p in (VX + "/voix.wav", VX + "/voix.flac") if os.path.exists(p))); v = np.stack([v, v], 1)[:M.n]; v = np.pad(v, ((0, M.n - len(v)), (0, 0)))
v = suit(v, [(0, 0), (P4 + 3.22, 0), (P4 + 3.30, 3), (P4 + 3.68, 3), (P4 + 3.78, 0), (DUR, 0)])          # « se dessine » : la voix baisse, la musique non
v = filt(v, 75); w = room(v, 1.1, .06, 3800)[:M.n]; mt = pyln.Meter(SR); w *= db(-17.0 - mt.integrated_loudness(w))
amb, fx = duck(M.bus["amb"], w, 5.0), duck(M.bus["fx"], w, 5.0); GA, GF = gains_voix(amb, amb + fx, w, 10.0, .08, .05), gains_voix(fx, amb + fx, w, 8.0, 0, .07)      # les bruitages gardent leur attaque, seule leur queue s'efface
print("place faite à la voix, dB au plus par plan :", {k_: [round(float(max(G_[b_][int(D[k_] * SR):int(FINP[k_] * SR)].max() for G_ in (GA, GF))), 1) for b_ in range(3)] for k_, _ in F}); amb, fx = degage(amb, GA), degage(fx, GF)
amb = suit(amb, [(0, 0), (P4 - .1, 0), (P4 + .3, -4), (P4 + 3.8, -4), (P4 + 4.4, 0), (DUR, 0)])
if A.sans_musique: mu = np.zeros((M.n, 2))
else:
    mu = load(H + "/musique.flac")[:M.n]; mu = np.pad(mu, ((0, M.n - len(mu)), (0, 0)))
    i0, i1 = int((env - .05) * SR), int(clic * SR); L_ = i1 - i0; src = mu[i0 - L_:i0][::-1].copy(); k = np.linspace(0, 1, L_)[:, None]      # n2 : la musique repart à l'envers avec les aiguilles, puis se tait net sur 1959
    env_ = np.clip(np.arange(L_) / (.10 * SR), 0, 1)[:, None]; bas = filt(src, None, 900); src = src * (1 - .55 * k) + bas * .55 * k; mu[i0:i1] = mu[i0:i1] * (1 - env_) + suit(src, [(0, -2), (L_ / SR * .5, 1), (L_ / SR, 2)]) * env_
    q = room(fade(mu[i1 - int(.6 * SR):i1], .3, .004), 1.6, 1.0, 1800)[int(.6 * SR):]; m_ = int(N3 * SR) - i1 - int(.02 * SR); mu[i1:i1 + m_] = fade(np.pad(q, ((0, max(0, m_ - len(q))), (0, 0)))[:m_], .001, .2) * db(-6)
    a, b = int((P5 + 1.85) * SR), int((P5 + 3.87) * SR); q = room(fade(mu[a:b], .4, .02), 5.5, 1.0, 5200)                       # l'accord final tient jusqu'au bout
    q = q[b - a - int(.35 * SR):]; q = q[:M.n - b + int(.35 * SR)]; q = fade(q, .35, 1.9); q *= db(rms(mu[int((P5 + 2.85) * SR):b]) - rms(q[:int(.8 * SR)]) - 1.5); mu[M.n - len(q):] += q
    G = [(0, 2), (P2, 2), (P2 + .4, 0), (P3 - .2, 1), (P3, 0), (N2, -1), (N3 - .01, 0), (N3, 0), (N7, 0), (P4, -1), (P4 + 3.1, -2), (P4 + 3.25, -6), (P4 + 3.7, -6), (P4 + 4.0, -2), (N9A + .2, 0), (N10, 0), (P5, 0), (DUR, 0)]
    mu = suit(mu, G) * db(-5.0); t_ = np.arange(M.n) / SR; k_ = lambda a, b: np.clip((t_ - a) / (b - a), 0, 1)[:, None]
    g_ = filt(mu, None, 150); mu = mu + (g_[:, :1] - g_) * k_(P5, P5 + .25); mu = mu + filt(mu, 300) * (db(10) - 1) * k_(P5 + 3.55, P5 + 4.05); amb = amb * (1 - (1 - db(-5)) * k_(P5 + 3.65, P5 + 4.15))
    j0, j1 = int((FIN - .25) * SR), int((FIN + .05) * SR); u_ = np.clip((np.arange(M.n) - j0) / (j1 - j0), 0, 1)[:, None]              # après la dernière image : plus aucune note nouvelle, seulement la résonance de ce qui vient d'être joué
    q = room(fade(mu[int((FIN - 2.2) * SR):j1], .4, .10), 4.2, 1.0, 4200); q = q[j0 - int((FIN - 2.2) * SR):][:M.n - j0]; q = np.pad(q, ((0, M.n - j0 - len(q)), (0, 0))) * db(rms(mu[int((FIN - .45) * SR):j0]) - rms(q[int(.05 * SR):int(.30 * SR)]) - 2.5)
    mu = mu * np.cos(u_ * np.pi / 2); mu[j0:] += fade(q, 0, .75) * np.sin(u_[j0:] * np.pi / 2)
    mu = duck(mu, w, 9.5, .10, .60)
print("assemblé en %.0f s" % (time.time() - T0_), flush=True); mix = w + amb + fx + mu; g = A.lufs - mt.integrated_loudness(mix)
for _ in range(3): y = limiter(mix * db(g), -1.6); g += A.lufs - mt.integrated_loudness(y)
y = limiter(mix * db(g), -1.6); y = fade(y, .002, .25); sf.write(A.sortie, y, SR, subtype="PCM_24")
print("intégré %.1f LUFS, crête %.1f dBFS, gain %.1f dB" % (mt.integrated_loudness(y), peak(y), g)); print("sons manquants :", sorted(set(MANQUE)) or "aucun")
if A.pistes:
    os.makedirs(A.pistes, exist_ok=True)
    for n_, x in (("voix", w), ("ambiances", amb), ("bruitages", fx), ("musique", mu)): sf.write("%s/%s.wav" % (A.pistes, n_), x * db(g), SR, subtype="PCM_24")
for k_, c_ in F + [["fin", 24]]:
    if k_ == "fin": D[k_], FINP[k_] = FIN, DUR
    s = slice(int(D[k_] * SR), int(FINP[k_] * SR)); print("%-4s" % k_, "  ".join("%s %6.1f" % (q, rms(x[s]) + g) for q, x in (("voix", w), ("amb", amb), ("bruit", fx), ("mus", mu), ("total", mix))))
json.dump(sorted(UTIL), open(VX + "/sons_utilises.json", "w"), ensure_ascii=False, indent=1)
if A.mesures:
    os.makedirs(A.mesures, exist_ok=True)
    for e_ in sorted({k.split("|")[0] for k in M.bus if "|" in k}): sf.write("%s/%s.wav" % (A.mesures, e_), sum(degage(duck(x, w, 5.0), GF if k.endswith("|fx") else GA) for k, x in M.bus.items() if k.startswith(e_ + "|")) * db(g), SR, subtype="PCM_24")
