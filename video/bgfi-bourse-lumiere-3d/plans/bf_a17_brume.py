"""Raccord A17 → A18 : la montée traverse une mince couche de brume du matin. Une seule fonction, la même des deux côtés de la coupe (82,25 s) :

    from bf_a17_brume import voile_brume
    y = voile_brume(y, t)          # y : image affichable (h, w, 3) de 0 à 1 ; t : secondes du film. Sans effet hors de 82,02 → 82,56 s.

Sur des images de A18 déjà finies, sans rien recalculer : venv/bin/python plans/bf_a17_brume.py raccord <dossier de A18> <nouveau dossier>  (huit images)
La brume arrive de face : sept nappes de volutes viennent à nous l'une après l'autre, chacune grandit et s'écarte vite du centre ; elle couvre environ 90 % à la coupe, puis s'ouvre par le milieu.
Couleur : celle de la brume de A18 (même éclairement du ciel, même courbe). SENS = -1 : volutes qui se resserrent vers le centre au lieu de s'écarter."""
import math, os, sys
import numpy as np, cv2
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
f4 = np.float32; T0, TC, T1 = 82.02, 82.25, 82.56; SENS = 1; N = 1024; _c = {}
def _pas(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def _bruit():
    """fractale raccordable, étirée en filaments par un léger tourbillon"""
    if "b" not in _c:
        r = np.random.default_rng(1725); k = np.fft.fftfreq(N) * N; kx, ky = np.meshgrid(k, k); q = np.hypot(kx, ky); q[0, 0] = 1
        def champ(p, lo, hi): a = q ** -p * np.exp(-(q / hi) ** 2) * (1 - np.exp(-(q / lo) ** 2)); a[0, 0] = 0; g = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * a).real; return g / g.std()
        d, vx, vy = champ(1.55, 1.6, 210), champ(2.2, 1.0, 40), champ(2.2, 1.0, 40); y, x = np.mgrid[0:N, 0:N].astype(f4); P = np.pad(d.astype(f4), ((0, 2), (0, 2)), "wrap"); d = cv2.remap(P, np.mod(x + 26 * vx, N).astype(f4), np.mod(y + 26 * vy, N).astype(f4), cv2.INTER_LINEAR); d = ((d - d.mean()) / d.std()).astype(f4); g = np.tile(d, (2, 2)); g = cv2.GaussianBlur(np.roll(g, (N // 2, N // 2), (0, 1)), (0, 0), 15)[:N, :N]; _c["b"] = np.pad(np.stack([d, np.roll(g, (-N // 2, -N // 2), (0, 1))], -1), ((0, 2), (0, 2), (0, 0)), "wrap")
    return _c["b"]
def couleur():
    """blanc bleuté de la brume de A18, vu par la même courbe : (clair, creux)"""
    if "c" not in _c:
        from finish import to_display; import bf_a18_fini as F
        gc = F.jour(TC)[0]; ex = F.jour(TC)[3]; a = F.E_CIEL * gc / math.pi * np.array((1.02, 1.0, .98), f4) * .92; _c["c"] = [np.clip(to_display((a * k).astype(f4).reshape(1, 1, 3), "AgX - Medium High Contrast", ex), 0, 1)[0, 0].astype(f4) for k in (2.15, 1.05)]
    return _c["c"]
def opacite(h, w, t):
    """(couverture 0..1, relief 0..1) de la brume à l'instant t"""
    B = _bruit(); hh, ww = max(2, h // 2), max(2, w // 2); y, x = np.mgrid[0:hh, 0:ww].astype(f4); x = (x + .5 - ww / 2) / ww; y = (y + .5 - hh / 2) / ww; r = np.sqrt(x * x + y * y); clair, relief, poids = np.ones((hh, ww), f4), np.zeros((hh, ww), f4), np.full((hh, ww), 1e-3, f4)
    for k in range(7):
        tp = TC - .085 + .052 * k; vie = .185                                                   # instant où la nappe k passe devant l'objectif, durée de son approche
        for s, ps in ((-.30, .3), (0, .4), (.30, .3)):                                          # flou de mouvement : trois instants dans l'ouverture
            u = (tp - (t + s / 24)) / vie
            if not -.16 < u < 1.0: continue
            d = math.exp(1.75 * u) if SENS > 0 else math.exp(1.75 * (1 - u)); a = 2.39996 * k; ca, sa = math.cos(a), math.sin(a); e = N * .40 * d; x_, y_ = x - .085 * math.cos(1.9 * k + .6), y - .045 * math.sin(2.7 * k + .4); X, Y = x_ * ca - y_ * sa, x_ * sa + y_ * ca;      # chaque nappe a son propre centre, près du milieu
            n = cv2.remap(B, np.mod(X * e + 137.0 * k + 300, N).astype(f4), np.mod(Y * e * 1.12 + 311.0 * k, N).astype(f4), cv2.INTER_LINEAR); fl = 1 - _pas(np.hypot(x_, y_), .015, .20); n = n[..., 0] * (1 - fl) + n[..., 1] * fl      # au point fixe de l'agrandissement, le détail est adouci : pas de noeud
            env = float(_pas(1.0 - u, .0, .42) * _pas(u, -.16, .10)); coeur = 1 - .55 * _pas(.34 - r, 0, .34) * (1 - _pas(np.float64(u), -.1, .35)); q = _pas(n + .45, -.35, 1.25) * env * coeur * ps * .74; clair *= (1 - q) ; m = q; relief += m * _pas(n, -1.0, 1.8); poids += m
    v = float(_pas(np.float64(t), T0 + .03, TC + .0) * (1 - _pas(np.float64(t), TC + .035, T1 - .06))) * .66; trou = _pas(np.float64(t), TC, TC + .20); clair *= 1 - v * (1 - .75 * trou * np.exp(-(r / (.10 + .42 * trou)) ** 2)).astype(f4)
    fin = float(_pas(np.float64(t), T0, T0 + .06) * (1 - _pas(np.float64(t), T1 - .13, T1))); f = lambda a: cv2.resize(cv2.GaussianBlur(a.astype(f4), (0, 0), 1.6 * ww / 960), (w, h), interpolation=cv2.INTER_CUBIC); return np.clip(f((1 - clair) * fin), 0, 1), np.clip(f(relief / poids), 0, 1)
def voile_brume(im, t):
    if not T0 < t < T1: return im
    h, w = im.shape[:2]; a, r = opacite(h, w, t); c1, c0 = couleur(); a = a[..., None]; return np.clip(im * (1 - a) + (c0 + (c1 - c0) * r[..., None]) * a, 0, 1).astype(f4)
def raccord(D, S):
    """pose la brume sur les huit premières images déjà finies de A18 (dossier D), sans y toucher : résultat dans le dossier S. Même image que si la ligne était dans la finition de A18"""
    from finish import grain; os.makedirs(S, exist_ok=True)
    if os.path.realpath(D) == os.path.realpath(S): sys.exit("choisir un autre dossier de sortie")
    for k in range(1, 9):
        o = cv2.imread("%s/fini_%04d.png" % (D, k)); H = (o.shape[0] - 804) // 2; y = o[H:H + 804, :, ::-1].astype(f4) / 255; t = TC + (k - 1) / 24; z = voile_brume(y, t); a = opacite(804, y.shape[1], t)[0][..., None]; z = np.clip(z + a * (grain(z, k, .010) - z), 0, 1); o[H:H + 804] = (z[..., ::-1] * 255 + .5).astype(np.uint8); p = "%s/fini_%04d.png" % (S, k); cv2.imwrite(p, o); print("RACCORD", k, "clarté %.0f -> %.0f" % (y.mean() * 255, z.mean() * 255))
if __name__ == "__main__" and len(sys.argv) == 4 and sys.argv[1] == "raccord": raccord(sys.argv[2], sys.argv[3])
elif __name__ == "__main__":
    print("couleurs", couleur()); O = []; fond = np.zeros((402, 960, 3), f4); fond[:, ::60] = .35; fond[::60] = .35; fond += .12
    for i in range(16): t = 82.0 + i / 24; a, r = opacite(402, 960, t); print("t %.3f  couverture %.2f  (min %.2f max %.2f)" % (t, a.mean(), a.min(), a.max())); O.append(cv2.resize(voile_brume(fond, t), (480, 201), interpolation=cv2.INTER_AREA))
    cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "bf_a17_brume.jpg"), (np.vstack([np.hstack(O[i:i + 4]) for i in range(0, 16, 4)])[..., ::-1] * 255).astype(np.uint8), [1, 92])
