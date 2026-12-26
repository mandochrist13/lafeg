# bf_a10 « La lentille » (45,00 → 49,50 s, 108 images)

Le cœur du phare : une optique de Fresnel tournante en vrai verre ; dans ses anneaux, les petites lampes de chacun ; face à nous, elles ne font plus qu'une lumière blanche. « OPC » sur le socle, deux professionnels règlent la machine. Aucun nom, aucun signe sur eux. Dehors, une rive sombre et ses petites lampes, toutes à terre.

| Fichier | Rôle |
|---|---|
| `bf_lentille.py` | l'optique : `profils()` calcule les anneaux (réfraction exacte), `optique()` le verre et l'armature, `grappe()` les 460 petites lampes et le cœur blanc, `socle()` les galets et la paroi où le mot est gravé. `python3 plans/bf_lentille.py` trace les rayons dans la section et dessine `bgfi/lentille_profils.png` |
| `bf_a10.py` | la scène : lentille réglée sur l'horloge (`K.angle`), chambre de veille, lumières, gestes (`geste(t)`), caméra (`cam_x`, `ZCAM`) |
| `bf_a10_fini.py` | la rive d'en face (`rive`), ses petites lampes et leurs reflets (`lampes`, `balayage` : elles brillent quand le faisceau passe), étoiles, air, éclat, blanc de la fin (à partir de 49,06 s) |
| `bf_a10_lentille.py` | la même scène, seule la fenêtre de l'optique est calculée (tout ce qui tourne : verre, armature, galets) |
| `bf_a10_film.py` | la suite : refait les images sautées, pose la fenêtre de l'optique, finit, range dans `fini/bf_a10/` |
| `bf_a10_rendu.sh` | le rendu final complet, dans l'ordre |
| `bf_gardiens_fab.py`, `.sh` | les deux personnes → `lib/bl/gens_gardien.npz`, `gens_gardienne.npz` (déjà faites ; à refaire seulement pour changer un geste) |

## Le rendu final

    cd $B && setsid nohup ./plans/bf_a10_rendu.sh 1600x670 12 > out/bf_a10_rendu.log 2>&1 &

Ce que fait ce script (il reprend où il s'est arrêté si on le relance) :
1. 42 images entières (`./rendu.sh bf_a10 …`, pas 4) : une sur quatre (1, 5, 9 … 105, 108), et une sur deux pendant l'éclat (39 à 47, la pièce blanchit vite) et pendant les gestes (59 à 99, les têtes bougent d'un demi-pixel par image) ;
2. aux 66 autres instants (`./rendu.sh bf_a10_lentille 1-108 1 …`), seulement la fenêtre de l'optique (39 % de la largeur, 82 % de la hauteur). L'optique tourne de 1,25 degré par image : elle est donc calculée à **toutes** les images. Les images entières y sont marquées par des fichiers vides, pour être sautées ;
3. `bf_a10_film.py 1-108 --part 0/2` et `1/2` : la pièce et les gens des images sautées sont recalés à partir des deux images entières voisines (`tools/milieu.py`, après avoir égalisé leur clarté : pendant l'éclat, la pièce blanchit vite), la fenêtre de l'optique est posée dessus (bord fondu sur 12 pixels), les contours refaits sont fondus sur un pixel comme dans une image calculée (`LISSE` .65), puis la finition.

Ne pas utiliser `tools/suivi.py` pour ce plan : il ne connaît pas la fenêtre de l'optique et efface les images brutes.
Refaire seulement la finition : `venv/bin/python plans/bf_a10_film.py 1-108 --force`.

## Coût
Mesuré à 1600x670, 12 échantillons (temps de processeur, qui ne dépend presque pas de la charge ; divisé par quatre, c'est la durée au mieux, quand les quatre cœurs sont libres : calculé, pas mesuré) :

| | temps de processeur | au mieux (÷ 4) | à 6 h, machine chargée (14 à 22 calculs en attente) |
|---|---|---|---|
| image entière (5 mesurées : 1, 34, 45, 81, 83) | 82 à 91 s | 21 à 23 s | 78 à 145 s |
| fenêtre de l'optique (2 mesurées : 36, 46) | 53 s | 13 s | 75 à 90 s |
| recalage et finition, par image | 5 s | | 10 s |

Le plan entier : 42 x 87 + 66 x 53 = 7 150 s de processeur, soit 30 min au mieux (40 min si on calculait les 108 images entières). Mémoire : 2,1 Go.
Tout calculer en entier, sans recalage : `./rendu.sh bf_a10 1-108 1 1600x670 12` puis `venv/bin/python plans/bf_a10_film.py 1-108`.

## Réglages utiles (variables d'environnement)
`COEUR` 34 (cœur blanc à l'éclat fort), `COEUR0` 5 (ailleurs : les anneaux restent visibles), `NL` 460 lampes, `RG` .60 m (rayon de la grappe), `FEU` 230 W (lumière chaude), `FILET` 480 W (filet de lumière sur les deux personnes seulement), `FEUB` 1050 W (la pièce blanchit à l'éclat), `CIEL` 3,1, `FLOU` .40 ; en finition `EXPO` .30, `BRUME` .004.

## Ce qui a été vérifié
- Mouvement autour de l'éclat fort : 24 images de suite (34 à 57), `epreuves/bf_a10_mvt/mvt.mp4` et `planche.jpg` (scène d'avant les dernières retouches : tringle du levier, fond de l'optique en laiton, reflets du pied calmés).
- Gestes et reste du plan, scène définitive : une image sur quatre de 60 à 100, `epreuves/bf_a10_geste/planche.jpg` ; les mains restent sur le volant et sur le levier.
- Blanc de la fin : aperçu `bgfi/a10_c4.jpg` (97 à 108, avec l'image 100 pour fond ; `bgfi/a10_blanc.py`). Il naît au cœur du grand panneau à 49,08 s ; tout est blanc de 106 à 108.
- Assemblage en deux couches, en taille finale : image 83 refaite à partir de 81 et 85, comparée à la vraie (écart moyen 0,5 sur 255 ; les visages, qui bougent, étaient un peu doublés : d'où une image entière sur deux pendant les gestes : ce pas serré n'a pas été comparé à une vraie image). Couche seule essayée sur l'image 46 : aucun raccord visible.
- Quatre images en taille finale : `bgfi/essai_a10.jpg` (1, 34, 45, 83).

## Pas encore vérifié, points faibles
- `bf_a10_rendu.sh` n'a jamais été lancé d'un bout à l'autre ; ses trois étapes ont été essayées séparément.
- Vers 47,6 s (image 64), entre deux éclats, l'optique est sombre pendant quelques images : c'est l'horloge du film.
- Une tache noire en forme de feuille dans le panneau de gauche (images 1 et 34).
- Les gestes sont petits (2 à 3 degrés de tout le corps).
