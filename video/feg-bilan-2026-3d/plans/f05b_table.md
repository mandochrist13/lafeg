# f05b_table (3 s = 72 images, + 8)
« … avec la réforme de l'électricité ; » La même fiche, à la même place, sur la table de réunion, le jour. Au fond, un ventilateur tourne normalement (le courant est là, aucune coupure) ; des gens travaillent.
- Repères : lumière constante d'un bout à l'autre (l'ombre d'un passant, prévue au départ, a été retirée le 29 décembre : elle couvrait la table un tiers de seconde et se lisait comme une coupure de courant) ; ventilateur en marche tout le long. 73 à 80 : images de sécurité.
- Raccord : première image jumelle de la dernière de f05_prise (`CAM_FICHE`, objectif 30, f/9).
- Réglages : `SOL` ; le passant (`W_`) reste dans la scène mais masqué (`PASSANT=1` le remet) ; ventilateur : `ventilateur()` dans f04_commun.py, hélice fondue par la vitesse (pas de battement d'image).
- 29 décembre (relecteur) : le dessin de l'hélice dérive maintenant de 0,075 radian par image au lieu de tourner de 0,37 : une image calculée sur quatre donnait un battement et une rotation à l'envers. Version d'avant : epreuves/f04_essais/f05b_table_avant.py.
- CALCUL FINAL (29 décembre) : images 1-72 (1-73 au calcul). Lignes de file : `f05b_table 1-73 4 8` ; `f05b_table 29-37 4 8` et `f05b_table 5-5 1 8` (refaites sans le passant). 1600x670, 12 échantillons : 61 s par image, 2 Go.
