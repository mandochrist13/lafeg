"""Range les couches calculées par bf_a14_rade.py et bf_a14_salle.py : une couche = un fichier lib/bf_a14/<jeu>/<clé>_<couche>.npz (demi-précision) ; la première couche de chaque clé porte aussi la couverture, la position, la normale et la couleur mate.
    venv/bin/python plans/bf_a14_ranger.py <jeu> [dossier des EXR]     puis lire(jeu, clé) en finition"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_a14_commun as C, bf_a15_commun as C5
COUCHES, COUCHES_SALLE = ("ciel", "lampes", "etoile"), ("ciel", "lampes", "etoile", "aube"); TRAVEE = 2                              # A16 : travée ouverte où descend la grappe (0 = la plus en avant)
CLES = {"navire14": [C.T14 + min(2 * k, 7.958) for k in range(5)], "pilote": [C.T14 + 1, C.T14 + 3, C.T14 + 5], "navire16": [C.T16 + C.D16 / 2], "panier16": [73.6, 76.6], "salle": [0.0, 1.0], "a15": C5.CLES}            # instants (s) ; pour la salle, avancées de la caméra (0 à 1)
SUR = {"a15": C5.SUR}                                                             # clés calculées plus larges que le cadre (A15 : la caméra va à droite et monte, les coins doivent être couverts)
def etiquette(jeu, W): return W if W in (640, 960, 1600) else int(round(W / SUR.get(jeu, 1)))
VIDES = {("a15", 0, "etoile"), ("a15", 3, "etoile")}                              # couches inutiles (le faisceau ne passe pas à ces instants) : lues comme du noir
def couches(jeu): return COUCHES_SALLE if jeu == "salle" else COUCHES
f4 = np.float32; _c = {}
def chemin(jeu, k, c, w=1600): return os.path.join(C.LIB, str(w), jeu, "%02d_%s.npz" % (k, c))      # w : largeur des images (960 pour les essais, 1600 pour le film)
def _cam(jeu, k, c, forme):
    """caméra de la clé : celle notée par Blender ; pour A15, celle du plan si la note a été écrasée par un autre lancement"""
    r = [int(forme[1]), int(forme[0])]
    if c is not None and [int(v) for v in c["res"]] == r: return c
    if jeu != "a15": raise SystemExit("%s clé %d : caméra absente ou d'une autre taille dans cams.json (%s au lieu de %s)" % (jeu, k, c and c["res"], r))
    return dict(C5.camera_cle(k), res=r)
def ranger(jeu, src=None, garder=False):
    sys.path.insert(0, os.path.join(C.K.RACINE, "tools")); from finish import read_exr
    src = src or os.path.join(C.K.RACINE, "epreuves", "bf_a15" if jeu == "a15" else "bf_a14_" + jeu); cams = json.load(open(src + "/cams.json")); n = 0
    for p in sorted(os.listdir(src)):
        if not (p[4:] == ".exr" and p[:4].isdigit()): continue                          # pas les « _part.exr » : un autre lancement est peut-être en train de les écrire
        i = int(p[:4]) - 1; N = couches(jeu); k, c = i // len(N), N[i % len(N)]; E = read_exr(os.path.join(src, p)); d = dict(rgb=E["rgb"].astype(np.float16))
        if c == COUCHES[0]: d.update(alpha=E["alpha"].astype(np.float16), pos=E["pos"].astype(f4), normal=E["normal"].astype(np.float16), mat=E["diffuse color"].astype(np.float16), cam=np.array(json.dumps(_cam(jeu, k, cams.get(str(i + 1)), E["rgb"].shape))))
        q = chemin(jeu, k, c, etiquette(jeu, E["rgb"].shape[1])); os.makedirs(os.path.dirname(q), exist_ok=True); np.savez_compressed(q + ".tmp.npz", **d); os.replace(q + ".tmp.npz", q); n += 1
        if not garder: os.remove(os.path.join(src, p))
    print("RANGE", jeu, n)
def existe(jeu, k, c, w): return (jeu, k, c) in VIDES or os.path.exists(chemin(jeu, k, c, w)) or (w < 1600 and os.path.exists(chemin(jeu, k, c)))
def _reduit(Z, w, sur=1):
    """couche calculée en 1600 relue plus petite : moyenne pour la lumière, plus proche voisin pour les positions (pixels pleins seulement) et les normales (rien n'est recalculé pour un essai)"""
    import cv2; W = Z["rgb"].shape[1]
    if W == w or W == int(round(w * sur)): return Z
    w = int(round(w * sur)); h = int(round(Z["rgb"].shape[0] * w / W)); r = {}
    for n in Z.files: a = np.where((Z["alpha"] >= .985)[..., None], Z[n], 0) if n == "pos" else Z[n]; r[n] = a if a.ndim < 2 else cv2.resize(a.astype(f4), (w, h), interpolation=cv2.INTER_NEAREST if n in ("pos", "normal") else cv2.INTER_AREA)
    return r
def lire(jeu, k, w=1600):
    """{"L": {couche: rgb}, "alpha", "pos", "normal", "mat", "cam", "t"} ou None ; en petit, se rabat sur la couche calculée en 1600"""
    if (jeu, k, w) not in _c:
        if not existe(jeu, k, COUCHES[0], w): return None
        def ouvre(c): p = chemin(jeu, k, c, w); p = p if os.path.exists(p) else chemin(jeu, k, c); return _reduit(np.load(p), w, SUR.get(jeu, 1)) if os.path.exists(p) else None
        Z = ouvre(COUCHES[0]); L = {}
        for c in couches(jeu):
            q = Z if c == COUCHES[0] else None if (jeu, k, c) in VIDES else ouvre(c)
            if (jeu, k, c) in VIDES: L[c] = np.zeros_like(L[COUCHES[0]])
            elif q is not None: L[c] = q["rgb"].astype(f4)
        _c[jeu, k, w] = dict(L=L, alpha=Z["alpha"].astype(f4), pos=Z["pos"], normal=Z["normal"].astype(f4), mat=Z["mat"].astype(f4), cam=json.loads(str(Z["cam"])), t=CLES[jeu][k])
        for q in [q for q in _c if q[0] == jeu and abs(q[1] - k) > 1]: del _c[q]
    return _c[jeu, k, w]
def manque(jeu, w):
    """numéros des images qui manquent encore dans la bibliothèque"""
    N = couches(jeu); return [1 + k * len(N) + q for k in range(len(CLES[jeu])) for q, c in enumerate(N) if (jeu, k, c) not in VIDES and not os.path.exists(chemin(jeu, k, c, w))]
def plages(jeu, w):
    """les mêmes, en plages « 4-20 » pour rendu.sh"""
    r = []
    for i in manque(jeu, w):
        if r and r[-1][1] == i - 1: r[-1][1] = i
        else: r.append([i, i])
    return ["%d-%d" % (a, b) for a, b in r]
if __name__ == "__main__":
    if "--plages" in sys.argv: print(" ".join(plages(sys.argv[1], int(sys.argv[3])))); sys.exit()
    if "--manque" in sys.argv: print(",".join(map(str, manque(sys.argv[1], int(sys.argv[3])))))
    else: ranger(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][:2] != "--" else None, "--garder" in sys.argv)
