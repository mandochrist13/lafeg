"""zone.py <dossier partiel> <dossier entier> <dossier de sortie> [images] : pose une zone recalculée (ZONE=photo) sur l'image entière déjà calculée, avec un bord fondu de 14 pixels.
Le reste de l'image est inchangé, au bit près. Affiche l'écart au bord de la zone : il doit être presque nul, sinon la zone est trop petite."""
import sys, os, glob, numpy as np, OpenEXR
Z, E, S = sys.argv[1:4]; L = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else sorted(int(os.path.basename(p)[:4]) for p in glob.glob(Z + "/[0-9]*.exr")); os.makedirs(S, exist_ok=True)
def rampe(n, a, b):
    """0 hors de [a, b[, 1 au milieu, montée douce sur 14 pixels, sauf contre le bord de l'image"""
    x = np.arange(n, dtype=np.float32); g = np.ones(n, np.float32) if a == 0 else np.clip((x - a) / 14, 0, 1); d = np.ones(n, np.float32) if b == n else np.clip((b - 1 - x) / 14, 0, 1); w = np.minimum(g, d); return w * w * (3 - 2 * w)
for f in L:
    s = "%s/%04d.exr" % (S, f)
    z, e = (OpenEXR.File("%s/%04d.exr" % (d, f), separate_channels=True) for d in (Z, E)); C = lambda F: {k: v for q in F.parts for k, v in q.channels.items()}; cz, ce = C(z), C(e)
    a = cz["ViewLayer.Combined.A"].pixels > 0; y, x = np.where(a.any(1))[0], np.where(a.any(0))[0]; y0, y1, x0, x1 = y[0], y[-1] + 1, x[0], x[-1] + 1; h, w = a.shape; m = rampe(h, y0, y1)[:, None] * rampe(w, x0, x1)[None]
    G = lambda c: np.stack([np.asarray(c["ViewLayer.Combined." + k].pixels, np.float32) for k in "RGB"], -1); d = np.abs(G(cz) - G(ce)).mean(-1); b = np.zeros_like(a); b[y0:y1, x0:x1] = True; b[(y0 + 14 if y0 else 0):(y1 - 14 if y1 < h else h), (x0 + 14 if x0 else 0):(x1 - 14 if x1 < w else w)] = False
    for k, v in ce.items():
        if "Noisy" in k or "Position" in k: continue
        v.pixels = (np.asarray(v.pixels) * (1 - m) + np.asarray(cz[k].pixels) * m).astype(v.pixels.dtype)
    e.write(s + ".tmp.exr"); os.replace(s + ".tmp.exr", s); print("ZONE %d : colonnes %d-%d, lignes %d-%d, écart au bord %.4f (moyen), %.4f (99e centile) ; dedans %.4f" % (f, x0, x1, y0, y1, d[b].mean(), np.percentile(d[b], 99), d[y0:y1, x0:x1].mean()), flush=True)
