"""n9c_cote.py : la côte d'en face, vue par la porte → lib/n9c/cote.npz. venv/bin/python plans/n9c_cote.py [image EXR du plan n10b]
Ce n'est plus une peinture : les points de l'image 4 du plan suivant (n10b : même forêt, mêmes palmiers, même plage, même pirogue, avec leur position en mètres) sont revus depuis notre porte, plus loin au large et plus bas ; l'air s'épaissit avec la distance.
Repère angulaire de la porte : u vers la droite, v vers le haut (tangentes) ; la ligne d'eau est en v = LIGNE."""
import os, sys, numpy as np, cv2
H0 = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H0, ".."); sys.path.insert(0, R + "/tools")
from finish import read_exr, noise3
f4 = np.float32; U, VB, VH, P = .20, float(os.environ.get("VB", "-.16")), float(os.environ.get("VH", ".16")), 3000.                 # demi-largeur, bas, haut ; pixels par unité
OX, OY, OZ, LIGNE = 0., float(os.environ.get("LARGE", "-150")), float(os.environ.get("HAUT", "30")), float(os.environ.get("LIGNE", "-.125"))      # notre œil dans le repère de n10b (m) : 300 m au large (430 d'abord : la côte sautait trop à la coupe vers n10b), 25 m au-dessus de l'eau (la forteresse est haute)
W, H = int(2 * U * P), int((VH - VB) * P); DEC = LIGNE + OZ / (-27. - OY)      # décalage vertical : la ligne d'eau (y = -27 m, plage élargie de moitié) tombe sur LIGNE
E = read_exr(sys.argv[1] if len(sys.argv) > 1 else R + "/lib/n9c/n10b_0004.exr"); h, w = E["rgb"].shape[:2]; ok = (E["alpha"] > .75) & (E["pos"][..., 2] > -.9); Q = E["pos"][ok].astype(np.float64); C = E["rgb"][ok].astype(np.float64); D0 = Q[:, 1] + 145.
x, y, z = Q.T.copy(); sable = (y < 13.5) & (z < 1.95) & (C.sum(-1) > .30)
rng = np.random.default_rng(3)
def onde(q, pas, g): k = np.arange(-400, 401, pas); return np.interp(q, k, np.random.default_rng(g).normal(0, 1, len(k)))
maree = .10 + .16 * onde(x, 21., 1) + .09 * onde(x, 7., 2) + .05 * onde(x, 2.6, 3)       # jusqu'où monte l'eau, irrégulier
garde = ~((y < 6) & (z < maree)); mouille = np.clip((z - maree) / .55, 0, 1)
CL = float(os.environ.get("COLLINES", ".85")); z = np.where(y > 150, np.where(z > 20, 20 + (z - 20) * CL, z), z)      # collines du fond adoucies : la bande de forêt reste une bande
y = np.where(y < 13, 13 + (y - 13) * 1.5, y); C = np.where(sable[:, None], C * np.array([.66, .61, .56]) * (.42 + .58 * mouille ** .8)[:, None] * (1 - .16 * np.clip(onde(x, 9., 5) * .5 + onde(x, 3., 6) * .4, -1, 1))[:, None], C * np.array([float(q) for q in os.environ.get("VERDURE", ".99,1.17,1.12").split(",")]))
C = np.where(sable[:, None], C, np.minimum(C, .34 + (C - .34) * .15))   # reflets de feuilles trop blancs
D = np.hypot(x - OX, y - OY); AIRL = float(os.environ.get("AIRL", ".52")); v_ = 1 - np.exp(-np.maximum(D - 180, 0) / (AIRL * np.array([[2600., 1900., 1450.]]).T)).T; C = C * (1 - v_) + np.array([.66, .76, .86]) * v_      # l'air du matin, bleuté
dep = y - OY; u = (x - OX) / dep; v = (z - OZ) / dep + DEC; px = (u + U) * P; py = (VH - v) * P; taille = np.clip((P / dep) / (1067. / D0) * 1.25, 1, 7)
m = garde & (px > -4) & (px < W + 4) & (py > -4) & (py < H + 4); o = np.argsort(-dep[m]); px, py, C, dep, ta = px[m][o], py[m][o], C[m][o], dep[m][o], taille[m][o]
rgb, al, Z = np.zeros((H, W, 3), f4), np.zeros((H, W), f4), np.full((H, W), 1e9)
n = 7                                                                  # du plus loin au plus près ; à égalité, le dernier écrit gagne
for lot in np.array_split(np.arange(len(px)), 60):
    for dj in range(n):
        for di in range(n):
            s = (di < np.round(ta[lot])) & (dj < np.round(ta[lot])); k = lot[s]; i = np.floor(px[k] - ta[k] / 2 + di).astype(int); j = np.floor(py[k] - ta[k] / 2 + dj).astype(int); q = (i >= 0) & (i < W) & (j >= 0) & (j < H); rgb[j[q], i[q]] = C[k[q]]; al[j[q], i[q]] = 1
b = cv2.morphologyEx(al, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); haut = np.array([np.nonzero(b[:, i])[0].min() if b[:, i].any() else H for i in range(W)]); fond_ = np.array([np.nonzero(b[:, i])[0].max() if b[:, i].any() else 0 for i in range(W)]); lig = np.arange(H)[:, None]; b = ((lig >= haut) & (lig <= fond_)).astype(f4)      # aucun trou entre la cime et le rivage : on n'y verrait que du ciel
vu = al > 0; plein = np.where(vu[..., None], rgb, 0)
for s_ in (1.6, 4., 10., 25.):                                         # petits trous d'abord, grands ensuite, remplis par ce qui les entoure
    w_ = cv2.GaussianBlur(vu.astype(f4), (0, 0), s_); g_ = cv2.GaussianBlur(np.where(vu[..., None], plein, 0).astype(f4), (0, 0), s_) / np.maximum(w_, 1e-4)[..., None]; q_ = ~vu & (w_ > .08); plein = np.where(q_[..., None], g_, plein); vu = vu | q_
rgb, al = plein.astype(f4), b
bas = np.array([np.nonzero(al[:, i] > 0)[0].max() if al[:, i].any() else 0 for i in range(W)]); bas = cv2.GaussianBlur(cv2.medianBlur(bas.astype(f4)[None], 5), (0, 0), 2)[0]
np.savez_compressed(os.environ.get("COTE_NPZ", R + "/lib/n9c/cote.npz"), rgb=(rgb * al[..., None]).astype(np.float16), al=(al * 255).astype(np.uint8), rive=(VH - bas / P).astype(f4), U=U, VB=VB, VH=VH, P=P, OZ=OZ, DEC=DEC, LIGNE=LIGNE)
print(rgb.shape, "forêt", np.percentile(rgb[al > 0] @ np.array([.2126, .7152, .0722], f4), (5, 50, 95)), "rive", (VH - bas / P).min(), (VH - bas / P).max())
cv2.imwrite(R + "/out/n9c_cote.jpg", ((rgb * al[..., None] * .9).clip(0, 1) ** (1 / 2.2) * 255)[..., ::-1])
