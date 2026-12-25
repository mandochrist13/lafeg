"""inventaire.py : dresse la liste des éléments réellement appelés par les plans (plans/p1…p5) → elements.json et tableau Markdown des crédits.
Un élément compte s'il est cité entre guillemets dans une scène, une finition ou un fichier commun, ou déclaré dans plans/pN.md. Sources lues dans lib/<type>/<id>/SOURCE.txt."""
import os, re, glob, json, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
HORS = ("p5_mur.py", "p5_fetch.py", "p3_bloc.py", "p3_essai.py")                                  # essais abandonnés
T = {p: open(p).read() for p in glob.glob(B + "plans/p[1-5]*.py") if os.path.basename(p) not in HORS}; out, md = [], []
for typ in ("hdri", "texture", "model"):
    for d in sorted(glob.glob(B + "lib/%s/*/SOURCE.txt" % typ)):
        i = d.split("/")[-2]; ou = sorted({os.path.basename(p)[:2] for p, s in T.items() if re.search(r"[\"'/(]%s[\"'/_)]" % re.escape(i), s)}); L = open(d).read().strip().splitlines()
        if not ou or re.match(r"p\d_", i): continue                                                          # p2_mur… : copies réduites, pas des éléments à télécharger
        aut = next((x.split(":", 1)[1].strip() for x in L if x.startswith("Auteurs")), "?"); lic = next((x.split(":", 1)[1].strip() for x in L if x.startswith("Licence")), "?"); url = next((x for x in L if x.startswith("http")), "")
        r = max([1] + [int(m) for f in os.listdir(os.path.dirname(d)) + [x for a, _, b in os.walk(os.path.dirname(d)) for x in b] for m in re.findall(r"_(\d+)k\b", f.replace(".", " "))]); out.append({"type": typ, "id": i, "resolution": "%dk" % r, "plans": ou})
        md.append("| %s | %s | %s | %s | %s |" % (", ".join(ou), {"hdri": "Ciel", "texture": "Matière", "model": "Objet"}[typ], "[%s](%s)" % (L[0], url) if url else L[0], aut, lic))
json.dump({"poly_haven": out}, open(sys.argv[1], "w") if len(sys.argv) > 1 else sys.stdout, ensure_ascii=False, indent=1); print()
print("| Plan | Type | Élément | Auteur | Licence |\n|---|---|---|---|---|\n" + "\n".join(md))
