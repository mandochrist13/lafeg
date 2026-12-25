"""retouche_n5b.py <dossier> <sortie> [a-b] — seconde série de retouches de n5, après tools/retouche_n5.py, une seule fois.
  aigrettes : elles surgissaient à pleine force à l'image 60 ; elles arrivent en fondu (60 à 72)
  arbre     : au bord de l'île de gauche, une couronne isolée ne tenait à la forêt que par des traits d'un pixel et ressemblait à un animal ; le vide dessous se remplit de feuillage
  sable     : le banc de sable de gauche garde sa forme mais perd son contour brun : le sable mouillé se fond dans l'eau"""
import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2; from concurrent.futures import ProcessPoolExecutor
import retouche_n5 as R; from retouche_n5 import K, W, H, Y0, lis, g_, f4, proj, garde, cam_rays
from scipy.optimize import least_squares
cv2.setNumThreads(1)
VU = {52: (518.5, 629.5), 65: (523.5, 558.), 80: (524.7, 506.5), 98: (523.7, 502.3), 110: (518.2, 504.), 122: (514.7, 504.6)}      # centre de la couronne, images entières 1920x1080
def point():
    ra, o = cam_rays(K.cam(98), H, W); v = ra[int(VU[98][1]) - Y0, int(VU[98][0])]; p0 = o + v * (K.EAU + 30 - o[2]) / v[2]
    f = lambda p: np.concatenate([proj(p, k)[0] - (a, b - Y0) for k, (a, b) in VU.items()]); s = least_squares(f, p0, x_scale=np.maximum(np.abs(p0) * .01, 5)); return s.x, f(s.x).reshape(-1, 2)
def centre(f): P, r = garde("arbre", point); ks = list(VU); x, y = proj(P, f)[0]; return x - np.interp(f, ks, r[:, 0]), y - np.interp(f, ks, r[:, 1])
FEUIL = np.array([(-9.5, 0), (-4, -2), (4, -2), (10.5, 1), (12.5, 4.2), (6, 7.5), (-2, 10), (-8, 11.5), (-11.5, 11.5), (-10.8, 5)], f4)
def arbre(I, f):
    x, y = centre(f); S = 8; x0, y0 = int(x) - 24, int(y) - 20; h, w = 44, 50; m = np.zeros((h * S, w * S), np.uint8); bord = FEUIL + np.random.default_rng(3).normal(0, .5, FEUIL.shape); cv2.fillPoly(m, [np.round((bord + [x - x0, y - y0]) * S * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
    m = g_(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(f4) / 255, .55)[..., None]; Z = I[y0:y0 + h, x0:x0 + w]; mx, my = np.meshgrid(np.arange(w) + x0 + 3.0, np.arange(h) + y0 + 14.0); T = cv2.remap(I, mx.astype(f4), my.astype(f4), cv2.INTER_LINEAR); O = I.copy(); O[y0:y0 + h, x0:x0 + w] = Z * (1 - m) + np.minimum(T, 74) * m; return O
def aigrettes(I, f):
    if not 60 <= f <= 71: return I
    t = (f - 60) / 12; x0, y0, x1, y1 = [int(round(a + (b - a) * t)) for a, b in zip((500, 672, 605, 720), (505, 635, 630, 700))]; y0 -= Y0; y1 -= Y0; z = np.clip(I[y0:y1, x0:x1], 0, 255).astype(np.uint8); g = cv2.cvtColor(z, cv2.COLOR_BGR2GRAY); m = cv2.dilate((g > 140).astype(np.uint8), np.ones((5, 5), np.uint8)); sans = cv2.inpaint(z, m, 3, cv2.INPAINT_TELEA).astype(f4)
    s = np.random.default_rng(f).normal(0, 1.6, sans.shape[:2]).astype(f4)[..., None]; sans = sans + s * m[..., None]; t = (f - 59) / 13; t = t * t * (3 - 2 * t); k = cv2.GaussianBlur(m.astype(f4), (0, 0), .8)[..., None]; O = I.copy(); O[y0:y1, x0:x1] = I[y0:y1, x0:x1] * (1 - k * (1 - t)) + sans * k * (1 - t); return O
def sable(I, f):
    ra, o = cam_rays(K.cam(f), H, W); t = (K.EAU - o[2]) / np.minimum(ra[..., 2], -1e-3); t = np.where(ra[..., 2] < -.02, t, 1e6); X, Y = o[0] + ra[..., 0] * t, o[1] + ra[..., 1] * t; D, X0, Y1, p = garde("rive", R.rive); d = cv2.remap(D, ((X - X0) / p - .5).astype(f4), ((Y1 - Y) / p - .5).astype(f4), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=-999) - 6
    d[:, 1180:] = -999; m = (d > -60) & (d < 60)
    if m.sum() < 50: return I
    ys, xs = np.nonzero(m); v0, v1, u0, u1 = max(0, ys.min() - 40), min(H, ys.max() + 40), max(0, xs.min() - 40), min(W, xs.max() + 40); J, d = I[v0:v1, u0:u1], d[v0:v1, u0:u1]; N = garde("bruit", R.bruit); n = cv2.remap(N, ((X[v0:v1, u0:u1] * .35) % 255).astype(f4), ((Y[v0:v1, u0:u1] * .35) % 255).astype(f4), cv2.INTER_LINEAR); lu = J.mean(-1); clair = lis(g_(lu, 1.5), 84, 104)
    def moy(w, s): w = w.astype(f4)[..., None]; q = g_(np.concatenate([J * w, w], -1), s); return q[..., :3] / np.maximum(q[..., 3:], 1e-3), np.minimum(q[..., 3] * 8, 1)
    (A, wa), (E, we) = moy((d > 22) & (d < 400) & (clair > .5), 8), moy((d < -15) & (d > -50) & (clair > .5), 8); s = lis(d + 16 * (n - .5), -16, 20)[..., None]; hf = J - g_(J, 2.6); neuf = E + (A - E) * s + hf / (1 + np.abs(hf).max(-1, keepdims=True) / 3.5)      # le détail fin est bridé : le trait brun y restait
    q = lis(d, -20, -12) * (1 - lis(d, 20, 30)) * wa * we * clair * R.arbres(f)[v0:v1, u0:u1] * .92; O = I.copy(); O[v0:v1, u0:u1] = J + (neuf - J) * np.clip(q, 0, 1)[..., None]; return O
def une(a):
    e, s, f = a; im = cv2.imread("%s/fini_%04d.png" % (e, f)); I = im[Y0:Y0 + H].astype(f4)
    if f >= 42: I = sable(I, f)
    if f >= 44: I = arbre(I, f)
    I = aigrettes(I, f); im[Y0:Y0 + H] = np.clip(np.round(I), 0, 255).astype(np.uint8); cv2.imwrite("%s/fini_%04d.png" % (s, f), im); return f
if __name__ == "__main__":
    e, s = sys.argv[1:3]; assert os.path.realpath(e) != os.path.realpath(s); os.makedirs(s, exist_ok=True); L = []
    for q in (sys.argv[3] if len(sys.argv) > 3 else "42-%d" % K.LAST).split(","): a, _, b = q.partition("-"); L += range(int(a), int(b or a) + 1)
    print("écart du suivi de l'arbre", point()[1].round(1).tolist())
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 1))) as X: print(len(list(X.map(une, [(e, s, f) for f in L]))), "images")
