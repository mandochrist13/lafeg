"""base2.py : ce que les recettes de la version 2 partagent (jouets de bois, papier, copeaux, fête au loin). S'appuie sur base.py et r_bois.py du premier lot ; écrit les notices dans sons/sons-v2.json. ESSAI=1 : écrit dans essais-v2/ au lieu de sons/."""
import sys, os
S_ = "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/"; sys.path.insert(0, S_ + "outils_sons")
import base as B_
import r_bois as RB_
from r_bois import *
B_.NOT = S_ + "sons/sons-v2.json"; AVANT = set(os.listdir(S_ + "sons"))
if os.environ.get("ESSAI"): B_.SONS = S_ + "essais-v2/"; B_.NOT = B_.SONS + "sons-v2.json"; os.makedirs(B_.SONS, exist_ok=True)
MIENS = {"jouet-roule", "jouet-sciure", "jouet-arret", "jouet-trajet", "vague-copeaux", "quai", "feuille-glisse-1", "feuille-glisse-2", "feuille-glisse-3", "feuille-aligne", "toc-1", "toc-2", "feux-loin", "fete-loin"}
def ecrit(nom, x, *a, **k):
    assert nom in MIENS, "nom étranger à ce lot : " + nom                    # jamais un son d'un autre lot
    return B_.ecrit(nom, x, *a, **k)
IA = "https://archive.org/details/"
# (artifice-loin, -belo, -beitou et bowling-* : téléchargés puis effacés, non retenus)
R_ = {k: DL + k + "/original.wav" for k in ("wagon-bois-bois", "wagon-roule", "bois-mecanique", "wagon-cliquette", "machine-bois-clics", "machine-bois-clics-2", "tiroir-bois", "tiroir-petit", "paille", "feuilles-brindilles", "bruissement", "feuille-mouvement", "papier-secoue", "queues-billard", "baguettes-courtes", "cuillere-bol", "bois-piece")}
def reech(x, r):
    """relecture à vitesse r avec filtre anti-repliement (scipy) : r > 1 = plus aigu et plus court"""
    from fractions import Fraction
    q = Fraction(1 / r).limit_denominator(200); return signal.resample_poly(x, q.numerator, q.denominator, axis=0)
def courbe(n, pts): t = np.arange(n) / SR; return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def lisse(n, g, hz, bas=0.0):
    """aléa lent entre -1 et 1 (interpolé), hz points par seconde"""
    k = int(n / SR * hz) + 4; p = g.uniform(-1, 1, k); from_ = np.arange(k) / hz; return np.interp(np.arange(n) / SR, from_, p)
def nrms(x, d): return x * db(d) / rms_(x)
def spectre(x, noms=(80, 160, 315, 630, 1250, 2500, 5000, 10000)):
    F = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); T = F.sum(); return " ".join("%d:%.0f" % (c, 10 * np.log10(F[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].sum() / T + 1e-9)) for c in noms)

def borne(x, ecart=16.0):
    """arrondit les pointes isolées : la crête ne dépasse pas `ecart` dB au-dessus du moyen (gain lissé, 1,5 ms d'avance, 25 ms de retour)"""
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d as gf
    for _ in range(3):
        a = np.abs(x).max(1); haut = rms_(x[a > a.max() * db(-40)]) * db(ecart); g = np.minimum(1, haut / np.maximum(maximum_filter1d(a, n_(.003)), 1e-9)); x = x * gf(np.minimum(g, gf(g, n_(.004))), n_(.0007))[:, None]
    return x
