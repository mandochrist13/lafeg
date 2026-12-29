"""dents.py <plan> <images,…> [dossier] : part des contours francs en escalier, image par image (écart moyen le long du contour, sur les pixels de contour). Une image calculée est basse ; une recomposée peut monter."""
import sys, cv2, numpy as np; sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/feg26/scripts"); from adoucit import pas, B
def dents(im, y0=138, y1=942):
    f = cv2.cvtColor(im[y0:y1], cv2.COLOR_BGR2GRAY).astype(np.float32); g = cv2.GaussianBlur(f, (0, 0), 1.0); h, w = g.shape
    gx, gy = cv2.Scharr(g, cv2.CV_32F, 1, 0, scale=1 / 32), cv2.Scharr(g, cv2.CV_32F, 0, 1, scale=1 / 32); fl = lambda q: cv2.GaussianBlur(q, (0, 0), 3.0)
    a, b, c = fl(gx * gx), fl(gy * gy), fl(gx * gy); d = np.sqrt((a - b) ** 2 + 4 * c * c); coh = d / (a + b + 1e-3); th = .5 * np.arctan2(2 * c, a - b); tx, ty = -np.sin(th), np.cos(th)
    m = pas(coh, .72, .92) * pas(cv2.dilate(np.sqrt(gx * gx + gy * gy), np.ones((3, 3), np.uint8)), 9., 20.); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    q = cv2.GaussianBlur(f, (0, 0), .5); s = [cv2.remap(q, X + k * tx, Y + k * ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k in (-1.5, 1.5)]; e = np.abs(2 * q - s[0] - s[1]) / 2; return float((e * m).sum() / max(m.sum(), 1)), float(m.mean() * 100)
if __name__ == "__main__":
    P, I = sys.argv[1:3]; D = sys.argv[3] if len(sys.argv) > 3 else "%s/%s" % (B, P); cv2.setNumThreads(1); I = [int(x) for x in I.split(",")] if "," in I or "-" not in I else range(int(I.split("-")[0]), int(I.split("-")[1]) + 1)
    print(P, " ".join("%d:%.2f" % (i, dents(cv2.imread("%s/fini_%04d.png" % (D, i)))[0]) for i in I))
