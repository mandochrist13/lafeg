"""retouche_n6.py <dossier> <sortie> [dossier des sept images déjà réparées au bord] — images paires 2 à 28 de n6, déduites de leurs voisines par flot optique : des lettres (MBA, ASSURANCES) et des trous de la pierre s'y déchiraient.
Les deux voisines calculées sont ramenées à mi-chemin (déplacement d'ensemble mesuré, puis petit reste local) ; là où elles s'accordent et où l'image déduite les contredit, elles la remplacent. Une seule fois."""
import sys, os; import numpy as np, cv2; cv2.setNumThreads(1); f4 = np.float32
E, S = sys.argv[1:3]; REP = sys.argv[3] if len(sys.argv) > 3 else ""; assert os.path.realpath(E) != os.path.realpath(S); os.makedirs(S, exist_ok=True); Y0, Y1 = 138, 942
def lire(d, n, f): p = "%s/%s_%04d.png" % (d, n, f); return cv2.imread(p) if os.path.exists(p) else None
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); gris = lambda a, s=1.5: G(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(f4), s) / 255
def demi(M):
    """racine carrée d'une homographie proche de l'identité (Denman et Beavers)"""
    Y, Z = M / np.cbrt(np.linalg.det(M)), np.eye(3)
    for _ in range(20): Y, Z = (Y + np.linalg.inv(Z)) / 2, (Z + np.linalg.inv(Y)) / 2
    return Y
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
for f in range(2, 29, 2):
    a, c0, b = lire(E, "fini", f - 1), lire(E, "fini", f), lire(E, "fini", f + 1); r = lire(REP, "essai_n6", f) if REP else None; plein = c0 if r is None else r; A, B, C = (x[Y0:Y1].astype(f4) for x in (a, b, plein)); h, w = A.shape[:2]
    m = np.zeros((h, w), np.uint8); m[:, 330:1700] = 255; W0 = np.eye(2, 3, dtype=f4); _, W0 = cv2.findTransformECC(gris(A), gris(B), W0, cv2.MOTION_AFFINE, (3, 80, 1e-6), m, 5); M = np.vstack([W0, [0, 0, 1]]).astype(f4); cc, M = cv2.findTransformECC(gris(A), gris(B), M, cv2.MOTION_HOMOGRAPHY, (3, 60, 1e-6), m, 5)
    D = demi(M.astype(float)); T = lambda x, H: cv2.warpPerspective(x, H, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=-999.0 if x.ndim == 2 else (-999.,) * 3)      # M : point de A vers point de B ; à mi-chemin, A avance de D, B recule de D
    Ah, Bh = T(A, D), T(B, D @ np.linalg.inv(M)); va, vb = [cv2.erode((np.abs(cv2.warpPerspective(np.ones((h, w), f4), H, (w, h), borderValue=0) - 1) < 1e-3).astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1) > 0 for H in (D, D @ np.linalg.inv(M))]
    Ah, Bh = np.where(va[..., None], Ah, Bh), np.where(vb[..., None], Bh, Ah); u8 = lambda x: np.clip(gris(np.clip(x, 0, 255), .8) * 255, 0, 255).astype(np.uint8); fl = np.clip(G(dis.calc(u8(Ah), u8(Bh), None), 2.0), -2.5, 2.5); yy, xx = np.mgrid[0:h, 0:w].astype(f4); R = lambda x, k: cv2.remap(x, xx + k * fl[..., 0], yy + k * fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    Ah, Bh = R(Ah, -.5), R(Bh, .5); ec = lambda p, q: np.abs(G(p - q, 1.1)).max(-1); dab = ec(Ah, Bh); dc = np.minimum(ec(C, Ah), ec(C, Bh)); moy = (Ah + Bh) / 2
    t = np.clip((dc - 9) / 6, 0, 1) * np.clip((9 - dab) / 4, 0, 1); k = G(cv2.dilate((t > .35).astype(f4), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))), 1.1)[..., None]; g = G(np.random.default_rng(f).normal(size=(h, w)).astype(f4), .7); g = g / g.std() * 1.1; O = C * (1 - k) + (moy + g[..., None]) * k; s = plein.copy(); s[Y0:Y1] = np.clip(O + .5, 0, 255).astype(np.uint8); cv2.imwrite("%s/fini_%04d.png" % (S, f), s)
    C0 = c0[Y0:Y1].astype(f4); d0 = np.minimum(ec(C0, Ah), ec(C0, Bh)); d1 = np.minimum(ec(O, Ah), ec(O, Bh)); bon = dab < 6; print("n6 %d : accord %.4f, voisines d'accord sur %.1f %% ; pixels en désaccord avant %d, après %d ; remplacé %.2f %%" % (f, cc, 100 * (dab < 9).mean(), (d0[bon] > 12).sum(), (d1[bon] > 12).sum(), 100 * (k > .5).mean()), flush=True)
