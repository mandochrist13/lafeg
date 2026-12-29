"""écrit plans/f15_lampe.json : position de la lampe à chaque image et place des trous du dossier dans l'espace (pour déplacer la lumière dans les images recomposées)"""
import sys, json; B = "/tmp/claude-0/s/484716051818/scratchpad/b3d/"; sys.path[:0] = [B + "plans", B + "tools"]
import f15_gabon as F
from mathutils import Vector
R = {}
for f in range(1, F.LAST + 1): F.animate(f); R[f] = [round(float(q), 6) for q in F.la.location]
V = Vector(F.C["vide"].location); T = [[round(float(q), 6) for q in V + F.dossier_pose(float(a), float(b))] for a, b in F.CP.TROUS]
json.dump({"lampe": R, "trous": T, "mur_y": 2.40, "P8": list(F.P8), "P0": list(F.P0), "L1": list(F.L1)}, open(B + "plans/f15_lampe.json", "w")); print("ECRIT", len(R), len(T), R[100], T[8])
