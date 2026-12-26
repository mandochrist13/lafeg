"""inventaire.py : dresse la liste des éléments réellement appelés par les plans du film (plans/p1…p5, n1…n10) → elements.json et tableau Markdown des crédits.
Un élément compte s'il est cité entre guillemets dans une scène, une finition ou un fichier commun, ou déclaré dans plans/pN.md. Sources lues dans lib/<type>/<id>/SOURCE.txt."""
import os, re, glob, json, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
HORS = ("p5_mur.py", "p5_fetch.py", "p3_bloc.py", "p3_essai.py")                                  # essais abandonnés
PLAN = lambda p: re.match(r"([pn]\d+[abc]?)", os.path.basename(p)).group(1)                      # p2f_fini.py → p2, n9a_commun.py → n9a
MONT = next((m for m in (B + "son-complet/montage.json", B + "son-complet/montage.json") if os.path.exists(m)), None); FILM = [x for x, _ in json.load(open(MONT))["plans"]] if MONT else ["p1", "p2", "p3", "p4", "p5"]
T = {p: open(p).read() for p in glob.glob(B + "plans/[pn][0-9]*.py") if os.path.basename(p) not in HORS and PLAN(p) in FILM and not re.search(r"essai|inspec|_vue|_test|n7_carte", p)}; out, md = [], []
REEL = {"syferfontein_0d_clear_puresky": ["p4", "n8"]}      # n3 le nomme sans s'en servir ; n8 reprend le ciel de p4
for typ in ("hdri", "texture", "model"):
    for d in sorted(glob.glob(B + "lib/%s/*/SOURCE.txt" % typ)):
        i = d.split("/")[-2]; ou = sorted({PLAN(p) for p, s in T.items() if re.search(r"[\"'/(]%s[\"'/_)]" % re.escape(i), s)}, key=FILM.index); ou = sorted((p for p in REEL.get(i, ou) if p in FILM), key=FILM.index); L = open(d).read().strip().splitlines()
        if not ou or re.match(r"[pn]\d+[abc]?_", i): continue                                                          # p2_mur… : copies réduites, pas des éléments à télécharger
        aut = next((x.split(":", 1)[1].strip() for x in L if x.startswith("Auteurs")), "?"); lic = next((x.split(":", 1)[1].strip() for x in L if x.startswith("Licence")), "?"); url = next((x for x in L if x.startswith("http")), "")
        r = max([1] + [int(m) for f in os.listdir(os.path.dirname(d)) + [x for a, _, b in os.walk(os.path.dirname(d)) for x in b] for m in re.findall(r"_(\d+)k\b", f.replace(".", " "))]); out.append({"type": typ, "id": i, "resolution": "%dk" % r, "plans": ou})
        md.append("| %s | %s | %s | %s | %s |" % (", ".join(ou), {"hdri": "Ciel", "texture": "Matière", "model": "Objet"}[typ], "[%s](%s)" % (L[0], url) if url else L[0], aut, lic))
json.dump({"poly_haven": out}, open(sys.argv[1], "w") if len(sys.argv) > 1 else sys.stdout, ensure_ascii=False, indent=1); print()
print("| Plan | Type | Élément | Auteur | Licence |\n|---|---|---|---|---|\n" + "\n".join(md))
