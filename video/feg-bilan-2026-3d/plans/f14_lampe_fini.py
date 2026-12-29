"""finition de f14_lampe : air chaud autour de l'ampoule tant qu'elle vit, puis le rayon de lune et sa poussière ; l'œil s'habitue au noir (exposition qui monte)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f02_fini_commun import *
import f14_commun as K
GRAIN = .013; X = lambda k, d: float(os.environ.get(k, d)); MEN = (-.784, .019)
def lune(p):                                                             # le grain est-il dans le rayon de lune ?
    d = np.asarray(K.LUNE) / np.linalg.norm(K.LUNE); k = (p[0] - K.FEN[0]) / d[0]; q = p - d * k; return float(k > 0 and K.FEN[1] < q[1] < K.FEN[2] and K.FEN[3] < q[2] < K.FEN[4] and abs(q[1] - (K.FEN[1] + K.FEN[2]) / 2) > .03)
def fil(E, cam, P, bas, plafond=3.02, r=.0028, force=(.90, .85, .62), flou=.3):
    """le fil de l'ampoule, de la douille (P.z + bas) au plafond : celui du décor commun est mille fois trop petit, on le dessine ici, avant l'air et le halo. Il assombrit ce qui est derrière lui, à la largeur exacte que voit la caméra (r en mètres, flou de mise au point en pixels pour 1600) ; un objet plus proche que lui le cache. Force par couleur : mesurée sur le fil calculé en 3D de f02_nuit"""
    im = E["rgb"]; h, w = im.shape[:2]; C = np.asarray(cam["matrix"], float); M = np.linalg.inv(C); k = cam["fx"] * w
    def pr(z): v = M @ np.array([P[0], P[1], z, 1.]); return np.array([v[0] / -v[2] * k + .5 * w, .5 * h - v[1] / -v[2] * k, k / -v[2]])
    a, b = pr(P[2] + bas), pr(plafond); y, x = np.mgrid[0:h, 0:w].astype(np.float32) + .5; t = np.clip((y - a[1]) / (b[1] - a[1]), 0, 1); e = .5 + flou * w / 3200.; R = r * (a[2] + (b[2] - a[2]) * t); m = np.clip((R + e - np.abs(x - (a[0] + (b[0] - a[0]) * t))) / (2 * e), 0, 1) * np.clip(a[1] - y + .5, 0, 1)
    z = -(E["pos"] - C[:3, 3]) @ C[:3, 2]; m = m * ((E["alpha"] < .5) | (z > k / (a[2] + (b[2] - a[2]) * t) - .03)); return (im * (1 - m[..., None] * np.asarray(force))).astype(np.float32)
def fini(E, cam, f, d):
    E = dict(E, rgb=fil(E, cam, K.AMP, .116))
    k = K.vie(f); nuit = 1 - k; x = max(0., min(1., (f - K.TC - 2) / 26.)); x = x * x * (3 - 2 * x); A = air(E, cam, 9.); L = [(K.AMP, (1., .56 * k ** .5, .22 * k), k)]; im = boule(E["rgb"].copy(), cam, np.asarray(K.AMP) - (0, 0, .004), X("BOULE", 38) * k * (1 + .012 * math.sin(f * 1.9) * math.sin(f * .37)) * np.array([a + (b - a) * (1 - k) ** .7 for a, b in zip((1., .66, .34), (1., .16, .02))])); B = ((-2.6, -1.9, .6), (.4, 1.6, 2.5)); net = (-.8, 0, 1.6)
    if k > .004: im = im + halo(E, cam, f, L, .5, .9, (.002, .001, .003), r0=.05, A=A) * X("HALO", .010) + poussieres(E, cam, f, L, B, 420, net, 2.0, .0006, X("POUS", .8), derive=(.0009, .0003, -.0006), tourb=.05, rmax=.02, A=A)
    bleu = (.30, .52, 1.); voit = .30 + .70 * x; im = im + faisceau(E, cam, f, K.LUNE, K.FEN, bleu, X("RAYON", .020) * voit, homme=(MEN[0], MEN[1], .20), A=A) + poussieres(E, cam, f, [((-9, 1.1, 3.6), bleu, 62.)], B, 1500, net, 2.0, .0007, X("POUSB", .5) * voit, graine=11, derive=(.0006, .0002, -.0004), tourb=.05, rmax=.02, A=A, eclaire=lune)
    im = im * np.array([1.0, 1.0, .96 + .04 * x], np.float32); return to_display(vignette(bloom(im, .10, (3, 9, 28, 80), 30), .30), os.environ.get("LOOK", "AgX - High Contrast"), X("EXPO", 1.0) * (1 + X("OEIL", 1.1) * x))
