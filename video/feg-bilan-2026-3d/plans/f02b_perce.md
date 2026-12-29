# f02b_perce — « Le soir, toujours la même planche. Un point après l'autre. » (4,5 s, images 1-108 + 8 de marge = 1-116)

État (29/12, 2 h) : grand copeau refait (le même que dans f03_salle), vérifié en mouvement et en taille finale. Prêt pour le calcul final.
Calcul conseillé : `f02b_perce 1-108 1 8`, TOUTES les images (la mèche tourne, les copeaux volent : une image recomposée montre une mèche double), 1600x670, 8 échantillons (aucune différence visible avec 12).
Mesure à 1600x670 : 21 à 31 s par image à 8 éch. (97 : 21,3 ; 90 : 30,6), machine chargée ; 0,6 Go.

## Fichiers
- `plans/f02b_perce.py` la scène ; `plans/f02b_perce_fini.py` la finition ; `plans/f02b_commun.py` les cotes (pas des trous 26,72 mm, rayon 7,48, épaisseur 9,8, trous déjà percés, croix)
- `plans/f02b_crayon.py` → `lib/f02/crayon_perce.png` (croix et bout de note au crayon ; à relancer avec `venv/bin/python plans/f02b_crayon.py` si l'image manque)
- communs à mes quatre plans : `plans/f02_commun.py` (maillages vivants, semis, okoumé, mandrin, perceuse), `plans/f02_fini_commun.py` (air, halo, poussière)

## Repère et temps (24 i/s)
Dessus de la planche z = 0, x à droite, y vers le fond, on perce en (0, 0).
43 la pointe touche · 47 les lèvres mordent (la planche « pleine » est remplacée par la « percée », le fond du trou est le maillage vivant `bouchon`) · 74 fond · 78 la mèche remonte · 87 le grand copeau saute · 106 à 108 il sort par le haut à droite.
La voix : « la même planche » = contact (1,9 s), « l'autre » = saut (3,6 s).

## Le grand copeau (refait le 29/12 : c'est celui que f03_salle fait tomber devant le carton)
`plans/f02b_copeau.py` (numpy seul) : même hélice et même graine que `copeau_raccord()` de f03_commun.py (graine 9, longueur .150, large .0092, r0 .0056, r1 .0122, pas .0095), mais lisse (ondulation en travers ramenée de 1,2 mm à 0,22 mm, bords presque droits) et à l'échelle de la mèche (ECH .70 ; f03 le montre à 1,65). `Copeau(...)` donne les sommets image par image : il pousse au bord du trou de 53 à 87, saute à 87, monte à droite et sort en haut à droite (repères (image, u, v) dans la classe), toujours à la distance de netteté.
Matière `copeau_blond("blond_grand", .60)` dans f02b_perce.py : base (.97, .74, .57), fil du bois en long ; ce qui traverse est pâli de .15, sinon l'ombre vire à la moutarde. Mesuré sur l'image 97 : clair r/v 1,19 à 1,26, ombre r/v 1,7 (f03, image 222 en taille finale : clair 1,1 à 1,3, ombre 1,8 à 1,95) : même famille, f03 un peu plus doré.
Aperçu instantané sans Blender : feg26/relec_A/apercu.py.

## Réglages
Caméra 60 mm, f/5.6, à 27 cm, azimut -14°, élévation 24° ; variables d'essai AZ, EL, DIST, LENS, CX, CZ, FST.
Ampoule : LAZ 52, LEL 14 (rasante), LDI .30 m, WATT 2.7. Finition : EXPO 1.4, HALO .0016, POUS 1.1, BLEU .88, LOOK « AgX - High Contrast ».
Contre les révélations : bord du fond droit et flou, aucun bord arrondi, aucune figure, six trous au plus.

## Reprendre
`./ep.sh f02b_perce 1,44,62,80,94,103 960x402 10` puis `./bout.sh f02b_perce 1-116 3`.
