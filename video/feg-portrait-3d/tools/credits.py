"""credits.py <sortie.md> : écrit CREDITS.md d'après ce que les scènes et le mixage appellent réellement (lib/*/SOURCE.txt, audio/index.json, son/mix.py)."""
import os, re, glob, json, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"; T = {os.path.basename(p)[:2]: "" for p in glob.glob(B + "plans/p[1-5].py")}
for p in glob.glob(B + "plans/p[1-5]*.py"):
    if not any(k in p for k in ("essai", "p1x", "p5_mur", "p5_fetch.", "p3_bloc")): T[os.path.basename(p)[:2]] += open(p).read()
def source(d):
    L = open(d).read().strip().splitlines(); f = lambda k: next((x.split(":", 1)[1].strip() for x in L if x.startswith(k)), None); return L[0], f("Auteur"), f("Licence"), next((x for x in L if x.startswith("http")), "")
def auteurs(d): L = open(d).read().splitlines(); return next((x.split(":", 1)[1].strip() for x in L if x.startswith("Auteur")), "?")
lignes = []
for typ, nom in (("hdri", "Ciel"), ("texture", "Matière"), ("model", "Objet")):
    for d in sorted(glob.glob(B + "lib/%s/*/SOURCE.txt" % typ)):
        i = d.split("/")[-2]; ou = sorted(p for p, s in T.items() if re.search(r"[\"'/(]%s[\"'/_)]" % re.escape(i), s))
        if ou and not i.startswith(("p2_", "p3_")): t, _, l, u = source(d); lignes.append("| %s | %s | [%s](%s) | %s | %s |" % (", ".join(ou), nom, t, u, auteurs(d), l))
for d in sorted(glob.glob(B + "lib/ambientcg/*/SOURCE.txt")):
    i = d.split("/")[-2]; ou = sorted(p for p, s in T.items() if re.search(r"\b%s\b" % re.escape(i), s))
    if ou: t, _, l, u = source(d); lignes.append("| %s | Matière | [%s](%s) | %s | %s |" % (", ".join(ou), t, u, auteurs(d), l))
A = json.load(open(B + "audio/index.json")); M = open(B + "son/mix.py").read(); noms = sorted({n for n in A if re.search(r"[\"']%s(_pret[^\"']*)?[\"']" % re.escape(n), M)}); sons = []; LIC = {"publicdomain/zero": "CC0 1.0", "publicdomain/mark": "Domaine public"}
for n in noms: a = A[n]; l = next((v for k, v in LIC.items() if k in a["lic"]), a["lic"]); sons.append("| %s | [%s](%s) | %s | %s |" % (a["cat"].replace("En plus de la demande (plans 4 et 5)", "Mer et électricité"), a["title"].replace("|", "/"), a["url"], a["author"], l))
open(sys.argv[1], "w").write("""# Crédits et sources

## À afficher ou à reprendre en publication

- **Plan de Libreville** : « © les contributeurs d'OpenStreetMap ». La mention est à l'écran pendant tout le plan.
- Rien d'autre n'est obligatoire : la musique, les bruitages, les matières et les objets sont tous en CC0 ou dans le
  domaine public. Citer les auteurs reste un geste apprécié.

## Images de la FEG

| Élément | Fichier | Source |
|---|---|---|
| Portrait dans le cadre (plan 3) | `public/images/président2.png` | Site de la FEG. La photo est imprimée dans le cadre, sans retouche du visage. |
| Logo FEG (plans 3 et 5) | `video/feg-portrait-kit/assets/img/feg-logo*.png` | Logo de la FEG, mis en relief. |

Le visage du président n'est jamais recréé en 3D. La plaque du bureau (« Alain-Claude KOUAKOUA, Président de la FEG »)
s'inspire de la plaque visible sur une photo du site de la FEG. Les lunettes sont une création originale d'après la même
photo. L'homme vu de dos (plan 2) est une silhouette générique.

## Décors, matières et objets

| Plan | Type | Élément | Auteur | Licence |
|---|---|---|---|---|
%s

La forteresse, la forêt, la porte, la salle, les lunettes, la plaque, les lettres et les bâtiments sont modélisés pour ce
film. Le corps du personnage vient de MakeHuman / MPFB (CC0) ; son costume est une création originale.

**Libreville** : rues, rivage et emprises des bâtiments d'OpenStreetMap (ODbL 1.0, https://www.openstreetmap.org/copyright) ;
relief des Terrain Tiles (projet Tilezen, hébergement AWS), données SRTM (NASA, USGS) et ETOPO1 (NOAA). La hauteur et les
façades des bâtiments sont inventées, comme les grues : le plan évoque la ville, il ne la documente pas.

## Son

- **Voix** : voix de synthèse Gemini TTS (voix « Sadaltager »), prises C01, C02, C03 et C10 du portrait court et L23 du
  portrait long, sans modification.
- **Musique** : « Epic Vista », John Bartmann, CC0 1.0,
  https://freemusicarchive.org/music/John_Bartmann/making-soundtracks-is-easy/epic-vista-moving-orchestral-electronic-commercial-soundtrack-music/,
  raccourcie et remontée pour ce film.

| Type | Son | Auteur | Licence |
|---|---|---|---|
%s

## Outils

Blender 5.3 (GPL), moteur Cycles et débruiteur Open Image Denoise, transformation de couleur AgX, OpenCV, ffmpeg.
""" % ("\n".join(lignes), "\n".join(sons)))
print(len(lignes), "éléments,", len(sons), "sons ; licences :", sorted({x.split("|")[-2].strip() for x in lignes + sons}))
