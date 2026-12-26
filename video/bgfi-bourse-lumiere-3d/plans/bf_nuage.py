"""Le nuage mince qui relie A03 et A04 : traversée en montant. nuee(W, H, x, y, zoom, plein) → (couverture 0..1, lumière 0..1). numpy et cv2."""
import numpy as np, cv2
f4 = np.float32; _m = {}
def _bruit():
    if "b" not in _m:
        r = np.random.default_rng(21); h, w = 900, 2100; b = np.zeros((h, w), f4); t = np.zeros((h, w), f4)
        def oct_(s): k = cv2.GaussianBlur(cv2.resize(r.normal(size=(int(h / s * 2) + 8, int(w / s * 2) + 8)).astype(f4), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), max(s / 5, .7)); return (k - k.mean()) / k.std()
        for s, a in ((260, 1.0), (130, .62), (64, .40)): b += a * oct_(s)
        for s, a in ((90, .60), (42, .46), (20, .32), (10, .20), (5, .10)): t += a * (.8 - np.abs(oct_(s)))                                     # bourgeonnements : crêtes rondes, creux fins
        b = b / b.std() + t / t.std() * .75; b = (b - b.mean()) / b.std(); l = cv2.GaussianBlur(b, (0, 0), 2.2); gx, gy = cv2.Sobel(l, cv2.CV_32F, 1, 0, ksize=5) / 128, cv2.Sobel(l, cv2.CV_32F, 0, 1, ksize=5) / 128; g = .80 * gy + .60 * gx; g = g / g.std(); _m["b"] = b; c = cv2.GaussianBlur(b, (0, 0), 20); g2 = .85 * cv2.Sobel(c, cv2.CV_32F, 0, 1, ksize=5) + .5 * cv2.Sobel(c, cv2.CV_32F, 1, 0, ksize=5); _m["s"] = np.clip(.40 + .13 * g2 / g2.std() + .10 * cv2.GaussianBlur(b, (0, 0), 60) / .5 + .035 * cv2.GaussianBlur(g, (0, 0), 3) / .5, 0, 1).astype(f4); _m["l"] = np.clip(.46 + .20 * g + .13 * cv2.GaussianBlur(b, (0, 0), 14), 0, 1.2).astype(f4)
    return _m["b"], _m["l"], _m["s"]
def nuee(W, H, x=0., y=0., zoom=1., plein=0., doux=1.1):
    """plein : de -3 (ciel libre) à +3 (tout est blanc)"""
    b, l, so = _bruit(); k = 1500 / W / zoom; X, Y = np.meshgrid((np.arange(W) - W / 2) * k + 1050 + x, (np.arange(H) - H / 2) * k + 450 + y); X, Y = X.astype(f4), Y.astype(f4); q = lambda a: cv2.remap(a, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); v = q(b); a = np.clip((v + plein) / doux + .5, 0, 1); a = a * a * (3 - 2 * a); e = np.clip((v + plein - .55) / 1.9, 0, 1); return a.astype(f4), np.clip(q(l) * (1 - e) + q(so) * e, 0, 1.2)      # là où le nuage est épais, sa surface est douce
