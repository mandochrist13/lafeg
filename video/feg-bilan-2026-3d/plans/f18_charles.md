# f18_charles (8,5 s = 204 images, + 10 → 214)
« Moi, c'est Charles. Je suis l'exemple, dans le formulaire de la FEG. Les rendez-vous, eux, sont vrais. » (version 4 ; l'image n'a pas changé)
Le soir, dans la salle de réunion : sur la grande table, le téléphone dans sa cale montre le formulaire « Espace Membres FEG » ; à côté, un carton de nom vierge, à demi dans l'ombre du téléphone, et un crayon couché sur sa cale ; derrière, la chaise d'okoumé percée, poussée sous la table, dans le soleil bas.
La caméra part de près (0,41 m) et avance sur « Prénom * / Ex: Charles » (lisible dès l'image 1, grand quand la voix dit « Charles », images 19 à 26, tenu jusqu'à l'image 146), puis glisse à gauche du téléphone : la mise au point passe sur le dossier (images 146 à 163), où se lisent « 24 décembre accord Gouvernement - FEG », « 27 octobre Kimba Connect », « 7 oct. SEEG », « 15 oct. budget 2027 » entre les trous.
- On regarde vers +x (le mur de bois) ; la mer et le soleil sont à gauche. u = vers la droite de l'image.
- Décor : `decor_salle("soir")` sans personne ; un drapeau (invisible) garde le mur de bois dans l'ombre derrière la chaise ; soleil : variables `SH, SAZ, SE`.
- Capture : feg26/ecrans/film_membre.png (coupée avant l'adresse du support). La finition fait le point sur le champ « Prénom » (`ANCRE`).
- Réglages : `APPROCHE` (distance œil - téléphone), `E0, E1` (cadre au début et à la fin de l'avancée), `CA` (glissement), `OUV` (ouvertures).
- Relecture du 29/12 : okoumé doré du soir (dore() : dossier, cale, cale du carton), soleil 7,5 et ciel 0,12 au lieu de 12 et 0,22 : bois dense, vrais noirs dans les trous et au mur ; départ plus près ; gris du formulaire plus soutenus (CP) et un souffle plus gras (gras()), écran un peu plus lumineux (FE 0,95). Le cadre de fin sur les dates n'a pas changé. Le copeau et la moitié du carton vierge sont désormais hors du champ.

- Lueur du téléphone sur la cale : LU .028 au lieu de .07 (la bande au pied de l'écran tournait au rose pâle).

**Calcul final (29/12, prêt).** Images 1-204, une sur 4, 12 échantillons, 43,2 s par image (1600x670, machine chargée), 1,4 Go ; images 153 à 204 toutes calculées, entières (glissement, mise au point qui passe aux dates, puis dates lues : recomposées, la dernière lettre de « Connect » et « 1er déc. » se dédoublent, même au pas de 4 sur la caméra presque arrêtée). Avant 156 les images sautées passent par `liseres` (f09_ecran.py). S'il faut gagner du temps : 189-204 au pas de 2 reste acceptable, pas au-delà.
