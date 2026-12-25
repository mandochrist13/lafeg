"""part de soleil reçue par la roue, le nom, le chargement et la cabine à chaque image, d'après la carte d'ombre des arbres : venv/bin/python plans/n3_jour.py [dossier]"""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../tools")]
import numpy as np, n3_commun as K, n3_fini as F
from finish import read_exr
d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, "../epreuves/n3"); s = read_exr(d+"/soleil.exr"); m = json.load(open(d+"/soleil.json")); sun = {"depth": s["depth"], "matrix": np.array(m["matrix"], np.float32)}
def zone(y0, y1, z0, z1, x=1.26): y, z = np.meshgrid(np.linspace(y0, y1, 30), np.linspace(z0, z1, 12)); return np.stack([0*y+x, y, z], -1).astype(np.float32)
Z = {"roue": zone(-.5, .5, .1, 1.0), "nom": zone(-1.0, 3.56, 1.35, 1.75), "fûts": zone(-1, 2.2, 1.9, 2.1, 1.0), "bouteilles": zone(2.4, 3.5, 1.9, 2.4, 1.0), "cabine": zone(3.9, 5.3, 1.1, 2.4, 1.08)}
print("image "+" ".join("%10s" % k for k in Z))
for f in range(1, 139, 4): print("%5d " % f+" ".join("%10.2f" % F.carte(q+np.array([0, float(K.avance(f)), 0], np.float32), sun).mean() for q in Z.values()))
