"""n8_pose.py <calcul> <fenêtre> <sortie> <images a-b ou a,b,c> rivets | x0,y0,x1,y1 [montée a-b] [descente c-d]
Pose dans les images calculées (EXR) de la maquette une fenêtre recalculée avec plus de tirages : les reflets trop fins (rivets, petits arbres de laiton) ne s'allument plus au hasard.
  rivets       : seulement autour des deux rivets de la plaque de la vue A (disque de 13 pixels, bord fondu)
  x0,y0,x1,y1  : toute la fenêtre (0 à 1, y vers le bas, comme BORD), bord fondu sur 28 pixels ; « montée 46-51 » et « descente 83-87 » : la dose change en douceur entre ces images."""
import sys, os, numpy as np, OpenEXR
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H + "/plans", H + "/tools"]
import n8_commun as C
from n8_fini import projette
from finish import read_exr
A, R, S, I, Q = sys.argv[1:6]; reste = sys.argv[6:]; q = C.PLAQUES["a"]; a, i = np.radians(q["cap"]), np.radians(q["inc"])
images = [f for m in I.split(",") for f in (range(int(m.split("-")[0]), int(m.split("-")[1]) + 1) if "-" in m else [int(m)])]
def entre(mot): return [float(v) for v in reste[reste.index(mot) + 1].split("-")] if mot in reste else None
def rivet(f, sx, h, w): p = projette(f, (np.array([*q["c"], .0021]) + np.array([np.cos(a), -np.sin(a), 0]) * sx * (q["L"] / 2 - .0016) + np.array([0, 0, q["l"] * np.sin(i) * .5])) / C.K); return p[0] * w - .5, p[1] * h - .5
def masque(f, h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if Q == "rivets":
        m = np.zeros((h, w), np.float32)
        for sx in (-1, 1): x, y = rivet(f, sx, h, w); m = np.maximum(m, np.clip((13 - np.hypot(xx - x, yy - y)) / 5, 0, 1))
        return m
    x0, y0, x1, y1 = (float(v) for v in Q.split(",")); m = np.ones((h, w), np.float32); lisse = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
    if x0 > 0: m *= lisse((xx - x0 * w - 5) / 28)
    if y0 > 0: m *= lisse((yy - y0 * h - 5) / 28)
    if x1 < 1: m *= lisse((x1 * w - 5 - xx) / 28)
    if y1 < 1: m *= lisse((y1 * h - 5 - yy) / 28)
    if entre("montée"): u, v = entre("montée"); m *= lisse((f - u) / (v - u))
    if entre("descente"): u, v = entre("descente"); m *= 1 - lisse((f - u) / (v - u))
    return m
os.makedirs(S, exist_ok=True)
for f in images:
    with OpenEXR.File("%s/%04d.exr" % (A, f), separate_channels=True) as F:
        N = read_exr("%s/%04d.exr" % (R, f))["rgb"]; ref = read_exr("%s/%04d.exr" % (A, f))["rgb"]; h, w = N.shape[:2]; m = masque(f, h, w); n = 0
        for p in F.parts:
            for k, v in p.channels.items():
                if "Noisy" in k or k.split(".")[-1] not in ("R", "G", "B"): continue
                c = "RGB".index(k.split(".")[-1]); px = np.asarray(v.pixels, np.float32)
                if px.shape == ref[..., c].shape and np.allclose(px, ref[..., c]): v.pixels = (px * (1 - m) + N[..., c] * m).astype(v.pixels.dtype); n += 1
        assert n == 3, "voies de couleur trouvées : %d" % n
        F.write("%s/%04d.exr" % (S, f))
    z = read_exr("%s/%04d.exr" % (S, f))["rgb"]; e = np.abs(z - ref); print("POSE %d : dose %.2f, %d pixels changés, lumière moyenne de la zone %.4f avant, %.4f après" % (f, m.max(), int((e.max(-1) > 1e-4).sum()), float((ref.mean(-1) * m).sum() / m.sum()), float((z.mean(-1) * m).sum() / m.sum())), flush=True)
