"""L'eau du port en haut de A13 : une bande d'une cinquantaine de lignes, refaite à chaque instant en finition (la scène n'est calculée qu'une fois, son eau serait figée).
Les vagues sont celles du film (bf_vagues.py, bf_reflets.py), avec une ride de plus, fine, parce qu'on est tout près. Bande(pos, nuit, cam).image(t) → (nuit, éclat de l'étoile) sur l'eau, et le masque de l'eau."""
import math
import numpy as np, cv2
import bf_commun as K, bf_a13_commun as P, bf_vagues as V, bf_reflets as R
f4 = np.float32; Z_EAU = -1.75; ETOILE = np.array([-.36, .82, .45]); FORCE, VENT, RUG = 1.6, .6, .10
if len(V.NAPPES) == 3: V.NAPPES = V.NAPPES + [(2.9, .045, .17, .0042, 11)]; V.ROT = V.ROT + (.45,)      # ride fine, dans ce programme seulement
def disque(d):
    """noyau rond de d pixels de diamètre (bords adoucis) : le flou de l'objectif, réglé sur les étoiles"""
    n = int(math.ceil(d / 2)) + 1; y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(d / 2 + .5 - np.hypot(x, y), 0, 1); return (k / k.sum()).astype(f4)
class Bande:
    def __init__(s, pos, nuit, cam, lum=2.2, ouverture=3.2):
        m = (pos[..., 2] < Z_EAU + .15) & (pos[..., 1] > P.Y_BORD + .4); s.H, s.W = m.shape; s.cam = cam; s.m = np.minimum(cv2.GaussianBlur(m.astype(f4), (0, 0), .7), cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(f4)); s.large = cv2.dilate(m.astype(np.uint8), np.ones((13, 13), np.uint8)).astype(f4); s.n = int(np.where(s.large.any(1))[0][-1]) + 1
        w = m[:s.n].astype(f4)[..., None]; g = lambda a: cv2.GaussianBlur(a, (0, 0), sigmaX=60, sigmaY=9); s.nuit = g(nuit[:s.n].astype(f4) * w) / np.maximum(g(np.repeat(w, 3, -1)), 1e-4); e = ETOILE / np.linalg.norm(ETOILE); o = np.asarray(cam["matrix"], float)[:3, 3]; s.P = o + e * 4000.; s.I = lum * np.asarray(K.BLANC, float) * 4000. ** 2
        d = float(np.linalg.norm(pos[m] - o, axis=-1).mean()); fo = P.FOC / P.MARGE; s.disque = disque(fo * fo / ouverture / (P.NET * 1000 - fo) * abs(d - P.NET) / d / 36 * s.W)
    def _un(s, t):
        E = R.Eau(s.cam, s.H, s.W, t, s.large, z=Z_EAU, vent=VENT, force=FORCE, rug=RUG, calme=False); F = lambda c: .02 + .98 * (1 - np.clip(c, .02, 1)) ** 5; f = F(E.st + E.su) * (1 + 1.5 * np.clip(E.su, -.25, .25)) / np.maximum(F(E.st), 1e-3); n = np.zeros((s.H, s.W), f4); n[E.y0:E.y1] = f; return n, E.lampes([s.P], [s.I])
    def image(s, t, poses=2):
        """obturateur à 180° : moyenne de <poses> instants, puis flou de l'objectif"""
        A = [s._un(t + ((i + .5) / poses - .5) / 48) for i in range(poses)]; n, e = (sum(a[k] for a in A) / poses for k in (0, 1)); v = np.s_[:s.n]; fl = lambda a: cv2.filter2D(a, -1, s.disque, borderType=cv2.BORDER_REFLECT); q, r = np.zeros((s.H, s.W, 3), f4), np.zeros((s.H, s.W, 3), f4); q[v] = s.nuit * fl(n[v])[..., None]; r[v] = fl(e[v]); return q, r, s.m
