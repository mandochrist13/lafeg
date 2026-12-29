# f05_prise (1,6 s = 39 images, + 6)
« … de mon courant… » L'établi, la nuit. La fiche électrique de la perceuse, débranchée, vient d'être posée : elle roule un rien et s'arrête. La perceuse attend, floue, derrière.
- Repères : balancement de 1 à 25 environ, repos à 38 ; 40 à 45 : images de sécurité.
- Raccord : la dernière image est la jumelle de la première de f05b_table. Fiche posée par `pose_fiche(F, O)` et câble par `cable_fiche(O)` avec les valeurs par défaut (FX, FY, FCAP) ; caméra `CAM_FICHE`, objectif 30, f/9.
- Jamais de coupure de courant : la perceuse est débranchée, la lampe est allumée.
- 29 décembre (relecteur) : flou de bougé ajouté (`FLOU`, obturateur 180°) pour le balancement du début. Version d'avant : epreuves/f04_essais/f05_prise_avant.py. `before=sans_memoire` (f04_commun.py) va avec le flou : sans lui une image peut sortir fausse quand l'objet s'arrête (vu dans f04_charniere).
- CALCUL FINAL (29 décembre) : images 1-39 (1-41 au calcul). Lignes de file : `f05_prise 1-41 4` ; `bord f05_prise 1-21 12 @1 .03,.05,.06,.08` (la zone de la fiche, 20 % de l'image, remplace les images entières de 1 à 13 : moins cher et rien de visible hors de la zone). 1600x670, 12 échantillons : 37 s par image entière, 1,2 Go.
