"""adoucit.py <plan> <images a-b ou liste> <dossier de sortie> : retire les dents de scie (1 à 3 pixels) des contours sur les images finies, sans 3D.
Principe : le long d'un contour franc, on fait la moyenne DANS LE SENS du contour, jamais en travers : le bord reste net, les marches disparaissent. Une image déjà lisse ne change presque pas,
donc le même passage peut servir aux images calculées et aux images recomposées, sans battement. Le grain est gardé à part et remis."""
import sys, os, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/fini"
def pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def adoucit(im, force=1.0, s0=9., s1=20., demi=3, sig=1.2, y0=138, y1=942):
    f = im[y0:y1].astype(np.float32); g = cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.0); h, w = g.shape
    gx, gy = cv2.Scharr(g, cv2.CV_32F, 1, 0, scale=1 / 32), cv2.Scharr(g, cv2.CV_32F, 0, 1, scale=1 / 32); fl = lambda q: cv2.GaussianBlur(q, (0, 0), 3.0)
    a, b, c = fl(gx * gx), fl(gy * gy), fl(gx * gy); d = np.sqrt((a - b) ** 2 + 4 * c * c); coh = d / (a + b + 1e-3); th = .5 * np.arctan2(2 * c, a - b); tx, ty = -np.sin(th), np.cos(th)
    bord = cv2.dilate(np.sqrt(gx * gx + gy * gy), np.ones((3, 3), np.uint8)); m = pas(coh, .72, .92) * pas(bord, s0, s1)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); P = [np.exp(-k * k / (2 * sig * sig)) for k in range(-demi, demi + 1)]; S = np.zeros_like(f)
    for k, p in zip(range(-demi, demi + 1), P): S += p * (f if k == 0 else cv2.remap(f, X + k * tx, Y + k * ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    S /= sum(P); e = np.abs(cv2.cvtColor(S - f, cv2.COLOR_BGR2GRAY)); m *= pas(cv2.GaussianBlur(e, (0, 0), 1.2), 2.5, 6.0); m = cv2.GaussianBlur(m, (0, 0), .7)[..., None] * force      # seulement là où il y a vraiment des marches
    o = im.copy(); o[y0:y1] = np.clip(f * (1 - m) + S * m + .5, 0, 255).astype(np.uint8); return o, m[..., 0]
if __name__ == "__main__":
    P, I, O = sys.argv[1:4]; I = [int(x) for x in I.split(",")] if "," in I or "-" not in I else list(range(int(I.split("-")[0]), int(I.split("-")[1]) + 1)); os.makedirs(O, exist_ok=True); cv2.setNumThreads(1)
    def un(i):
        im = cv2.imread("%s/%s/fini_%04d.png" % (B, P, i)); o, m = adoucit(im); p = "%s/fini_%04d.png" % (O, i); cv2.imwrite(p + ".tmp.png", o); os.replace(p + ".tmp.png", p); return "%d:%.2f%%" % (i, 100 * (m > .1).mean())
    with ThreadPoolExecutor(2) as ex: print(" ".join(ex.map(un, I)))
