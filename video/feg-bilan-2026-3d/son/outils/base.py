"""base.py : ce que toutes les recettes partagent. Lecture, nettoyage du souffle (copie du nettoyeur de son3/sons.py), écriture 48 kHz stéréo 24 bits crête -3 dBFS, notice json mise à jour à chaque son."""
import sys, os, json, numpy as np, soundfile as sf
sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/son3")
from outils import *
import outils as O
from scipy.ndimage import uniform_filter, gaussian_filter1d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lecture import lis
R = "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/"; DL = R + "dl/"; SONS = R + "sons/"; NOT = SONS + "sons-atelier.json"; os.makedirs(SONS, exist_ok=True)
SR = 48000; A48 = "/tmp/claude-0/s/484716051818/scratchpad/b3d/audio/"; D48 = "/tmp/claude-0/s/484716051818/scratchpad/b3d/dl/"
def n_(t): return int(round(t * SR))
def seg(x, a, b): return x[n_(a):n_(b)].copy()
def debruit(x, ref, force=14.0, n=2048):
    """retire le bruit de fond (mesuré sur ref) sans toucher aux attaques ; force en dB"""
    pas_ = n // 4; w = np.sqrt(np.hanning(n + 1)[:n]); g_ = db(-force); y = np.zeros((len(x) + 2 * n, 2))
    for c in (0, 1):
        r = np.stack([np.abs(np.fft.rfft(ref[i:i + n, c] * w)) ** 2 for i in range(0, max(1, len(ref) - n), pas_)]); N = np.median(r, 0) / .69; X_ = np.pad(x[:, c], (n, n)); I = range(0, len(X_) - n, pas_); S = np.stack([np.fft.rfft(X_[i:i + n] * w) for i in I])
        P = uniform_filter(np.abs(S) ** 2, (3, 5)); G = np.maximum(1 - 2.2 * N / np.maximum(P, 1e-20), 0) ** .7; G = uniform_filter(np.maximum(G, g_), (3, 3))
        for k, i in enumerate(I): y[i:i + n, c] += np.fft.irfft(S[k] * G[k]) * w / 2
    return y[n:n + len(x)]
def sans_tics(x, bas=900, fen=.5, k=1.7, n=1024):
    """efface les petits chocs étrangers d'un bruit continu : chaque fréquence est plafonnée à k fois sa valeur médiane autour (au-dessus de `bas` Hz)"""
    from scipy.ndimage import median_filter
    h = n // 4; w = np.sqrt(np.hanning(n + 1)[:n]); y = np.zeros((len(x) + 2 * n, 2)); f = np.fft.rfftfreq(n, 1 / SR); L = int(fen * SR / h) | 1
    for c in (0, 1):
        X = np.pad(x[:, c], (n, n)); I = range(0, len(X) - n, h); S = np.stack([np.fft.rfft(X[i:i + n] * w) for i in I]); M = uniform_filter(np.abs(S), (1, 9)); m = median_filter(M, (L, 1)); G = np.minimum(1, k * m / np.maximum(M, 1e-9)); G[:, f < bas] = 1; G = np.minimum(G, uniform_filter(G, (3, 1)))
        for j, i in enumerate(I): y[i:i + n, c] += np.fft.irfft(S[j] * G[j]) * w / 2
    return y[n:n + len(x)]
def egal(x, pts, n=4096):
    """égaliseur doux : pts = [(Hz, dB)…], interpolé en log-fréquence, phase nulle"""
    m = len(x) + n; X = np.fft.rfft(np.pad(x, ((0, m - len(x)), (0, 0))), axis=0); f = np.fft.rfftfreq(m, 1 / SR); lf = np.log2(np.maximum(f, 10)); g = np.interp(lf, [np.log2(p[0]) for p in pts], [p[1] for p in pts]); return np.fft.irfft(X * (10 ** (g / 20))[:, None], m, axis=0)[:len(x)]
def large(x, k):
    """largeur stéréo : k = 1 inchangé, 0 mono"""
    m = x.mean(1, keepdims=True); return m + (x - m) * k
def cale(x, avant=.010, seuil=.30):
    """coupe pour que l'attaque (premier passage à `seuil` de la crête) tombe à `avant` secondes"""
    a = np.abs(x).max(1); i = int(np.argmax(a >= seuil * a.max())); d = i - n_(avant)
    return x[d:].copy() if d >= 0 else np.concatenate([np.zeros((-d, 2)), x])
def avance(x, t=.008, f=.004):
    """quelques millisecondes de silence puis une montée très courte : aucun départ coupé net"""
    return np.concatenate([np.zeros((n_(t), 2)), fade(x, f, .002)])
def equilibre(x):
    """remet les deux côtés au même niveau"""
    g = np.sqrt((x ** 2).mean(0)); m = np.sqrt(g[0] * g[1]); return x * (m / g)
def env(x, ms=5):
    k = max(1, n_(ms / 1000)); e = np.convolve((x ** 2).mean(1), np.ones(k) / k, "same"); return 20 * np.log10(np.sqrt(np.maximum(e, 1e-14)))
def niveau_seg(x, a, b): return 20 * np.log10(np.sqrt((seg(x, a, b) ** 2).mean()) + 1e-12)
def ecrit(nom, x, source, auteur, licence, page, fait, crete_=-3.0, attaque_=None, **plus):
    """écrit le son (crête -3 dBFS, 24 bits) puis sa notice ; imprime les mesures"""
    x = np.asarray(x, float); x = x - x.mean(0); x = x * db(crete_) / np.abs(x).max(); f = SONS + nom + ".wav"; sf.write(f, x, SR, subtype="PCM_24")
    a = np.abs(x).max(1); att = float(np.argmax(a >= .30 * a.max())) / SR if attaque_ is None else float(attaque_)
    e = env(x, 20); J = json.load(open(NOT)) if os.path.exists(NOT) else {}
    J[nom] = dict(source=source, auteur=auteur, licence=licence, page=page, fait=fait, duree=round(len(x) / SR, 3), attaque=round(att, 4), **plus)
    t = NOT + ".tmp"; json.dump(J, open(t, "w"), ensure_ascii=False, indent=1); os.replace(t, NOT)
    b = [(20, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 20000)]; F = np.abs(np.fft.rfft(x.mean(1))) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); tot = F.sum(); B = " ".join("%d-%d:%.0f%%" % (p, q, 100 * F[(fr >= p) & (fr < q)].sum() / tot) for p, q in b)
    print("%-20s %.3f s  attaque %.4f s  crête %.2f  moyen %.1f  plancher %.1f dB | %s" % (nom, len(x) / SR, att, 20 * np.log10(np.abs(x).max()), 20 * np.log10(np.sqrt((x ** 2).mean())), np.percentile(e, 3), B)); return x
WWS = "Work With Sounds (musées européens du travail)"; CCBY4 = "CC BY 4.0"; PDM = "domaine public (Public Domain Mark 1.0)"; CC0 = "CC0 1.0"
def wm(f): return "https://commons.wikimedia.org/wiki/File:" + f
