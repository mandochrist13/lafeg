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
cv2.setNumThreads(1); HB, DER = 138, 44; f32 = np.float32
flou = lambda x, s: cv2.GaussianBlur(x, (0, 0), s) if s > .05 else x
def lire(d, f): return cv2.imread("%s/fini_%04d.png" % (d, f))[HB:1080 - HB, :, ::-1].astype(f32) / 255
def carte(png, dst):
    if not os.path.exists(dst): K.carte(png, dst)
    return read_exr(dst)["rgb"]
def norme(x, s=14):
    """détail local, indépendant de l'éclairement : ce que l'on recale"""
    y = np.log2(x.mean(-1) + .02); y = flou(y, 1.2); d = y - flou(y, s); return (d / (flou(np.abs(d), s) + .02)).astype(f32)
def pose(M, W, s, inter=cv2.INTER_CUBIC): return flou(cv2.warpPerspective(M, W, (1920, 804), flags=inter | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT), s)
def bb_(m, e=60): ys, xs = np.nonzero(m > .02); return slice(max(0, ys.min() - e), ys.max() + e), slice(max(0, xs.min() - e), xs.max() + e)
Z0 = np.array([[1600 / 1920, 0, 319], [0, 670 / 804, 133], [0, 0, 1]], f32)              # image 1 : la carte sans sa marge remplit le cadre


def local(L, X, w, s=26):
    """régression locale L = a X + b (a commun aux trois couleurs, b par couleur)"""
    g = lambda q: flou((q * w[..., None]).astype(f32), s); n = flou(w.astype(f32), s)[..., None] + 1e-4; mL, mX = g(L) / n, g(X) / n; c, v = g(L * X) / n - mL * mX, g(X * X) / n - mX * mX
    a = np.clip(c.sum(-1, keepdims=True) / (v.sum(-1, keepdims=True) + 1e-9), 0, 3); return a, mL - a * mX


if __name__ == "__main__":
    if sys.argv[1] == "mesure":
        T = sys.argv[3]; os.makedirs(T, exist_ok=True); M = carte(sys.argv[2], T + "/carte_avant.exr"); Md = to_display(M); W = Z0.copy(); R = {}; src = os.path.join(H, "..", "fini", "p3")
        r_ = lambda y0, y1, x0, x1: (lambda q: (q.__setitem__((slice(y0, y1), slice(319 + x0, 319 + x1)), 1), q)[1])(np.zeros(M.shape[:2], f32))
        # recalage puis flou. Jusqu'à l'image 23 : piliers de gauche et chaîne ; ensuite la monture les cache : mur du fond et porte, entiers dans le verre jusqu'à l'image 37
        ZA, ZB, ZC, ZD = r_(134, 760, 320, 680), r_(134, 560, 320, 470), r_(190, 640, 560, 1130), r_(190, 600, 560, 740)
        for f in range(1, DER + 1):
            D = lire(src, f); nD = norme(D); cc = 0; z, zc = (ZA, ZB) if f < 24 else (ZC, ZD)
            if f > 37: A_, B_ = (np.array(R[str(q)]["W"]) for q in (31, 37)); W = (B_ + (B_ - A_) * (f - 37) / 6).astype(f32)          # presque tout est flou ou caché : on prolonge le mouvement
            for it in range(2 if f <= 37 else 0):
                X = to_display(pose(M, W, .8)); m = pose(z, W, 0, cv2.INTER_NEAREST) > .5; m &= cv2.GaussianBlur(X.mean(-1), (0, 0), 20) > .01; A = np.eye(2, 3, dtype=f32)
                try: cc, A = cv2.findTransformECC(nD, norme(X), A, cv2.MOTION_AFFINE, (3, 100, 1e-6), m.astype(np.uint8) * 255, 5)
                except cv2.error as e: print(f, "ECC", str(e)[:60]); break
                B = np.vstack([A, [0, 0, 1]]); W = (W @ B).astype(f32)
            m = pose(zc, W, 2) * (np.arange(804)[:, None] < 804); e = {}; C = pose(M, W, 0)[bb_(m)]; bb = bb_(m); L = K.inverse(D[bb], 8)
            for s in (0, .5, .8, 1.1, 1.5, 2, 2.6, 3.3, 4.2, 5.5, 7, 9):
                X = flou(C, s); a, b = local(L, X, m[bb]); r = D[bb] - to_display(a * X + b); e[s] = float(np.sqrt((flou(r, .8) ** 2 * m[bb][..., None]).sum() / m[bb].sum() / 3))
            s = min(e, key=e.get); R[str(f)] = {"W": W.tolist(), "flou": s, "cc": float(cc), "reste": e[s]}
            v = W / W[2, 2]; print(f, "cc %.3f flou %.1f reste %.4f | échelle %.4f %.4f place %.2f %.2f" % (cc, s, e[s], v[0, 0], v[1, 1], v[0, 2], v[1, 2]), flush=True)
        json.dump(R, open(T + "/pose.json", "w"))
    else:
        av, ap, T, src, dst = sys.argv[2:7]; os.makedirs(dst, exist_ok=True); assert os.path.realpath(src) != os.path.realpath(dst); M, N = carte(av, T + "/carte_avant.exr"), carte(ap, T + "/carte_apres.exr"); R = json.load(open(T + "/pose.json"))
        d = np.abs(flou(np.log2(M.mean(-1) + .004), 2) - flou(np.log2(N.mean(-1) + .004), 2)); z = (d > .06).astype(np.uint8); z = cv2.morphologyEx(z, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); z[:, 319 + 520:] = 0; z = flou(cv2.dilate(z, np.ones((9, 9), np.uint8)).astype(f32), 2.5)      # seulement là où la chaîne, l'anneau et leurs ombres ont disparu
        cv2.imwrite(T + "/zone.png", (z * 255).astype(np.uint8)); J = {}
        for x in sorted(os.listdir(src)):
            f = int(x[5:9]); r = R.get(str(f)); o = "%s/%s" % (dst, x)
            if os.path.exists(o): continue
            if r is None: shutil.copyfile("%s/%s" % (src, x), o); continue
            I = cv2.imread("%s/%s" % (src, x)); D = I[HB:1080 - HB, :, ::-1].astype(f32) / 255; E = np.zeros_like(D)
            W, s = np.array(r["W"], f32), r["flou"]
            # la chaîne et l'anneau, au contour net (cachés par la monture dès l'image 34) ; puis l'ombre de la chaîne sur le premier pilier, large et douce (elle passe dans le noir de la monture de 16 à 26)
            for x0, x1, S, k in ((319 + 240, 2238, 8, min(1, max(0, (34 - f) / 2))), (0, 319 + 240, 26, min(1, max(0, (26 - f) / 10)))):
                if k <= 0: continue
                q = z.copy(); q[:, :x0] = 0; q[:, x1:] = 0; m = pose(q, W, s) > .004
                if not m.any(): continue
                bb = bb_(m, 90); X, Y = pose(M, W, 0)[bb], pose(M + (N - M) * q[..., None], W, 0)[bb]; X, Y = flou(X, s), flou(Y, s); L = K.inverse(D[bb], 8); a, b = local(L, X, np.ones(X.shape[:2], f32), S); u = to_display(np.maximum(a * X + b, 0)); q = (to_display(np.maximum(a * Y + b, 0)) - u) * m[bb][..., None]
                if S < 20: hp = lambda v: v - flou(v, 6); G = lambda v: flou(v.sum(-1), 14); h = hp(q); q = q * np.clip(1 - G(hp(D[bb] - u) * h) / (G(h * h) + 1e-5), 0, 1.7)[..., None]          # au ras de la monture le reflet s'affaiblit vite : la correction est dosée sur ce qui reste vraiment de la chaîne
                E[bb] += q * k
            e = np.abs(E).max(); J[f] = float(e)
            if e < .5 / 255: shutil.copyfile("%s/%s" % (src, x), o); print(f, "inchangée %.4f" % e); continue
            I[HB:1080 - HB] = np.clip((D + E)[..., ::-1] * 255 + .5, 0, 255).astype(np.uint8); cv2.imwrite(o, I); print(f, "corrigée, écart maximal %.3f, pixels changés %.2f %%" % (e, 100 * (np.abs(E).max(-1) > .5 / 255).mean()), flush=True)
        json.dump(J, open(T + "/ecarts.json", "w"))
