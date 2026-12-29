"""lisse_contours.py <plan> <a-b | f,f,…> [--part k/n] [--sortie dossier] [--longueur 4] : lisse les contours crénelés des images SAUTÉES (recomposées à partir de deux images calculées, donc sans anticrénelage).
Le contour vient de l'image calculée la plus proche (saut de profondeur, côté du premier plan), déplacé dans la caméra de l'image à lisser ; l'image finie est ensuite moyennée le long du contour, jamais en travers.
Les images calculées ne sont pas touchées. À lancer une seule fois par image (ou refaire d'abord la finition : suivi.py --refait)."""
import sys, os, json, argparse, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); R = os.path.join(H, "..")
A = argparse.ArgumentParser(); A.add_argument("plan"); A.add_argument("images"); A.add_argument("--part", default="0/1"); A.add_argument("--sortie"); A.add_argument("--longueur", type=int, default=4); A.add_argument("--dilate", type=int, default=5); A = A.parse_args()
import numpy as np, cv2, glob
from finish import load_cam, cam_rays
from reproj import project, grid
cv2.setNumThreads(1); D = "%s/final/%s" % (R, A.plan); C = D + "_c"; O = "%s/fini/%s" % (R, A.plan); S = A.sortie or O; k, n = map(int, A.part.split("/")); os.makedirs(S, exist_ok=True)
CLE = sorted(int(os.path.basename(p)[:4]) for p in glob.glob(C + "/[0-9]*.npz")); I = [int(x) for x in A.images.split(",")] if "," in A.images or "-" not in A.images else list(range(int(A.images.split("-")[0]), int(A.images.split("-")[1]) + 1)); I = [f for f in I if f not in CLE][k::n]; _b = {}
def bord(u):
    """points du contour (côté premier plan) de l'image calculée u, en 3D"""
    if u not in _b:
        cam = load_cam(D + "/cams.json", u); q = np.load("%s/%04d.npz" % (C, u))["dist"]; h, w = q.shape; z = np.where(q > 0, q, 1e6).astype(np.float32); loin = cv2.dilate(z, np.ones((3, 3), np.uint8)); m = (loin - z) > .010 * z
        o = np.asarray(cam["matrix"], float)[:3, 3]; d = cam_rays(cam, h, w)[0]; d = d / np.linalg.norm(d, axis=-1, keepdims=True); P = (o + d * z[..., None]).astype(np.float32); _b[u] = (P[m], (h, w))
    return _b[u]
def lisse(f):
    im = cv2.imread("%s/fini_%04d.png" % (O, f)); Hh, Ww = im.shape[:2]; u = min(CLE, key=lambda c: abs(c - f)); P, (h, w) = bord(u); x, y, _ = project(P[None], load_cam(D + "/cams.json", f), h, w); s = Ww / w; haut = (Hh - h * s) / 2; X, Y = (x.ravel() + .5) * s - .5, (y.ravel() + .5) * s - .5 + haut
    m = np.zeros((Hh, Ww), np.uint8); ok = (X > 0) & (Y > 0) & (X < Ww - 1) & (Y < Hh - 1); m[np.round(Y[ok]).astype(int), np.round(X[ok]).astype(int)] = 1; e = A.dilate; m = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e))).astype(np.float32), (0, 0), .9); m[:int(haut) + 1] = 0; m[int(Hh - haut) - 1:] = 0
    F = im.astype(np.float32); g = cv2.GaussianBlur(F.mean(-1), (0, 0), 1.3); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); G = lambda q: cv2.GaussianBlur(q, (0, 0), 2.6); a, b, c = G(gx * gx), G(gx * gy), G(gy * gy)
    th = .5 * np.arctan2(2 * b, a - c) + np.pi / 2; tx, ty = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32); net = np.sqrt((a - c) ** 2 + 4 * b * b) / (a + c + 1e-3); fort = np.clip((np.sqrt(a + c) - 4) / 8, 0, 1); p = np.clip(m * np.clip((net - .35) / .3, 0, 1) * fort, 0, 1)[..., None]      # contour net, contrasté et de direction franche
    X0, Y0 = grid(Hh, Ww); acc, wt = F.copy(), 1.
    for q in range(1, A.longueur + 1):
        g_ = float(np.exp(-.5 * (q / (A.longueur * .55)) ** 2))
        for sg in (-1, 1): acc += g_ * cv2.remap(F, (X0 + sg * q * tx).astype(np.float32), (Y0 + sg * q * ty).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); wt += g_
    r = np.clip(F * (1 - p) + acc / wt * p + .5, 0, 255).astype(np.uint8); t = "%s/fini_%04d.png" % (S, f); cv2.imwrite(t + ".l.png", r, [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace(t + ".l.png", t); return float(p.mean())
for f in I: print("LISSE", f, "%.4f" % lisse(f), flush=True)
