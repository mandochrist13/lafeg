"""mix.py [--musique fichier.wav] [--sortie mix.wav] [--pistes dossier] : bande son de l'extrait 3D (24,5 s).

Voix (voix.wav) + musique montée + sons réels calés sur l'image. Les instants viennent des plans eux-mêmes
(p2_commun, p4_commun, p5_commun) : si un plan change de rythme, le son suit. Temps en secondes du film ; niveaux en dB."""
import sys, os, argparse, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "plans")]
from mixlib import *
import soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument("--musique", default=""); ap.add_argument("--sortie", default=H + "/mix.wav"); ap.add_argument("--pistes", default=""); ap.add_argument("--gm", type=float, default=-5.0); ap.add_argument("--lufs", type=float, default=-16.0)
A = ap.parse_args()
AU = os.environ.get("SONS", os.path.join(H, "..", "audio"))
P1, P2, P3, P4, P5, DUR = 0.0, 5.0, 8.75, 14.25, 18.75, 24.5
T = lambda debut, f: debut + (f - 1) / 24                                     # image d'un plan → seconde du film
son = lambda nom, a=0.0, d=None: load("%s/%s/%s.wav" % (AU, nom.split("_pret")[0], nom if "_pret" in nom else nom + "_pret"), a, d)


def loop(x, n, x_fade=.6):
    """prolonge une ambiance trop courte par fondu croisé"""
    k = int(x_fade * SR); out = x.copy()
    while len(out) < n:
        a = np.linspace(0, 1, k)[:, None]; out = np.concatenate([out[:-k], out[-k:] * np.sqrt(1 - a) + x[:k] * np.sqrt(a), x[k:]])
    return out[:n]


def seg(x, a, b, fa=.3, fb=.3): return fade(loop(x, int((b - a) * SR)), fa, fb)


def pose(M, bus, x, t, gain, attaque=.05, **k):
    """pose un son pour que son attaque (à `attaque` secondes dans le fichier) tombe à l'instant t"""
    M.put(bus, x, t - attaque, gain)


def suit(x, pts):
    """gain variable (dB) par points (seconde dans l'extrait, dB)"""
    t = np.arange(len(x)) / SR; return x * db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))[:, None]


M = Mix(DUR)
# ---------------------------------------------------------------- 1. la forteresse : une vraie forêt d'Afrique de l'Ouest à l'aube, le vent en altitude
M.put("amb", suit(filt(seg(son("foret-bobiri"), P1, P2 + .35, .05, .30), 120, 9500), [(0, -9), (1.2, -4), (4.2, -1), (5.35, -6)]), P1, 0)
M.put("amb", suit(filt(seg(son("foret-aube-atwea"), P1, P2 + .2, .05, .2), 250), [(0, 0), (5, 0)]), P1, 0)
M.put("amb", suit(filt(seg(son("vent-atlas", 4), P1, P2 + .2, .05, .2), 60, 1400), [(0, -8), (3, -12), (5, -14)]), P1, 0)
pose(M, "fx", filt(pitch(son("souffle-grave-6"), .72), 24, 900), .10, -8, .881 / .72)
# ---------------------------------------------------------------- 2. la porte : choc de nef, serrure, bois et gonds, chaîne, puis le vent et le dehors
import p2_commun as K2
cede = T(P2, 20); touche = T(P2, 40)                                          # les vantaux tournent dès 13, mais de face l'ouverture ne se voit qu'à partir de 20
pose(M, "fx", filt(room(pitch(son("porte-choc-nef_pret_2"), .80), 3.0, .45, 1800), 28, 2600), P2 + .02, -8, .06 / .80)
RF = P3 + 1.55                                                                                        # le reflet a fini de s'éloigner : on est dans le bureau
salle = filt(seg(son("bureau-vide"), P2, P3 + .6, .05, .5), 50, 500); M.put("amb", fade(room(salle, 2.8, .5, 900)[:len(salle)], 0, .3), P2, 4)
pose(M, "fx", room(fade(son("porte-serrure_pret_1", .55), .035, .01), 2.4, .35, 2400), cede - .08, -13, .09)
pose(M, "fx", room(filt(son("porte-choc-battant"), 40, 1500), 2.6, .4, 1500), cede, -9, .06)
g = fade(son("porte-grincement-grave_pret_2_grave", 1.9, 3.9), .05, .5); M.put("fx", room(suit(g, [(0, -4), (1.4, 1), (2.6, -2), (3.9, -12)]), 2.6, .30, 2600), cede + .02, -5)
g = fade(filt(son("porte-chateau-entiere", .5, 3.7), 45, 1700), .08, .6); M.put("fx", room(suit(g, [(0, -3), (2.0, -3), (3.7, -14)]), 2.6, .30, 1800), cede + .05, -15)
c = fade(son("chaine-lourde_pret_1", 0, 3.2), .02, .5); M.put("fx", room(pan(c, -.55), 2.4, .35, 3200), cede + .25, -21)
def eloigne(x, t0):
    """le dehors devient un reflet : à partir de P3, le son se bouche et recule"""
    y = filt(x, 180, 850); t = t0 + np.arange(len(x)) / SR; k = np.clip((t - P3 - .1) / 1.1, 0, 1)[:, None]; k = k * k * (3 - 2 * k); return x * np.sqrt(1 - k) + y * np.sqrt(k) * .8


M.put("amb", suit(eloigne(filt(seg(son("vent-atacama", 14), cede, RF, .2, .5), 90, 5200), cede), [(0, -30), (1.2, -14), (2.4, -8), (3.3, -4), (4.8, -14)]), cede, 0)      # le dehors entre avec la lumière
M.put("amb", suit(eloigne(filt(seg(son("foret-bobiri", 14), touche, RF, .5, .5), 300, 8000), touche), [(0, -20), (2.1, -5), (3.6, -14)]), touche, 0)
# ---------------------------------------------------------------- 3. le reflet, puis le bureau : presque le silence, la mise au point qui glisse deux fois, l'éclat du laiton
M.put("amb", seg(son("bureau-calme"), P3 + .3, P4 + .3, .9, .5), P3 + .3, 0)
M.put("amb", filt(seg(son("foret-bobiri", 26), P3 + .6, P4 + .3, .8, .5), 400, 1500), P3 + .6, -12)      # le dehors derrière la vitre
pose(M, "fx", filt(pitch(son("souffle-grave-1"), .9), 40, 1100), T(P3, 16), -14, .79 / .9)               # la caméra recule : ce n'était qu'un reflet
pose(M, "fx", room(pan(fade(filt(son("objet-verre-bois_pret_1"), 200, 7000), .003, .1), .1), .6, .2, 5200), T(P3, 48), -25)      # les lunettes deviennent nettes
pose(M, "fx", filt(pitch(son("souffle-grave-1"), .8), 40, 700), T(P3, 67), -17, .79 / .8)                # bascule vers le portrait
pose(M, "fx", room(pan(filt(pitch(son("metal-tintement-pierre_pret_1"), .62), 500, 6500), .25), 2.2, .55, 4200), T(P3, 106), -15, .05 / .62)      # le trait de lumière sur le laiton
# ---------------------------------------------------------------- 4. la ville : la mer, un chantier au loin, les lampadaires un par un
M.put("amb", suit(seg(son("mer-nuit", 3), P4 - .35, P5 + .1, .5, .15), [(0, 2), (4.8, 2)]), P4 - .35, 0)
M.put("amb", filt(seg(son("chantier-poznan", 8), P4 - .1, P5 + .1, .5, .2), 200, 1500), P4 - .1, -6)
import p4_commun as K4
F0, F1 = getattr(K4, "F_ALLUME", 74.0), getattr(K4, "F_FIN", 91.0); rng = np.random.default_rng(4); L4 = son("lampe-disjoncteur"); G4 = son("lampe-gymnase"); n = 13
for i, f in enumerate(getattr(K4, "F_CHANTIERS", [8, 23, 38])):                                         # chantier après chantier : un disjoncteur au loin, porté par l'eau
    pose(M, "fx", room(pan(filt(pitch(G4, .92 - .06 * i), 70, 2600 - 500 * i), -.70 + .40 * i), 2.4, .42, 1900), T(P4, f), -14 - 2.5 * i, .06 / (.92 - .06 * i))
for i in range(n):                                                                                    # les lampadaires, de gauche à droite : de plus en plus nets et proches, la course sort par la droite
    u = i / (n - 1); x = pitch(L4 if i % 3 else G4, 1.28 - .30 * u + .05 * rng.uniform(-1, 1)); x = filt(fade(x, .001, .4), 160, 1800 + 7000 * u)
    pose(M, "fx", room(pan(x, -.7 + 1.5 * u), 1.2, .30 - .14 * u, 3000), T(P4, F0 + (F1 - F0) * u ** 1.15), -17 + 2 * u, .06 / 1.2)
pose(M, "fx", pan(filt(son("souffle-grave-6"), 40, 3200), np.linspace(-.6, .9, len(son("souffle-grave-6")))), P5 - .03, -13, .881)
# ---------------------------------------------------------------- 5. le nom : un déclic par lettre, le courant qui monte, le dernier A seul, puis le logo
import p5_commun as K5
hall = filt(seg(son("bureau-vide", 8), P5 - .05, DUR, .05, .8), 60, 1200); M.put("amb", room(hall, 2.2, .45, 1400)[:len(hall)], P5 - .05, 3)
bz = filt(seg(son("lampe-bourdonnement"), T(P5, K5.ON1[0]), DUR, .3, .9), 70, 3200); M.put("amb", suit(bz, [(0, -14), (1.2, -2), (3.0, -4), (5, -8)]), T(P5, K5.ON1[0]), 0)
lettres = list(K5.ON1) + list(K5.ON2)
for i, f in enumerate(lettres):
    x = pitch(L4, 1.42 + .10 * rng.uniform(-1, 1)); x = filt(fade(x, .001, .45), 220, 7500); u = (i / (len(K5.ON1) - 1)) if i < len(K5.ON1) else (i - len(K5.ON1)) / (len(K5.ON2) - 1)
    pose(M, "fx", room(pan(x, -.5 + u), 1.6, .22, 3600), T(P5, f + 2), -23 + 4 * (i >= len(K5.ON1)) + rng.uniform(-1, 1), .06 / 1.42)
der = T(P5, K5.ON2[-1] + 2); plein = T(P5, getattr(K5, "F_SUFFIT", 68.0))
pose(M, "fx", room(filt(son("lampe-gymnase"), 60, 7000), 2.6, .30, 3000), der, -14, .06)                 # le nom est complet
pose(M, "fx", room(filt(pitch(son("metal-plaque-lourde_pret_4"), .52), 32, 1100), 3.2, .5, 1400), plein, -11, .05 / .52)      # « suffit » : sa lumière emplit la pièce
pose(M, "fx", filt(pitch(son("souffle-grave-1"), .7), 32, 900), plein + .1, -12, .79 / .7)
for k, f in enumerate(np.linspace(K5.LOGO_ON[0], K5.LOGO_ON[1], 5)):
    pose(M, "fx", room(pan(filt(fade(pitch(L4, 1.6 - .05 * k), .001, .4), 260, 5200), -.2 + .1 * k), 1.6, .30, 3000), T(P5, f + 2), -29 + k, .06 / 1.6)

# ---------------------------------------------------------------- voix, musique, master
v, sr = sf.read(H + "/voix.wav"); v = np.stack([v, v], 1)[:M.n]; v = np.pad(v, ((0, M.n - len(v)), (0, 0)))
v = suit(v, [(0, 0), (17.47, 0), (17.55, 3), (17.93, 3), (18.03, 0), (24.5, 0)])                      # « se dessine » : la voix baisse, la musique non
v = filt(v, 75); w = room(v, 1.1, .06, 3800)[:M.n]                                                    # un rien d'air autour de la voix
import pyloudnorm as pyln
mt = pyln.Meter(SR); w *= db(-17.0 - mt.integrated_loudness(w))
amb, fx = M.bus["amb"], M.bus["fx"]
amb = duck(amb, w, 5.0); fx = duck(fx, w, 5.0)
amb = suit(amb, [(0, 0), (14.1, 0), (14.5, -4), (18.0, -4), (18.7, 0), (24.5, 0)])                      # « Chantier après chantier… » : la mer et la ville laissent passer la phrase
if A.musique:
    mu = load(A.musique)[:M.n]; mu = np.pad(mu, ((0, M.n - len(mu)), (0, 0)))
    a, b = int(20.6 * SR), int(22.62 * SR); q = room(fade(mu[a:b], .4, .02), 5.5, 1.0, 5200)                # l'accord final tient jusqu'au bout : sa propre résonance prend le relais
    q = q[b - a - int(.35 * SR):]; q = q[:M.n - b + int(.35 * SR)]; q = fade(q, .35, .9); q *= db(rms(mu[int(21.6 * SR):b]) - rms(q[:int(.8 * SR)]) - 1.5); mu[M.n - len(q):] += q
    mu = suit(mu, [(0, 7), (.9, 7), (1.4, 3.5), (3.7, 3.5), (4.2, 6), (4.6, 6), (5.0, 3), (7.0, 7), (9.0, 8), (9.20, 0), (14.1, 0), (14.5, -3), (17.3, -3), (17.5, -7), (17.95, -7), (18.25, -3), (18.7, 0), (24.5, 0)]) * db(A.gm)      # l'ouverture de la musique est très douce : on la remonte, sans toucher au coup de 9,25 s
    t_ = np.arange(M.n) / SR; k_ = lambda a, b: np.clip((t_ - a) / (b - a), 0, 1)[:, None]
    g_ = filt(mu, None, 150); mu = mu + (g_[:, :1] - g_) * k_(18.75, 19.0)                               # la note grave de la fin est en opposition de phase : sur un seul haut-parleur elle s'annulait sous le nom
    mu = mu + filt(mu, 300) * (db(10) - 1) * k_(22.3, 22.8)                                             # l'accord final n'avait que du grave : au téléphone, le logo restait sans musique
    amb = amb * (1 - (1 - db(-5)) * k_(22.4, 22.9))
    mu = duck(mu, w, 9.5, .10, .60)
else: mu = np.zeros((M.n, 2))
mix = w + amb + fx + mu
g = A.lufs - mt.integrated_loudness(mix)
for _ in range(3):
    y = limiter(mix * db(g), -1.6); g += A.lufs - mt.integrated_loudness(y)
y = limiter(mix * db(g), -1.6); y = fade(y, .002, .25)
sf.write(A.sortie, y, SR, subtype="PCM_24")
print("integre %.1f LUFS, crete %.1f dBFS, gain %.1f dB" % (mt.integrated_loudness(y), peak(y), g))
if A.pistes:
    os.makedirs(A.pistes, exist_ok=True)
    for n_, x in (("voix", w), ("ambiances", amb), ("bruitages", fx), ("musique", mu)): sf.write("%s/%s.wav" % (A.pistes, n_), x * db(g), SR, subtype="PCM_24")
    for a, b, n_ in ((P1, P2, "p1"), (P2, P3, "p2"), (P3, P4, "p3"), (P4, P5, "p4"), (P5, DUR, "p5")):
        s = slice(int(a * SR), int(b * SR)); print(n_, " ".join("%s %.1f" % (k, rms(x[s]) + g) for k, x in (("voix", w), ("amb", amb), ("fx", fx), ("mus", mu))))
