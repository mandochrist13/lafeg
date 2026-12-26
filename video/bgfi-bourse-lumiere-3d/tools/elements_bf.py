"""elements_bf.py : tableau (Markdown) des éléments de la bibliothèque réellement cités par les scripts du film BGFIBourse, avec auteur et licence lus dans lib/<type>/<id>/SOURCE.txt.
Suit les importations : on part des plans bf_a01…bf_a19 et on ne lit que les modules qu'ils utilisent (bf_*, bl_*, n*…)."""
import os, re, glob
B = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); P = B + "/plans/"
vus, pile, qui = {}, [], {}
for n in range(1, 20):
    for f in glob.glob(P + "bf_a%02d*.py" % n): pile.append((os.path.basename(f)[:-3], "A%02d" % n))
while pile:
    m, a = pile.pop(); f = P + m + ".py"
    if (m, a) in vus or not os.path.exists(f): continue
    vus[(m, a)] = 1; s = open(f).read(); qui.setdefault(m, set()).add(a)
    for x in re.findall(r"(?:from|import)\s+([a-z][\w]*(?:\s+as\s+\w+)?(?:\s*,\s*[a-z]\w*(?:\s+as\s+\w+)?)*)", s):
        for y in re.split(r"\s*,\s*", x): pile.append((y.split()[0], a))
T = {}
for d in sorted(glob.glob(B + "/lib/*/*/SOURCE.txt")):
    t, i = d.split("/")[-3:-1]
    for m, A in qui.items():
        if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(i), open(P + m + ".py").read()): T.setdefault((t, i), set()).update(A)
N = {"hdri": "Ciel", "texture": "Matière", "model": "Objet", "ambientcg": "Matière"}
lien = lambda t, i: "https://ambientcg.com/a/" + i if t == "ambientcg" else "https://polyhaven.com/a/" + i
print("| Plans | Type | Élément | Auteur | Licence |\n|---|---|---|---|---|")
for (t, i), A in sorted(T.items(), key=lambda e: (e[0][0], sorted(e[1]))):
    s = open("%s/lib/%s/%s/SOURCE.txt" % (B, t, i)).read(); g = lambda k: (re.search(r"(?im)^\s*%s[^:]*:\s*(.+)$" % k, s) or [0, "?"])[1].strip()
    print("| %s | %s | %s | %s | %s |" % (", ".join(sorted(A)), N.get(t, t), "[%s](%s)" % (i.replace("_", " ").capitalize() if t != "ambientcg" else i, lien(t, i)), g("aut"), g("lic")))
import sys; print("modules lus :", len(qui), file=sys.stderr)
