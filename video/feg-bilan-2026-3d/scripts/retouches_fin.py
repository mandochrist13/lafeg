"""retouches_fin.py [dossier de sortie] : les dernières retouches faites à la main sur les images finies, sans 3D, le 29 décembre (après suivi.py, avant film.py).
Chaque retouche ne touche qu'une petite zone à bords doux et prend sa matière dans une image voisine du même plan. Sans dossier, écrit dans b3d/fini (à ne passer qu'une fois sur des images neuves).
 f11  copeau du rabot (fond flou) : il disparaissait d'un coup entre 29 et 30, et entre 81 et 82 ; il s'efface maintenant en cinq images.
 f14  chaînette de la lampe : deux fils sur 32, 34 et 36 ; un seul maintenant.
 f17  trois points clairs d'une seule image (56, 64, 68).
 f18  « Shanghai », « nov. », le t de « Connect » et le bord du trou : flous une image sur deux de 190 à 204 ; repris de l'image d'avant, recalés d'un demi-pas.
Avant ce script : adoucit.py f03_salle 113-184 et adoucit.py f14_lampe 77-89 (contours en marches d'escalier), adoucit.py f17_table 1-180, fond_flou.py pour f11 2-8."""
import cv2, numpy as np, os, sys
B = os.environ.get("FINI", "/tmp/claude-0/s/484716051818/scratchpad/b3d/fini"); S = sys.argv[1] if len(sys.argv) > 1 else B; cv2.setNumThreads(1)
u = lambda q: np.uint8(np.clip(q + .5, 0, 255)); lit = lambda p, i: cv2.imread("%s/%s/fini_%04d.png" % (B, p, i)).astype(np.float32)
def ecrit(p, i, im): os.makedirs("%s/%s" % (S, p), exist_ok=True); cv2.imwrite("%s/%s/fini_%04d.png" % (S, p, i), u(im))
def glisse(im, dx, dy, mode=cv2.INTER_CUBIC): return cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, dy]]), (1920, 1080), flags=mode, borderMode=cv2.BORDER_REPLICATE)
def masque(x0, y0, x1, y1, flou):
    m = np.zeros((1160, 2000), np.float32); X0, X1 = (0 if x0 <= 0 else x0 + 40), (2000 if x1 >= 1920 else x1 + 40); Y1 = 1160 if y1 >= 942 else y1 + 40; m[(0 if y0 <= 138 else y0 + 40):Y1, X0:X1] = 1
    m = cv2.GaussianBlur(m, (0, 0), flou)[40:1120, 40:1960]; m[:138] = 0; m[942:] = 0; return m[..., None]
def decalage(a, b, z):
    x0, y0, x1, y1 = z; g = lambda q: cv2.GaussianBlur(cv2.cvtColor(q[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), (0, 0), 1.3); return cv2.phaseCorrelate(g(a), g(b), cv2.createHanningWindow((x1 - x0, y1 - y0), cv2.CV_32F))[0]
def copeau():
    for ref, pas, part, x0, x1, bas in ((30, {25: (87, 0), 26: (51, 0), 27: (25, 0), 28: (10, 0), 29: (2, 0)}, (.10, .27, .48, .69, .88), 1150, 1352, 438), (82, {81: (18, -3), 80: (37, -6), 79: (60, -8), 78: (87, -9), 77: (117, -9)}, (.88, .69, .48, .27, .10), 987, 1222, 478)):
        r = lit("f11_salles", ref)
        for (i, (dx, dy)), w in zip(pas.items(), part): m = masque(x0 + dx, 138, x1 + dx, bas + dy, 15.5) * w; ecrit("f11_salles", i, lit("f11_salles", i) * (1 - m) + glisse(r, dx, dy, cv2.INTER_LINEAR) * m)
def chainette():
    for i in (32, 34, 36): m = masque(1336, 138, 1374, 319, 2.5); ecrit("f14_lampe", i, lit("f14_lampe", i) * (1 - m) + glisse(lit("f14_lampe", i + 1), -1.5, 0) * m)
def points():
    yy, xx = np.mgrid[-30:31, -30:31]; d = np.hypot(xx, yy)
    for i, cx, cy, r, dx, dy in ((56, 53, 451, 9, 15, -1), (64, 93, 272, 8, 14, 1), (68, 141, 262, 9, 13, 1)):
        f, n = lit("f17_table", i), lit("f17_table", i + 1); z = f[cy - 30:cy + 31, cx - 30:cx + 31]; p = n[cy - 30 + dy:cy + 31 + dy, cx - 30 + dx:cx + 31 + dx]; m = np.clip((r + 1.5 - d) / 2.2, 0, 1)[..., None]
        a = (d > r + 1) & (d < r + 8); f[cy - 30:cy + 31, cx - 30:cx + 31] = z * (1 - m) + (p + (z[a] - p[a]).mean(0)) * m; ecrit("f17_table", i, f)
def mots():
    Z = [((60, 790, 420, 930), (80, 822, 310, 900), 4.5), ((0, 790, 300, 942), (0, 808, 104, 898), 5), ((330, 860, 600, 942), (338, 896, 532, 942), 5)]; t = ((1560, 540, 1880, 680), (1766, 566, 1826, 640), 3.5)
    for i in range(190, 205, 2):
        o, p = lit("f18_charles", i), lit("f18_charles", i - 1)
        for z, zm, fl in Z + ([t] if i < 194 else []):
            dx, dy = decalage(p, lit("f18_charles", i + 1), z) if i < 204 else decalage(lit("f18_charles", i - 3), p, z); m = masque(*zm, fl); o = o * (1 - m) + glisse(p, dx / 2, dy / 2) * m
        ecrit("f18_charles", i, o)
if __name__ == "__main__": copeau(); chainette(); points(); mots(); print("retouches faites dans", S)
