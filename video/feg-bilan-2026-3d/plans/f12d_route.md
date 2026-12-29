# f12d_route : « Et la feuille de route a pris la route. »

Images 1 à 168 (160 montées, 6,667 s, + 8 de marge). Un seul plan continu, sur l'établi, la nuit (décor `etabli_nuit` de f04_commun, comme f04, f05, f06).
Un camion de bois fait main roule sur une route dessinée au crayon (titre « Feuille de route », et sous la route, comme un nom de rue, « corridor logistique »), sort de la feuille, et la route continue pour de vrai : deux ornières dans la sciure, dans le prolongement exact des deux traits. Il passe « Mouila » et s'arrête à « Libreville ».

Voix (secondes du plan) : « Et la feuille de route a pris la route. » 1,05 à 2,85 (le mot « route » tombe à 2,54 s) ; « Pour mon bois, une compagnie nationale de transport. » 3,5 à 5,9.

## Fichiers
- `plans/f12d_route_commun.py` : **tous les instants et toutes les cotes** (constantes en tête), la trajectoire du camion, la caméra. numpy seul.
- `plans/f12d_route_animatique.py` : le plan en fil de fer en 2 secondes, sans Blender (`venv/bin/python plans/f12d_route_animatique.py [images] [film]` → `out/f12d_animatique.jpg`, `.mp4`). À regarder avant tout changement de cadre ou de minutage.
- `plans/f12d_route_image.py` : le dessin au crayon et les mots des panneaux → `lib/f12d/feuille.png`, `mouila.png`, `libreville.png` (police Caveat). À relancer si l'on change un mot (`MOT`, `XM`, `YM`, `CAPM` pour « corridor logistique »), le titre, la courbe de la route ou la taille des panneaux.
- `plans/f12d_route_tapis.py` : la sciure et ses ornières → `lib/f12d/tapis.npz`. À relancer si l'on change la courbe de la route ou `TRAIT`.
- `plans/f12d_route.py` : la scène ; `plans/f12d_route_fini.py` : la finition (mêmes grain, halo et exposition que f04 : GRAIN .012, expo .75).
- `plans/jouet_camion.py` : le camion, `camion(mat=None, charge=True, nom="camion") -> (e, roule)` ; vues de près : `plans/jouet_camion_vue.py`. Sert aussi à f21 : ne changer ni le nom ni les arguments.
- `lib/f12d/voir.py` (planche rognée + clarté chiffrée), `lib/f12d/pas.py` (teste un pas entre images calculées contre les vraies images), `lib/f12d/bout2.py` (fourmillement entre deux images, 12 contre 8 échantillons), `lib/f12d/ou.py` (où tombe un mot de la feuille dans l'image).
- État d'avant la relecture (Oyem, sans « corridor logistique ») : `lib/f12d/avant/`.

## Décaler un geste (constantes de f12d_route_commun.py ; l'image f est visible à (f - 1) / 24 s)
| geste | constante | image | seconde |
|---|---|---|---|
| les roues avant quittent la feuille (petit saut, la feuille tressaille) | `F_BORD` | 62 | 2,54 |
| les roues arrière la quittent | suit `F_BORD` : + .112 m / `VITESSE` = 20 images | 82 | 3,38 |
| le nez arrive au panneau « Mouila » ; le toit passe devant le bas de la planchette de 106 à 131 | `F_MOUILA` | 104 | 4,29 |
| début du freinage | `F_FREIN` | 127 | 5,25 |
| le nez arrive à la planchette « Libreville » | `F_LIBRE` | 134 | 5,54 |
| arrêt, puis petit tangage (8 images) | `F_ARRET` | 149 | 6,17 |

Les panneaux se replacent d'eux-mêmes d'après ces instants. Vitesse : `VITESSE` (m par image). Caméra : repères `C_X, C_Y, C_Z, V_X, V_Y, V_Z` (image, valeur), lissés (σ = 9 images) ; elle suit le camion avec un léger retard (`suit`). Si l'on décale `F_BORD`, décaler d'autant les repères de caméra 34 / 62 / 86-100.
Après un changement : animatique, puis `./bout.sh f12d_route 1-168 6`.

## Lumière (f12d_route.py, valeurs surchargeables par variables d'environnement)
Une seule lampe franche, à droite et derrière (1,25 / .80 / .85 de l'ancre, 132 W, cône 50°) : elle éclaire également la feuille et la route sur un mètre. Une plaque hors champ (`DRAPEAU`) la coupe à gauche : le camion sort de l'ombre au tout début. Devant, un grand panneau chaud très faible (3,4 W) pour la face des panneaux et du camion. Au fond, l'ampoule de l'atelier abaissée (`SOLEIL`) : à l'arrêt elle brille entre la cabine et « Libreville », comme un soleil bas.
Clarté mesurée : image 160 moyenne .287, R/B 3,9 ; f04 image 50 .286 et 3,4 ; f06 image 25 .284 et 4,3 ; f12e image 1 .300 et 3,6.

## Relecture du 29/12, 16 h 38 (critique : feg26/spec/critique-v2-route.md)
- « Oyem » devient « Mouila » (même planche ; lettres un peu moins grasses et plus aérées).
- « corridor logistique » au crayon sous la route, le long de sa courbe : lettres à la moitié de celles du titre. Dans le cadre et hors de l'ombre du camion de 0 à 1,2 s, encore lisible dans l'ombre jusqu'à 2,5 s. Au-dessus de la route, le camion l'aurait caché dès 1 s.
- Caméra : elle vise 1 cm plus bas au début (`V_Y`), pour donner de l'air à ce mot ; rien ne change après l'image 70.
- L'arbre du milieu avait un feuillage en zigzag qui se lisait « www » : petites bosses à la place. L'arbre coupé par le bas de l'image est retiré.
- Un petit tas de sciure au pied de chaque poteau (`butte`) : ils sont plantés, plus posés.
- Le saut au bord de la feuille : tangage 0,85 → 1,25° (roues avant) et 0,70 → 1,05° (roues arrière) ; papier 1,1 → 1,5 et 1,7 → 2,1. **Cela reste très discret** : environ 5 points à l'écran d'après le calcul ; suivi sur les épreuves en 640x268 (56 à 68), il ne sort pas du bruit de mesure. Ce qui se voit au bon moment, c'est le changement de sol sous la roue.
- Le copeau du premier plan ne masque plus la roue arrière à l'arrêt.

## Calcul final
Coût en 1600x670, 12 échantillons : 27 à 31 s par image machine libre (mesure du constructeur, non refaite) ; 73 à 93 s mesurées à la relecture (images 30, 104, 105, 160) avec quatre ou cinq Blender en même temps.
**Commande** (depuis le dossier b3d, 168 images, toutes calculées) : `./rendu_suivi.sh f12d_route 1-168 1 1600x670 12`
On peut la partager en deux calculs lancés ensemble, `1-84` et `85-168` : chaque suite de plus de 8 images écrit la caméra du plan entier (lu dans tools/b3d.py ; f12e_bateau tourne ainsi). Pas essayé sur ce plan.
Pourquoi pas de saut d'image :
- images 62 à 156, au ras du bois : un pas de 2 durcit une image sur deux les contours flous du panneau et du copeau du premier plan (essai du constructeur, image 103, relu : `epreuves/f12d_route_mvt/pas2z.png`). **Interdit.**
- images 1 à 61, vues de dessus : relecture : 57 à 59 recomposées au pas de 4 et 61, 63 au pas de 2, comparées aux vraies images en 640x268 ; hors du camion et de son ombre, pas de défaut visible. Mais cette zone couvre 53 à 55 % de l'image : on ne gagne qu'une dizaine de minutes. **Façon non conseillée et jamais essayée de bout en bout** (`rendu_bord.sh` n'a pas tourné sur ce plan) : (1) `./rendu_suivi.sh f12d_route 1-61 4 1600x670 12` ; (2) `./rendu_suivi.sh f12d_route 62-168 1 1600x670 12` ; (3) `./rendu_bord.sh f12d_route 1-61 12 @1 .05,.04,.04,.25`.
Fourmillement de la sciure entre les images 104 et 105 en taille finale, mouvement retiré (`lib/f12d/bout2.py`) : reste moyen .0068 à 12 échantillons, .0107 à 8. Image fixe : 8 et 12 ne se distinguent pas, même agrandies deux fois (écart moyen 2 sur 255) ; en mouvement, la sciure bout un peu plus à 8, à peu près au niveau du grain du film (.012). **Garder 12 ; prendre 8 seulement si l'heure l'impose** (mesuré machine chargée : 62 et 48 s, contre 73 et 93 s à 12).

## Ce qu'on lit, et quand (relevé sur les images)
« Feuille de route » entier de l'image 1 à 42 (1,7 s), puis il sort par la gauche et le camion le cache. « corridor logistique » entier de 1 à 61 (2,5 s) ; l'ombre du camion l'atteint vers 30 et le couvre en entier vers 56, il reste lisible. « Mouila » lisible de 78 (3,2 s) à la fin, même quand le toit de la cabine passe devant le bas de la planchette. « Libreville » entier à partir de 120 (5,0 s). Bas de l'image (dernier cinquième) : libre dès l'image 66 ; avant, seul « corridor logistique » y touche (les sous-titres sont dans la bande noire).

## État
**Calcul terminé et contrôlé le 29/12.** 150 images calculées ; dix refaites à partir de leurs voisines, quand le camion est presque arrêté (145, 147, 149, 151, 153 à 155, 157 à 159). Elles suivent le mouvement mesuré entre les voisines (`recompose` dans `f12d_route_fini.py`), car le recalage habituel suppose un décor immobile. Essai sur l'image 141, où le camion va deux fois plus vite : la différence avec la vraie image ne se voit qu'à la loupe. Toutes les images finies ont été regardées sur planches, et le contrôle image par image est passé.
