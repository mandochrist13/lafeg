"""Carte du reflet : la dernière image finie du plan 2 devient une « affiche » lumineuse que les lunettes du plan 3 reflètent.
usage : venv/bin/python plans/p3_carte.py <image finie du plan 2.png> [sortie.exr]   → lib/texture/p3/carte_p2.exr
        venv/bin/python plans/p3_carte.py --compare <image finie du plan 2.png> <image 1 finie du plan 3.png>   → mesure du raccord
L'image (1920 x 1080 avec ses bandes, ou déjà au format 2,39) est remise en lumière linéaire par l'inverse exact de la courbe de finition,
et entourée d'une marge sombre (MARGE) pour que les bords du verre n'en voient jamais la fin.
Pas de retournement ici : p3.py pose la carte dans le repère de l'image vue (vérifié : la chaîne du plan 2 reste à gauche)."""
import os, sys
import numpy as np, cv2, OpenEXR
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "tools"))
from finish import to_display, read_exr
MARGE, W0, H0 = 1.40, 1600, 670


def inverse(img, tours=14, haut=9.0):
    """lumière linéaire qui, passée dans to_display, redonne l'image : point fixe canal par canal."""
    v = np.r_[0, np.geomspace(2e-4, 40, 500)].astype(np.float32); g = to_display(np.repeat(v[None, :, None], 3, 2))[0, :, 1]; g = np.maximum.accumulate(g)+np.arange(len(g))*1e-7
    inv = lambda y: np.interp(y, g, v).astype(np.float32); x = inv(img)
    for _ in range(tours): y = to_display(x); x = np.clip(x*np.clip((inv(img)+2e-4)/(inv(y)+2e-4), .5, 2)**.85, 0, haut)
    return x


def carte(src, dst):
    a = cv2.imread(src)[..., ::-1].astype(np.float32)/255; h, w = a.shape[:2]
    if abs(w/h-W0/H0) > .05: k = int(round(w*H0/W0)); y = (h-k)//2; a = a[y:y+k]
    a = cv2.GaussianBlur(a, (0, 0), .55*a.shape[1]/W0); a = cv2.resize(a, (W0, H0), interpolation=cv2.INTER_AREA).clip(0, 1); x = inverse(a); e = np.abs(to_display(x)-a); print("retour à l'image : écart moyen %.4f, 99e centile %.4f, maximum de lumière %.2f" % (e.mean(), np.percentile(e, 99), x.max()))
    mx, my = int(W0*(MARGE-1)/2), int(H0*(MARGE-1)/2); b = cv2.copyMakeBorder(x, my, my, mx, mx, cv2.BORDER_REFLECT); yy, xx = np.mgrid[0:b.shape[0], 0:b.shape[1]].astype(np.float32); d = np.maximum(np.maximum(mx-xx, xx-(mx+W0-1))/mx, np.maximum(my-yy, yy-(my+H0-1))/my).clip(0, 1); soft = cv2.GaussianBlur(b, (0, 0), 14); t = np.clip(d*6, 0, 1)[..., None]; b = (b*(1-t)+soft*t)*((1-np.clip(d*1.25, 0, 1)**.8)[..., None])
    b = b.astype(np.float32); os.makedirs(os.path.dirname(dst), exist_ok=True); OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": np.ascontiguousarray(b.astype(np.float16))}).write(dst); print("écrit", dst, b.shape)


def cadre(p):
    a = cv2.imread(p).astype(np.float32)/255; h, w = a.shape[:2]
    if abs(w/h-W0/H0) > .05: k = int(round(w*H0/W0)); y = (h-k)//2; a = a[y:y+k]
    return cv2.resize(a, (1920, 804), interpolation=cv2.INTER_AREA)


def compare(p2, p3):
    """raccord : décalage, agrandissement et écart de lumière entre l'image du plan 2 et l'image 1 finie du plan 3"""
    a, b = cadre(p2), cadre(p3); g = lambda x: cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 2); cc, M = cv2.findTransformECC(g(a), g(b), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 200, 1e-6)); P = np.float32([[0, 0], [1919, 0], [0, 803], [1919, 803], [960, 402]]); d = np.linalg.norm(P@M[:, :2].T+M[:, 2]-P, axis=1)
    print("raccord : corrélation %.4f ; décalage au plus %.2f px, au centre %.2f px (sur 1920) ; écart moyen de valeur %.4f ; moyennes RVB %s contre %s" % (cc, d.max(), d[-1], np.abs(a-b).mean(), a.mean((0, 1))[::-1].round(3), b.mean((0, 1))[::-1].round(3)))


if __name__ == "__main__":
    if sys.argv[1] == "--compare": compare(sys.argv[2], sys.argv[3])
    else: carte(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, "..", "lib", "texture", "p3", "carte_p2.exr"))
