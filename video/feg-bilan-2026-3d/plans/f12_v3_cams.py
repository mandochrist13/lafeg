"""f12_v3_cams.py <plan> : remet dans final/<plan>/cams.json la caméra de TOUTES les images (out/cams_<plan>/cams.json) : une passe de moins de neuf images n'écrit que les siennes, et les images intermédiaires en ont besoin"""
import json, os, sys
R = os.path.dirname(os.path.abspath(__file__)) + "/../"; p = sys.argv[1]; f = R + "final/%s/cams.json" % p; o = json.load(open(f)); n = json.load(open(R + "out/cams_%s/cams.json" % p)); assert all(n[k] == o[k] for k in o), "caméras différentes"
json.dump(n, open(f + ".tmp", "w")); os.replace(f + ".tmp", f); print(p, len(o), "→", len(n), "caméras")
