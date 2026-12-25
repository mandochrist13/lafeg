"""retouche_p3.py <dossier de sortie> : images 1 à 9 de p3. Un relief très léger de la chaîne et de l'anneau effacés restait sur le pilier de gauche (visible seulement agrandi).
La pierre de ces endroits est remplacée par celle de la dernière image de p2, sans grain, recalée, à la même netteté, avec le grain pris juste à côté."""
import sys, os
import numpy as np, cv2
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"; cv2.setNumThreads(2); C = np.ascontiguousarray
bl = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); R_ = lambda p: cv2.imread(B + p).astype(np.float32); g = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
ref = R_("out/chaine_travail/sg/fini_0090.png"); rg = g(ref); x0, x1, y0, y1 = 300, 560, 142, 790; os.makedirs(sys.argv[1], exist_ok=True)
for i in range(1, 10):
    I = cv2.imread(B + "fini/p3/fini_%04d.png" % i); N = I.astype(np.float32); V = R_("fini/p3_avec_chaine/fini_%04d.png" % i); T = C(bl(g(N), 1)[y0:y1, x0:x1]); S = C(bl(rg, 1)[y0 - 4:y1 + 20, x0 - 20:x1 + 20])
    _, _, _, (px, py) = cv2.minMaxLoc(cv2.matchTemplate(S, T, cv2.TM_CCOEFF_NORMED)); M = np.array([[1, 0, x0 - 20 + px], [0, 1, y0 - 4 + py]], np.float32); _, M = cv2.findTransformECC(T, C(bl(rg, 1)), M, cv2.MOTION_AFFINE, (3, 60, 1e-5), None, 1)
    R = cv2.warpAffine(ref, M, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP); n, v = C(N[y0:y1, x0:x1]), C(V[y0:y1, x0:x1]); d = np.abs(bl(g(v - n), 1.))
    core = (d > 3).astype(np.uint8); core[:, :430 - x0] = 0; an = np.zeros_like(core); an[610 - y0:700 - y0, 340 - x0:422 - x0] = 1; core |= (d > 2).astype(np.uint8) & an                          # chaîne et crochet, puis anneau de gauche
    out = cv2.dilate(core, np.ones((17, 17))) == 0; best = min((float(((bl(n, .6) - bl(bl(R, s) if s else R, .6) - bl(n - R, 14))[out] ** 2).mean()), s) for s in (0, .4, .6, .8, 1.0, 1.2, 1.5))[1]; Q = bl(R, best) if best else R
    m = np.clip(bl(cv2.dilate(core, np.ones((13, 13))).astype(np.float32), 2.5), 0, 1)[..., None]; gr = (n - Q) - bl(n - Q, 1.2); a = np.roll(gr, 37, 0); gr = np.where(np.roll(out, 37, 0)[..., None], a, np.roll(gr, 70, 1)); P = (1 - m) * n + m * (Q + bl(n - Q, 14) + gr)
    z = cv2.dilate(core, np.ones((5, 5))) > 0; w = np.roll(z, -60, 1); f = lambda a, q: float(np.percentile(np.abs(bl(g(a - Q), 1.) - bl(g(a - Q), 14))[q], 99)); za, zc = z & (an > 0), z & (an == 0)
    print("p3 %d : flou %.1f | relief chaîne %.1f → %.1f, anneau %.1f → %.1f (pierre voisine %.1f)" % (i, best, f(n, zc), f(P, zc), f(n, za) if za.any() else 0, f(P, za) if za.any() else 0, f(n, w)))
    I[y0:y1, x0:x1] = np.clip(np.round(P), 0, 255).astype(np.uint8); cv2.imwrite("%s/fini_%04d.png" % (sys.argv[1], i), I, [cv2.IMWRITE_PNG_COMPRESSION, 4])
