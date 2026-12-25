"""n7_ombre1.py <sortie.jpg> groupe[:clé=v+clé=v] … : ombres de quelques groupes du plan n7, avec des formes clés (aperçu sans Blender)"""
import sys, numpy as np, cv2, n7_ombres as O, n7_familles as FA
L = []
for a in sys.argv[2:]:
    g, _, k = a.partition(":"); K = dict((q.split("=")[0], float(q.split("=")[1])) for q in k.split("+")) if k else {}; O._c.clear()
    for p in FA.membres(g):
        d = O.charge(p["nom"]); O.TE.reprendre(d, p["a"], nom=p["nom"])
        for c, v in K.items():
            if c in list(d["cles"]): d["v2"] = d["v2"] + v * d["d2"][list(d["cles"]).index(c)]
    G = FA.GROUPES.get(g); L.append(O.groupe(g))
while len(L) % 4: L.append(np.zeros_like(L[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[i:i + 4]) for i in range(0, len(L), 4)]), [1, 90])
