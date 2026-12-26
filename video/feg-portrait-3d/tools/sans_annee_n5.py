"""sans_annee_n5.py <images 16 bits de n5> <sortie> <ancien legendes.py> : le compteur « 1959 → 2009 » devient « 2026 → 2009 ».
Les images de n5 sans légende ne sont pas dans le dépôt : l'ancien compteur est effacé des images du film (sa forme exacte est recalculée par l'ancien script), puis le nouveau est posé."""
import importlib.util, os, shutil, sys
import cv2, numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [B, B + "/plans"]; import legendes as N
E, O = sys.argv[1:3]; anc = B + "/_ancien_legendes.py"; shutil.copy(sys.argv[3], anc)
sp = importlib.util.spec_from_file_location("ancien", anc); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A); os.unlink(anc); os.makedirs(O, exist_ok=True)
lin = lambda x: np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4).astype(np.float32); cod = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)
y0, y1, x1 = 582, 942, 640
def couv(M, i):
    C = np.zeros((1080, 1920), np.float32); e = M.etat("n5", i)
    if e and e[2] > 0: k, t, o, _, (b, bas) = e; y = round(M.place(k, t, b, bas)) - M.H // 2 - M.OUV; x = round(M.X0 - M.G2); C[y:y + 2 * M.OUV, x:x + 4 * M.PASX] = M.chiffres(k, t) * o
    return C[y0:y1, :x1]
ombre = lambda C: 1 - .40 * np.clip(cv2.resize(1.9 * cv2.GaussianBlur(cv2.resize(C, (x1 // 4, (y1 - y0) // 4), interpolation=cv2.INTER_AREA), (0, 0), 13 / 4), (x1, y1 - y0), interpolation=cv2.INTER_CUBIC), 0, 1)[..., None]
fin = A.LEG["A"]["marche"][-1][0]
for i in range(1, 60):
    f = "%s/%04d.png" % (E, i)
    if not os.path.exists(f): break
    if N.DEB["n5"][0] + (i - 1) / 24 >= fin: break
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED); C0, C1 = couv(A, i), couv(N, i); L = lin(im[y0:y1, :x1].astype(np.float32) / 65535)
    if C0.max() > .004:
        m = cv2.dilate((C0 > .012).astype(np.uint8), np.ones((9, 9), np.uint8)); L = L / ombre(C0)
        g = np.round(np.clip(cod(L), 0, 1) * 65535).astype(np.uint16); P = np.stack([cv2.inpaint(g[..., c], m, 7, cv2.INPAINT_TELEA) for c in range(3)], -1).astype(np.float32) / 65535; flou = cv2.GaussianBlur(P, (0, 0), 2.5); d = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]
        P = P * (1 - d) + (flou + np.random.default_rng(i).normal(0, .006, m.shape + (1,)).astype(np.float32)) * d; L = lin(np.where(d > .01, P, cod(L)))
    J = L * ombre(C1) * (1 - C1[..., None]) + np.array(N.CREME[::-1], np.float32) * C1[..., None]; im[y0:y1, :x1] = np.round(np.clip(cod(J), 0, 1) * 65535); cv2.imwrite("%s/%04d.png" % (O, i), im, [cv2.IMWRITE_PNG_COMPRESSION, 1]); print(i, "%.3f" % (N.DEB["n5"][0] + (i - 1) / 24), round(float(C0.max()), 2), round(float(C1.max()), 2))
