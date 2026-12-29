"""outils.py : la table de mixage de « Le port, la nuit » (numpy, scipy). 48 kHz stéréo, flottant, temps en secondes du film.
Tous les niveaux d'effets sont donnés en « niveau ressenti » (pondération K, comme les LUFS) : la voix parle vers −17, un effet présent est vers −26, un fond vers −40."""
import os, subprocess
import numpy as np
from scipy import signal
import soundfile as sf
SR = 48000
H = os.path.dirname(os.path.abspath(__file__))
SONS, BIBLIO = H + "/sons", os.path.normpath(H + "/../audio")
db = lambda x: 10 ** (x / 20)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
crete = lambda x: 20 * np.log10(np.abs(x).max() + 1e-12)
_cache, _ir, MANQUE, UTIL, EN_COURS = {}, {}, [], set(), []                    # EN_COURS : les fichiers lus pour le prochain événement posé


# ---------------------------------------------------------------- lecture
def lit(p):
    """un fichier entier en (n, 2) à 48 kHz, gardé en mémoire"""
    if p not in _cache:
        try:
            x, sr = sf.read(p, dtype="float64", always_2d=True)
            if sr != SR: x = signal.resample_poly(x, SR // np.gcd(SR, sr), sr // np.gcd(SR, sr), axis=0)
        except Exception:
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)
        _cache[p] = x[:, :2] if x.shape[1] >= 2 else np.repeat(x, 2, 1)
    return _cache[p].copy()


def son(nom, a=0.0, d=None, repli=None):
    """un son préparé : d'abord son3/sons/<nom>.wav (faits pour ce film), puis la bibliothèque audio/ (nom, ou nom_pret_2 pour une variante) ; a = départ, d = durée (s)"""
    base = nom.split("_pret")[0]; essais = [SONS + "/" + nom + ".wav", "%s/%s/%s.wav" % (BIBLIO, base, nom if "_pret" in nom else nom + "_pret"), "%s/%s/%s_pret_1.wav" % (BIBLIO, base, base)]
    p = next((q for q in essais if os.path.exists(q)), None)
    if p is None:
        MANQUE.append(nom); return son(repli, a, d) if repli else np.zeros((SR // 2, 2))
    UTIL.add(os.path.relpath(p, H)); EN_COURS.append(os.path.relpath(p, H)); x = lit(p); L = len(x) / SR; a = a if a < L - .5 else (a % max(L - .5, .1) if L > 1 else 0.0); i = int(a * SR); return (x[i:i + int(d * SR)] if d else x[i:]).copy()


def existe(nom): return os.path.exists(SONS + "/" + nom + ".wav")


# ---------------------------------------------------------------- traitements simples
def filt(x, lo=None, hi=None, order=2):
    """coupe-bas lo, coupe-haut hi (Hz), sans décalage de phase"""
    if lo: x = signal.sosfiltfilt(signal.butter(order, lo, "hp", fs=SR, output="sos"), x, axis=0)
    if hi: x = signal.sosfiltfilt(signal.butter(order, hi, "lp", fs=SR, output="sos"), x, axis=0)
    return x


def pitch(x, r):
    """relecture à vitesse r (0,5 = une octave plus bas, deux fois plus long)"""
    n = int(len(x) / r); t = np.arange(n) * r; i = np.minimum(t.astype(int), len(x) - 2); f = (t - i)[:, None]
    return x[i] * (1 - f) + x[i + 1] * f


def vitesse(x, v):
    """relecture à vitesse variable : v = une valeur par échantillon de sortie (1 = normale) ; le son est repris au début s'il est trop court"""
    t = np.concatenate([[0], np.cumsum(v)[:-1]]); x = boucle(x, int(t[-1]) + 3) if t[-1] + 3 > len(x) else x; i = t.astype(int); f = (t - i)[:, None]
    return x[i] * (1 - f) + x[i + 1] * f


def fade(x, a=.01, b=.05):
    x = x.copy(); n, m = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if n: x[:n] *= (np.sin(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]
    if m: x[-m:] *= (np.cos(np.linspace(0, np.pi / 2, m)) ** 2)[:, None]
    return x


def pan(x, p):
    """son mono placé de −1 (gauche) à 1 (droite) ; p : nombre ou courbe de même longueur ; puissance constante"""
    a = (np.clip(np.asarray(p, float), -1, 1) + 1) * np.pi / 4; m = x.mean(1); return np.stack([m * np.cos(a), m * np.sin(a)], 1) * 1.2


def place(x, p, large=.35):
    """son stéréo qui garde un peu de sa largeur et se place à p"""
    m = x.mean(1, keepdims=True); return pan(x, p) * (1 - large) + (m + (x - m)) * large


def suit(x, pts):
    """courbe de niveau : pts = [(seconde depuis le début de x, dB)]"""
    t = np.arange(len(x)) / SR; return x * db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))[:, None]


def boucle(x, n, x_fade=.6):
    """prolonge un fond en le recollant sur lui-même, sans trou ni bosse"""
    if len(x) < 2400: raise ValueError("son trop court pour être bouclé")
    k = int(min(x_fade, len(x) / SR / 3) * SR); out = x.copy()
    while len(out) < n: a = np.linspace(0, 1, k)[:, None]; out = np.concatenate([out[:-k], out[-k:] * np.sqrt(1 - a) + x[:k] * np.sqrt(a), x[k:]])
    return out[:n]


def balaye(x, pts, bas, haut):
    """coupe-haut mobile : le son s'ouvre de `bas` à `haut` Hz ; pts = [(seconde, ouverture 0..1)]"""
    k = np.interp(np.arange(len(x)) / SR, [p[0] for p in pts], [p[1] for p in pts])[:, None]; a, b = filt(x, None, bas), filt(x, None, haut); return a * (1 - k) + b * k


def salle(x, secondes=2.2, part=.35, sombre=2600, avant=.02, graine=1):
    """réverbération : réponse de bruit décroissant, plus sourde avec le temps ; `part` = proportion de salle"""
    c = (round(secondes, 2), sombre, avant, graine)
    if c not in _ir:
        n = int(secondes * 1.4 * SR); g = np.random.default_rng(graine); t = np.arange(n) / SR; ir = g.normal(size=(n, 2)) * np.exp(-6.9 * t / secondes)[:, None]
        clair = signal.sosfilt(signal.butter(2, sombre, "lp", fs=SR, output="sos"), ir, axis=0); sourd = signal.sosfilt(signal.butter(2, sombre * .4, "lp", fs=SR, output="sos"), ir, axis=0); k = np.clip(t / (secondes * .6), 0, 1)[:, None]
        ir = signal.sosfilt(signal.butter(1, 110, "hp", fs=SR, output="sos"), clair * (1 - k) + sourd * k * 1.6, axis=0); m = int(.004 * SR); ir[:m] *= np.linspace(0, 1, m)[:, None]; ir = np.concatenate([np.zeros((int(avant * SR), 2)), ir]); _ir[c] = ir / np.sqrt((ir ** 2).sum(0))
    ir = _ir[c]; y = np.stack([signal.fftconvolve(x[:, k], ir[:, k]) for k in (0, 1)], 1); y[:len(x)] += x * (1 - part) / max(part, 1e-6); return y * part


# ---------------------------------------------------------------- mesures
_K = [signal.tf2sos([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]), signal.tf2sos([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])]


def pondere(x):
    """pondération K (UIT-R BS.1770) à 48 kHz"""
    return signal.sosfilt(_K[1], signal.sosfilt(_K[0], x, axis=0), axis=0)


def niveau(x, fen=.1):
    """niveau ressenti le plus fort sur `fen` secondes (LUFS instantanés)"""
    e = (pondere(np.concatenate([x, np.zeros((int(.05 * SR), 2))])) ** 2).sum(1); n = int(fen * SR); c = np.cumsum(np.concatenate([[0], e])); m = (c[n:] - c[:-n]) / n if len(e) > n else np.array([e.mean()]); return -.691 + 10 * np.log10(m.max() + 1e-14)


def niveau_moyen(x): return -.691 + 10 * np.log10((pondere(x) ** 2).sum(1).mean() + 1e-14)


def attaque(x, seuil=.30):
    """instant (s) du premier son franc d'un fichier"""
    e = np.sqrt(np.convolve(x.mean(1) ** 2, np.ones(96) / 96, "same")); k = np.where(e > e.max() * seuil)[0]; return k[0] / SR if len(k) else 0.0


# ---------------------------------------------------------------- la table
class Table:
    """pistes « ambiances » et « effets » ; chaque effet est posé par son attaque, à un niveau ressenti voulu, et noté dans la liste des événements"""
    def __init__(s, duree): s.n = int(round(duree * SR)); s.duree = duree; s.bus = {}; s.ev = []

    def ajoute(s, piste, x, t, gain=0.0):
        b = s.bus.setdefault(piste, np.zeros((s.n, 2))); i = int(round(t * SR)); j = 0
        if i < 0: j, i = -i, 0
        k = min(len(x) - j, s.n - i)
        if k > 0: b[i:i + k] += x[j:j + k] * db(gain)

    def pose(s, x, t, niv, att=None, nom="", piste="effets", fen=.1, geste=None, seuil=.25):
        """pose un bruitage : son attaque tombe à l'instant t ; niv = niveau ressenti le plus fort (LUFS sur `fen` s) ; geste = instant du geste à l'image s'il diffère ; seuil = part de la force où l'on mesure l'attaque (bas pour ce qui commence doucement)"""
        a = attaque(x) if att is None else att; s.ajoute(piste, x, t - a, niv - niveau(x, fen))
        s.ev.append(dict(t=round(t, 3), nom=nom, niveau=niv, piste=piste, geste=round(t if geste is None else geste, 3), attaque=round(t - a + attaque(x[:int((a + .35) * SR)], seuil), 3), fichiers=sorted(set(EN_COURS)))); EN_COURS.clear()

    def lit(s, x, a, b, niv, fa=.3, fb=.3, courbe=None, nom="", piste="ambiances"):
        """étend un fond de a à b (s) au niveau moyen niv ; courbe = [(instant du film, dB)]"""
        y = boucle(x, int((b - a) * SR)); y = y * db(niv - niveau_moyen(y))
        if courbe: y = suit(y, [(t - a, g) for t, g in courbe])
        s.ajoute(piste, fade(y, fa, fb), a)
        s.ev.append(dict(t=round(a, 3), fin=round(b, 3), nom=nom, niveau=niv, piste=piste, fichiers=sorted(set(EN_COURS)))); EN_COURS.clear()


# ---------------------------------------------------------------- la voix passe devant
BANDES = ((300, 900, 9.0), (900, 2500, 8.0), (2500, 5200, 6.0))                 # Hz, Hz, écart voulu entre la voix et tout le reste (dB)


def bande(x, a, b): return signal.sosfiltfilt(signal.butter(2, [a, b], "bp", fs=SR, output="sos"), x, axis=0)


def niv_blocs(y, d, pas): return 10 * np.log10(signal.fftconvolve((y ** 2).mean(1), np.ones(int(d * SR)) / int(d * SR), "same").clip(0)[::pas] + 1e-12)


def parle(cle, pas=480, seuil=-42, avance=.08):
    p = (niv_blocs(cle, .06, pas) > seuil).astype(float); return np.maximum.reduce([np.roll(p, -k) for k in range(int(avance * SR / pas) + 1)])


def suiveur(q, att, rel, pas=480):
    a, r = 1 - np.exp(-pas / SR / att), 1 - np.exp(-pas / SR / rel); v, g = 0.0, np.zeros_like(q)
    for i, k in enumerate(q): v += (k - v) * (a if k > v else r); g[i] = v
    return g


def baisse(x, cle, prof=8.0, att=.12, rel=.45, avance=.10, seuil=-42, pas=480):
    """baisse x de `prof` dB quand la voix parle, et le laisse remonter entre les phrases"""
    g = suiveur(parle(cle, pas, seuil, avance), att, rel, pas); return x * db(-prof * np.interp(np.arange(len(x)), np.arange(len(g)) * pas, g))[:, None]


def gains_voix(x, tout, cle, maxi, avance, att, rel=.24, pas=480, bandes=BANDES):
    """dans chaque bande de la parole, de combien baisser `x` pour que la voix garde l'écart voulu sur la somme `tout` : juste ce qu'il faut, au plus `maxi` dB, seulement quand elle parle"""
    p = parle(cle, pas, -42, avance); out = []
    for lo, hi, ecart in bandes:
        q = np.clip(ecart - (niv_blocs(bande(cle, lo, hi), .40, pas) - niv_blocs(bande(tout, lo, hi), .12, pas)), 0, maxi) * p; g = suiveur(q, att, rel, pas); out.append(np.interp(np.arange(len(x)), np.arange(len(g)) * pas, g).astype(np.float32))
    return out


def degage(x, gains, bandes=BANDES):
    y = x.copy()
    for (lo, hi, _), g in zip(bandes, gains): y += bande(x, lo, hi) * (db(-g) - 1)[:, None]
    return y


def crete4(x, B):
    """crête du signal suréchantillonné x4, par blocs de B échantillons ; calculée par tranches de 13 s pour ne pas remplir la mémoire"""
    n = len(x) // B * B; o = np.empty(n // B); P_ = B * (640000 // B)
    for i in range(0, n, P_):
        a, e = max(0, i - 512), min(n, i + P_); u = np.abs(signal.resample_poly(x[a:min(len(x), e + 512)], 4, 1, axis=0)).max(1)[(i - a) * 4:(e - a) * 4]; o[i // B:e // B] = u.reshape(-1, 4 * B).max(1)
    return o


def limiteur(x, plafond=-1.5, avance=.004, rel=.08, B=16):
    """limiteur à anticipation sur la crête vraie (suréchantillonnage x4), par blocs de 16"""
    n = len(x) // B * B; up = crete4(x, B); c = db(plafond); need = np.minimum(1, c / np.maximum(up, 1e-9)); L = max(1, int(avance * SR / B))
    m = np.lib.stride_tricks.sliding_window_view(np.pad(need, (L, L), constant_values=1), 2 * L + 1).min(1); g = np.empty_like(m); v = 1.0; r = 1 - np.exp(-B / SR / rel)
    for i, q in enumerate(m): v = q if q < v else v + (q - v) * r; g[i] = v
    h = np.hanning(2 * L + 1); g = signal.fftconvolve(np.pad(g, (L, L), mode="edge"), h / h.sum(), "valid"); g = np.minimum(g, need); G = np.interp(np.arange(len(x)), np.arange(len(g)) * B + B / 2, g)
    G[:n] = np.minimum(G[:n], np.repeat(np.minimum(g, np.minimum(np.roll(g, 1), np.roll(g, -1))) * 1.02, B)); return x * G[:, None], 20 * np.log10(G.min())


def crete_vraie(x): return 20 * np.log10(max(crete4(x, 16).max(), np.abs(x).max()) + 1e-12)
def attend_memoire(mo=4300, au_plus=1500):
    """les rendus du film partagent la machine : comme eux (place.sh), on attend que la mémoire soit libre avant de commencer"""
    import time
    lib = lambda: int(next(l for l in open("/proc/meminfo") if l.startswith("MemAvailable")).split()[1]) // 1024; t = time.time()
    while lib() < mo:
        if time.time() - t > au_plus: raise SystemExit("mémoire occupée par les rendus (%d Mo libres, il en faut %d) : rien n'a été fait, à relancer plus tard" % (lib(), mo))
        time.sleep(2)
