"""crayon-trait, crayon-ecrit : le crayon du luthier (deux micros de contact collés sous l'établi) et le grain du papier (dessin sur papier, Irlande)."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
VC = DL + "violon-contact/original.mp3"; DS = DL + "dessin-16/original.flac"
S1 = "« Violin Builder Carving A Viola » (crayon sur l'établi d'un luthier, micros de contact)"; S2 = "« Drawing number 16 » (dessin sur papier)"; A = "kathrin grenzdörffer ; mareehensey (radio aporee)"; P = "https://archive.org/details/aporee_39263_44874 ; https://archive.org/details/aporee_25815_29880"
EQC = [(100, -16), (230, -9), (450, -5), (900, 0), (2000, 4), (5000, 9), (9000, 10), (16000, 5)]
_r = None
def bois(a, b, f=18):
    """crayon sur bois : bourdon de l'établi coupé, souffle retiré ; les deux micros resserrés vers le centre"""
    global _r
    if _r is None: _r = filt(lis(VC, 52.30, 53.05), 170, None, 3)
    x = filt(lis(VC, a - .1, b + .1), 170, None, 3); x = debruit(x, _r, f); return large(x[n_(.1):n_(.1) + n_(b - a)], .45)
def papier(a, b, v=1.0):
    x = pitch(filt(lis(DS, a, b), 160, None, 2), v); return large(x, .6)
def suit_niveau(x, m, ms=12):
    """donne à x (texture de papier) l'enveloppe de m (gestes du crayon)"""
    def ev(y): return np.sqrt(np.maximum(gaussian_filter1d((filt(y, 300, None, 2) ** 2).mean(1), n_(ms / 1000)), 1e-14))
    n = min(len(x), len(m)); x = x[:n]; m = m[:n]; g = ev(m) / np.maximum(ev(x), 1e-6); return x * np.minimum(g, np.percentile(g, 98))[:, None]
def rms_(x): return np.sqrt((x ** 2).mean())
EB = DL + "ecrit-boulder/original.mp3"; H = [(100, -20), (230, -13), (450, -8), (900, -2), (2000, 3), (5000, 9), (9000, 11), (16000, 6)]
def trait():
    r = np.concatenate([filt(lis(EB, q, q + .16), 105, None, 3) for q in (243.95, 245.10, 244.42)]); t = debruit(filt(lis(EB, 245.95, 246.75), 105, None, 3), r, 14); t = t[n_(.255):n_(.33)]; t = fade(egal(t, [(100, -5), (450, -2), (2000, 4), (6000, 8), (16000, 4)]), .003, .03)   # le bout du crayon se pose
    p = egal(papier(2.46, 3.05), H)[n_(.035):n_(.515)]; p = fade(p, .009, .022); p = suit(p, [(0, 2), (.06, 0), (.25, .5), (.42, 2), (len(p) / SR, 2)]); y = np.zeros((n_(.64), 2)); y[:len(t)] += t * np.abs(p).max() / np.abs(t).max() * db(-2.5); i = n_(.052); y[i:i + len(p)] += p
    y = cale(y, .010, .18)[:n_(.60)]; ecrit("crayon-trait", avance(fade(y, .001, .03)), S2 + " + « Writing » (stylo sur papier, table)", "mareehensey ; emily.weisiger (radio aporee)", PDM, "https://archive.org/details/aporee_25815_29880 ; https://archive.org/details/aporee_16612_19563", "le bout touche la feuille (246,2 s du second), puis un seul trait sur papier épais (2,5 à 3,0 s du premier) ; graves de la table adoucis, aigus du papier relevés, souffle et bourdon retirés", attaque_=.010)
def ecrit_():
    a = bois(54.86, 55.42); c = bois(51.585, 52.24); a = fade(a, .004, .05); c = fade(c, .01, .06); n = n_(1.22); y = np.zeros((n, 2)); y[:len(a)] += a; i = n_(.56); y[i:i + len(c)] += c[:n - i] * db(1.5)
    p = np.concatenate([papier(1.24, 1.80), papier(5.17, 5.80), papier(2.50, 2.98)])[:n]; y = y + np.pad(suit_niveau(p, y), ((0, n - min(n, len(p))), (0, 0))) * db(-4)
    y = egal(y, EQC); y = cale(fade(y, .002, .06), .010, .25)
    ecrit("crayon-ecrit", avance(equilibre(fade(y, .001, .05))), S1 + " + " + S2, A, PDM, P, "deux gestes du même crayon mis bout à bout (54,9 à 55,4 s puis 51,6 à 52,2 s) : huit petits traits ; bourdon coupé, souffle retiré (-18 dB), grain du papier calé sur chaque trait (-4 dB)", attaque_=.010)
if __name__ == "__main__":
    for f in sys.argv[1:] or ["trait", "ecrit_"]: globals()[f]()
