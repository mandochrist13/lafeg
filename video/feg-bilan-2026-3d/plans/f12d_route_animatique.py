"""f12d_route_animatique.py : le plan en fil de fer, en deux secondes : cadre, minutage, ce que le camion cache.
venv/bin/python plans/f12d_route_animatique.py [images] → out/f12d_animatique.jpg (planche) ; avec « film » : out/f12d_animatique.mp4"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f12d_route_commun import *
import cv2
W, H = 640, 268
def proj(P, f):
    c, v = (np.array(q) for q in cadre(f)); a = v - c; a /= np.linalg.norm(a); d = np.cross(a, (0, 0, 1.)); d /= np.linalg.norm(d); h = np.cross(d, a); q = np.asarray(P, float) - c; z = q @ a; k = OBJECTIF / 36 * W / np.maximum(z, 1e-3); return np.stack([W / 2 + q @ d * k, H / 2 - q @ h * k], -1), z
def boite(x0, x1, y0, y1, z0, z1): return [[(x, y, z) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] for z in (z0, z1)] + [[(x0, y0, z0), (x0, y0, z1), (x1, y0, z1), (x1, y0, z0)]]
def image(f, txt=True):
    im = np.full((H, W, 3), 40, np.uint8); X = chemin(f)
    def poly(P, c, ferme=True, plein=None, e=1):
        q, z = proj(P, f)
        if z.min() < .02: return
        q = np.round(q * 8).astype(np.int32)
        if plein: cv2.fillPoly(im, [q], plein, cv2.LINE_AA, 3)
        cv2.polylines(im, [q], ferme, c, e, cv2.LINE_AA, 3)
    poly([(-.8, 1.1, 0), (1.3, 1.1, 0), (1.3, -.3, 0), (-.8, -.3, 0)], (60, 80, 110), True, (45, 62, 90)); poly([(FX0, FY0, 0), (FX1, FY0, 0), (FX1, FY1, 0), (FX0, FY1, 0)], (255, 255, 255), True, (190, 205, 215)); x = np.linspace(FX0, .85, 160)
    for s in (-1, 1): poly(np.stack([x, yc(x) + s * TRAIT, 0 * x], 1), (30, 30, 40), False, None, 2)
    l = CAP * 6.15; poly([(XT, YT - .004, 0), (XT + l, YT - .004, 0), (XT + l, YT + CAP, 0), (XT, YT + CAP, 0)], (40, 40, 160), True, (150, 150, 190)); poly([(XT, YT - .015, 0), (XT + l, YT - .015, 0)], (40, 40, 160), False)
    for (l, h, z, e), x0, d in ((MOUILA, X_MOUILA, 0), (LIBREVILLE, X_LIBRE, 0)): y = float(yc(x0)) + e; poly([(x0, y, 0), (x0, y, z + h / 2 + .012)], (80, 120, 160), False, None, 2); poly([(x0 - l / 2, y, z - h / 2), (x0 + l / 2, y, z - h / 2), (x0 + l / 2, y, z + h / 2), (x0 - l / 2, y, z + h / 2)], (120, 200, 255), True, (90, 160, 210))
    y = float(yc(X))
    for b, c in (((X - .099, X - .005, y - .026, y + .026, .036, .062), (70, 110, 170)), ((X - .003, X + .040, y - .026, y + .026, .034, .080), (60, 100, 190)), ((X + .040, X + .084, y - .024, y + .024, .032, .054), (60, 100, 190))):
        for p in boite(*b): poly(p, (20, 40, 80), True, c)
    t = np.linspace(0, 2 * np.pi, 24)
    for a in (AR, AV): poly(np.stack([X + a + .014 * np.cos(t), 0 * t + y - .032, .014 + .014 * np.sin(t)], 1), (10, 20, 40), True, (30, 40, 60))
    q, z = proj([SOLEIL], f); cv2.circle(im, tuple(int(v) for v in q[0]), 10, (200, 230, 255), -1); cv2.line(im, (0, int(H * .8)), (W, int(H * .8)), (90, 90, 200), 1)
    if txt: cv2.putText(im, "%d  %.2f s" % (f, f / 24), (6, H - 8), 0, .45, (255, 255, 255), 1, cv2.LINE_AA)
    return im
if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if q != "film"]; L = [int(v) for v in a[0].split(",")] if a else [1, 16, 32, 46, 56, 62, 70, 80, 90, 98, 104, 112, 122, 134, 149, 168]; I = [image(f) for f in L]; I += [np.zeros_like(I[0])] * (-len(I) % 3); d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
    cv2.imwrite(d + "/f12d_animatique.jpg", np.vstack([np.hstack(I[i:i + 3]) for i in range(0, len(I), 3)]))
    if "film" in sys.argv:
        v = cv2.VideoWriter(d + "/f12d_animatique.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 24, (W, H)); [v.write(image(f)) for f in range(1, DERNIERE + 1)]; v.release()
