# BGFIBourse, « Le port, la nuit », en 3D réaliste

La nouvelle version du film BGFIBourse : 96 s, 1920 × 1080, 24 images/s, dix-neuf plans calculés dans Blender 5.3 (moteur Cycles, sur
processeur, sans carte graphique), finis et étalonnés en Python, avec voix off, musique, bruitages et sous-titres. Mêmes faits et même voix (à deux mots et une
pause près) que le film [`bgfi-bourse-lumiere`](../bgfi-bourse-lumiere/), gardé à côté sans changement ; toutes les images sont nouvelles.

- [`SPEC.md`](SPEC.md) : l'idée, les règles, ce que chaque chose représente, le découpage plan par plan.
- [`REVIEW.md`](REVIEW.md) : **les points à valider par BGFIBourse avant diffusion**, puis la revue et les mesures du fichier livré.
- [`CREDITS.md`](CREDITS.md) : les sources et les licences, avec le texte à recopier en publication.
- [`recit/`](recit/) : la vérification des faits, source par source, et le traitement complet.

## Les vidéos (`renders/`)

| Fichier | Usage |
|---|---|
| `BGFIBourse-le-port-la-nuit-3D.mp4` | Le film, version de référence |
| `BGFIBourse-le-port-la-nuit-3D-sous-titres.mp4` | Le même, sous-titré dans la bande noire du bas : pour un écran sans le son |
| `BGFIBourse-le-port-la-nuit-3D-whatsapp.mp4` | Copie sous-titrée légère, pour l'envoi par téléphone |
| `BGFIBourse-le-port-la-nuit-3D-couverture.jpg` | Image de couverture pour une publication : la vidéo s'ouvre sur du noir |

## Les plans

| Plan | Début | Durée | Ce qu'on voit | Images calculées en 3D | Temps de calcul |
|---|---|---|---|---|---|
| `A01` | 0,00 s | 5,75 s (138 images) | Un ciel plein d'étoiles ; une onde le traverse : c'était de l'eau | aucune | calcul direct en Python |
| `A02` | 5,75 s | 4,00 s (96 images) | Au bout du ponton, une lampe et sa plaque : ÉPARGNE | 49 | 33 min |
| `A03` | 9,75 s | 9,75 s (234 images) | Une lampe seule, puis toute la rive : l'usine, la route, les logements | 64 | 1 h 33 |
| `A04` | 19,50 s | 6,50 s (156 images) | L'Afrique centrale vue de très haut : six pays, un marché, BVMAC, Douala | aucune | calcul direct en Python |
| `A05` | 26,00 s | 5,50 s (132 images) | L'entrée du port : INTERMÉDIAIRE AGRÉÉ, COSUMAF, le régulateur | 67 | 33 min |
| `A06` | 31,50 s | 5,50 s (132 images) | L'étoile est un phare, et il porte un nom : BGFIBourse | 134 | 34 min |
| `A07` | 37,00 s | 2,50 s (60 images) | À bord, la plaque « Agréée par la COSUMAF depuis 2006 » | 120 | 25 min |
| `A08` | 39,50 s | 3,25 s (78 images) | Le transmetteur d'ordres du navire : ACHAT, VENTE | 78 | 39 min |
| `A09` | 42,75 s | 2,25 s (54 images) | Le mur de casiers vitrés, sous le mot CONSERVATION : la plaque TITRE est rangée, la porte se ferme | 54 | 46 min |
| `A10` | 45,00 s | 4,50 s (108 images) | La grande optique du phare rassemble les petites lumières : les OPC | 42 | 33 min |
| `A11` | 49,50 s | 2,50 s (60 images) | La carte marine et ses trois routes : le conseil | 60 | 15 min |
| `A12` | 52,00 s | 6,25 s (150 images) | La levée : 1 612 lampes sous le portique, une par milliard | 69 | 51 min |
| `A13` | 58,25 s | 3,25 s (78 images) | Vingt étoiles de laiton dans la pierre du quai | 1 | 6 min |
| `A14` | 61,50 s | 8,00 s (192 images) | Le navire BGFI Holding Corporation entre au port : 45,32 milliards | 25 | 14 min |
| `A15` | 69,50 s | 2,75 s (66 images) | Vingt-quatre hublots, vingt-quatre tissus : 24 pays | 12 | 25 min |
| `A16` | 72,25 s | 7,00 s (168 images) | La même fenêtre, à l'aube : 100,836 milliards, 125,17 % | 9 | 3 min |
| `A17` | 79,25 s | 3,00 s (72 images) | Le pont vu du ciel : huit conteneurs ouverts sur soixante-dix | 72 | 33 min |
| `A18` | 82,25 s | 3,75 s (90 images) | Le jour se lève sur la côte | 38 | 51 min |
| `A19` | 86,00 s | 10,00 s (240 images) | Vue du ciel, la côte devient le logo | aucune | calcul direct en Python |

2304 images dans le film, 894 calculées en 3D, environ 8 h 53 de calcul sur une machine à quatre cœurs, sans carte graphique, occupée en même temps par
d'autres tâches. Les images sautées sont reconstruites à partir de leurs voisines (`tools/milieu.py`, `tools/milieu_eau.py`), et beaucoup de choses sont
ajoutées en finition, sans calcul 3D : l'étoile et ses faisceaux, le ciel, les reflets des lampes, la brume. `A01`, `A04` et `A19` sont calculés
directement en Python.

## Fichiers

| Fichier | Rôle |
|---|---|
| `plans/bf_commun.py` | Ce que tous les plans partagent : l'horloge de l'étoile, les mots de la voix, les couleurs, la géographie |
| `plans/bf_aNN.py` | La scène du plan NN : décor, matières, lumière, caméra, animation |
| `plans/bf_aNN_fini.py`, `_film.py` | La finition : ciel, étoile, reflets, brume, étalonnage |
| `plans/bf_aNN.md` | Mode d'emploi du plan, commandes exactes du rendu final, points faibles connus |
| `plans/bf_*.py` (autres) | Les objets partagés : fanal, navire, phare, portique, quai, bateau pilote, lentille, mer, tableau à volets |
| `film_bf.py`, `film_livrer_bf.sh` | Assemblent les images et le son ; les trois fichiers livrés |
| `son/` | Montage du son, sous-titres, licences ; `son/pistes/` garde les quatre pistes séparées (voix, musique, bruitages, ambiances) |
| `tools/` | Boîte à outils : rendu, finition, images reconstruites, contrôles |
| `rendus/` | Les commandes exactes des rendus finaux, dans l'ordre où elles ont été lancées |

## Reconstruire ou corriger

La même installation que le portrait 3D (voir [`../feg-portrait-3d/README.md`](../feg-portrait-3d/README.md)) : Linux, Python 3.13, ffmpeg, 16 Go de mémoire, environ 40 Go de
disque. Les matières, les objets et les données de la NASA se retéléchargent depuis les pages citées dans `CREDITS.md` ; ils ne sont pas fournis ici, et
les scripts gardent des chemins de la machine de fabrication. Un plan se corrige sans refaire les autres, et beaucoup de réglages (lumière, couleurs,
horaires des lampes) se font en finition, sans recalcul 3D : c'est écrit dans chaque `plans/bf_aNN.md`.
