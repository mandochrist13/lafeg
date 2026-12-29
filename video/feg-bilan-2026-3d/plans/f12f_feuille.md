# f12f_feuille — trois formulaires, trois figurines : une seule feuille

Deux faits portés par l'image : « les contrôles se font ensemble » (les trois figurines côte à côte) et « la paie se déclare une seule fois » (les trois feuilles n'en font plus qu'une).
Images 1 à 132 (124 utiles + 8 de marge). Même établi, même nuit, même ampoule que f04, f05, f12e.

## Fichiers
- `jouet_ouvriers.py` : `ouvrier(i, mat=None)` (0 : casque sombre ; 1 : casquette plate ; 2 : tête nue et planchette sous le bras), `penche(o, p, lacet, axe, a)` pour les poser et les basculer sur le bord de leur pied. `PIED` = 12,5 mm : deux figurines se touchent à 25 mm.
- `f12f_feuille_image.py` : dessine les trois formulaires → `lib/f12f/form0.png`, `form1.png`, `form2.png`. Texte d'imprimerie (Inter) en lettres tirées au hasard, petit et doux : aucun mot, aucun logo, aucun tampon. À relancer seulement si on change le dessin : `venv/bin/python plans/f12f_feuille_image.py`.
- `f12f_feuille_temps.py` : **tous les instants**. `f12f_feuille_commun.py` : places des feuilles (`DEBUT`, `CROISE`, `FIN`), mouvement, souplesse du papier (`souffle`, `souple`), papier. `f12f_feuille.py` : décor, lumière, caméra. `f12f_feuille_fini.py` : nappe de la lampe, poussières, étalonnage de f04 (expo .75, grain .012).

## Caler un geste (images, 24 par seconde)
- `DEPART_A = 22` départ de la feuille jaune ; `TOC1 = 35` première rencontre (1,45 s).
- `DEPART_C = 31` départ de la feuille rosée ; `TOC2 = 47` deuxième rencontre (1,95 s).
- `COUP0 = 65`, `COUP1 = 74` : le coup net qui aligne tout (2,7 à 3,1 s, juste avant « une seule », à 3,3 s). Rien ne bouge plus après l'image 80, sauf la caméra, très lente.

## Comment ça marche
La feuille du milieu (crème) est dessus ; la jaune et la rosée se glissent dessous, et leurs figurines montent sur elle. Après les rencontres, le rang de figurines suit la feuille du milieu.
**Souplesse** : chaque feuille a deux formes, « gauche » et « droite », qui lèvent les coins de ce côté (10 mm pour une valeur de 1), seulement près du bord extérieur (`leve`). `souffle(f)` les anime : les coins de derrière prennent l'air avec la vitesse (6 à 7 mm au plus fort), puis se reposent en deux battements ; celle du milieu se soulève un peu quand une autre passe dessous ; au coup, elles se soulèvent ensemble.
**Piège** : une feuille du dessous trop soulevée perce celle du dessus (un coin jaune en travers de la feuille blanche). `ecart(f, "A")` et `ecart(f, "C")` donnent le jeu en mm, sans Blender : ils doivent rester positifs (au pire .09 mm). À refaire si l'on touche à `souffle`, `leve`, `COINS`, `CROISE` ou aux instants : `venv/bin/python ../feg26/v2/relB/perce.py`.

## Lumière
`LAMPE` : baladeuse basse, au fond à droite (ombres longues vers la gauche). `CONTRE` : petit contre-jour chaud. `CARTON` : débouché très léger à gauche. Essais par variable d'environnement : `CONE=34 ./ep.sh f12f_feuille 100 640x268 8`.
**La nuit se fait en finition** : `NAPPE` (dans `f12f_feuille_fini.py`) n'éclaire qu'un rond de l'établi, calculé sur la position réelle de chaque point (centre, rayons en mètres), comme l'abat-jour de la baladeuse ; `BORD` : ce qui reste de lumière autour ; `ROUGIT` : elle rougit en baissant. Se règle sans aucun calcul 3D. Clarté moyenne : 119 au début, 100 à la fin (141 et 121 avant ; 76 dans f12e, 119 dans f13).

## Calcul final : une seule commande
```
plans/f12f_feuille_final.sh 1600x670 8
```
58 images calculées sur 132, finition comprise, dans `fini/f12f_feuille/` ; se relance sans rien refaire. Elle enchaîne `rendu_suivi.sh` : 20-58 et 65-79 image par image, 1-20 au pas de 19, 58-65 au pas de 7, 79-132 au pas de 18.
- **Pas de 2 essayé pour de vrai pendant le coup (66 et 70 recomposées à partir de leurs voisines) : refusé**, les feuilles se dédoublent. Donc pas de 1 dès que quelque chose bouge.
- **Grand pas essayé pour de vrai quand seule la caméra avance** : 10 recomposée à partir de 1 et 20, 97 à partir de 79 et 115 (36 images d'écart) : aucune différence visible avec l'image calculée.
- **8 échantillons suffisent** (essayé en taille finale) : figurines de l'image 110, écart moyen de .7 % avec 12 échantillons, invisible à l'œil ; bois immobile suivi sur 76, 77, 78 : ce qui change d'une image à l'autre vaut .0078 à 8 échantillons et .0071 à 12, sous le grain du film (.012). À 12, la commande devient `plans/f12f_feuille_final.sh 1600x670 12`.
- Temps mesurés en 1600x670, 12 échantillons : 41 à 49 s avec trois Blender en marche ; 93 s à l'image 110 avec cinq calculs à la fois sur la machine. À 8 échantillons, dans les mêmes conditions chargées : 53 s (images 1 et 44).
- Autre machine : emporter aussi `lib/f12f/form0.png`, `form1.png`, `form2.png`.

## Relecture du 29 décembre
Critique complète : `../feg26/spec/critique-v2-bateau-feuille.md`. Images à jour dans `epreuves/f12f_feuille/` : 1 et 44 (taille finale, 8 échantillons), 40 et 110 (taille finale, 12), 10, 20, 35, 68, 70, 76, 79, 97, 115 (petites) ; les autres (24, 30, 33, 36, 48, 52, 58, 66, 67, 100, 109) datent d'avant les derniers réglages : ne pas s'y fier. Version d'avant (code et formulaires) : `../feg26/v2/relB/avant/`.
- Cela paraît-il filmé ? Oui, en taille réelle (110 et 40) : bois tourné, papier, encre, ombre longue, flou de bougé de la troisième figurine.
- Ce qui trahit encore la 3D : le papier se soulève par les coins, mais il ne fait ni pli ni vague ; la figurine monte sur la feuille du milieu par un petit saut (deux images, dans le flou).
- Compris en une seconde sur un téléphone ? Oui : trois couleurs et trois personnages, puis une seule feuille et un seul groupe.
- Le geste tombe-t-il juste ? Contacts aux images 35 et 47 ; feuilles réunies à l'image 71 (2,96 s), immobiles à 80 ; la voix dit « une seule » à 3,3 s.

## Dernière relecture, sur les images finales (29 décembre, 19 h)
Deux retouches des images finies, sans calcul 3D : contours en escalier adoucis sur les 67 images recomposées (`tools/lisse_contours.py`), petite traînée blanche effacée près du pied de la figurine au casque, images 32 à 34 (`tools/efface_trainee.py --ecrit`). La ceinture rouge écaillée est voulue : de la peinture de jouet usée, comme la cheminée du cargo. Ne plus refinir ce plan sans relancer ces deux retouches.
