"""p3_net.py : retire la chaîne et l'anneau du reflet du plan 3 (images 1 à ~40), sur les images finies, sans nouveau calcul 3D.
usage : venv/bin/python plans/p3_net.py mesure <ancienne image 90 de p2f sans grain> <travail>                       → <travail>/pose.json (place, échelle, flou du reflet)
        venv/bin/python plans/p3_net.py pose <ancienne 90> <nouvelle 90> <travail> <p3 fini> <sortie>                → toutes les images ; celles qui ne changent pas sont copiées
Principe : la carte du reflet (p3_carte.py) est refaite avant et après retrait ; pour chaque image on mesure l'homographie carte → image et le flou, puis, localement, le gain et le voile
(image = gain x carte + voile, en lumière linéaire). La correction est la différence entre les deux modèles une fois passés dans la courbe d'affichage : le grain de l'image n'est pas touché."""
import os, sys, json, shutil
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import numpy as np, cv2
from finish import to_display, read_exr
import p3_carte as K
cv2.setNumThreads(1); HB, DER = 138, 48; f32 = np.float32
flou = lambda x, s: cv2.GaussianBlur(x, (0, 0), s) if s > .05 else x
def lire(d, f): return cv2.imread("%s/fini_%04d.png" % (d, f))[HB:1080 - HB, :, ::-1].astype(f32) / 255
def carte(png, dst):
    if not os.path.exists(dst): K.carte(png, dst)
    return read_exr(dst)["rgb"]
def norme(x, s=14):
    """détail local, indépendant de l'éclairement : ce que l'on recale"""
    y = np.log2(x.mean(-1) + .02); y = flou(y, 1.2); d = y - flou(y, s); return (d / (flou(np.abs(d), s) + .02)).astype(f32)
def pose(M, W, s, inter=cv2.INTER_CUBIC): return flou(cv2.warpPerspective(M, W, (1920, 804), flags=inter | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT), s)
Z0 = np.array([[1600 / 1920, 0, 320], [0, 670 / 804, 134], [0, 0, 1]], f32)              # image 1 : la carte sans sa marge remplit le cadre


def local(L, X, w, s=26):
    """régression locale L = a X + b (a commun aux trois couleurs, b par couleur)"""
    g = lambda q: flou((q * w[..., None]).astype(f32), s); n = flou(w.astype(f32), s)[..., None] + 1e-4; mL, mX = g(L) / n, g(X) / n; c, v = g(L * X) / n - mL * mX, g(X * X) / n - mX * mX
    a = np.clip(c.sum(-1, keepdims=True) / (v.sum(-1, keepdims=True) + 1e-9), 0, 3); return a, mL - a * mX


if __name__ == "__main__":
    if sys.argv[1] == "mesure":
        T = sys.argv[3]; os.makedirs(T, exist_ok=True); M = carte(sys.argv[2], T + "/carte_avant.exr"); Md = to_display(M); W = Z0.copy(); R = {}; src = os.path.join(H, "..", "fini", "p3")
        z = np.zeros(M.shape[:2], f32); z[134:760, 640:1000] = 1; zc = np.zeros(M.shape[:2], f32); zc[134:560, 640:790] = 1          # recalage : piliers et mur de gauche ; flou : autour de la chaîne
        for f in range(1, DER + 1):
            D = lire(src, f); nD = norme(D); cc = 0
            for it in range(2):
                X = to_display(pose(M, W, max(.6, R[str(f - 1)]["flou"] if f > 1 else .6))); m = pose(z, W, 0, cv2.INTER_NEAREST) > .5; m &= cv2.GaussianBlur(X.mean(-1), (0, 0), 20) > .01; A = np.eye(2, 3, dtype=f32)
                try: cc, A = cv2.findTransformECC(nD, norme(X), A, cv2.MOTION_AFFINE, (3, 100, 1e-6), m.astype(np.uint8) * 255, 3)
                except cv2.error as e: print(f, "ECC", str(e)[:60]); break
                B = np.vstack([A, [0, 0, 1]]); W = (W @ np.linalg.inv(B)).astype(f32)
            L = K.inverse(D, 8); m = pose(zc, W, 2) * (np.arange(804)[:, None] < 804); e = {}; C = pose(M, W, 0)
            ys, xs = np.nonzero(m > .02); bb = (slice(max(0, ys.min() - 60), ys.max() + 60), slice(max(0, xs.min() - 60), xs.max() + 60)) if len(ys) else None
            for s in (0, .5, .8, 1.1, 1.5, 2, 2.6, 3.3, 4.2, 5.5, 7, 9):
                X = flou(C[bb], s); a, b = local(L[bb], X, m[bb]); r = D[bb] - to_display(a * X + b); e[s] = float(np.sqrt((flou(r, .8) ** 2 * m[bb][..., None]).sum() / m[bb].sum() / 3))
            s = min(e, key=e.get); R[str(f)] = {"W": W.tolist(), "flou": s, "cc": float(cc), "reste": e[s]}
            v = W / W[2, 2]; print(f, "cc %.3f flou %.1f reste %.4f | échelle %.4f %.4f place %.2f %.2f" % (cc, s, e[s], v[0, 0], v[1, 1], v[0, 2], v[1, 2]), flush=True)
        json.dump(R, open(T + "/pose.json", "w"))
