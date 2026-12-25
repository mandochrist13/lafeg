"""contours.py <dossier des images sans grain> <dossier de sortie> <a-b> <grain> [seuil 18] : retire les points qui n'existent que sur une seule image le long des contours contrastés
(feuilles devant la brume, crêtes des murs) : médiane de trois images voisines remises en face par flot optique, seulement là où l'image a un contour. Le grain est ajouté après.
Les images d'entrée viennent de tools/suite.py avec GRAIN1=0 BITS=16.
SAUF=<dossier d'images EXR> : ce que couvrent ces images (les oiseaux du plan 1, trop petits et trop rapides) n'est pas filtré."""
import sys, os, time
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, cv2
import finish as F
SRC, DST, (A, B), GR = sys.argv[1], sys.argv[2], (int(x) for x in sys.argv[3].split("-")), float(sys.argv[4]); SEUIL = float(sys.argv[5]) if len(sys.argv) > 5 else 18.0; os.makedirs(DST, exist_ok=True); H0 = F.BAR; SAUF = os.environ.get("SAUF", "")
def lire(f):
    im = cv2.imread("%s/fini_%04d.png" % (SRC, f), cv2.IMREAD_UNCHANGED); return None if im is None else (im[H0:1080-H0, :, ::-1]/(65535 if im.dtype == np.uint16 else 255)).astype(np.float32)
def gris(x): return cv2.cvtColor((x*255).clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
def recale(s, r):
    D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); h, w = r.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = D.calc(cv2.GaussianBlur(gris(r), (0, 0), 2), cv2.GaussianBlur(gris(s), (0, 0), 2), None); v = cv2.GaussianBlur(v, (0, 0), 6)
    return cv2.remap(s, x+v[..., 0], y+v[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def garde(f):
    """1 là où l'on filtre, 0 sur les objets de SAUF"""
    p = "%s/%04d.exr" % (SAUF, f)
    if not SAUF or not os.path.exists(p): return 1.0
    a = cv2.resize(np.clip(F.read_exr(p)["alpha"], 0, 1), (1920, 1080-2*H0), interpolation=cv2.INTER_LINEAR); return 1-np.clip(cv2.GaussianBlur(cv2.dilate((a > .02).astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 1.2)*1.6, 0, 1)[..., None]
def une(f):
    cv2.setNumThreads(1); t = time.time(); I = lire(f); a, c = lire(f-1), lire(f+1)
    if a is not None and c is not None:
        a, c = recale(a, I), recale(c, I); T = a+I+c-np.maximum(np.maximum(a, I), c)-np.minimum(np.minimum(a, I), c); g = cv2.GaussianBlur(gris(I), (0, 0), .8); k = np.ones((3, 3), np.uint8); e = cv2.dilate(g, k).astype(np.float32)-cv2.erode(g, k)
        m = np.clip((cv2.GaussianBlur(cv2.dilate(e, np.ones((7, 7), np.uint8)), (0, 0), 2)-SEUIL)/SEUIL, 0, 1)[..., None]*garde(f); I = I*(1-m)+T*m
    F.save_png("%s/fini_%04d.png" % (DST, f), F.frame_1080(I, f, GR)); return "CONTOURS %d %.1f s" % (f, time.time()-t)
if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 2))) as ex:
        for m in ex.map(une, range(A, B+1)): print(m, flush=True)
    print("CONTOURS TERMINES", flush=True)
