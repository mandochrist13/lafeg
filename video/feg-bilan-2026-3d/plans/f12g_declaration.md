# f12g_declaration — la Déclaration de Libreville, issue du Gabon Economic Forum
95 images au montage, 99 calculées (24 par seconde). Voix de Charles, images 7 à 86 : « Il en est sorti un texte : la Déclaration de Libreville. »
Entre f12c3 (le forum) et f12d_route (la feuille de route). Même table, même jour ; caméra à 61 degrés au-dessus du bois, focale 50, rapprochement de 6,6 % vers le titre de la Déclaration, arrêt en douceur à la 97e image.

## Ce qu'on voit
- À gauche, le « Rapport général 2026 » du forum : brochure A4 de 9 mm, couverture souple satinée (document du client). Elle ne bouge pas.
- La Déclaration (deux feuilles A4 agrafées en haut à gauche, vraie page 1 du PDF ; la page 2 dépasse le long du bord droit) sort de dessous la brochure : départ image 5, plus grande vitesse image 12, arrêt image 26. Son bord gauche reste dans l'ombre de la brochure, son coin bas gauche dessous.
- À droite, du bois : un stylo, le pied d'un micro et l'ombre longue de son col ; en bas à droite, l'ombre d'une plante (elle est hors champ) : c'est là que le montage écrit « 27 juin. / Déclaration de Libreville » (colonnes 1228 à 1840, lignes 746 à 902). Aucun joint du plateau n'y passe ; à la dernière image, la page s'arrête à la colonne 1205.
- Le montant de la fenêtre traverse la brochure sous son titre ; aucun titre n'est coupé. Le pied de page de la Déclaration (téléphone, adresse électronique) reste sous le bord du cadre à toutes les images.

## Fichiers
- `f12g_declaration_commun.py` : TOUTES les places, le mouvement, la forme des feuilles, la caméra. Sans Blender : la scène et la finition s'en servent toutes les deux.
- `f12g_declaration.py` : scène. `f12g_declaration_pages.py` : pose de l'impression nette. `f12g_declaration_fini.py` : finition (exposition .14, saturation 1,14, grain .011, éclats plafonnés ; mêmes réglages que f12c pour le reste).
- Textures : `../feg26/v4/papiers/` (`declaration_p1.png`, `declaration_p2.png`, `rapport_gef.png`, et `doux_*.png`, écrites par `venv/bin/python plans/f12g_declaration_pages.py`).

## Le texte net
Dans la scène, les papiers portent leur impression très adoucie (4,5 mm). La finition multiplie l'image par (impression nette / impression adoucie), au point exact de la page que voit chaque pixel (position, angle et galbe de la feuille, caméra de l'image), en 1920 de large, avec le même flou de bougé que la scène pendant le glissement. Lumière, ombres et galbe restent ceux du calcul ; les lettres ne tremblent pas, même sur les images recomposées.

## Réglages d'essai (variables d'environnement)
`GX GY GR` brochure ; `DX DY DR` Déclaration arrêtée ; `TOURNE2` angle de la page 2 ; `DIST VX VY AVANCE` caméra ; `OX OY` place du décor sur la table ; `BL`, `BC` blancheur du papier et de la couverture ; `GALBE` bombé de la feuille ; `MX MY` micro ; `STX STY STR` stylo ; `PLANTE=0` enlève l'ombre de la plante, `PLY` la déplace ; `FLOU` durée d'obturation ; en finition `EXPO`, `SAT`, `FLOU_BAS`, `PLAFOND`.
Soleil : azimut et énergie de f12c3 ; hauteur 19,5 degrés au lieu de 17, pour que l'ombre de la brochure s'arrête avant le logo.

## Calcul final (1600x670, 8 échantillons, finition en 1920x1080)
```
FLOU=.5 ./rendu_suivi.sh f12g_declaration 5-5 1 1600x670 8                         # les images 5 et 28 d'abord, entières
FLOU=.5 ./rendu_suivi.sh f12g_declaration 28-28 1 1600x670 8
BORD=.26,0,.68,1 FLOU=.5 ./rendu_suivi.sh f12g_declaration 6-27 1 1600x670 8       # la feuille glisse : toutes les images, mais seulement la bande où elle passe
FLOU=0 ./rendu_suivi.sh f12g_declaration 1-5 4 1600x670 8                          # avant le départ : seule la caméra avance
FLOU=0 ./rendu_suivi.sh f12g_declaration 28-60 8 1600x670 8                        # après l'arrêt : une sur huit
FLOU=0 ./rendu_suivi.sh f12g_declaration 60-99 20 1600x670 8                       # la caméra ne bouge presque plus : 60, 80, 99
```
Images 6 à 27 : seules les colonnes 26 % à 68 % sont calculées ; la finition (`complete`) prend le reste, où rien ne bouge que la caméra, dans les images 5 et 28, avec un raccord fondu de 43 points de chaque côté.
Refaire la finition sans calcul 3D (changement d'étalonnage ou de document) : `venv/bin/python tools/suivi.py f12g_declaration 1-99 --refait --dispo`. Il faut pour cela TOUTES les copies légères `final/f12g_declaration_c/0001, 0005 à 0028, 0036, 0044, 0052, 0060, 0080, 0099.npz` : s'il manque une image de 6 à 27, la feuille en mouvement serait recomposée de travers.
