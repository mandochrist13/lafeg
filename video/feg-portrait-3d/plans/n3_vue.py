"""petites planches de contrôle : venv/bin/python plans/n3_vue.py 1,58,138 [largeur] [dossier] → epreuves/n3/vue.jpg ; option brut=gain pour voir le calcul sans finition"""
import sys, os, cv2, numpy as np
os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); F = [int(v) for v in sys.argv[1].split(",")]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 1280; D = os.path.join(B, sys.argv[3] if len(sys.argv) > 3 else "epreuves/n3")
T = [cv2.resize(cv2.imread("%s/fini_%04d.png" % (D, f))[138:942], (W, round(W*804/1920)), interpolation=cv2.INTER_AREA) for f in F]; cv2.imwrite(D+"/vue.jpg", np.vstack(T), [1, 90])
for f, t in zip(F, T): g = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY)/255.; print(f, "médiane %.2f  p99 %.2f  p1 %.3f" % (np.median(g), np.percentile(g, 99), np.percentile(g, 1)))
