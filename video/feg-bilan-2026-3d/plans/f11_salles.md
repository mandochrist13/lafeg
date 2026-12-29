# f11_salles (images 1-156, + 8 → 164) : « Des salles, à réserver en ligne. Le tout sans quitter l'établi. Du temps rendu au métier. »

**Image.** Même établi, caméra 50 mm qui regarde le long de l'établi. À gauche l'ardoise « Salles », puis le téléphone dans sa cale : photo vraie de la salle de réunion, bouton « RÉSERVER CET ESPACE ». Derrière, flou, le menuisier (coupé par le cadre : tablier, avant-bras) donne ses coups de rabot.

**Gestes.** image 56 : le bouton s'enfonce (film_salles.png → film_salles_presse.png) ; 66-96 : l'écran baisse ; 76-128 : la caméra glisse vers la droite ; 104-124 (« Du temps rendu au métier ») : la mise au point passe du téléphone au rabot ; 92-164 : une seule belle passe, le copeau blond monte le long du fer et s'enroule en crosse, à contre-jour.

**Fichiers.** plans/f11_salles.py, f11_salles_fini.py, f11_copeau.py (forme du copeau, numpy seul) ; communs du lot C : voir f09_guide.md. Personnage : gens_menuisier_pousse (main droite sur la poignée), tablier de cuir.

**Relecture du 29/12.** Copeau refait : une seule boucle qui s'ouvre à mesure que le bois sort (l'ancienne spirale laissait voir le fond entre deux tours : le « trou noir ») ; il sort de la bouche et longe le fer ; la lumière le traverse (« contre » placé presque derrière lui, que ni l'homme ni le drapeau n'arrêtent : collections « sans_ampoule » et « sans_ombre »). Copeaux posés : neuf rubans fins (ruban_pose) au lieu d'une soixantaine de petits rouleaux.

**Réglages utiles.** avance(f) : course du rabot ; f11_copeau.py : TOURS (longueur sortie → nombre de tours), montee, pente (bas du ruban), derive, fin et pas (bout qui se détache) ; k1 « contre » : KX, KY, KZ, KW (place et force) ; dr « drapeau » ; CA : points de passage de la caméra.

**Bouton.** Après l'appui, la page restait un fondu de deux boutons de tailles différentes : « RÉSERVER » se lisait en double de l'image 61 au noir. `bouton(k)` (f11_salles_fini.py) ramène les deux états à la même taille avant de les mêler.

**Calcul final (29/12, prêt).** Images 1-156, une sur 4, 12 échantillons, 48,1 s par image (1600x670, machine chargée), 2,1 Go ; plus les moments où le rabot bouge, à chaque image mais en fenêtre seulement (rabot, copeau, homme, drapeau) :
- `bord f11_salles 90-157 12 @1,2,3,4 .02,.02,.04,.04,0,0,1,.82` (la belle passe, indispensable ; 48 à 59 % du cadre) ;
- `bord f11_salles 1-31 12 @1,2,3,4 .02,.02,.04,.04,0,0,1,.60` et `bord f11_salles 36-83 12 @1,2,3,4 .02,.02,.04,.04,0,0,1,.60` (passes floues derrière le téléphone ; le rabot n'y descend jamais plus bas que 55 % de la hauteur ; sans elles le rabot et son copeau se dédoublent dans les images sautées, vu sur 22 et 50).
De 31 à 36 et de 82 à 90 le rabot est arrêté : le pas de 4 suffit (vu sur 81).
