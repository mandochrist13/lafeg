import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *; import bf_commun as K; from bf_etoile import *; from bf_reflets import *
GRAIN = .010; rng = np.random.default_rng(4); FO = float(os.environ.get("FORCE", "1")); P = []
for k in range(46): x, z = rng.uniform(-330, 330), rng.uniform(4, 12); P.append((x, 398, z))
P = np.array(P); I = np.tile(2500 * K.CHAUD / (4 * np.pi), (46, 1))
def fini(E, cam, f, d):
    im = E["rgb"].copy(); H, W = im.shape[:2]; x, y, z = bord(cam, (40, 326, 36), H, W); t = K.temps("a05", f); D = distance(E, cam); eau = masque_eau(E); t0 = time.time(); e = Eau(cam, H, W, t, eau, force=FO); t1 = time.time(); r = e.lampes(P, I, gros=.35); t2 = time.time(); r += e.lampes([(40, 326, 36)], [60000 * K.BLANC / (4 * np.pi)], gros=.8); print("eau %.2f s, 46 reflets %.2f s" % (t1 - t0, t2 - t1), r.max())
    im += r + points(cam, H, W, P, I, D, .35) + faisceaux(cam, H, W, (40, 326, 36), K.angle(t) + .3, D, force=.5) + etoile(H, W, x, y, 90 * W / 1600, 1.0); im = bloom(im, .12, (2, 6, 20, 70), 40); return to_display(vignette(im, .2), "AgX - Medium High Contrast", .3)
