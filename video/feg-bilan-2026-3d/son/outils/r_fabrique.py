"""sons fabriqués pour ce film (aucune prise extérieure) : jour-passe"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
def rose(g, n):
    X = np.fft.rfft(g.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR); X /= np.sqrt(np.maximum(f, 20)); x = np.fft.irfft(X, n); return x / x.std()
def bande(b, fc, q):
    """passe-bande à fréquence mobile (filtre à variable d'état), une valeur de fc par échantillon"""
    lo = ba = 0.; o = np.empty(len(b)); F_ = 2 * np.sin(np.pi * np.minimum(fc, SR / 6.5) / SR)
    for i in range(len(b)): lo += F_[i] * ba; hi = b[i] - lo - q * ba; ba += F_[i] * hi; o[i] = ba
    return o
def jour_passe():
    """un jour qui passe : un souffle grave qui s'ouvre et se referme en traversant l'image ; le plus fort tombe à midi"""
    g = np.random.default_rng(1229); L = n_(1.2); t = np.arange(L) / SR; k = np.exp(-((t - .42) / .20) ** 2); fc = 95 + 215 * k; y = np.zeros((L, 2))
    for c in (0, 1): r = rose(g, L); y[:, c] = bande(r, fc, .8) + .10 * bande(r, fc * 2.6, 1.2)
    m = y.mean(1, keepdims=True); y = m + (y - m) * .7; e = np.where(t < .42, np.exp(-((t - .42) / .17) ** 2), np.exp(-(np.maximum(t - .42, 0) / .26) ** 1.5)); p = np.clip((t - .42) / .5, -1, 1) * .45
    y = np.stack([y[:, 0] * np.sqrt(1 - p), y[:, 1] * np.sqrt(1 + p)], 1) * e[:, None]
    ecrit("jour-passe", fade(filt(y, 60, None, 2), .02, .2), "souffle fabriqué pour ce film", "—", "aucun droit extérieur", "—", "bruit filtré dans une bande qui monte de 95 à 310 Hz puis redescend, en cloche, de gauche à droite", attaque_=.42)
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
