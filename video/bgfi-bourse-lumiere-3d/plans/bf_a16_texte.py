"""bf_a16_texte.py <premiere-derniere> [dossier] : pose sur les images déjà finies de A16 le texte peint au-dessus des hublots, « Souscripteurs de 24 pays », que A14 et A15 montrent aussi.
Le texte est lu là où l'œil voit le flanc du navire (même caméra, même navire, même masque que bf_a14_fini). Sa teinte suit la lumière du flanc : relation mesurée sur des images calculées en entier (epreuves/revue1/bf_a16_*.png). Sans dossier : remplace fini/bf_a16."""
import os, sys, glob, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R + "/plans", R + "/tools"]
import numpy as np, cv2; cv2.setNumThreads(1)
import bf_a14_fini as M, bf_a14_commun as C, bf_commun as K
Y0, Y1, X1 = 528, 612, 130; f4 = np.float32
def masque(f):
    t = K.temps("a16", f); cam = C.camera(C.avance("a16", t), 1920, 804); d, o = M.cam_rays(cam, 804, 1920); d = np.asarray(d)[Y0 - 138:Y1 - 138, :X1].astype(float); N = np.asarray(C.matrice(C.navire("a16", t)), float); r = d @ N[:3, :3]; q = (np.asarray(o, float) - N[:3, 3]) @ N[:3, :3]; s = (-12.0 - q[1]) / r[..., 1]; return M._pays((q[0] + s * r[..., 0]).astype(f4), (q[2] + s * r[..., 2]).astype(f4))
def flou(a): return cv2.GaussianBlur(a, (0, 0), 2.2)
def fond(im, m):
    """le flanc autour des lettres, sans elles (sur une image d'origine il n'y en a pas)"""
    return flou(im)
def modele():
    X, Y = [], []
    for p in sorted(glob.glob(R + "/epreuves/revue1/bf_a16_*.png")):
        f = int(p[-8:-4]); o = R + "/final/bf_a16_v/fini_%04d.png" % f; a, b = (cv2.imread(q)[Y0:Y1, :X1].astype(f4) for q in (o, p)); m = masque(f); k = m > .15; X.append(np.concatenate([fond(a, m), m[..., None]], -1)[k]); Y.append((b - a)[k])
    X, Y = np.concatenate(X), np.concatenate(Y); m = X[:, 3]; q = [np.linalg.lstsq(np.stack([m * X[:, c], m], -1), Y[:, c] + m * X[:, c], rcond=None)[0] for c in range(3)]; print("masque au plus %.2f" % m.max()); return q, len(X)      # écart = m (a fond + b - fond)
def poser(im, f, mod):
    m = masque(f)[..., None]; z = im[Y0:Y1, :X1].astype(f4); b = fond(z, m); c = np.stack([np.polyval(mod[i], b[..., i]) for i in range(3)], -1); z = z + m * (c - b); im = im.copy(); im[Y0:Y1, :X1] = np.clip(z + .5, 0, 255).astype(np.uint8); return im
if __name__ == "__main__":
    a, b = (int(x) for x in sys.argv[1].split("-")); D = sys.argv[2] if len(sys.argv) > 2 else R + "/fini/bf_a16"; mod, n = modele(); print("modèle", n, "points", [np.round(x, 2).tolist() for x in mod], flush=True)
    for f in range(a, b + 1): im = poser(cv2.imread(R + "/final/bf_a16_v/fini_%04d.png" % f), f, mod); p = "%s/fini_%04d.png" % (D, f); q = p[:-4] + ".neuf.png"; assert cv2.imwrite(q, im, [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace(q, p)
    print("TEXTE bf_a16", b - a + 1, "images", flush=True)
