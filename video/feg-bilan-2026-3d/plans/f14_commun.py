"""f14_commun.py : ce que la scène et la finition de f14_lampe partagent (sans Blender)"""
import math, numpy as np
T0, TC, TL, TB = 37, 51, 63, 94                                          # les doigts sur la chaînette ; clic ; il lâche ; bras en bas
AMP = (-1.06, .22, 2.08); LUNE = (.80, -.13, -.265); FEN = (-3.0, -.55, .75, 1.02, 2.06)                       # ampoule ; sens où va la lumière de la lune ; fenêtre (x, y0, y1, z0, z1)
POSES = ["menuisier_lampe", "menuisier_bras1", "menuisier_bras2", "menuisier_bras3", "menuisier_bras4"]
def vie(f): return 1. if f < TC + 1 else math.exp(-(f - TC) / 2.1) * max(0., 1 - (f - TC) / 12.)                 # lumière de l'ampoule : morte en 0,35 s
def braise(f): return 1. if f < TC + 1 else math.exp(-(f - TC) / 3.6) * max(0., 1 - (f - TC) / 26.)              # le filament rougit un peu plus longtemps
def defroisse(W, F, seuil=.62, anneaux=7, tours=60, zone=None):
    """W (poses, sommets, 3) : la chemise dans chaque pose, la dernière bras baissé (référence) ; F : faces. Là où le tissu est tassé sur lui-même (arêtes plus courtes que seuil fois la référence) il se déchirait en éclats : on le lisse, en fondu tout autour. → W corrigé"""
    e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0); e = e[e[:, 0] != e[:, 1]]; i, j = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; n = W.shape[1]; d = np.maximum(np.bincount(i, minlength=n), 1); moy = lambda X: np.stack([np.bincount(i, X[j, k], n) for k in range(X.shape[1])], 1) / d[:, None]
    l = lambda V: np.linalg.norm(V[i] - V[j], axis=1); ref = np.maximum(l(W[-1]), 1e-6); S = W.copy()
    for p in range(len(W) - 1):
        r = l(W[p]) / ref; w = np.zeros(n); np.maximum.at(w, i, (r < seuil).astype(float)); w *= 1. if zone is None else zone(W[p])
        for a in range(anneaux): v = w.copy(); np.maximum.at(v, i, w[j] * (1 - 1.2 / anneaux * (a > anneaux // 2))); w = np.maximum(w, v)
        for _ in range(6): w = moy(w[:, None])[:, 0] * .5 + w * .5
        V = W[p].copy()
        m = np.clip(w, 0, 1)[:, None]
        for _ in range(tours): V += .62 * m * (moy(V) - V); V -= .64 * m * (moy(V) - V)          # Taubin : efface les plis serrés sans rétrécir
        S[p] = V
    return S
