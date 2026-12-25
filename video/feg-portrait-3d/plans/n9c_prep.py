"""n9c_prep.py : le dehors, vu par la porte → lib/n9c/pays.npz (terre et mer, en lumière, avec leur découpe) et lib/n9c/ciel.npy (morceau de ciel photographié, le même que celui de n10b).
venv/bin/python plans/n9c_prep.py [image de n10b]   (par défaut epreuves/n10b/etude/f020.png : la vue du début de n10b, sans la porte ; horizon à la ligne YH)"""
import sys, os, math, numpy as np, cv2
H0 = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H0, ".."); D = os.path.join(R, "lib", "n9c"); f4 = np.float32
SRC = sys.argv[1] if len(sys.argv) > 1 else R + "/epreuves/n10b/etude/f020.png"
im = cv2.imread(SRC)[..., ::-1].astype(f4) / 255; h, w = im.shape[:2]
for a, b in ((706, 716), (720, 730), (732, 746)):                    # repères de travail de l'autre constructeur : effacés
    x = np.arange(a, b); t = ((x - a + 1) / (b - a + 1))[None, :, None]; im[162:290, a:b] = im[162:290, a - 3:a - 2] * (1 - t) + im[162:290, b + 2:b + 3] * t
lig = np.interp(np.arange(w), [0, 300, 400, 600, 740, 800, 960], [145, 147.5, 151, 157.5, 160.5, 162.5, 163.0])                  # ligne des cimes, puis horizon de la mer
y = np.arange(h)[:, None]; al = np.clip(y - lig[None] + .5, 0, 1).astype(f4); lin = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4).astype(f4)
np.savez_compressed(D + "/pays.npz", rgb=lin, al=al, YH=162.5, FX=.6667 * w); print("pays", lin.shape, "forêt", lin[200:300, 200:400].mean((0, 1)), "mer", lin[200:260, 780:900].mean((0, 1)))
# ciel : même photo et même orientation que n10b (n10b_commun.CIEL_ROT) ; repère de la salle (x, y, z) → repère de la côte (y, -x, z)
P = R + "/lib/hdri/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky_4k.hdr"; hdr = np.maximum(cv2.imread(P, cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(f4), 0); Hc, Wc = hdr.shape[:2]; ROT = math.radians(171.8)
U, V = np.meshgrid(np.linspace(-.40, .40, 1200), np.linspace(.50, -.05, 825)); n = np.sqrt(1 + U * U + V * V); dx, dy, dz = 1 / n, -U / n, V / n; c, s = math.cos(ROT), math.sin(ROT); X, Y = dx * c - dy * s, dx * s + dy * c
u = (-np.arctan2(Y, X) / (2 * math.pi) + .5) * Wc - .5; v = (.5 - np.arctan2(dz, np.hypot(X, Y)) / math.pi) * Hc - .5; e = np.concatenate([hdr[:, -4:], hdr, hdr[:, :4]], 1); C = cv2.remap(e, (u + 4).astype(f4), v.astype(f4), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); np.save(D + "/ciel.npy", np.maximum(C, 0).astype(np.float16)); print("ciel", C.shape, "moyenne", C.mean((0, 1)), "horizon", C[720:750].mean((0, 1)))
cv2.imwrite(R + "/epreuves/n9c/_v_ciel.jpg", ((C / 1.6).clip(0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1])
