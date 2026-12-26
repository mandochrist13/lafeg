"""A16 et A14, dernière retouche : entre la main droite et la hanche du veilleur, un éclat du rebord de la fenêtre (cinq à douze pixels) changeait de forme à chaque image dans le coin noir en bas à droite. Il est couvert par le noir du manteau, pris 34 pixels plus à gauche ; la tache suit une trajectoire mesurée sur les 139 images où elle se voit (A14 : même éclat, deux fois plus sombre, images 1 à 167).
    venv/bin/python plans/bf_a16_main.py 1-150        # reprend fini/bf_a16 sur place ; sans effet si on la repasse (noir sur noir)
    venv/bin/python plans/bf_a16_main.py 1-167 bf_a14"""
import sys, os, cv2, numpy as np
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
C = dict(bf_a16=((3.182087e-05, -.0072223402, .97713451, 1828.8297), (-3.2380184e-06, .00074527606, .15196861, 832.98925)),                 # courbes ajustées à la position mesurée (écart : 2,8 pixels au plus)
         bf_a14=((2.64314e-06, -.0007541428, .6799424, 1812.682), (-3.418844e-07, 7.768355e-05, .1738759, 831.9488)))
def couvre(f, a, plan="bf_a16"):
    X, Y = C[plan]; x, y = int(np.polyval(X, f)), int(np.polyval(Y, f)); h, w = a.shape[:2]; m = np.zeros((h, w), np.float32); m[y - 6:y + 26, x - 6:min(w, x + 27)] = 1; m = np.clip(cv2.GaussianBlur(m, (0, 0), 1.5), 0, 1)[..., None]; c = np.roll(a, 34, 1).astype(np.float32)
    return np.clip(a * (1 - m) + np.minimum(c, a) * m + .5, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    a, _, b = sys.argv[1].partition("-"); plan = sys.argv[2] if len(sys.argv) > 2 else "bf_a16"
    for f in range(int(a), int(b or a) + 1):
        p = os.path.join(B, "fini", plan, "fini_%04d.png" % f); im = cv2.imread(p); r = couvre(f, im, plan); cv2.imwrite(p + ".tmp.png", r); os.replace(p + ".tmp.png", p)
    print("TERMINE", sys.argv[1], flush=True)
