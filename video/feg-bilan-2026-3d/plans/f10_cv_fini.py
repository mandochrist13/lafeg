import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
from f09_ecran import *
from ecrans import vers_image
GRAIN = .012; P_ = encre(gras(lire_page(FILM + "cv.png")), 1.8)
AMPOULE, GLOBE, ECLAT, PENTE = (2.06, .93, 1.74), .0146, np.float32([2352, 1609, 1049]), 0.      # l'ampoule du fond : place (m, monde), demi-largeur de son globe (m), lumière moyenne relevée sur les 30 images calculées
recompose = liseres                                                          # images sautées : bords francs autour du téléphone et des copeaux (f09_ecran.py)


def ampoule_ronde(E, cam, f, d, bande=5., n=240):
    """l'ampoule floue du fond, redessinée avant le halo. Calculée à 12 échantillons, sa tache changeait de forme toutes les quatre images (triangle, polygone, bas aplati). On efface l'ancienne en prolongeant le fond relevé sur son pourtour (solution lisse de Poisson dans le cercle), puis on ajoute un disque : place projetée d'après la caméra, rayon du flou de mise au point (point.json), bord adouci par la taille du globe, même lumière en moyenne. Profil comparé à un calcul de l'ampoule seule à 600 échantillons. Ce qui passe tout près de la caméra (moins de 1,6 m) reste devant."""
    im = E["rgb"]; h, w = im.shape[:2]; e = w / 1600.; q, z = vers_image(cam, np.float64([AMPOULE]), h, w); (x, y), z = q[0], float(z[0]); l, s, N = point(d, f); R, r = .935 * l / N * 1e-3 * abs(z - s) / (z * s) * cam["fx"] * w / 2, GLOBE / z * cam["fx"] * w; Re = R + 3.7 * r + bande * e; t = int(np.ceil(Re + bande * e)) + 2; yd, y = y, y - 1.2 * r       # le culot, au-dessus du globe, brille aussi : l'effacement monte un peu plus haut que le disque
    if x < -Re or x > w + Re or y < -Re or y > h + Re: return E
    X, Y = np.meshgrid(np.arange(int(x) - t, int(x) + t + 1), np.arange(int(y) - t, int(y) + t + 1)); ro = np.hypot(X - x, Y - y).astype(np.float32); m = cv2.GaussianBlur(np.clip(R + .5 - np.hypot(X - x, Y - yd), 0, 1).astype(np.float32), (0, 0), r); k = (slice(max(0, t - int(y)), h + t - int(y)), slice(max(0, t - int(x)), w + t - int(x))); X, Y, ro, m = X[k], Y[k], ro[k], m[k]; x0, y0 = X[0, 0], Y[0, 0]; k = (slice(y0, Y[-1, 0] + 1), slice(x0, X[0, -1] + 1)); c = im[k].astype(np.float32)
    D = np.linalg.norm(E["pos"][k] - np.asarray(cam["matrix"], np.float32)[:3, 3], axis=-1); libre = 1 - cv2.GaussianBlur(cv2.dilate(((D < 1.6) & (np.abs(E["pos"][k]).sum(-1) > 0)).astype(np.float32), np.ones((3, 3))), (0, 0), .8)
    a = np.arange(n) * 2 * np.pi / n; G, K = np.zeros((n, 3)), np.zeros(n)                            # couleurs du pourtour ; ce qui sort de l'image ou passe derrière un objet proche est déduit de ses voisins
    for t in np.linspace(Re, Re + bande * e, 6): u, v = (x + t * np.cos(a) - x0).astype(np.float32)[None], (y + t * np.sin(a) - y0).astype(np.float32)[None]; g = ((u > 0) & (v > 0) & (u < c.shape[1] - 1) & (v < c.shape[0] - 1))[0] * (cv2.remap(libre, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] > .98); G += cv2.remap(c, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] * g[:, None]; K += g
    i = np.nonzero(K > 2)[0]
    if len(i) < 12: return E
    g = G[i] / K[i][:, None]; g = np.stack([np.interp(np.arange(n), np.r_[i[-1] - n, i, i[0] + n], np.r_[g[-1, j], g[:, j], g[0, j]]) for j in range(3)], 1); t = np.minimum(np.arange(n), n - np.arange(n)) * 72. / n; t = np.exp(-.5 * t * t); g = np.real(np.fft.ifft(np.fft.fft(g, axis=0) * np.fft.fft(t / t.sum())[:, None], axis=0))
    p = np.minimum(ro / Re, .985)[..., None]; q = (1 - p ** 2) / (1 - 2 * p * np.cos(np.arctan2(Y - y, X - x)[..., None] - a) + p ** 2); F = (q @ g) / q.sum(-1, keepdims=True); o = np.clip((Re + 1 - ro) / 5., 0, 1); o = (o * o * (3 - 2 * o) * libre)[..., None]
    im = im.copy(); im[k] = c * (1 - o) + (F + m[..., None] * ECLAT * (24. / R * e) ** PENTE / (R / e) ** 2 * (5. / z) ** 2) * o; return dict(E, rgb=im)


def page(f):
    """sur « à l'ingénieur » (image 82), la ligne « Ingénierie & Maintenance industrielle » s'éclaire, comme touchée du doigt"""
    k = float(np.interp(f, (80, 87), (0, 1))); k = k * k * (3 - 2 * k)
    if k <= 0: return P_
    p = P_.copy(); m = np.zeros(p.shape[:2], np.uint8); y0, y1, x0, x1, r = 786, 1160, 60, 2340, 34; cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for x in (x0 + r, x1 - r):
        for y in (y0 + r, y1 - r): cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    return p * (1 - (m.astype(np.float32) / 255)[..., None] * k * (1 - lin(np.array([.835, .945, .885], np.float32))))


def fini(E, cam, f, d):
    E = ampoule_ronde(E, cam, f, d); w = E["rgb"].shape[1]; im = ecran_net(E, cam, f, d, "tab", page(f), .95, w, lambda x: bloom(x, .075, (3, 9, 28, 80), 30), cale=False); return to_display(vignette(im, .22), "AgX - Medium High Contrast", float(os.environ.get("EXPO", "0.6")))
