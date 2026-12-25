"""clignotements.py <film.mp4 | dossier d'images | image_%04d.png> [images/s] : contrôle pour les spectateurs sensibles aux flashs.
Règle suivie (WCAG 2.3.1, « flash général ») : un flash = deux variations opposées de luminance relative d'au moins 0,10, quand la plus sombre des deux est sous 0,80 ;
jamais plus de trois flashs dans une même seconde sur plus d'un quart de l'image. Même contrôle pour le rouge saturé. Code de sortie 1 si la règle n'est pas tenue."""
import sys, os, glob, subprocess, numpy as np
src = sys.argv[1]; ips = float(sys.argv[2]) if len(sys.argv) > 2 else 24.0; W, H = 64, 36
if os.path.isdir(src): src = os.path.join(src, "fini_*.png")
ent = ["-framerate", str(ips), "-pattern_type", "glob", "-i", src] if "*" in src else (["-framerate", str(ips), "-start_number", "1", "-i", src] if "%" in src else ["-i", src])
r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *ent, "-vf", "scale=%d:%d:flags=area" % (W, H), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
if r.returncode: print(r.stderr.decode()[-400:]); sys.exit(2)
x = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255; N = len(x)
li = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); Y = li @ np.array([.2126, .7152, .0722], np.float32)
actif = (Y.max(0) > .002) if N > 1 else np.ones((H, W), bool)                      # les bandes noires ne comptent pas dans la surface
rouge = np.maximum(0, li[..., 0] - li[..., 1] - li[..., 2]) * 320; sature = li[..., 0] / np.maximum(li.sum(-1), 1e-4) >= .8


def transitions(S, seuil, cond):
    """pour chaque case : images où une variation d'au moins `seuil` (depuis le dernier extrême) s'achève, avec son signe"""
    T = np.zeros(S.shape, np.int8); ext = S[0].copy(); sens = np.zeros(S.shape[1:], np.int8)
    for i in range(1, len(S)):
        d = S[i] - ext; haut = (d >= seuil) & (sens != 1) & cond(ext, S[i]); bas = (d <= -seuil) & (sens != -1) & cond(ext, S[i])
        T[i][haut] = 1; T[i][bas] = -1; sens[haut] = 1; sens[bas] = -1
        suit = haut | bas | ((sens == 1) & (S[i] > ext)) | ((sens == -1) & (S[i] < ext)) | ((sens == 0) & (np.abs(d) < seuil) & False); ext[suit] = S[i][suit]
    return T


def pire(T):
    """plus grand nombre de flashs (paires de variations opposées) dans une seconde, sur plus d'un quart de la surface, et l'image où cela arrive"""
    n = int(round(ips)); C = np.cumsum(np.concatenate([np.zeros((1,) + T.shape[1:], np.int32), np.abs(T).astype(np.int32)]), 0); m, ou = 0, 1; aire = max(1, actif.sum())
    for i in range(1, N + 1):
        k = (C[i] - C[max(0, i - n)]) // 2
        for f in range(m + 1, 13):
            if ((k >= f) & actif).sum() > .25 * aire: m, ou = f, i
            else: break
    return m, ou


g, ig = pire(transitions(Y, .10, lambda a, b: np.minimum(a, b) < .80)); ro, ir = pire(transitions(rouge * sature, 20, lambda a, b: True))
moy = Y[:, actif].mean(1) if actif.any() else Y.mean((1, 2)); saut = np.abs(np.diff(moy)); k = int(saut.argmax()) if N > 1 else 0
print("images : %d (%.2f s) ; flashs généraux : %d par seconde au plus (vers l'image %d) ; flashs rouges : %d (vers l'image %d) ; plus grand saut de lumière moyenne : %.2f entre les images %d et %d" % (N, N / ips, g, ig, ro, ir, saut[k] if N > 1 else 0, k + 1, k + 2))
ok = g <= 3 and ro <= 3; print("RÈGLE TENUE" if ok else "TROP DE FLASHS"); sys.exit(0 if ok else 1)
