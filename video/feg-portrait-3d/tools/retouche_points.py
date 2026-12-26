"""retouche_points.py <entrée> <sortie> <a-b> [seuil 7] [--fin a-b] [--carte dossier] : retire les points isolés le long des contours flous (images finies, sans calcul 3D).
Le débruitage entre images voisines se trompe de surface dans le flou d'un contour : il y laisse des points clairs ou sombres qui changent à chaque image.
Un point est retenu s'il s'écarte de la médiane de son voisinage de plus de <seuil> niveaux, là où l'image est floue (contour large, sans détail fin) et où d'autres points l'entourent.
Il prend la valeur de cette médiane, avec le grain mesuré juste à côté.
--fin a-b : la retouche s'efface de l'image a à l'image b (là où les lettres deviennent nettes, elle mangerait leur liseré de lumière)."""
import cv2, numpy as np, sys, os
cv2.setNumThreads(1); f4 = np.float32; BAR = 138
def nettete(g):
    """largeur du contour : rapport entre la pente fine et la pente large ; 0 dans le flou, 1 sur un bord net"""
    a = cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), 1.6), cv2.CV_32F)), (0, 0), 5); b = cv2.GaussianBlur(np.hypot(cv2.Sobel(cv2.GaussianBlur(g, (0, 0), 3.5), cv2.CV_32F, 1, 0), cv2.Sobel(cv2.GaussianBlur(g, (0, 0), 3.5), cv2.CV_32F, 0, 1)), (0, 0), 5); return a, b
def points(im, seuil):
    """masque des points (0 à 1) et image médiane"""
    g = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY); m5 = cv2.medianBlur(g, 7).astype(f4); d = g.astype(f4)-m5; q = np.abs(d) > seuil; p = np.zeros(g.shape, f4); garde = np.zeros(g.shape, np.uint8)
    for signe in (1, -1):                                                  # clairs et sombres à part : un point est petit ; un trait continu (reflet fin, liseré) est protégé avec son pourtour
        c = (q & (d*signe > 0)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(c, connectivity=8); long_ = np.maximum(st[:, 2], st[:, 3]); pt = (st[:, 4] <= 24) & (long_ <= 9); tr = long_ >= 14; pt[0] = tr[0] = False; p += pt[lab]; garde |= tr[lab].astype(np.uint8)
    p = p*(1-cv2.dilate(garde, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))))
    dens = cv2.boxFilter(p, -1, (25, 25)); _, pente = nettete(m5); tex = cv2.boxFilter(np.abs(m5-cv2.GaussianBlur(m5, (0, 0), 3)), -1, (25, 25))
    zone = np.clip((dens-.012)/.012, 0, 1)*np.clip((pente-1.5)/2.0, 0, 1)*(tex < 6.0); return p*zone, zone
def une(im, f, seuil=7, force=1.0):
    u = im[BAR:1080-BAR]; p, zone = points(u, seuil); p = p*force; m = cv2.dilate(p, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))); m = cv2.GaussianBlur(m, (0, 0), .9)[..., None]
    med = np.dstack([cv2.medianBlur(u[..., c], 7) for c in range(3)]).astype(f4); med = cv2.GaussianBlur(med, (0, 0), 1.0); k = zone < .05; bruit = u.astype(f4)-cv2.GaussianBlur(u.astype(f4), (0, 0), 1.2); s = float(np.median(np.abs(bruit[k]))*1.4826) if k.any() else 1.4
    n = cv2.GaussianBlur(np.random.default_rng(7919*f+41).normal(size=u.shape[:2]).astype(f4), (0, 0), .6); n = n/n.std()*s; out = im.copy(); out[BAR:1080-BAR] = np.clip(u*(1-m)+(med+n[..., None])*m+.5, 0, 255).astype(np.uint8); return out, int((p > .3).sum()), zone
if __name__ == "__main__":
    A, S, r = sys.argv[1:4]; a, b = (int(x) for x in r.split("-")); seuil = float(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4][0] != "-" else 7.0; os.makedirs(S, exist_ok=True); carte = sys.argv[sys.argv.index("--carte")+1] if "--carte" in sys.argv else None
    fa, fb = (int(x) for x in sys.argv[sys.argv.index("--fin")+1].split("-")) if "--fin" in sys.argv else (b+1, b+2)
    for f in range(a, b+1):
        im = cv2.imread("%s/fini_%04d.png" % (A, f)); o, n, z = une(im, f, seuil, float(np.clip((fb-f)/(fb-fa), 0, 1))); cv2.imwrite("%s/fini_%04d.png" % (S, f), o, [cv2.IMWRITE_PNG_COMPRESSION, 3]); print("%d:%d" % (f, n), end=" ", flush=True)
        if carte: os.makedirs(carte, exist_ok=True); cv2.imwrite("%s/carte_%04d.jpg" % (carte, f), cv2.resize((z*255).astype(np.uint8), (960, 402)))
    print()
