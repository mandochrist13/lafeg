# f08_mur — « Et puis elle fabriquait, elle aussi : des outils. » (4,5 s, images 1-108 + 8 = 1-116)

État (29/12, 2 h) : relu de près et en mouvement, rien à changer, prêt pour le calcul final.
Calcul conseillé (lignes de feg26/rendus2.txt), 1600x670, 8 échantillons (aucune différence visible avec 12) :
    f08_mur 1-108 4 8
    bord f08_mur 62-96 8 @1 .03,.06,.09,.04
La seconde ligne ne calcule que le téléphone et son ombre (4 à 13 % de l'image) : il glisse de 38 à 42 pixels par image puis rebondit. Sans elle : images entières 62-96.
Mesure à 1600x670 : 15,9 s par image à 8 éch., 29,2 s à 12 ; 2 Go.
Le téléphone se voit à partir de 67-70 ; clac 85 ; écran 86 à 88 ; rebonds jusqu'à 95. Texte de l'écran net et lisible en taille finale ; sur un téléphone (400 px de large) on lit l'objet et la page, pas les mots : l'étiquette du montage est nécessaire.

## Fichiers
- `plans/f08_mur.py` la scène ; `plans/f08_mur_fini.py` la finition (page posée dans l'écran avec tools/ecrans.py) ; `plans/f08_temps.py` repères de temps et de lieu ; `plans/f08_commun.py` le panneau (mêmes outils et même peinture que mur_outils de ch_outils.py, rangés plus serré autour de la place du téléphone) et la coulisse de bois qui porte le téléphone.

## L'idée
Panneau vert écaillé, chaque outil a sa silhouette jaune peinte ; une silhouette est vide, avec une petite coulisse rainurée dessous. Le téléphone arrive par la droite dans la coulisse, bute (clac), bascule de 5,6° sur son coin, retombe avec deux petits rebonds, et sa page s'allume. Il ne flotte jamais : semelle, lèvre avant et butée le tiennent, il est adossé au panneau (3,9°).

## Temps (24 i/s)
1-62 la caméra s'approche de la place vide · 62 le téléphone part (hors champ à droite) · 85 il bute : clac (3,5 s, « outils ») · 86 l'écran s'allume en 3 images · 86-95 rebonds · 106 cadre final (0,715 m de large : le téléphone fait la moitié de la hauteur), l'avance continue très lentement.

## Réglages (variables d'essai)
WATT 150 (ampoule hors champ, en haut à gauche, à 72 cm du panneau : LEC, LU, LV sa place), NUIT 16, RFROID .40 (carte bleue vue par l'acier). Finition : ECRAN .38, EXPO 1.45, HALO .010, POUS .8.
La page est la capture platform_tel_long.png à partir du pixel 266 (sous l'en-tête au logo : Y0, HP dans f08_temps.py). L'adresse platform.lafeg.ga est posée sur l'image au montage (`montage/etiquettes.py`), pas ici.
Attention : telephone() de ch_outils.py rend la pastille sous la clé "ecran" ; l'écran s'appelle "tel_ecran" dans la scène.

## Reprendre
`./ep.sh f08_mur 1,76,87,106 960x402 8` ; mouvement `./bout.sh f08_mur 1-116 3`.
