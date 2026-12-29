"""petits bruits de bois et d'objets : cale, cale-2, telephone-pose, prise, copeaux, copeau-pose, chaise-glisse, chaise-craque"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
U = {k: DL + "usc-" + k + "/original.wav" for k in ("baguettes", "bois-creux", "balaye", "chaise", "chaise-mvt", "tire-bois", "boite-glisse", "objets-piece", "eclats", "craque-leger", "craque-bois", "petit-objet", "bois-entrechoque", "sculpte", "objets-glissent")}
OUT = A48 + "objet-outils-bois/242548_4425061-hq.mp3"; USC = "USC Cinema / Sunset Editorial"; P2 = "https://archive.org/details/Red_Library_Foley_Props_2"; P4 = "https://archive.org/details/Red_Library_Foley_Props_4"; PC = "https://archive.org/details/Red_Library_Creaks"
S_OUT = "« TOOLS PLACED ON WOODEN SURFACE » (Freesound 242548)"; A_OUT = "BathroomCrooner"; P_OUT = "https://freesound.org/people/BathroomCrooner/sounds/242548/"
def rms_(x): return np.sqrt((x ** 2).mean())
def pose(y, x, t, g=0.0, p=0.0):
    i = n_(t); x = x[max(0, -i):]; i = max(0, i); m = min(len(x), len(y) - i); q = x[:m] * db(g); y[i:i + m] += np.stack([q[:, 0] * (1 - max(p, 0)), q[:, 1] * (1 + min(p, 0))], 1); return y
def pris(k, a, b, ref=None, bas=110, f=14, v=1.0):
    """un morceau propre : grave de bande coupé, souffle retiré (mesuré sur ref)"""
    p = U.get(k, k); m = .08; x = filt(lis(p, max(0, a - m), b + m), bas, None, 2); d = a - max(0, a - m)
    if ref: x = debruit(x, filt(lis(p, *ref), bas, None, 2), f)
    x = x[n_(d):n_(d) + n_(b - a)]; return pitch(x, v) if v != 1 else x
def unite(x, c=1.0): return x * c / max(1e-9, np.abs(x).max())
RB = (4.6, 5.2); RC = (13.95, 15.2); RY = (11.05, 11.45)          # calmes : baguettes, bois creux, balaye
def tock(a, d=.16, v=1.0, k="baguettes", queue=.08):
    x = cale(pris(k, a - .02, a + d, RB if k == "baguettes" else RC, 110, 14, v), .004, .35); return unite(fade(x, .002, queue))
def baguette(*a, **k): return tock(*a, **k)
def creuse(a, d=.2, v=1.0, queue=.1): return tock(a, d, v, "bois-creux", queue)
def outil(a, b, v=1.0, bas=90, queue=.08):
    x = filt(lis(OUT, a, b), bas, None, 2); return unite(fade(pitch(x, v), .002, queue))
def petite_piece(x, part=.10, s=.25): 
    """à peine d'air autour : premières réflexions d'une petite pièce encombrée"""
    return salle(np.concatenate([x, np.zeros((n_(.12), 2))]), s, part, 4500, .004, 5)
def cale1():
    g = pris("balaye", 3.36, 3.80, RY, 220, 14, 1.12); g = unite(fade(g, .03, .05)); y = np.zeros((n_(.95), 2)); pose(y, suit(g, [(0, -6), (.18, 0), (len(g) / SR, 2)]), .012, -9)
    e = .012 + len(g) / SR - .012; pose(y, creuse(4.21, .12, 1.12), e, -3, .1); pose(y, baguette(46.03, .10, .92), e + .003, -7, -.1); pose(y, baguette(46.11, .08, .95), e + .092, -17); y = egal(y, [(90, -8), (200, 0), (700, 0), (2500, 1), (6000, 3), (12000, 3)])
    ecrit("cale", fade(y[:n_(.85)], .001, .15), "« Scrape or Sweep Wood Surface », « Wood Sticks - Foley », « Wood Foley - Hollow Flat Surface »", USC, CC0, P2 + " ; " + P4, "un glissement de bois sur bois (0,4 s), puis la cale se pose : deux petits bois secs ensemble et un rebond ; souffle de bande retiré", pose=round(e + .004, 3), attaque_=.010)
def cale2():
    y = np.zeros((n_(.42), 2)); g = pris("balaye", 3.60, 3.80, RY, 300, 14, 1.25); pose(y, unite(fade(g, .03, .03)), 0, -24); t = .012; pose(y, baguette(37.73, .12, 1.06), t, 0, .08); pose(y, baguette(46.03, .09, 1.05), t + .001, -8, -.08); pose(y, baguette(46.56, .06, 1.0), t + .068, -15)
    ecrit("cale-2", fade(cale(egal(y, [(90, -8), (200, 0), (2500, 1), (6000, 3), (12000, 3)]), .010, .30)[:n_(.36)], .001, .1), "« Wood Sticks - Foley », « Scrape or Sweep Wood Surface »", USC, CC0, P2, "deux petits morceaux de bois qui se touchent (37,7 et 46,0 s), un minuscule rebond ; souffle de bande retiré")
VB = A48 + "objet-verre-bois/218333_1480854-hq.mp3"; S_VB = "« Glass cup pick up put down on wood table » (Freesound 218333)"; P_VB = "https://freesound.org/people/SpliceSound/sounds/218333/"
def telephone():
    """téléphone qui entre dans son logement de bois : un frôlement très court, un « clac » mat (corps de bois + coque), un petit rebond"""
    y = np.zeros((n_(.60), 2)); t = .075
    g = pris("balaye", 3.62, 3.74, RY, 500, 14, 1.3); pose(y, unite(fade(g, .03, .02)), t - .085, -25)
    pose(y, creuse(12.62, .16, 1.05), t, -1); pose(y, baguette(37.73, .10, 1.0), t, -5, .06); v = unite(cale(filt(lis(VB, 5.27, 5.42), 900, None, 2), .004, .3)); pose(y, fade(v, .001, .06), t, -9, -.06)
    pose(y, creuse(13.86, .08, 1.2), t + .062, -13, -.1); pose(y, baguette(46.11, .07, 1.05), t + .063, -17)
    y = egal(y, [(70, -12), (140, -2), (300, 0), (900, 0), (2500, 2), (5000, 3), (12000, 2)])
    ecrit("telephone-pose", fade(cale(y, .010, .30)[:n_(.48)], .001, .14), "« Wood Foley - Hollow Flat Surface », « Wood Sticks - Foley », « Scrape or Sweep Wood Surface » (USC) ; " + S_VB, USC + " ; SpliceSound", CC0, P4 + " ; " + P2 + " ; " + P_VB, "un choc mat de bois creux et un petit bois sec posés ensemble (le logement), la touche dure d'un verre posé sur du bois au-dessus de 900 Hz (la coque), un seul rebond 62 ms après ; souffle retiré", rebond=.072)
def chaise_glisse():
    """1,13 s de pieds qui raclent, l'élan qui augmente, puis l'arrêt : deux pieds et le dossier contre la table"""
    R_ = (.02, .36); a = pris("chaise", 3.04, 3.98, None, 170, 0); b = pris("chaise", 4.375, 4.835, None, 170, 0)
    a = filt(a, 190, None, 3); b = filt(b, 190, None, 3); f = n_(.12); n = len(a) + len(b) - f; g = np.zeros((n, 2)); w = np.linspace(0, 1, f)[:, None]
    g[:len(a)] = a * db(1.5); g[len(a) - f:len(a)] *= np.sqrt(1 - w); b[:f] *= np.sqrt(w); g[len(a) - f:] += b
    i = n_(.13); g = g[i:]; L = len(g) / SR; g = suit(fade(g, .035, .03), [(0, -7), (.35, -3), (.8, 0), (L, 1)])
    d = pris("tire-bois", .55, .55 + L, None, 90, 0); d = filt(d, 90, 700, 2); d = suit(d * rms_(g) / rms_(d), [(0, -12), (L * .7, -7), (L, -6)])
    y = np.zeros((n_(1.75), 2)); pose(y, g, .004); pose(y, fade(d, .06, .03), .004); c = np.abs(g).max(); t = .004 + L - .012
    k = lambda x, q: x * c * db(q)
    pose(y, k(creuse(3.34, .2, .80), 1.0), t); pose(y, k(baguette(35.955, .12, .85), -4), t + .004, 0, .15); pose(y, k(creuse(4.21, .1, .95), -9), t + .046, 0, -.15); pose(y, k(baguette(46.03, .09, .8), -15), t + .049)
    y = egal(y, [(60, -10), (130, -1), (300, 1), (900, 0), (3000, 0), (8000, 1)]); r = salle(y, .35, .08, 3800, .006, 4)[:len(y)]
    ecrit("chaise-glisse", fade(r[:n_(1.62)], .002, .22), "« Wooden Chair », « Drag Large Object Over Wood », « Wood Foley - Hollow Flat Surface », « Wood Sticks - Foley »", USC, CC0, PC + " ; " + P2 + " ; " + P4, "deux raclements d'une vraie chaise de bois raccordés (3,0 à 4,0 s et 4,4 à 4,8 s), un peu de bois traîné dessous pour le plancher, puis l'arrêt : un choc mat et un petit rebond ; grondement sous 190 Hz retiré, à peine d'air de pièce", arret=round(t + .004, 3), attaque_=.010)
CC = D48 + "son3_craque-calme/original.flac"; RCC = (31.05, 31.6); PG = "https://archive.org/details/GOLD_TAPE_27_Creaks"
def chaise_craque():
    """on s'assoit : le poids se pose (choc mou, tissu), le bois travaille, un deuxième craquement plus lent, un dernier petit"""
    M = "chaise-mvt"; RM = (12.55, 13.2); y = np.zeros((n_(1.8), 2)); a = lambda x, z, v, i=.004: unite(fade(pris(CC, x, z, RCC, 260, 13, v), i, .05))
    pose(y, unite(filt(creuse(25.655, .14, .62, .1), 60, 380, 2)), .010, -4); pose(y, unite(fade(pris(M, 3.45, 3.95, RM, 350, 12), .05, .25)), .010, -20)
    pose(y, a(33.60, 34.03, 1.2), .110, 0, .08); pose(y, a(43.55, 43.97, 1.1, .03), .715, -7, -.08); pose(y, a(61.6, 61.75, 1.1), 1.22, -14)
    y = egal(y, [(60, -8), (120, 0), (300, 0), (1000, 2), (3000, 5), (8000, 7)]); r = salle(y, .35, .10, 3800, .006, 6)[:len(y)]
    ecrit("chaise-craque", fade(r[:n_(1.6)], .002, .2), "« Quiet Wooden Creak », « Wood Foley - Hollow Flat Surface », « Bed or Chair Movement »", USC, CC0, PG + " ; " + P4 + " ; " + P2, "le poids qui se pose (choc de bois ralenti et assourdi, un peu de tissu), puis trois craquements de bois de plus en plus petits (33,6 s, 43,6 s et 61,6 s) montés d'un ou deux tons ; souffle de bande et grondement retirés", craque=.11, attaque_=.010)
if __name__ == "__main__":
    for f in sys.argv[1:]: globals()[f]()
