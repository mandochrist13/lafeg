# Portrait d'Alain-Claude Kouakoua : extrait en 3D réaliste

24,5 s, 1920 × 1080, 24 images/s. Cinq plans calculés dans Blender 5.3 (moteur Cycles, sur processeur, sans carte
graphique), finis et étalonnés en Python, avec la voix off des portraits déjà livrés.

- [`SPEC.md`](SPEC.md) : le traitement, le découpage, les règles de réalisme.
- [`REVIEW.md`](REVIEW.md) : la revue, les mesures du fichier livré et les points à valider par la FEG.
- [`CREDITS.md`](CREDITS.md) : les sources et les licences.
- [`fiche/fiche-brief-video-3d.docx`](fiche/fiche-brief-video-3d.docx) : la fiche à remplir pour la prochaine demande.
- [`fiche/coulisses.jpg`](fiche/coulisses.jpg) et [`fiche/comparaison.jpg`](fiche/comparaison.jpg) : les étapes d'un plan, et le film dessiné
  face à la 3D.

## Les vidéos (`renders/`)

| Fichier | Usage |
|---|---|
| `FEG-portrait-Kouakoua-3D.mp4` | Version de référence |
| `FEG-portrait-Kouakoua-3D-sous-titres.mp4` | La même, sous-titrée dans la bande noire du bas |
| `FEG-portrait-Kouakoua-3D-whatsapp.mp4` | Copie sous-titrée légère, pour l'envoi par téléphone |

## Fichiers

| Fichier | Rôle |
|---|---|
| `plans/pN.py` | La scène du plan N : décor, matières, lumière, caméra, animation |
| `plans/pN_commun.py` | Ce que la scène, la finition et le son partagent : caméra, rythme des événements |
| `plans/pN_fini.py` | La finition du plan N : ciel, brume, halo, étalonnage (pour le plan 2 : `p2f_fini.py`, réglages du film) |
| `plans/pN.md` | Mode d'emploi du plan, réglages, points faibles connus |
| `tools/b3d.py` | Boîte à outils Blender (matières, dispersion, caméra, rendu, reprise) |
| `tools/finish.py` | Finition « cinéma » : brume volumétrique, halo, vignette, AgX, grain, cadre |
| `tools/reproj.py`, `tools/suite.py` | Débruitage dans le temps et images intermédiaires recalculées |
| `tools/contours.py`, `tools/zone.py` | Contours sans scintillement ; retouche d'une seule zone sans tout recalculer |
| `tools/retouches.py` | Dernières retouches sur les images finies des plans 3 et 5 |
| `tools/regul.py`, `tools/revue.py`, `tools/peau.py` | Contrôles : scintillement, fichier exporté, fidélité de la photo officielle |
| `tools/ph.py`, `elements.json` | Téléchargement des éléments libres de Poly Haven |
| `son/` | Voix, bruitages, musique, mixage, sous-titres ; `son/pistes/` garde les quatre pistes séparées ; `son/mention.ass` : la mention de la carte à la fin du film |
| `personnage/` | L'homme en costume vu de dos (création originale) et les scripts qui l'ont construit |
| `donnees/osm/` | Requêtes OpenStreetMap et trait de côte de Libreville |
| `montage.sh`, `livrer.sh` | Assemblage des 588 images avec le son ; les trois fichiers livrés |
| `fiche/` | La fiche de brief, la planche comparative et les coulisses |

## Reconstruire le film

Il faut Linux, Python 3.13, ffmpeg, les polices Carlito et Inter, 16 Go de mémoire et environ 15 Go de disque. Depuis ce dossier :

```bash
./installer.sh
```

```bash
./preparer.sh
```

Une épreuve rapide (images 1 et 120 du plan 1, petite taille) :

```bash
./ep.sh p1 1,120 960x402 8
```

Le calcul final d'un plan, puis sa finition (les réglages propres à chaque plan sont dans `plans/pN.md`) :

```bash
./rendu.sh p2 1-90 2 1600x670 12
```

```bash
venv/bin/python tools/suite.py p2f 1-90 final/p2 fini/p2 --mode fixe --jobs 3
```

Le plan 3 s'ouvre sur la dernière image du plan 2, vue en reflet dans un verre de lunettes. Il faut donc finir le plan 2
d'abord, puis fabriquer ce reflet :

```bash
venv/bin/python plans/p3_carte.py fini/p2/fini_0090.png
```

Quand les cinq plans sont finis, il reste les dernières retouches des plans 3 et 5, à faire une seule fois : étape 4 de
`plans/p3.md`.

Le son est prêt : `son/pistes/mixage.flac`, avec les quatre pistes séparées (voix, ambiances, bruitages, musique). Pour
le modifier, le plus simple est de partir de ces pistes. `son/mix.py` refait tout depuis les enregistrements cités dans
`CREDITS.md`, mais il attend des extraits déjà découpés et nettoyés dans `audio/`, qui ne sont pas fournis ici :

```bash
venv/bin/python son/voix.py
```

```bash
venv/bin/python son/mix.py --musique son/musique.flac --sortie out/son.wav --pistes out/pistes
```

Les trois vidéos livrées :

```bash
./livrer.sh
```

Le calcul est protégé : il attend qu'il y ait assez de mémoire, garde les images déjà faites et reprend tout seul.
Un plan se corrige sans refaire les autres.
