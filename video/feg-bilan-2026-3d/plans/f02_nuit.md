# f02_nuit — « Toute l'année 2026, à Libreville, mes voisins se sont posé la question. Le jour, les commandes. » (6,5 s, images 1-156 + 8 = 1-164)

> **Version 4** : l'ancien n'a plus de chapeau, et les deux silhouettes se devinent un peu mieux. La fenêtre a été recalculée à part (`f02_fenetre.py`, `voisins_v4.py`), puis reposée dans les images de la version 3 ; le passage des phares a été recalculé en entier. La fiche qui suit est celle de la version 1.

État (29/12, 2 h 35) : mouvement revu (1-111 de 5 en 5, 113-147 de 2 en 2), la caméra ne tremble pas (0,07 pixel au plus), ampoule et réverbère stabilisés, prêt pour le calcul final.
Calcul conseillé (lignes de feg26/rendus2.txt), 1600x670, 8 échantillons (aucune différence visible avec 12) :
    f02_nuit 1-156 4 8
    bord f02_nuit 57-154 8 chapeau_ancien .03,.20,.15,.36,.0,.27,.215,.78
La seconde ligne ne calcule que la fenêtre des voisins (11 % de l'image, environ 7 s) : recomposés d'une image sur 4, la voisine qui se penche et le chapeau se dédoublent (vu à 71 et 83). Les voisins sont des collections : leur zone se prend sur l'objet chapeau_ancien, élargie puis limitée à la main.
Mesuré à 8 éch. : 26 à 33 s par image entière, 2,4 Go. Phares : recomposition vérifiée à 123, 127, 131, 139.

## Ampoule et réverbère (29/12)
- La boule de lumière vue à travers le verre changeait de forme et de force à chaque image (jusqu'à 12 % en taille finale). `sans_boule(R)` de f02_decor.py : la lampe n'éclaire plus le verre ; `boule()` de f02_fini_commun.py dessine la lueur dans le profil exact du verre, la même à chaque image. `lampe(f)` de f02_nuit_fini.py suit la baisse de l'ampoule quand la mèche force : à changer en même temps que la formule de f02_nuit.py.
- Le réverbère (dehors() de f02_decor.py) était un double cône : c'est une sphère au bord fondu, ronde et stable.

## Fichiers
- `plans/f02_nuit.py` la scène, `plans/f02_nuit_fini.py` la finition
- `plans/f02_decor.py` l'atelier habillé, commun à f02 et f14 : atelier_nuit(), porte(), paquet(), fagot(), dehors(), voisin(), poste(), douille_chaine(), Poses (personnage qui passe d'une pose à l'autre)
- `plans/f02_commun.py` maillages vivants, semis, perceuse, compteur() (temps de processeur), rebonds_simples() (matières complètes pour la caméra seulement : deux fois plus rapide)
- `plans/f02_fini_commun.py` air, halo, poussière, rayon de lune
- le menuisier penché : `lib/bl/gens_menuisier_perce.npz`, fabriqué par `plans/f02_gens_fab.sh menuisier_perce` (journal out/f02_gens.log). La fabrique a besoin de l'extension MPFB : elle est recopiée dans `out/f02_gens_tmp/blender_user` ; si ce dossier manque, recopier `dl/mpfb_src/mpfb` dans un dossier d'extensions neuf et l'activer (addon_utils.enable("bl_ext.user_default.mpfb")).

## Repère et temps (24 i/s)
Repère de ch_atelier.py : sol z = 0, mur du fond y = 2,40, fenêtre du mur de gauche (x = -3), rue côté -y. Caméra (.25, -3.15, 1.50), 32 mm, f/2.2, travelling latéral de 16 cm.
59-84 la voisine au foulard se penche à l'oreille de l'ancien (« la question ») · 78-87 elle bouscule son chapeau, qui reste de travers · 97-115 il fait non de la tête · 115-146 des phares passent dans la rue et montrent les commandes : deux portes d'okoumé, un meuble bas emballé de kraft et ficelé, des pieds de table en botte · l'ampoule baisse un peu quand la mèche force (30-60 et 96-120).

## Réglages (variables d'essai)
WATT 46 (ampoule), NUIT 34 (fenêtre), PHARE 780, CIEL 1, MX, MY, DIR 58 (place et sens du menuisier), FONDU, NOIR (drapeau « ombre_droite » : panneau invisible qui coupe l'ampoule vers les commandes ; ni la fenêtre ni les phares ne le voient). Finition : EXPO 1, HALO .010, POUS .8, SCIURE .9.
Corrigé le 29/12 à 11 h 10, dans la scène : il perce une planche d'okoumé brut de 60 cm (bois et mèche de f02b_perce) posée sur une cale ; sa main gauche est à plat dessus et n'en bouge pas quand le corps oscille (`pose_main()`, `bras()`). L'ampoule pend à un fil de 5,6 mm jusqu'au plafond, la lampe à pétrole est rangée sans son verre, qui traversait l'étagère, et l'ancien ne porte plus sa toque sous le chapeau. Les images calculées avant ne se mélangent pas avec les nouvelles : tout recalculer.
En finition, `recompose_lent()` (moyenne de quatre recompositions décalées d'un quart de pixel) lisse le bord en escalier du menuisier, mais elle n'est pas branchée depuis 11 h 19 : 15 à 17 s de processeur par image pour un gain très faible en mouvement. Pour s'en servir, la renommer `recompose()` avant une ligne « refait ».
Contrôlé le 29/12 à 11 h 30 avec cette scène : la main touche la planche sans la traverser de 1 à 164, et la planche, la mèche et le fil restent nets sur les images recomposées (3 et 155).

## Reprendre
`./ep.sh f02_nuit 30,96,132 960x402 10` ; mouvement `./bout.sh f02_nuit 1-164 4`.
