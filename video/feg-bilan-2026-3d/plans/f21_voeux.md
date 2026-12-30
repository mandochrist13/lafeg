# f21_voeux : la nuit des vœux (version 2 : 15,5 s = 372 images, + 4 de marge = 376)

> **Version 4** : avant-dernier plan du film (le président vient après), 514 images. Le voisin n'a plus de chapeau, le numéro est le +241 11 77 55 95, et tout commence un tiers de seconde plus tard. La fiche qui suit est celle de la version 2. En version 3, le plan durait 22 s (528 images) : après la voisine, Charles répond. Les textes du mur et leurs instants sont dans `f21_voeux_commun.py`.

La nuit de la Saint-Sylvestre dans l'atelier de f14 et f15. La guirlande et la fenêtre bleue d'abord ; à 1,30 s la petite lampe du téléphone s'allume : **2027** s'écrit en 55 points de lumière sur le mur ; les vœux de la FEG s'écrivent autour, à la lumière. La voisine se penche vers l'ancien (« Mais qu'est-ce qu'il fabrique encore ? »), il hausse les épaules ; « Rendez-vous en » 2027 ; le plus beau bouquet du feu d'artifice part sur le dernier accord ; l'image tient.

État au 29/12, 17 h 05 (après relecture) : corrigé, essayé en mouvement, **prêt pour le calcul final** (non lancé). Planche : `feg26/planche_f21_voeux.jpg`. Critique et liste des corrections : `feg26/spec/critique-v2-voeux.md`. Air autour de 2027 donné après la remarque de 16 h 40 ; toutes les lignes ont des capitales d'au moins 24 pixels sur 1080 (2,2 %).

## Ce que la relecture a changé (16 h 50 à 17 h 05)
- **Voisine** : la tête tourne maintenant sur les épaules (`TETE` = 60 degrés, loi `tourne(f)`, `gestes_voisine()` dans `f21_voeux_objets.py`), elle part quatre images avant le corps et revient avant lui ; le corps ne pivote plus que de 30 degrés.
- **Charnière du bateau** : elle était noire (miroir dans une pièce sombre) ; un panneau chaud qu'elle seule voit (`reflet_laiton`, force `LAITON` .40) lui rend son or, comme dans f12e.
- **Planche de 2027** : okoumé brut au dessin marqué, lampe de la chaise descendue (`WC` .80 au lieu de 1.25) : on voit du bois, plus un abat-jour.
- **Feu d'artifice** : braises dorées et non plus rouges (`FEUX`, deuxième couleur).
- **Avant la lampe** : les trous de la planche se fondent dans le bois (finition), `OMBRE` .58 : « 2027 » ne se devine plus.
- **Poussière** : moins de grains, presque aucun entre les points du mur (`POUSL` 3).
- **Antenne de télévision** : elle dépassait encore derrière la joue de l'ancien (image 345) ; retirée de ce plan (sommets x = -6,89 de « silhouettes », descendus sous le sol).
- **Fenêtre à 8 échantillons** au lieu de 16 : image identique à l'œil (écart moyen 0,007 avant grain), 11 s de processeur au lieu de 19,5.
- Contrôlé : 24 images consécutives du geste (132-143, 166-177) assemblées par la vraie chaîne ; pas de 8 au repos contre toutes les images (97-105) : écart moyen 0,005, rien de visible ; images 150 et 345 en 1600x670, 12 échantillons, toutes lumières : 120 s de processeur, 77 à 95 s au mur avec quatre autres Blender en marche.

## Fichiers (tous dans plans/)
- `f21_voeux_commun.py` : TOUT ce qui se règle. En tête, les instants (images) : `ALLUME`, `PENCHE`, `PARLE`, `HAUSSE`, `REDRESSE`, `ACCORD`, `FEUX` ; puis `TEXTES` (texte, début en s, hauteur de la ligne, hauteur des capitales, graisse) ; le cadre ; le motif 5 x 7 de 2027, la planche, la lampe et le mur (les trous se déduisent des points voulus sur le mur : changer `L27`, `Z27` ou `X27` recalcule la planche) ; les deux guirlandes ; les lois de lumière `lampe(f)`, `souffle(f, g)`, `feu(f)` ; les gestes des voisins.
- `f21_voeux.py` : la scène. `f21_voeux_objets.py` : planche brute, sciure, guirlandes, sapin de lattes, rubans, gestes de l'ancien (formes clés).
- `f21_voeux_fini.py` : `fini(E, cam, f, d)`, finition d'une image : feu d'artifice dans le ciel, écran du téléphone, points, rayons, vœux, rayon de lune, halo, vignette, AgX.
- `f21_voeux_film.py` : assemble les couches, les dose, appelle `fini`. `f21_voeux_final.sh` : le calcul final.
- Jouets importés : `jouet_camion.camion()`, `jouet_bateau.bateau()` (agrandis 1,35 fois, un ruban chacun).

## Instants calés sur la voix (fiche V2-plans.md, 16 h 07)
Voix : vœux de 2,0 à 5,3 s ; la voisine de 5,6 à 7,2 s ; « Rendez-vous en 2027. » de 7,95 à 9,45 s ; dernier accord à 9,10 s. Les mots du mur sont ceux de la voix (`TEXTES`) : « De notre table à la vôtre » à 2,05 s, « Joyeuses fêtes et bonne année » à 3,5 s.
- `ALLUME` 32 (1,30 s) ; `PENCHE` 130-148 (5,4 à 6,1 s ; la tête part à 126) ; `PARLE` 134-174 ; `HAUSSE` 164 (épaules en haut à 7,05 s) ; `REDRESSE` 180-210 ; `ACCORD` 219 (9,1 s : les points gonflent de 24 %, le grand bouquet part une image avant).

## Comment c'est éclairé
- Nuit et lune de f14 (`COUCHE=nuit`), guirlande en deux groupes, une ampoule sur deux (`guirA`, `guirB`), lampe + son rebond sur l'enduit + écran (`lampe`), lueur du feu d'artifice (`feu`).
- La lampe du mur ne « voit » qu'un masque sans épaisseur percé des mêmes trous que la planche (light linking) : points ronds et nets, dossier de la chaise ignoré (il est juste derrière la planche et l'aurait bouchée). La planche, la chaise et la sciure ont leur propre lampe, plus faible, comme dans f15.
- Avant la lampe, la finition garde la chaise dans l'ombre (`OMBRE` .58) et fond les trous dans le bois : on ne lit pas « 2027 » trop tôt sur la planche.
- Aucun grain de poussière n'est dessiné près des lettres (il ferait un faux point dans le numéro).
- Le feu d'artifice est dessiné à la finition, derrière les voisins, le palmier et la fenêtre. Ses couleurs sont très saturées exprès : le bleu du ciel s'y ajoute et les ramène à l'or.

## Calcul par couches (pourquoi c'est rapide)
La caméra avance de 16 cm en tout et s'arrête ; le décor ne bouge pas. Chaque lumière du décor : quatre images clés seulement (1, 126, 251, 376), recalées par `tools/milieu.py`. Seule la fenêtre (voisins) est calculée plus souvent : une image sur 8 (recalée elle aussi, `recale`), et toutes les images pendant le geste (`PENCHE` - 8 à `REDRESSE` + 6, lu par le script).
Vérifié en 640x268 : image composée (3 clés) contre calcul direct de toutes les lumières, image 97 : écart moyen 0,006 ; aucun saut de lumière aux images clés ni aux bords de la plage dense ; ciel stable à 0,01 niveau près.

    ./plans/f21_voeux_final.sh voisins      # la fenêtre, 1600x670, 8 échantillons : 132 images à 11 s de processeur
    ./plans/f21_voeux_final.sh decor        # 5 lumières x 4 images, 12 échantillons : 113 s de processeur l'image (mesuré), 87 s au mur avec quatre autres Blender en marche
    ./plans/f21_voeux_final.sh film         # fini/f21_voeux/fini_0001.png … fini_0376.png : environ 5 s l'image, trois à la fois
    ./plans/f21_voeux_final.sh tout         # les trois à la suite ; reprend où il s'est arrêté ; journal out/f21_voeux_final.log

(processeur : diviser par 4 quand la machine est libre.) Disque : environ 0,8 Go de couches, 0,8 Go d'images finies.
**Décaler `ALLUME`, `ACCORD`, `FEUX` ou `TEXTES`, ou changer une dose de lumière : aucun calcul de Blender, seulement `REFAIT=--refait ./plans/f21_voeux_final.sh film`** (`IMAGES=32,168,345` pour n'en refaire que quelques-unes). Décaler `PENCHE`, `PARLE`, `HAUSSE`, `REDRESSE` : effacer les images de `final/f21_voeux_voisins`, relancer `voisins` puis `film`.

Épreuve d'une image, toutes lumières ensemble : `./ep.sh f21_voeux 330 960x402 8`. Essai de mouvement : `./bout.sh f21_voeux 1-376 8`.
Même chaîne en petit : `PV=16 PG=4 PD=188 ./plans/f21_voeux_final.sh tout 640x268 8 6 epreuves/f21_voeux_essai`.

`epreuves/f21_voeux_essai/` garde les couches en petit (décor : 3 clés ; fenêtre : une image sur deux pendant le geste) pour essayer une finition sans rien calculer : `IMAGES=60,172,300 REFAIT=--refait ./plans/f21_voeux_final.sh film 640x268 8 6 epreuves/f21_voeux_essai`. `essai.mp4` (24 i/s) y montre le mouvement complet, mais avec les gestes et la hauteur des lignes d'avant 16 h 10.

## Réglages sans calcul (variables d'environnement de la finition)
`TEXTE` .50 (niveau des lettres), `POINTS` .95, `RAIS` .58 (rayons), `POUSL` 3 (poussière dans les rayons), `FEUX` 6 (bouquets), `OMBRE` .58, `HALO` .11, `EXPO` 2.0. Dans la scène : `WL`, `WC`, `WG`, `WF`, `WR` (forces des lampes), `NUIT`, `LUNE`, `CIEL`, `CX`…`FOC` (cadre).

Durée totale : environ 5 700 s de processeur, soit 25 minutes machine libre, une heure quand quatre autres Blender tournent. Si le temps manque : `PD=188` (trois images clés de décor au lieu de quatre, 15 images au lieu de 20 ; vérifié en petit seulement).

`epreuves/f21_voeux/fini_0168.png` et les EXR de ce dossier datent d'avant la relecture (charnière noire, planche claire) : ne pas s'y fier ; `fini_0020, 0045, 0110, 0150, 0226, 0345.png` sont à jour.

## Ce qui triche, ce qui reste faible
- Le faisceau traverse le dossier de la chaise (light linking) ; dans la vraie vie il serait bouché : personne ne le voit, la planche le cache.
- Focale 24 mm (la fiche disait 26 à 30) et 2027 large de 2,24 m (la fiche disait 2 m) : c'est ce qu'il faut pour tenir la fenêtre, l'établi et cinq lignes lisibles sur un téléphone.
- La chaise et le téléphone sont en partie dans le cinquième du bas (sous-titres), pieds coupés.
- Les jouets sont petits (60 à 130 pixels) : on reconnaît le bateau, sa charnière dorée et le camion.

## Dernière relecture, sur les images finales (29 décembre, 19 h)
Les 372 images regardées par un relecteur extérieur, puis corrigées à la finition, sans calcul 3D :
- **Un sixième bouquet** part à l'image 346 : sans lui, le film finissait sur un ciel vide ; il est grand ouvert sur la dernière image, celle qui reste à l'écran et peut servir de carte de vœux. Il n'a pas de coup dans le son (il arriverait après la fin).
- Chaque bouquet naît d'une étincelle et s'ouvre en trois images (il naissait en disque flou, comme une lune).
- La lueur du feu ne se pose plus que sur les corps : un second liseré pointillé flottait à 3 pixels des silhouettes. Images refaites : `REPRISES` (8 à 26, 84 à 112, 218 à 276, 306 à 372).
- De 345 à 353, la poussière devant la fenêtre et un petit éclat de ciel sous le toit du voisin s'effacent en fondu (`FEN_NETTE`). Si l'on refinit tout le plan : `FEN_NETTE = (0, 1)` et `REPRISES = ((1, 400),)`.
- « À nos membres, à nos partenaires : merci. » (sur le mur, `TEXTES` de `f21_voeux_commun.py`) reste jusqu'à la dernière image.

## Version 4, corrigé après la relecture des images (30 décembre)
- **Le visage de la voisine** : sous les bandes du foulard, une calotte lisse descend devant le front et les yeux. Quand elle se tournait, cette calotte avait la couleur claire du foulard : un visage en deux tons, comme un masque. Elle prend maintenant la matière de la peau (`calotte()` dans `voisins_v4.py` ; `VISAGE=foulard` redonne l'ancienne image).
- **Le contour de la tête du voisin** clignotait quand il fait non : ses cheveux ne sont pas un maillage, ils restaient immobiles pendant que le crâne tournait. Ils suivent maintenant la même loi (`gestes_ancien()` dans `f21_voeux_objets.py`).
- Images recalculées : 121 à 217 de la fenêtre ; images refinies : 122 à 232 du plan. Au repos, rien ne change.
