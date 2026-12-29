"""filets.py <plan ou dossier> [a-b] — cherche un filet d'un ou deux pixels au ras de l'image (haut, bas, gauche, droite).
Un filet : la ligne du bord (ou les deux premières) diffère de plus de 24 niveaux de la suivante alors que la suivante ressemble à celle d'après. Une arête réelle qui sort du cadre s'étale sur plusieurs lignes et ne compte pas.
Alerte quand la part de pixels en cause dépasse de 4 points la médiane des 8 images voisines, ou 25 % sur l'image seule. Et bandes noires : doivent être à zéro."""
import sys, os, glob; import numpy as np, cv2; from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Y0, Y1 = 138, 942; cv2.setNumThreads(1); NOMS = ("haut", "bas", "gauche", "droite")
def une(p):
    im = cv2.imread(p).astype(np.int16); I = im[Y0:Y1]; R = []
    for L in (I[:6], I[::-1][:6], I[:, :6].transpose(1, 0, 2), I[:, ::-1][:, :6].transpose(1, 0, 2)):
        d = lambda i, j: np.abs(L[i] - L[j]).max(-1); un = (d(0, 1) > 24) & (d(1, 2) < 12) & (d(1, 3) < 16); deux = (d(1, 2) > 24) & (d(0, 2) > 24) & (d(2, 3) < 12) & (d(2, 4) < 16); R.append(100 * float((un | deux).mean()))
    return R + [int(im[:Y0].max()), int(im[Y1:].max())]
def controle(d, a=None, b=None):
    P = sorted(glob.glob(d + "/fini_*.png")); P = [p for p in P if a is None or a <= int(p[-8:-4]) <= b]; N = [int(p[-8:-4]) for p in P]
    with ThreadPoolExecutor(2) as X: T = np.array(list(X.map(une, P)))
    al = []
    for i in range(len(P)):
        v = [j for j in range(max(0, i - 4), min(len(P), i + 5)) if j != i]
        for c, n in enumerate(NOMS):
            m = float(np.median(T[v, c])) if v else 0.
            if T[i, c] > m + 4 or T[i, c] > 25: al.append("image %d, bord %s : %.1f %% (voisines %.1f %%)" % (N[i], n, T[i, c], m))
    return len(P), al, [N[i] for i in range(len(P)) if T[i, 4] or T[i, 5]]
if __name__ == "__main__":
    d = sys.argv[1]; d = d if os.path.isdir(d) else B + "/fini/" + d; a, _, b = (sys.argv[2] if len(sys.argv) > 2 else "").partition("-"); n, al, noir = controle(d, int(a) if a else None, int(b or a) if a else None)
    print("%s : %d images, %d alerte(s) au bord, bandes noires %s" % (os.path.basename(d), n, len(al), "à zéro" if not noir else "NON NULLES " + str(noir[:10]))); [print("  " + x) for x in al[:40]]
