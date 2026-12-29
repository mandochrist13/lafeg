# f09_guide (images 1-120, + 8 → 128) : « Un Guide numérique : une loi à vérifier, une banque à trouver. »

**Image.** Nuit, atelier. Le téléphone debout dans sa cale d'okoumé, sur l'établi, parmi les copeaux ; à gauche l'ardoise « Guide numérique » sur une chute de bois ; au fond, flou, le menuisier de dos rabote devant le mur d'outils vert, l'ampoule derrière lui. La caméra (40 mm, f/2,8) s'approche lourdement jusqu'à lire l'écran.

**Gestes.** 1-30 : l'ardoise et la page « Textes Juridiques pour les PME Gabonaises » ; image 31 : coup de pouce, la liste file et s'arrête à l'image 53 sur « La Loi de Finances 2026 » (la voix dit « une loi » à 51 : la page se lit de 53 à 86, soit 1,4 s) ; images 86-96 (« une banque ») : la page « Institutions Financières pour les PME Gabonaises » entre par la droite (lisible de 95 à 120, soit 1 s). Les deux gestes : D1, D2 dans f09_guide_fini.py.

**Fichiers.** plans/f09_guide.py, f09_guide_fini.py ; communs au lot C : f09_commun.py (pose du téléphone, ardoise, copeaux, tréteaux, Vif), f09_ecran.py (pose de l'écran : flou d'après la caméra, bord franc de la cale, texte noir gardé noir), f09_ardoises.py (mots à la craie → ../feg26/ardoises/), f09_gens_fab.py / .sh (poses « menuisier_rabot » et « menuisier_pousse » → lib/bl/gens_menuisier_*.npz), f09_gens_noms.py (tablier, rabot en main).
Écrans : ../feg26/ecrans/film_textes.png et film_fin.png (montages faits par ../feg26/_lotC/montages.py à partir des captures du site ; aucun mot changé, ni logo, ni publicité, ni nom de banque).

**Réglages utiles.** Y1 (f09_guide_fini.py) : hauteur d'arrêt de la liste ; P0, P1, T0, T1 : début et fin de caméra ; « contre » : liseré chaud caché ; ampoule 58 W ; fenêtre 11 W.

**Relecture du 29/12.** Copeaux « en roses » remplacés par quatre rubans fins (ruban_pose de f09_commun.py) et un peu de sciure ; la caméra arrive près de l'écran plus tôt (images 5 à 80) pour que la loi se lise ; textes sombres un souffle plus gras (gras() dans f09_ecran.py) ; pastille de la caméra vraiment noire.

**Calcul final (29/12, prêt).** Images 1-120, une sur 4, 12 échantillons, aucune zone dense : 42,6 s par image (1600x670, machine chargée), 3,1 Go. Les images sautées passent par `recompose = liseres` (f09_ecran.py) : sans elle, au pas de 4, un fil pointillé court le long du téléphone et le contour du copeau de droite se déchire (vu sur 42 et 54). Gestes : 31 coup de pouce ; 53 arrêt sur la loi ; 86 second geste ; 96 la banque en place (mixage : feg26/montage/mix.py attend encore f09_touches = 2,1 s et 3,5 s ; mettre "f09_touches": [1.25, 3.54] dans montage/gestes.json).
