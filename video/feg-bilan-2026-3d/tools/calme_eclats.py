"""calme_eclats.py <plan> <a-b> <image de départ> "x,y,l,h[,a-b]" … [--sortie dossier] : calme de minuscules reflets de métal qui s'allument et s'éteignent d'une image à l'autre (5 à 15 pixels, trop peu d'échantillons).
Chaque petite fenêtre suit l'objet (recalage au dixième de pixel sur ce qui l'entoure), puis reçoit la moyenne pondérée 1-2-3-2-1 de cinq images recalées, sous un masque ovale doux. Lit fini/<plan>/, garde l'original dans fini/<plan>_avant_eclats/.
À lancer une seule fois (relit toujours les originaux mis de côté)."""
import sys, os, shutil, numpy as np, cv2
cv2.setNumThreads(1); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); a = [x for x in sys.argv[1:]]; S = None
if "--sortie" in a: i = a.index("--sortie"); S = a[i + 1]; del a[i:i + 2]
P = a[0]; A, Z = map(int, a[1].split("-")); I0 = int(a[2]); O = "%s/fini/%s" % (R, P); V = O + "_avant_eclats"; os.makedirs(V, exist_ok=True); S = S or O; os.makedirs(S, exist_ok=True); n = "fini_%04d.png"
def lit(i):
    q = "%s/%s" % (V, n % i); return cv2.imread(q if os.path.exists(q) else "%s/%s" % (O, n % i))
IM = {i: lit(i) for i in range(A - 2, Z + 3) if os.path.exists("%s/%s" % (O, n % i))}; L = {i: cv2.GaussianBlur(cv2.cvtColor(np.minimum(q, 150), cv2.COLOR_BGR2GRAY), (0, 0), 1.).astype(np.float32) for i, q in IM.items()}      # écrêté : le reflet ne guide pas le recalage
M = 26; OUT = {i: q.astype(np.float32) for i, q in IM.items()}; touche = set()
def suit(i, j, x, y, w, h):
    """position dans l'image j de la fenêtre centrée en (x, y) dans l'image i"""
    x0, y0 = int(round(x - w / 2 - M / 2)), int(round(y - h / 2 - M / 2)); W, H = int(w + M), int(h + M); T = L[i][y0:y0 + H, x0:x0 + W]; r = 14; Z_ = L[j][y0 - r:y0 + H + r, x0 - r:x0 + W + r]; c = cv2.matchTemplate(Z_, T, cv2.TM_CCOEFF_NORMED); _, v, _, (cx, cy) = cv2.minMaxLoc(c)
    f = lambda m, k, l: 0. if not 0 < k < l - 1 else float((m[0] - m[2]) / (2 * (m[0] - 2 * m[1] + m[2]) - 1e-9)); dx = f(c[cy, cx - 1:cx + 2], cx, c.shape[1]) if 0 < cx < c.shape[1] - 1 else 0.; dy = f(c[cy - 1:cy + 2, cx], cy, c.shape[0]) if 0 < cy < c.shape[0] - 1 else 0.
    return x + cx - r + dx, y + cy - r + dy, v
for spec in a[3:]:
    q = spec.split(","); x, y, w, h = map(float, q[:4]); da, dz = map(int, q[4].split("-")) if len(q) > 4 else (A, Z); pos = {I0: (x, y)}; pire = 1.
    for i in range(I0 + 1, max(IM) + 1): X = suit(i - 1, i, *pos[i - 1], w, h); pos[i] = X[:2]; pire = min(pire, X[2])
    for i in range(I0 - 1, min(IM) - 1, -1): X = suit(i + 1, i, *pos[i + 1], w, h); pos[i] = X[:2]; pire = min(pire, X[2])
    av, ap = [], []
    for i in range(da, dz + 1):
        px, py = pos[i]; x0, y0 = int(px - w), int(py - h); W, H = int(2 * w), int(2 * h); yy, xx = np.mgrid[y0:y0 + H, x0:x0 + W].astype(np.float32); acc = 0; s = 0.
        for d, g in ((-2, 1), (-1, 2), (0, 3), (1, 2), (2, 1)):
            j = i + d
            if j not in IM: continue
            acc = acc + g * cv2.remap(IM[j].astype(np.float32), xx + (pos[j][0] - px), yy + (pos[j][1] - py), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); s += g
        m = np.clip(1.6 - 1.6 * np.sqrt(((xx - px) / (w / 2)) ** 2 + ((yy - py) / (h / 2)) ** 2) * .9, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; z = OUT[i][y0:y0 + H, x0:x0 + W]; av.append(float(z[m[..., 0] > .5].max())); z[:] = z * (1 - m) + acc / s * m; ap.append(float(z[m[..., 0] > .5].max())); touche.add(i)
    print("fenêtre %s : recalage au pire %.3f ; éclat le plus fort par image avant %s, après %s" % (spec, pire, [round(v) for v in av], [round(v) for v in ap]))
for i in sorted(touche):
    q = "%s/%s" % (V, n % i)
    if S == O and not os.path.exists(q): shutil.copy2("%s/%s" % (O, n % i), q)
    t = "%s/%s" % (S, n % i); cv2.imwrite(t + ".e.png", np.clip(OUT[i] + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace(t + ".e.png", t)
print("images retouchées :", len(touche))
