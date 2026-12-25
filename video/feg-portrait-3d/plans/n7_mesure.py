"""n7_mesure.py <dossier> <images> : médiane, 99e centile, 5e centile de la luminance et couleur moyenne des ombres des images finies du plan n7"""
import sys, cv2, numpy as np
for f in sys.argv[2].split(","):
    a = cv2.imread("%s/fini_%04d.png" % (sys.argv[1], int(f)))[138:942].astype(np.float32); y = a @ np.float32([.0722, .7152, .2126]) / 255; k = y < np.percentile(y, 6); s = a[~k & (y > .4)].mean(0)[::-1]
    print("%4d mediane %.3f  p99 %.3f  p5 %.3f  ombres RVB %s  sol %s" % (int(f), np.median(y), np.percentile(y, 99), np.percentile(y, 5), np.round(a[k].mean(0)[::-1]).astype(int), np.round(s).astype(int)))
