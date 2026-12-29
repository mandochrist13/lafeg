"""raccord_bras.py : f14_lampe, le bras droit levé est un tube coupé qui s'arrête à 8 cm de la manche (on voit l'intérieur creux). Ses quatre premiers anneaux sont étirés jusque dans la manche, le bord un peu resserré ; rien d'autre ne bouge. numpy seul.
Dans plans/f14_lampe.py, juste après la ligne H = Poses(...) ; H.P["chemise"][:] = K.defroisse(...) :
    D_ = G_.donnees("menuisier_lampe"); H.P["corps"][:] = raccorde(H.P["corps"], H.P["chemise"], D_["corps/f"], D_["chemise/f"])"""
import numpy as np
def _aretes(F):
    F = np.asarray(F, int); E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1); return np.unique(E[E[:, 0] != E[:, 1]], axis=0, return_counts=True)
def _voisins(E):
    A = {}
    for x, y in E.tolist(): A.setdefault(x, set()).add(y); A.setdefault(y, set()).add(x)
    return A
def _bord_droit(F, V, taille):
    """la boucle de bord de « taille » sommets la plus à la droite du personnage (x le plus petit)"""
    e, n = _aretes(F); B = _voisins(e[n == 1]); vus, L = set(), []
    for s in B:
        if s in vus: continue
        c, p = [s], [s]; vus.add(s)
        while p:
            for y in B[p.pop()]:
                if y not in vus: vus.add(y); c.append(y); p.append(y)
        L.append(np.array(c))
    return min((l for l in L if len(l) == taille), key=lambda l: V[l, 0].mean()), _voisins(e)
def _anneaux(l, A, n):
    R, vus = [list(l)], set(int(i) for i in l)
    for _ in range(n): s = {y for x in R[-1] for y in A[int(x)]} - vus; vus |= s; R.append(list(s))
    return R
def raccorde(PC, PS, FC, FS, n=4, m=5, serre=.68):
    """PC, PS : corps et chemise, (poses, sommets, 3)"""
    PC = np.asarray(PC, float); bras, A = _bord_droit(FC, PC[0], 22); ourlet, As = _bord_droit(FS, np.asarray(PS[0], float), 44); an = _anneaux(bras, A, n); fond = _anneaux(ourlet, As, m)[-1]; Q = PC.copy()
    for p in range(len(Q)):
        c = PC[p][bras].mean(0); o = np.asarray(PS[p])[ourlet].mean(0); axe = PC[p][an[-1]].mean(0) - c; axe /= np.linalg.norm(axe)
        if float((c - o) @ axe) < -.035: continue                               # déjà caché dans la manche
        cible = np.asarray(PS[p])[fond].mean(0); print("INFO raccord du bras, pose %d : recul %.1f cm" % (p, 100 * np.linalg.norm(cible - c)))
        for k, g in enumerate(an[:-1]): w = 1 - k / n; Q[p][g] = (Q[p][g] - c) * (1 - (1 - serre) * w) + c + (cible - c) * w
    return Q
