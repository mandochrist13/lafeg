"""Le nuage mince qui relie A03 et A04 : on le traverse en montant.
nuee(W, H, x, y, zoom, plein, …) → (couverture 0..1, lumière 0..1). numpy et cv2.
Trois épaisseurs de brume à des distances différentes (la plus proche va plus vite, elle est plus floue), éclairées d'en haut : chaque épaisseur s'assombrit sous elle-même.
Aucun motif en miroir : le hasard est tiré sur un tore (les bords se raccordent)."""
import numpy as np, cv2
f4 = np.float32; _m = {}; N = 1536
def _tore(graine, pente=1.75, bas=2.2, haut=170.):
    """bruit naturel qui se répète sans couture : spectre en 1/f^pente, entre « bas » et « haut » cycles par côté"""
    r = np.random.default_rng(graine); k = np.hypot(np.fft.fftfreq(N)[:, None] * N, np.fft.rfftfreq(N)[None] * N); a = np.where(k > 0, np.maximum(k, 1e-6) ** -pente, 0) * (1 - np.exp(-(k / bas) ** 4)) * np.exp(-(k / haut) ** 2); z = np.fft.irfft2(a * (r.normal(size=k.shape) + 1j * r.normal(size=k.shape)), s=(N, N)).astype(f4); return (z - z.mean()) / z.std()
def _lit(a, X, Y): return cv2.remap(a, np.mod(X, N).astype(f4), np.mod(Y, N).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
def _champs():
    if "b" not in _m:
        p, q = _tore(5, 2.4, 2, 24), _tore(6, 2.4, 2, 24); Y, X = np.mgrid[0:N, 0:N].astype(f4); b = _tore(21); _m["b"] = _lit(b, X + 34 * p, Y + 26 * q)      # le hasard est tordu par lui-même : volutes, pas de grain régulier
    return _m["b"]
# (taille à l'écran, vitesse, décalage x, décalage y, manque, flou en pixels à 1600, lumière)
COUCHES = ((.80, .70, 210., 640., .10, .0, .90), (1.35, 1.0, 905., 130., .35, 2.2, 1.0), (2.60, 1.9, 480., 1010., .80, 9.0, 1.06))
def nuee(W, H, x=0., y=0., zoom=1., plein=0., file=(0., 0., 0.), poses=7):
    """plein : de -3 (ciel libre) à +3 (tout est couvert) ; x, y : chemin parcouru (vers le haut : y diminue) ; file : ce chemin pendant que l'obturateur est ouvert (x, y, puis agrandissement relatif)"""
    b = _champs(); s = W / 1600; T = np.ones((H, W), f4); L = np.zeros((H, W), f4); X, Y = np.meshgrid(np.arange(W) - W / 2, np.arange(H) - H / 2); X, Y = X.astype(f4) / s, Y.astype(f4) / s; n = poses if any(file) else 1; w, h = W // 2, H // 2; pas = lambda a: (lambda c: c * c * (3 - 2 * c))(np.clip(a, 0, 1))
    for taille, vite, dx, dy, manque, flou, eclat in COUCHES[::-1]:                                              # de la plus proche à la plus lointaine
        v = np.zeros((H, W), f4)
        for i in range(n): u = (i + .5) / n - .5; k = 1 / (taille * (1 + (zoom - 1) * vite) * (1 + u * file[2] * vite)); v += _lit(b, X * k + dx + (x + u * file[0]) * vite / taille, Y * k + dy + (y + u * file[1]) * vite / taille)
        v /= n
        if flou: v = cv2.GaussianBlur(v, (0, 0), flou * s)
        d = pas((v + plein - manque) / 2.6 + .5); a = d * (.90 if taille < 2 else .62)
        # l'ombre que la couche porte sur elle-même : ce qu'il y a de brume au-dessus de chaque point (lumière d'en haut, un peu de gauche)
        p = cv2.resize(d, (w, h), interpolation=cv2.INTER_AREA); o = np.zeros_like(p); m = 6
        for j in range(1, m + 1): e = j / m * 62 * taille * s; o += cv2.warpAffine(p, np.float32([[1, 0, e * .35], [0, 1, e]]), (w, h), borderMode=cv2.BORDER_REPLICATE) / m
        o = cv2.resize(cv2.GaussianBlur(o, (0, 0), 7 * taille * s), (W, H), interpolation=cv2.INTER_LINEAR); l = eclat * (.17 + .72 * np.exp(-1.9 * o * (.35 + .65 * d)) + .10 * d); L += T * a * l; T *= 1 - a
    A = 1 - T; return A, np.clip((L + .02 * .45) / (A + .02), 0, 1.2)      # là où il n'y a pas de nuage : une clarté moyenne, jamais du noir (A03 couvre tout avant la coupe)
