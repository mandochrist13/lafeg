"""essai_fini.py <plan> <images 1,2,…> <planche.jpg> [colonnes] : refait la finition de quelques images calculées (copies légères) dans un dossier d'essai et en tire une planche ; ne touche pas aux images du film."""
import sys, os
B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/"; P, I, S = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 2
src = open(B + "tools/suivi.py").read(); i = src.index("\nF = [f for f in range(a, b + 1)"); sys.argv = ["suivi.py", P, "%d-%d" % (min(I), max(I))]; __file__ = B + "tools/suivi.py"; exec(src[:i])
O = "/tmp/claude-0/s/484716051818/scratchpad/feg26/_essai_" + P; os.makedirs(O, exist_ok=True); import cv2
CLE = sorted(int(q[:4]) for q in os.listdir(C) if q.endswith(".npz")); L = []
for f in I:
    if f in CLE: cam = load_cam(D + "/cams.json", f); E = relit("%s/%04d.npz" % (C, f), cam)
    else: E, cam = saute(f)
    finit(f, E, cam); im = cv2.imread("%s/fini_%04d.png" % (O, f))[138:942]; L.append(cv2.resize(im, (1920 // N, 804 // N), interpolation=cv2.INTER_AREA) if N > 1 else im)
while len(L) % N: L.append(np.zeros_like(L[0]))
cv2.imwrite(S, np.vstack([np.hstack(L[k:k + N]) for k in range(0, len(L), N)]), [1, 90])
