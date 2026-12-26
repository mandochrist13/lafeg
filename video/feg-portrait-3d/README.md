# Portrait d'Alain-Claude Kouakoua, en 3D réaliste

Le film complet : 79,5 s (78,5 s de film, puis un fondu et le silence), 1920 × 1080, 24 images/s, seize plans calculés dans Blender 5.3 (moteur Cycles, sur processeur,
sans carte graphique), finis et étalonnés en Python, avec voix off, musique, bruitages et sous-titres. L'extrait de 24,5 s
qui l'a précédé est gardé à côté, sans changement.

- [`SPEC-complet.md`](SPEC-complet.md) et [`fiches/`](fiches/) : le récit, le découpage à l'image près, une fiche par plan.
- [`SPEC.md`](SPEC.md) : les règles de réalisme, valables pour tous les plans.
- [`REVIEW.md`](REVIEW.md) : la revue, les mesures du fichier livré et les points à valider par la FEG.
- [`CREDITS.md`](CREDITS.md) : les sources et les licences, avec le texte à recopier en publication.
- [`fiche/planche-film-complet.jpg`](fiche/planche-film-complet.jpg) : une image par plan, avec la phrase dite.
- [`fiche/fiche-brief-video-3d.docx`](fiche/fiche-brief-video-3d.docx) : la fiche à remplir pour la prochaine demande.

## Les vidéos (`renders/`)

| Fichier | Usage |
|---|---|
| `FEG-portrait-Kouakoua-3D-complet.mp4` | Film complet, version de référence |
| `FEG-portrait-Kouakoua-3D-complet-sous-titres.mp4` | Le même, sous-titré dans la bande noire du bas |
| `FEG-portrait-Kouakoua-3D-complet-whatsapp.mp4` | Copie sous-titrée légère, pour l'envoi par téléphone |
| `FEG-portrait-Kouakoua-3D-complet-variante-prudente.mp4`, `-sous-titres.mp4`, `-whatsapp.mp4` | La variante prudente : le même film sans la phrase « Un homme en a pris le contrôle », à diffuser tant que la clôture de la vente de Colas Gabon n'est pas prouvée |
| `FEG-portrait-Kouakoua-3D.mp4`, `-sous-titres.mp4`, `-whatsapp.mp4` | L'extrait de 24,5 s, gardé pour mémoire : ne plus l'utiliser (voir `REVIEW.md`) |

## Les plans

Les plans `p1` à `p5` viennent de l'extrait ; `n1` à `n10` ont été construits pour le film complet. Dans `p2` et `p3`, la chaîne et
les anneaux de fer de la porte ont été retirés pour le film complet : l'extrait, lui, les montre encore. L'ordre et les durées
sont dans `son-complet/montage.json`.

| Plan | Début | Durée | Ce qu'on voit | Images calculées en 3D | Temps de calcul |
|---|---|---|---|---|---|
| `p1` | 0,00 s | 5,00 s (120 images) | La forteresse à l'aube, vue du ciel | 38 | 29 min |
| `n1` | 5,00 s | 4,00 s (96 images) | COLAS GABON gravé au-dessus de la porte | 49 | 57 min |
| `p2` | 9,00 s | 3,75 s (90 images) | La porte s'ouvre devant un homme de dos | 46 | 1 h 01 |
| `p3` | 12,75 s | 5,50 s (132 images) | Les lunettes, puis la photo officielle dans son cadre | 132 | 2 h 39 |
| `n2` | 18,25 s | 4,71 s (113 images) | La montre remonte le temps, sans s'arrêter sur une année | 113 | 40 min |
| `n3` | 22,96 s | 5,75 s (138 images) | Le camion de Mika Transports démarre sur la piste | 138 | 1 h 48 |
| `n4` | 28,71 s | 3,21 s (77 images) | Le rouleau de Mika Services, la nuit | 74 | 1 h 00 |
| `n5` | 31,92 s | 5,08 s (122 images) | La brume s'ouvre sur Lambaréné | 85 | 24 min |
| `n6` | 37,00 s | 6,38 s (153 images) | Les huit plaques, puis HOLDING ACK | 153 | 1 h 16 |
| `n7` | 43,38 s | 6,38 s (153 images) | Près de mille casques et l'ombre des familles, vus d'en haut | 44 | 39 min |
| `n8` | 49,75 s | 4,46 s (107 images) | Trois chantiers en maquette : Acaé, échangeur, front de mer | 93 | 43 min |
| `p4` | 54,21 s | 4,50 s (108 images) | Libreville s'allume, vue de la mer | 5 | 8 min |
| `n9a` | 58,71 s | 4,46 s (107 images) | Au pupitre, les micros s'allument dans la salle | 137 | 29 min |
| `n9c` | 63,17 s | 3,21 s (77 images) | Les 258 feuilles mènent à la porte ouverte | 77 | 1 h 54 |
| `n10b` | 66,38 s | 6,38 s (153 images) | Le pays devient drapeau : forêt, sable, mer | 56 | 16 min |
| `p5` | 72,75 s | 5,75 s (138 images) | Le nom en lettres de laiton | 56 | 2 h 22 |

1884 images dans le film, 1296 calculées en 3D, environ 17 heures de calcul sur une machine à quatre cœurs, sans carte graphique.

Plus de calculs que d'images dans `n9a` : des éléments (l'homme, le décor) y sont calculés séparément, puis réunis.

## Fichiers

| Fichier | Rôle |
|---|---|
| `plans/X.py` | La scène du plan X : décor, matières, lumière, caméra, animation |
| `plans/X_commun.py` | Ce que la scène, la finition et le son partagent : caméra, instants des événements |
| `plans/X_fini.py` | La finition : ciel, brume, halo, étalonnage |
| `plans/X_*.py` | Les préparations propres au plan (cartes, matières, personnages, tissu…) |
| `plans/X.md` | Mode d'emploi du plan, commandes exactes du rendu final, points faibles connus |
| `plans/RETOUCHES.md` | Les corrections faites sur les images finies, sans calcul 3D : outil, ordre, images concernées |
| `legendes.py` | Les trois dates qui roulent à l'image comme le compteur de la montre (2009, 2012, 2026) ; la première remonte depuis 2026 ; à lancer avant `film.py` |
| `film.py` | Assemble les images finies et le son d'après `son-complet/montage.json` ; `--brouillon` accepte les images manquantes |
| `film_livrer.sh` | Les trois fichiers du film complet |
| `film_variante.sh` | Les trois fichiers de la variante prudente, après `film_livrer.sh` ; son mixage et ses sous-titres sont dans `son-complet/variante/` |
| `film_sans_annee.sh`, `tools/sans_annee_*.py` | Le retrait de l'année 1959 (26 décembre 2026) : montre, compteur, voix, puis les six fichiers. À relancer si le film est réassemblé avec `film.py` |
| `son-complet/` | Voix, mixage, musique, sous-titres du film complet ; `son-complet/pistes/` garde les quatre pistes séparées |
| `tools/revue_film.py` | Contrôle du fichier exporté : cadence, volume, coupes, sauts, éclairs, planches |
| `tools/flux/` | Les enchaînements qui ont servi à construire, critiquer, corriger et revoir les plans |
| `rendus/` | Les commandes exactes du rendu final de chaque plan, dans l'ordre où elles ont été lancées |
| `montage.sh`, `livrer.sh`, `son/` | Les mêmes étapes pour l'extrait |
| `tools/`, `personnage/`, `donnees/` | Boîte à outils ; homme en costume vu de dos, familles et public (créations du film) ; polices libres, requêtes cartographiques, origine et découpe de chaque son |

## Reconstruire le film

Il faut Linux, Python 3.13, ffmpeg, les polices Carlito et Inter, 16 Go de mémoire et environ 40 Go de disque. Depuis ce
dossier :

```bash
./installer.sh
```

```bash
./preparer.sh
```

```bash
./preparer_complet.sh
```

Ces deux scripts téléchargent ou recalculent les cartes, les matières et les objets de chaque plan (environ une demi-heure). Ils
reprennent les étapes faites pendant la fabrication, mais l'enchaînement complet n'a pas été rejoué sur une machine neuve.

Une épreuve rapide (deux images d'un plan, petite taille) :

```bash
./ep.sh n2 26,100 960x402 8
```

Le calcul final d'un plan, puis sa finition, se lancent avec les commandes données dans `rendus/` et dans `plans/X.md`.
Viennent ensuite les retouches de `plans/RETOUCHES.md`. Quand les images des seize plans sont dans `fini/` :

```bash
venv/bin/python legendes.py n5 n6 n10b
```

```bash
venv/bin/python film.py --sortie renders/essai.mp4
```

```bash
./film_livrer.sh
```

```bash
./film_variante.sh
```

Le son est prêt : `son-complet/pistes/mixage.flac`, avec les quatre pistes séparées (voix, ambiances, bruitages, musique).
`son-complet/mix.py` refait tout depuis les enregistrements cités dans `CREDITS.md`, mais il attend des extraits déjà
découpés et nettoyés dans `audio/`, qui ne sont pas fournis ici.

Le calcul est protégé : il attend qu'il y ait assez de mémoire, garde les images déjà faites et reprend tout seul.
Un plan se corrige sans refaire les autres.
