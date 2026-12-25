# Plan n9c « La feuille de route » : mode d'emploi

77 images, 24 i/s (3,208 s ; film 63,167 → 66,375 s). Une page de titre au bout d'une longue table (258, RECOMMANDATIONS, 2026). La caméra relève les yeux et avance : 258 feuilles en rang mènent à la grande porte de p2, ouverte sur le pays, et à lui, de dos, debout sur le seuil.

## État (25/12, 14 h 50) : prêt pour le rendu final
Les cinq points de la mise à jour de 14 h 05 sont traités :
1. Table : soleil et ciel de porte baissés, papier plus gris, bois plus sombre et sans vernis, texte gris en gros corps (une recommandation par feuille). Luminance du papier mesurée à l'image 70 : 0,72 à 0,79 selon les rangs (cible 0,75) ; image 38 : 0,63 à 0,72.
2. Dehors : `n9c_cote.py` peint la côte d'en face (collines, forêt, sable doré) ; la mer, ses risées et ses éclats sont calculés à la finition. Forêt en haut, sable, mer en bas, bandes horizontales.
3. Lui : caméra finale rapprochée et relevée (y −15,6, z 2,30, assiette −0,55°), lui avancé sur le seuil (y −0,10). Il occupe un cinquième de la hauteur, jambes entières et séparées (seules les semelles passent derrière le bout de la table), costume bleu nuit, col blanc, cheveux ras gris, il respire.
4. Page de titre : encre mate, noire ; papier 0,75 ; grain visible.
5. Bords de la porte : au bord d'une silhouette, l'air est calculé pour les deux distances puis mêlé ; plus de pointillé, plus de points de ciel dans les joints de l'arc.

Compte des feuilles : 6 x 43 = 258, plus la page de titre (deux `assert`, dans `n9c_commun.py` et `n9c.py`).

## Rendu final (49 images calculées sur 77)
Depuis `/tmp/claude-0/s/484716051818/scratchpad/b3d`, dans l'ordre :
1. La page, presque immobile, une image sur deux (11 images) : `./rendu.sh n9c 1-21 2 1600x670 12 4500`
2. Le mouvement, toutes les images (31 images) : `./rendu.sh n9c 23-53 1 1600x670 12 4500`
3. Le cadre posé, une image sur quatre (7 images : 55, 59, 63, 67, 71, 75, 77) : `./rendu.sh n9c 55-77 4 1600x670 12 4500`
4. Finition des 77 images : `venv/bin/python tools/suite.py n9c 1-77 final/n9c fini/n9c --mode fixe --jobs 2`

Ne pas sauter d'images entre 23 et 53 : essayé, les coins de la table et les dossiers des chaises se déforment. Au cadre posé, une image recalculée entre deux images distantes de 8 est indiscernable de la vraie (essai en 640x268).
Si le temps manque : `./rendu.sh n9c 1-57 2` puis `57-77 4` (35 images) ; `fond()` comble les trous, mais les défauts ci-dessus restent sur une image sur deux.

## Temps et mémoire
En 1600x670 à 12 échantillons : 25 à 30 s par image avec les quatre cœurs pour soi (27,5 s en moyenne sur cinq images), 50 à 77 s quand la machine est partagée ; 3,06 Go. Rendu final : 23 minutes seul, 50 à 60 minutes en partage. Finition : 10 à 16 s par image, soit 7 à 10 minutes à deux processus.

## Fichiers
- `n9c_commun.py` : mesures, calendrier, feuilles, souffle, caméra, soleil. `n9c.py` : la scène. `n9c_salle.py` : la salle, copiée de p2.
- `n9c_textures.py` → `lib/n9c/page.png`, `lignes.png`, `numeros.png`, `papier.png`. `n9c_cote.py` → `lib/n9c/cote.npz`. `n9c_prep.py` → `lib/n9c/ciel.npy` (et `pays.npz`, l'ancien paysage, encore chargé mais plus montré).
- `n9c_fini.py` : dehors, air, poussière, flou de mouvement, étalonnage. Réglages par variable d'environnement : `EXPO` (.55), `COTE` (clarté de la côte, .92), `BRUMEP` (.08), `DENS` (air), `PSS` (poussière).
- `n9c_h.py`, `n9c_h_fini.py` : loupe sur l'homme, pour les épreuves (image étirée, ne pas s'en alarmer).
- `n9c_page.py`, `n9c_feuilles.py`, `n9c_feuilles_t.py`, `n9c_prep.sh` : restes de l'ancienne idée, inutiles.

## Sons à prévoir (secondes du plan)
| seconde | son |
|---|---|
| 0,00 | salle de pierre au matin, papier qui frémit tout près (jusqu'à 0,9) |
| 0,42 | petit coup d'air dans le coin de la page |
| 0,71 | la caméra se relève (`T_REGARD`) : départ d'un souffle grave qui monte |
| 1,20 | le plus vite au-dessus de la table (3,8 m/s) jusqu'à 1,8 |
| 1,46 | l'air entre par la porte (`T_SOUFFLE`) : mer lointaine, vent doux |
| 1,75 | il apparaît (image 43) |
| 2,36 | le frisson des feuilles passe sous nous (`T_PASSAGE`) |
| 2,50 | le cadre se pose : mer, oiseaux au loin, jusqu'à la coupe |

## Points faibles connus
- Dans la seconde finale on compte les rangs, mais on ne lit pas de texte : seulement des lignes grises. Le cadre ne montre alors que les seize derniers rangs environ ; les 258 se comprennent pendant l'avancée.
- Le bois de la table tire vers le rose près de la porte, là où le jour rase.
- La côte est une image peinte : aucune parallaxe (à cette distance, invisible).
- Le plan suivant (n10b) voit la côte de bien plus haut (62 m) : l'ordre des bandes et les couleurs se raccordent, pas l'échelle.
- Deux lumières n'éclairent que lui (liseré et dos) : sans elles il n'était qu'une découpe noire.

## Éléments empruntés
| élément | auteur | licence | adresse |
|---|---|---|---|
| medieval_blocks_03, floor_tiles_02, medieval_wood | Rob Tuytel | CC0 | https://polyhaven.com |
| rust_coarse_01 | Dimitrios Savva, Rico Cilliers | CC0 | https://polyhaven.com/a/rust_coarse_01 |
| okoume_veneer (table) | Jenelle van Heerden | CC0 | https://polyhaven.com/a/okoume_veneer |
| dining_chair_02 | James Ray Cock | CC0 | https://polyhaven.com/a/dining_chair_02 |
| stationery_supplies | Mateusz Sadek | CC0 | https://polyhaven.com/a/stationery_supplies |
| round_spectacles | Sean Buckley | CC0 | https://polyhaven.com/a/round_spectacles |
| kloofendal_48d_partly_cloudy_puresky (ciel) | Greg Zaal, Jarod Guest | CC0 | https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky |
| l'homme | MakeHuman, voir `lib/human/LICENCES.md` | CC0 | https://static.makehumancommunity.org/about/license.html |

Forêt d'en face : tirée d'une image calculée du plan n10b. Police et logo de la page de titre : charte du client. Table, feuilles, tasses, dossiers, côte : fabriqués pour ce plan.
