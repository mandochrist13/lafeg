"""clignotements.py <film.mp4 | dossier d'images | image_%04d.png> [images/s] : contrôle pour les spectateurs sensibles aux flashs.
Règle suivie (WCAG 2.3.1, « flash général ») : un flash = deux variations opposées de luminance relative d'au moins 0,10, quand la plus sombre des deux est sous 0,80 ;
jamais plus de trois flashs dans une même seconde sur plus d'un quart de l'image, mesurés comme dans la norme UIT-R BT.1702 (ce qui change en même temps). Même contrôle pour le rouge saturé.
Deux indications en plus, sans effet sur le verdict : le papillotement dans un tiers d'écran, et celui des zones prises une à une. Code de sortie 1 si la règle n'est pas tenue."""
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


def normes(S, seuil, local=False, aire=.25):
    """méthode des normes (UIT-R BT.1702, reprise par WCAG 2.3.1) : entre deux images, moyenne des plus fortes hausses et des plus fortes baisses sur un quart du champ ; les variations de même sens s'additionnent ;
    un flash = une hausse puis une baisse (ou l'inverse) d'au moins `seuil`. Champ : toute l'image ; avec `local`, la pire fenêtre d'un tiers de l'écran. Rend le plus grand nombre de flashs dans une seconde"""
    n = int(round(ips)); m, ou = 0, 1; h, w = S.shape[1:]; F = [(j, j + h // 3, i, i + w // 3) for j in range(0, h - h // 3 + 1, h // 9) for i in range(0, w - w // 3 + 1, w // 9)] if local else [(0, h, 0, w)]
    for j0, j1, i0, i1 in F:
        a = actif[j0:j1, i0:i1].ravel()
        if a.mean() < .5: continue
        X = S[:, j0:j1, i0:i1].reshape(N, -1)[:, a]; D = np.diff(X, axis=0); k = max(1, int(aire * D.shape[1])); D.sort(axis=1); up = np.maximum(D[:, -k:], 0).mean(1); dn = np.maximum(-D[:, :k], 0).mean(1); d = np.where(up >= dn, up, -dn); ev = []; cum = 0.; fait = False; der = 0
        for t, v in enumerate(d):
            if v * cum < 0: cum = 0.; fait = False
            cum += v
            if not fait and abs(cum) >= seuil and np.sign(cum) != der: ev.append(t + 2); der = np.sign(cum); fait = True
        for e in ev:
            c = sum(1 for q in ev if e - n < q <= e) // 2
            if c > m: m, ou = c, e
    return m, ou


g, ig = pire(transitions(Y, .10, lambda a, b: np.minimum(a, b) < .80)); ro, ir = pire(transitions(rouge * sature, 20, lambda a, b: True)); gn, ign = normes(Y, .10); rn, irn = normes(rouge * sature, 20); gl, igl = normes(Y, .10, True)
moy = Y[:, actif].mean(1) if actif.any() else Y.mean((1, 2)); saut = np.abs(np.diff(moy)); k = int(saut.argmax()) if N > 1 else 0
print("images : %d (%.2f s) ; méthode des normes, flashs généraux : %d par seconde au plus (vers l'image %d), rouges : %d (vers l'image %d) ; plus grand saut de lumière moyenne : %.2f entre les images %d et %d" % (N, N / ips, gn, ign, rn, irn, saut[k] if N > 1 else 0, k + 1, k + 2))
print("pour information, papillotement : %d dans la pire fenêtre d'un tiers d'écran (vers l'image %d) ; %d sur un quart de l'image sans exiger que les zones clignotent ensemble (vers l'image %d)" % (gl, igl, g, ig))
ok = gn <= 3 and rn <= 3; print("RÈGLE TENUE" if ok else "TROP DE FLASHS"); sys.exit(0 if ok else 1)
