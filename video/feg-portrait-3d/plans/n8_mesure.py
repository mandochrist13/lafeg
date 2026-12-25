"""médiane et répartition des images finies : venv/bin/python plans/n8_mesure.py <image.png> …"""
import sys, cv2, numpy as np
for p in sys.argv[1:]: im = cv2.imread(p)[138:942]/255.; g = im@[.0722, .7152, .2126]; print(p[-13:], "mediane %.3f" % np.median(g), "p5 p95", np.percentile(g, [5, 95]).round(3), "teinte RVB", np.median(im.reshape(-1, 3), 0)[::-1].round(3))
