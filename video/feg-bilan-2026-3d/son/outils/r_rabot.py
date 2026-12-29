"""rabot, rabot-2 : le coup de rabot du luthier (cèdre), long, d'un seul geste."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/son/outils_sons")
from base import *
def colle(P, xf):
    """met bout à bout des morceaux de texture de même nature ; fondu à puissance égale, niveaux raccordés"""
    y = P[0]
    for q in P[1:]:
        k = n_(xf); a = np.sqrt((y[-k:] ** 2).mean()); b = np.sqrt((q[:k] ** 2).mean()); m = min(len(q), n_(xf * 3)); g = np.ones(len(q)); r = a / max(b, 1e-9); g[:m] = np.linspace(r, 1, m) if len(q) > m else r; q = q * g[:, None]
        t = np.linspace(0, np.pi / 2, k)[:, None]; y = np.concatenate([y[:-k], y[-k:] * np.cos(t) + q[:k] * np.sin(t), q[k:]])
    return y
x = lit(DL + "rabot-planche/original.ogg"); x = filt(x, 75, None, 2)
ref = np.concatenate([seg(x, 30.33, 30.68), seg(x, 25.52, 25.92), seg(x, 32.35, 32.75)]); c = debruit(x, ref, 11)
c = large(c, .8); EQ = [(60, -2), (130, 1), (210, 4.5), (340, 2.5), (700, 0), (1800, -.5), (2700, -2.5), (3800, -1), (6500, 1), (9500, 1.5), (15000, 0)]
# 1. le grand coup : posé du nez, 28,35 s ; milieu prolongé par le coup suivant (même planche, même fer) ; sortie de la planche
A = colle([seg(c, 28.32, 29.40), seg(c, 31.22, 31.98), seg(c, 29.42, 30.36)], .20); A = egal(A, EQ); A = cale(A, .010, .25); A = suit(A, [(0, -7), (.12, -6), (.24, 0), (.34, 1.5), (.9, 0), (1.5, 0), (2.05, 0), (len(A) / SR, 0)]); A = fade(A, .003, .30)
e = env(filt(A, 600, None, 2), 30); m = np.median(e[n_(.6):n_(1.6)]); on = np.where(e > m - 8)[0]; i0 = next(i for i in on if i > n_(.12)); i1 = on[-1]
ecrit("rabot", A, WWS + " : « Planing (lutherie) », atelier de luthier à Bruxelles", "Work With Sounds / La Fonderie", CCBY4, wm("WWS_Planinglutherie.ogg"), "coup de rabot à 28,35 s, milieu prolongé de 0,56 s par le coup suivant (31,2 s, même planche, même fer), souffle de la pièce retiré (-11 dB), graves de roulement coupés sous 75 Hz, corps du bois relevé vers 200 Hz, image stéréo un peu resserrée", debut_coupe=round(i0 / SR, 3), fin_coupe=round(i1 / SR, 3))
# 2. l'autre coup : 23,6 s, le fer chante en entrant (la note monte), geste entier sans montage
B = egal(seg(c, 23.57, 25.72), EQ); B = suit(B, [(0, -1), (.10, -2), (.35, 0), (.62, 0), (.82, 3), (.95, 5.5), (1.15, 4), (1.45, 1.5), (1.65, 0), (1.72, 0), (len(B) / SR, 0)]); B = cale(B, .010, .22); B = fade(B, .003, .30)
e = env(filt(B, 600, None, 2), 30); m = np.median(e[n_(.6):n_(1.4)]); on = np.where(e > m - 8)[0]; i0 = next(i for i in on if i > n_(.12)); i1 = on[-1]
ecrit("rabot-2", B, WWS + " : « Planing (lutherie) », atelier de luthier à Bruxelles", "Work With Sounds / La Fonderie", CCBY4, wm("WWS_Planinglutherie.ogg"), "coup de rabot entier à 23,6 s, sans montage : le fer chante en entrant dans le bois ; creux du milieu relevé de 5 dB, souffle retiré (-11 dB), graves coupés sous 75 Hz, corps du bois relevé vers 200 Hz", debut_coupe=round(i0 / SR, 3), fin_coupe=round(i1 / SR, 3))
