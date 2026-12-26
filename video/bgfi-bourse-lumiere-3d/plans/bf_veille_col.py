"""Redresse le col de la chemise du veilleur (A14, A16), sans toucher au personnage commun.
Celui d'origine plonge à la nuque et monte sur les côtés : de dos, à contre-jour, il fait une corne sur l'épaule. Ici le pli reste à hauteur régulière, près du cou, et le tombant repose sur la chemise.
    venv/bin/python plans/bf_veille_col.py [dessin.png]     → lib/bf_a14/col_veilleur.npz (sommets seuls, même maillage), lu par bf_veille.salle()"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_a14_commun as C
B = C.K.RACINE + "/"; D = dict(np.load(B + "lib/bl/gens_homme_chemise.npz")); V = D["col/v"].astype(float); n = len(V) // 12; G = V.reshape(12, n, 3).copy(); c = np.array((-.005, -.045))      # c : milieu du cou
def echant(v, f, k):
    """points et normales serrés sur une pièce"""
    a = (np.arange(k) + .5) / k; q = v[f]; N = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    P = np.concatenate([q[:, 0] * (1 - s) * (1 - t) + q[:, 1] * s * (1 - t) + q[:, 2] * s * t + q[:, 3] * (1 - s) * t for s in a for t in a]); N = np.tile(N, (k * k, 1)); return P, N * np.sign(((P - (c[0], c[1], 1.40)) * N).sum(1).mean())
def tranche(nom, lo, hi): v, f = D[nom + "/v"].astype(float), D[nom + "/f"]; z = v[f][..., 2]; return v, f[(z.min(1) > lo) & (z.max(1) < hi)]
pas = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def redresse():
    Pc, _ = echant(*tranche("corps", 1.40, 1.62), 5); Ps, Ns = echant(*tranche("chemise", 1.30, 1.62), 6)
    phi = np.arctan2(G[4, :, 0] - c[0], G[4, :, 1] - c[1]); d = np.degrees(np.abs(phi)); s = (1 - pas(d, 74, 116))[:, None]; o = np.c_[np.sin(phi), np.cos(phi), 0 * phi]          # s : 1 à la nuque, 0 devant (col d'origine)
    an, rc, h = np.arctan2(Pc[:, 0] - c[0], Pc[:, 1] - c[1]), np.hypot(Pc[:, 0] - c[0], Pc[:, 1] - c[1]), np.abs(Pc[:, 2] - 1.532) < .006
    rn = np.array([rc[h & (np.abs((an - a + math.pi) % math.tau - math.pi) < .09)].max(initial=.055) for a in phi]); g = np.exp(-.5 * (np.arange(-8, 9) / 3.) ** 2); rn = np.convolve(np.pad(rn, 8, "edge"), g / g.sum(), "valid")
    pli = np.c_[c + o[:, :2] * (rn + .0095)[:, None], 1.533 - .010 * pas(d, 20, 95)]; pli = G[4] * (1 - s) + pli * s; R = G.copy(); L = (G[5, :, 2] - G[-1, :, 2]) * (1 - s[:, 0]) + .052 * s[:, 0]
    for i, h in enumerate((-.004, .30, .62, .86, .98)): R[i] = G[i] * (1 - s) + (G[0] * (1 - h) + pli * h) * s
    R[5] = G[5] * (1 - s) + (pli + o * .0044 + (0, 0, .0016)) * s
    for i, h in enumerate((.08, .22, .40, .60, .80, 1.)): R[6 + i] = G[6 + i] * (1 - s) + (pli + o * (.0052 + .0105 * h ** .8 + .004 * math.sin(math.pi * h)) - np.c_[0 * L, 0 * L, h * L - .001]) * s
    for _ in range(6):                                                               # le tombant repose sur la chemise, jamais dedans
        for i in range(5, 12): k = ((R[i][:, None] - Ps[None]) ** 2).sum(2).argmin(1); R[i] = R[i] + Ns[k] * np.clip(.0045 - ((R[i] - Ps[k]) * Ns[k]).sum(1), 0, .03)[:, None] * (d < 118)[:, None] * .8
        R[5:, 1:-1] = .6 * R[5:, 1:-1] + .2 * (R[5:, :-2] + R[5:, 2:])
    return R.reshape(-1, 3).astype(np.float32)
def dessin(col, u=.27, x0=1371, y0=216, L=210, H=140, k=5):
    """le haut du veilleur vu par la caméra du film, dessiné en facettes (col en rouge)"""
    import cv2
    rz = math.radians(9) + math.pi; ca, sa = math.cos(rz), math.sin(rz); cam = C.camera(u, 1600, 670); M = np.array(cam["matrix"]); f = cam["fx"] * 1600; im = np.full((H * k, L * k, 3), (150, 200, 255), np.uint8); T = []
    for nom, coul in (("corps", (60, 70, 95)), ("chemise", (110, 75, 45)), ("col", (60, 60, 220))):
        v = np.asarray(col if nom == "col" else D[nom + "/v"], float); F = D[nom + "/f"]; W = np.c_[v[:, 0] * ca - v[:, 1] * sa + C.VEILLEUR[0], v[:, 0] * sa + v[:, 1] * ca + C.VEILLEUR[1], v[:, 2] + C.ZS - float(D["sol"])]; q = (W - M[:3, 3]) @ M[:3, :3]; z = -q[:, 2]
        p = (np.c_[800 + q[:, 0] / z * f, 335 - q[:, 1] / z * f + cam["shift"][1] * 1600] - (x0, y0)) * k; q = p[F]; N = np.cross(W[F[:, 2]] - W[F[:, 0]], W[F[:, 3]] - W[F[:, 1]]); l = .35 + .65 * np.abs(N @ np.array((.5, -.75, .43))) / (np.linalg.norm(N, axis=1) + 1e-9)
        T += [(z[F[i]].mean(), q[i], tuple(float(a * l[i]) for a in coul)) for i in np.nonzero((q[..., 0].max(1) > 0) & (q[..., 0].min(1) < L * k) & (q[..., 1].max(1) > 0) & (q[..., 1].min(1) < H * k))[0]]
    for _, q, cc in sorted(T, key=lambda t: -t[0]): cv2.fillPoly(im, [np.round(q * 16).astype(np.int32)], cc, cv2.LINE_AA, 4)
    return im
if __name__ == "__main__":
    N = redresse(); np.savez(C.LIB + "/col_veilleur.npz", v=N); print("col redressé, déplacement max %.0f mm" % (1000 * np.linalg.norm(N - V, axis=1).max()))
    if len(sys.argv) > 1: import cv2; cv2.imwrite(sys.argv[1], np.concatenate([dessin(V), dessin(N)], 1))
