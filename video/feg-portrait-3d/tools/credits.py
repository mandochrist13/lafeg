"""credits.py <sortie.md> : écrit CREDITS.md d'après ce que les scènes et les mixages appellent réellement
(lib/*/SOURCE.txt, audio/index*.json, son/mix.py, son-complet/mix.py). Les textes propres à chaque plan viennent de credits_plans.json."""
import os, re, glob, json, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"; SC = next((d for d in ("son2", "son-complet") if os.path.isdir(B + d)), None)
FILM = [x for x, _ in json.load(open(B + SC + "/montage.json"))["plans"]] if SC else ["p1", "p2", "p3", "p4", "p5"]; PLAN = lambda p: re.match(r"([pn]\d+[abc]?)", os.path.basename(p)).group(1)
T = {p: "" for p in FILM}
for p in glob.glob(B + "plans/[pn][0-9]*.py"):
    if PLAN(p) in T and not re.search(r"essai|inspec|_vue|_test|p1x|p5_mur|p5_fetch\.|p3_bloc|n7_carte", p): T[PLAN(p)] += open(p, encoding="utf8").read()
def source(d):
    L = open(d, encoding="utf8").read().strip().splitlines(); f = lambda k: next((x.split(":", 1)[1].strip() for x in L if x.startswith(k)), "?"); return L[0], f("Auteur"), f("Licence"), next((x for x in L if x.startswith("http")), "")
REEL = {"syferfontein_0d_clear_puresky": ["p4", "n8"]}      # n3 le nomme sans s'en servir ; n8 reprend le ciel de p4
ordre = lambda ou: ", ".join(sorted(ou, key=FILM.index)); lignes = []
for typ, nom in (("hdri", "Ciel"), ("texture", "Matière"), ("ambientcg", "Matière"), ("model", "Objet")):
    for d in sorted(glob.glob(B + "lib/%s/*/SOURCE.txt" % typ)):
        i = d.split("/")[-2]; ou = [p for p, s in T.items() if re.search(r"\b%s\b" % re.escape(i) if typ == "ambientcg" else r"[\"'/(]%s[\"'/_)]" % re.escape(i), s)]; ou = [p for p in REEL.get(i, ou) if p in FILM]
        if ou and not re.match(r"[pn]\d+[abc]?_", i): t, a, l, u = source(d); lignes.append("| %s | %s | %s | %s | %s |" % (ordre(ou), nom, "[%s](%s)" % (t, u) if u else t, a, l))
A = {}
for f in ("audio/index.json", "audio/index-complet.json"):
    if os.path.exists(B + f): A.update({k: v for k, v in json.load(open(B + f, encoding="utf8")).items() if isinstance(v, dict)})
M = {"extrait": open(B + "son/mix.py", encoding="utf8").read(), "film": open(B + SC + "/mix.py", encoding="utf8").read() if SC else ""}
LIC = {"publicdomain/zero": "CC0 1.0", "publicdomain/mark": "Domaine public", "licenses/by/4.0": "CC BY 4.0", "licenses/by/3.0": "CC BY 3.0"}
PRISE = {"foret-bobiri": "Samuel Kudjodzi, prise de son d'Abigail Baffoe", "foret-aube-atwea": "Samuel Kudjodzi, prise de son d'Emmanuel Baffoe"}      # d'après audio/LICENCES.md
MANQ = set(json.load(open(B + SC + "/sons_absents.json"))) if SC and os.path.exists(B + SC + "/sons_absents.json") else set(); UTIL = json.load(open(B + SC + "/sons_utilises.json")) if SC and os.path.exists(B + SC + "/sons_utilises.json") else None
def cite(n, s): return re.search(r"[\"']%s(_pret[^\"']*)?[\"']" % re.escape(n), s) is not None
sons, by = [], []
for n in sorted(A):
    ou = [k for k, s in M.items() if (n in UTIL if k == "film" and UTIL is not None else cite(n, s))]
    if not ou: continue
    a = A[n]; l = next((v for k, v in LIC.items() if k in a["lic"]), a["lic"]); sons.append("| %s | [%s](%s) | %s | %s | %s |" % (a.get("cat", "Bruitage").replace("En plus de la demande (plans 4 et 5)", "Mer et électricité"), a["title"].replace("|", "/"), a["url"], PRISE.get(n, a["author"]), l, " et ".join(ou)))
    if "BY" in l: by.append("> « %s » par %s, %s, %s, son coupé et mixé." % (a["title"], a["author"], l, a["url"]))
X = json.load(open(B + "tools/credits_plans.json", encoding="utf8")) if os.path.exists(B + "tools/credits_plans.json") else {"images": [], "creations": "", "polices": [], "cartes": ""}
tab = lambda L: "\n".join("| " + " | ".join(x) + " |" for x in L)
open(sys.argv[1], "w", encoding="utf8").write("""# Crédits et sources

Les plans sont nommés comme dans le projet : `p1` à `p5` viennent de l'extrait, `n1` à `n10` ont été faits pour le film complet.

## À afficher ou à reprendre en publication

La mention « Cartes : © les contributeurs d'OpenStreetMap, openstreetmap.org/copyright » s'affiche pendant le plan de la
maquette (de 50 à 54 s), dans la bande noire du haut : ne pas la couper. À recopier aussi dans la description de la vidéo :

> Cartes : © les contributeurs d'OpenStreetMap, licence ODbL, openstreetmap.org/copyright. Relief : GMTED2010 et SRTM,
> U.S. Geological Survey. Images et voix de synthèse.
%s
%s

## Images de la FEG et des sociétés

| Élément | Fichier | Source |
|---|---|---|
%s

Le visage du président n'est jamais recréé en 3D. L'homme vu de dos (`p2`, `n9a`, `n9c`, `n10b`) est un personnage de synthèse générique.

## Décors, matières et objets

| Plan | Type | Élément | Auteur | Licence |
|---|---|---|---|---|
%s

%s

%s

## Polices

| Police | Où | Droits |
|---|---|---|
%s

## Son

- **Voix** : voix de synthèse Gemini TTS (voix « Sadaltager »). Phrases des deux portraits déjà livrés, coupées et remontées ;
  trois phrases dites à nouveau pour le film complet. Dans la première, une liaison fautive (« croi-z-imprenables ») a été retirée.
- **Musique** : « Epic Vista », John Bartmann, CC0 1.0,
  https://freemusicarchive.org/music/John_Bartmann/making-soundtracks-is-easy/epic-vista-moving-orchestral-electronic-commercial-soundtrack-music/,
  remontée pour ce film.

| Type | Son | Auteur | Licence | Où |
|---|---|---|---|---|
%s

## Outils

Blender 5.3 (GPL), moteur Cycles et débruiteur Open Image Denoise, transformation de couleur AgX, MakeHuman / MPFB, OpenCV, ffmpeg.
""" % ("\n" + "\n".join(by) + "\n" if by else "", ("Ce son demande à être cité" if len(by) == 1 else "Ces sons demandent à être cités") + " ; les autres sons, les matières et les objets n'obligent à aucune mention." if by else "Pour la musique, les bruitages, les matières et les objets, aucune mention n'est obligatoire : ils sont en CC0 ou dans le\ndomaine public. Citer les auteurs reste un geste apprécié.", tab(X["images"]), "\n".join(lignes), X["creations"], X["cartes"], tab(X["polices"]), "\n".join(sons)))
print(len(lignes), "éléments,", len(sons), "sons ; licences :", sorted({x.split("|")[-2].strip() for x in lignes} | {x.split("|")[-3].strip() for x in sons}), "; à citer :", len(by))
