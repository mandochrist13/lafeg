"""licences.py : écrit LICENCES-SON.md à partir de ce que le mixage utilise vraiment (pistes/evenements.json), des recettes (sons/sons.json) et des fiches de provenance."""
import json, os, re, collections
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.normpath(H + "/.."); E = json.load(open(H + "/pistes/evenements.json")); S = json.load(open(H + "/sons/sons.json")); LOC = open(B + "/audio/LICENCES.md").read()
LIC = {"publicdomain/zero": "[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)", "publicdomain/mark": "[Domaine public (marque PDM 1.0)](https://creativecommons.org/publicdomain/mark/1.0/)", "licenses/by/4.0": "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)"}
USC = "USC Cinema / Sunset Editorial (archives numérisées par l'Université de Californie du Sud)"
def lic(u):
    k = next((v for q, v in LIC.items() if q in (u or "")), None); assert k, "licence non permise : %s" % u; return k
def fiche(src):
    """(titre, auteur, licence, page) d'une source : dl/son3_<nom> ou audio/<nom>"""
    if src.startswith("audio/"):
        n = src[6:]; m = re.search(r"^\| `%s` \| (.*?) \| (.*?) \| \[(.*?)\]\((.*?)\) \| (\S+) \|" % re.escape(n), LOC, re.M)
        if m: return m[1], m[2], lic(m[4]), m[5]
        p = open("%s/audio/%s/provenance.txt" % (B, n)).read(); q = lambda *c: next(x[1].strip() for x in (re.search(r"^(?:%s): (.*)$" % k, p, re.M) for k in c) if x); return q("title", "titre"), q("author", "auteur"), lic(q("licence_url")), q("page_url")
    d = json.load(open("%s/dl/son3_%s/provenance.json" % (B, src))); t = os.path.basename(d["titre"]).rsplit(".", 1)[0]; a = d.get("auteur") or USC
    return "%s (%s)" % (t, d["recueil"]), a, lic(d["licence"]), d["page"]
hms = lambda t: ("%.2f" % t).replace(".", ",")
qd = collections.defaultdict(list); fait = {}; ins = collections.defaultdict(list)
for e in E["tous"]:
    for f in e["fichiers"]:
        if f.startswith("notes/"): ins[f[6:]].append(e["t"]); continue
        if f.startswith("sons/"): n = os.path.basename(f)[:-4]; src, ft = S[n]["source"], S[n]["fait"]
        else: src, ft = ["audio/" + f.split("/")[2]], "tel quel, coupé et filtré"
        for s in src: qd[s].append((e["t"], e["nom"])); fait.setdefault(s, []).append(ft) if ft not in fait.get(s, []) else None
def moments(L):
    out = []
    for t, n in sorted(set(L)): out.append("%s s%s" % (hms(t), " (%s)" % n if n else ""))
    return " ; ".join(out[:7]) + (" ; … (%d fois en tout)" % len(out) if len(out) > 7 else "")
INS = dict(marimba="marimba (lames de bois) : les lampes, l'éclat de l'étoile", balafon_soft="balafon, maillets doux : une partie des lampes et des hublots", kalimba="kalimba : notre lampe", vibraphone_soft="vibraphone, maillets doux : le halo de l'étoile", handchimes="cloches à main : les vingt étoiles de laiton")
o = ["# Licences et provenance du son", "", "Film « Le port, la nuit » (96 s). Tableau écrit par `licences.py` à partir des sons réellement posés dans `mix.wav`. Tout est libre pour un usage public et commercial : domaine public, CC0 ou CC BY 4.0.", "", "**D'où vient chaque licence.** Archive.org et les instruments (GitHub) : lue le 26 décembre 2026 dans la fiche de la page citée. Freesound : reprise de la liste du projet `audio/LICENCES.md`, qui dit l'avoir lue sur la page de l'auteur le 25 décembre ; elle n'a **pas** été relue ici, car Freesound refuse la lecture automatique (erreur 403). Ces pages sont à ouvrir une fois à la main avant diffusion.", "",
 "## Mention obligatoire (une seule)", "", "À recopier au générique ou dans la description de la vidéo :", "", "> 'Passage Of Time' by Scott Buckley – released under CC-BY 4.0. www.scottbuckley.com.au (extrait monté)", "", "Licence relevée dans la fiche d'Internet Archive, déposée par un tiers ; la page de l'auteur (https://www.scottbuckley.com.au/library/passage-of-time/) a refusé la lecture automatique : à ouvrir une fois à la main avant diffusion, pour confirmer. Les musiques de Scott Buckley sont suivies par le système Content ID de YouTube : sans cette mention dans la description, une réclamation est probable.", "",
 "## Musique", "", "| Titre | Auteur | Licence | Page | Ce qui a été changé |", "|---|---|---|---|---|", "| Passage Of Time | Scott Buckley | %s | https://archive.org/details/passage-of-time | montée sur le film par `musique.py` ; ici, seul son niveau change (elle baisse quand la voix parle) |" % LIC["licenses/by/4.0"], "",
 "## Voix", "", "Phrases L01 à L10 du projet (`assets/voice/`), L09b remplacée par `L09b_plus.wav` et L03 par `L03_pause.wav` (une pause plus longue de 0,35 s). Aucun traitement au mixage, sauf le niveau.", "",
 "## Instruments (une vraie note enregistrée par lampe)", "", "Versilian Community Sample Library, Versilian Studios, %s, https://github.com/sgossner/VCSL. Notes accordées une à une sur la musique (si mineur)." % LIC["publicdomain/zero"], "", "| Instrument | Emploi | Nombre de notes | Premier et dernier instant |", "|---|---|---|---|"]
for k, L in sorted(ins.items()): o.append("| %s | %s | %d | %s s et %s s |" % (k.replace("_soft", " (doux)"), INS.get(k, ""), len(L), hms(min(L)), hms(max(L))))
o += ["", "## Bruitages et fonds", "", "| Où dans le film | Titre d'origine | Auteur ou archive | Licence | Page | Préparation |", "|---|---|---|---|---|---|"]
for s, L in sorted(qd.items(), key=lambda x: min(x[1])[0]): t, a, l, p = fiche(s); o.append("| %s | %s | %s | %s | %s | %s |" % tuple(q.replace("|", "/") for q in (moments(L), t, a, l, p, " / ".join(fait[s]))))
o += ["", "Aucune mention n'est exigée pour ces sons ; citer les auteurs reste un geste apprécié.", "", "## Ce qui est construit, et non enregistré", "",
 "- **Le tableau à volets** (66,91 ; 73,01 ; 75,96 s) : aucun enregistrement libre d'un vrai tableau de gare n'a été trouvé. La cascade est montée volet par volet, aux instants mêmes où les volets tombent à l'image, avec de vrais claquements de languette de cuir (roue de loterie).",
 "- **Les échos de salle et de port** : réverbération calculée (bruit décroissant filtré), ajoutée à presque tous les bruitages.",
 "- **Hauteurs changées** : la cloche du transmetteur (un vrai appareil de navire) est accordée sur la musique, son second coup est une quarte plus bas ; la corne est accordée et éloignée ; la porte vitrée est rendue petite ; le pont roulant suit la vitesse de la charge à l'image ; le navire est la salle des machines d'un bateau, une octave plus bas.",
 "- **Aucun son n'est fabriqué par synthétiseur.**", ""]
open(H + "/LICENCES-SON.md", "w").write("\n".join(o)); print("LICENCES-SON.md : %d sources, %d instruments" % (len(qd), len(ins)))
