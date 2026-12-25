"""Plan 4, contrôle du cadre : pour chaque image (filé compris), écart entre le bord du cadre et les bâtiments à ne pas montrer.
Empreintes OpenStreetMap relevées de 0 à 45 m. Usage : venv/bin/python plans/p4_cadre.py [image.png : plan avec les champs]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p4_commun import *
EVITES = {168587922: "Palais présidentiel", 380056505: "bâtiment noté « Service secret du Gabon »", 410343353: "Cour constitutionnelle", 251029377: "Primature"}
RETIRES = (*range(1435653859, 1435653868), 1495944465)                                      # monument et tribune de la place : aucun monument imité, on ne les modélise pas
B = json.load(open(LIB+"/p4_osm/bati.json"))["elements"]
def geo(e): g = e["geometry"]; return np.stack(xy([q["lon"] for q in g], [q["lat"] for q in g]), -1)
FP = {EVITES[e["id"]]: geo(e) for e in B if e["id"] in EVITES}
def dense(P, pas=2.0):
    A = P; Bb = np.roll(P, -1, 0); return np.concatenate([a+(b-a)*np.linspace(0, 1, max(2, int(np.hypot(*(b-a))/pas)))[:, None] for a, b in zip(A, Bb)])
def ecart(P, f, h, w=1600):
    """pixels (largeur 1600) entre le cadre et le bâtiment ; négatif : le bâtiment est dans l'image."""
    p, cap, ass, rou = camera(f); F, R, U = axes(cap, ass, rou); Q = dense(P); Q = np.concatenate([np.c_[Q, np.full(len(Q), z)] for z in (0., 15., 30., 45.)])-p; z = Q@F; k = FOC/36*w; ok = z > 1
    if not ok.any(): return 9999.0
    x, y = Q[ok]@R/z[ok]*k, Q[ok]@U/z[ok]*k; return float(np.maximum(np.abs(x)-w/2, np.abs(y)-h/2).min())
if __name__ == "__main__":
    for nom, P in FP.items():
        for fmt, h in (("2,39:1", 670), ("16:9", 900)):
            e = [ecart(P, f, h) for f in range(1, LAST+1)]; i = int(np.argmin(e)); print("%-45s %-7s écart minimal %6.0f px (image %d)%s" % (nom, fmt, e[i], i+1, "" if e[i] > 0 else "   DANS LE CADRE"))
