# f04b_mer (2,6 s = 63 images, + 8)
« … qui arrivent par la mer. » La même charnière, fermée, à la même place dans l'image, mais sur la table de réunion, le jour. Le point quitte le laiton et part vers l'horizon, où un porte-conteneurs avance très lentement (coque sombre, piles de couleurs passées, aucune marque).
- Repères (images) : le point part à 18, le navire se dessine sur « la mer » (28 à 32) et il est net dès 35 (`MER` ; avant le 29 décembre : 26 à 50, il n'était net qu'une demi-seconde après le mot). 64 à 71 : images de sécurité.
- Raccord : première image jumelle de la dernière de f04_charniere (`CHARN`, `CAM_CHARN`, objectif 27, f/5,6 dans f04_commun.py). Le navire est là où était le crayon rouge.
- Réglages : `SOL` (soleil : hauteur, azimut depuis la gauche vers la mer, énergie), `NX` (place du navire), `LAITON` et `BOIS` (teintes). `polarise()` : la table renvoie moins le ciel. `drapeau()` : carton dégradé vu par les seuls reflets, juste derrière la charnière ; sans lui le laiton paraît de la crème et la table rosit (reflet du ciel).
- Navire : `porte_conteneurs()` dans f04_commun.py (235 m, à 860 m, 7 m/s).
- 29 décembre (relecteur) : raccord 1,3 point avec f04_charniere. Images sautées : les bords flous sont traités par tools/milieu_flou.py (réglage du réalisateur).
- CALCUL FINAL (29 décembre) : images 1-63 (1-65 au calcul), aucun moment à calculer en entier : `f04b_mer 1-65 4 8`. 1600x670, 12 échantillons : 25 s par image, 1 Go.
