# n9c « La feuille de route » : 77 images (3,208 s ; dans le film de 63,167 à 66,375 s)

**Mise à jour du 25/12, 14 h 05 (dernière décision ; elle passe avant tout le reste).** Bravo : votre essai de mouvement de 10:52 est **choisi pour le film** (n9b est écarté). La page 258, la longue table, la grande porte, lui sur le seuil : tout se comprend d'un seul geste. Il reste, dans cet ordre :
1. **La table est brûlée** : à partir de l'image 37 les feuilles ne sont plus qu'une nappe blanche. On doit voir **258 feuilles séparées**, texte gris imprimé, ombres fines entre elles, bois visible entre les rangées : baissez la lumière rasante sur la table et sur le papier (blanc du papier à 0,75 au plus dans l'image finale), laissez le reflet de la porte seulement sur le dernier tiers.
2. **Dehors** : l'ordre vient de n10b (vol face à la côte) : ciel clair, puis forêt verte, trait de sable doré, mer bleue en bas, en bandes horizontales douces et brumeuses, de l'autre côté de l'eau. Aujourd'hui : forêt à gauche, mer à droite. Le sable doit se voir.
3. **Lui** : à peine plus grand (un cinquième de la hauteur du cadre, donc rapprochez la caméra finale ou avancez-le), silhouette d'homme en costume qui se tient droit, bras le long du corps, jambes visibles et séparées ; cheveux ras gris ; il respire. Aujourd'hui il est un peu tassé et coupé aux genoux par la table.
4. La page de titre : le jour rasant blanchit les chiffres (258 est gris) : encre bien noire et nette, papier moins blanc, grain visible.
5. Bords crénelés de la porte sur le ciel (ligne pointillée sur l'arc et le montant de droite) : à lisser.
Puis mesurez le temps par image et écrivez les commandes finales dans `plans/n9c.md`.

**Mise à jour du 25/12, 10 h 30 (ce qui a changé depuis la première lecture ; le texte plus bas est déjà corrigé).**
1. **Dehors, par la porte** : en face, de l'autre côté d'un bras de mer, trois bandes horizontales douces et floues : forêt verte en haut, trait de sable doré, mer bleue en bas, ciel clair au-dessus. Le même ordre que le drapeau, que le plan suivant (n10b, vol face à la côte) révèle. Plus de « forêt à gauche, mer à droite ».
2. **La table est cirée mate** (rugosité 0,5 ou plus) : un reflet net empêcherait de sauter des images.
3. **Lui** : cheveux ras grisonnants, pas un crâne lisse et brillant.
4. Deux essais pour trouver le bon cadre de la table, pas plus. Si la composition finale n'est pas belle à votre deuxième épreuve, dites-le franchement dans votre rapport : le plan n9b (le document) est la solution de secours.

Autre version du plan n9b (le document dont les pages défilent, en construction de son côté). On gardera la plus forte des deux. Ne touchez à aucun fichier `n9b*` ; vous pouvez les lire et en copier des morceaux.
(Récrite le 25/12 à 10 h 20. L'ancienne idée, une pluie de feuilles qui dessinent un chemin sur le sol d'une salle vide, est abandonnée : des recommandations que l'on piétine, et une salle sans personne qui ressemblait à un hommage funèbre. Aucune feuille ne tombe, aucune feuille par terre.)

**Idée.** La biographie appelle ces 258 recommandations « une feuille de route ». Ici, on la voit, d'un seul mouvement de caméra. On part de tout près d'une page de titre posée au bout d'une très longue table : 258, RECOMMANDATIONS, 2026. La caméra relève les yeux et avance : la table file droit devant, couverte de feuilles blanches bien rangées, comme une route,
jusqu'à la grande porte de p2, **ouverte sur le pays**. Et là, debout sur le seuil, de dos, **lui** : il regarde dehors. Au plan suivant (n10b), on voit ce qu'il voit. Ton : clair, solide, vivant ; un matin de travail, pas une cérémonie.
Entrée : coupe franche depuis la grande salle sombre (n9a). Sortie : coupe franche sur un temps fort de la musique, vers n10b (on passe à côté de lui et l'on sort).

**Voix (secondes du plan, mesurées sur le son).** « deux cent cinquante-huit recommandations (0,27–1,78) en deux mille vingt-six (1,93–2,75). »
- Images 1 à 22 : la page de titre, 50 à 60 % de la largeur du cadre, nette, le texte se lit d'un coup d'œil ; le jour rasant de la porte allume le grain du papier ; un coin frémit. Légère avance, jamais figée.
- Images 20 à 60 : le regard se relève et la caméra avance de 2,5 à 3,5 m au-dessus de la table (moins de 4 m/s) ; les rangées de feuilles défilent sous nous, le point glisse de la page à la porte. La table se comprend vers l'image 40 (1,6 s), lui vers l'image 48 (2,0 s).
- Vers l'image 36, un souffle d'air entre par la porte et court sur les feuilles jusqu'à nous : les coins se soulèvent l'un après l'autre, comme un frisson, puis se reposent ; aucune ne s'envole.
- Images 60 à 77 : le cadre se pose : la porte immense, le paysage lumineux, lui, la table qui mène à lui. Il respire ; le bas de sa veste bouge un peu ; la poussière brille. La caméra dérive encore de 0,15 m/s.

**Matière existante.** La salle, sans l'homme, est déjà recopiée de p2 : `plans/n9c_salle.py` (repère : porte dans le plan y = 0, marche à y = −3,30, palier à z = 0,16, salle du côté y < 0, axe x = 0, piliers à x = ±4,30, mur du fond à y = −27). Page imprimée : `plans/n9c_page.py`, `plans/n9c_textures.py`, `plans/n9b_textures.py`. L'homme : `lib/human/homme.blend`, comme dans `plans/p2.py` (de dos ou trois quarts dos, à contre-jour, **jamais de visage ni de profil**).
Les autres fichiers `plans/n9c_*` et `epreuves/n9c/` viennent de l'ancienne idée : reprenez ce qui sert, effacez le reste de vos imports.

**À faire.**
1. **Commencez par l'image 70** (la composition finale), en 960x402, puis l'image 12 (la page). Point de départ : 26 à 28 mm, caméra finale vers (0, −17, 1,6 à 2,2), regard vers le milieu de la porte ; la porte ouverte occupe environ 80 % de la hauteur du cadre, lui environ 20 %.
   Il se tient sur le seuil (vers y = −0,8, z = 0,16), un peu décalé de l'axe si cela montre sa silhouette entière à côté du bout de la table ; sinon au bout, coupé aux genoux par la table : choisissez la plus forte. Il est debout, solide, les mains dans le dos ou le long du corps, tête droite, cheveux ras grisonnants (pas un crâne lisse).
2. **La table** : okoumé brun-rouge, plateau de 1,75 m de large, 15 m de long (de y = −19,4 à y = −4,4), dessus à 0,78 m, chants et pieds simples, faite de plusieurs plateaux aux joints fins ; usée, cirée **mate** (rugosité 0,5 ou plus : un reflet net empêcherait de sauter des images). Quelques chaises en bois tirées le long, un ou deux dossiers, des lunettes, un crayon : des gens travaillent ici.
3. **Les feuilles** : une page de titre seule au bout le plus proche, puis exactement **258 feuilles** A4 en 6 x 43 (pas d'environ 0,25 x 0,336 m) ; pose humaine : décalages de 3 à 10 mm, angles de ± 1,5°, coins un peu relevés, ombre de contact. Chacune porte quelques lignes grises et, en bas, son numéro (lisible seulement au premier plan, dans l'ordre). **Comptez-les dans le script** (`assert`) et écrivez-le dans `n9c.md`. Aucun texte inventé lisible.
4. **Dehors, par la porte** (vantaux ouverts à 85–90°) : la brume de p2 s'est levée, **on voit le pays**. En face, de l'autre côté d'un bras de mer, trois bandes horizontales douces, floues et un peu brumeuses : la forêt verte en haut, un trait de sable doré, la mer bleue en bas ; au-dessus, le ciel clair. Le même ordre que le drapeau, sans le dire : le plan suivant (n10b) le révèle.
   Jamais un rectangle blanc. Horizon vers 2,2 à 2,8 m de haut dans la porte, un peu au-dessus de sa tête ou à hauteur d'épaules : choisissez ce qui dessine le mieux sa silhouette. Dès qu'une première image de n10b existe (`epreuves/n10b/`), prenez-la, floutée ; en attendant, un dégradé peint.
5. **La lumière** : le jour entre de face par la porte ; il rase la table, allume les feuilles, découpe sa silhouette ; piliers et murs dans l'ombre chaude, encore lisibles. Médiane de l'image finie entre 0,14 et 0,26. Un peu de poussière et de lumière dans l'air (comme p2). C'est un matin.
6. **Calcul** : tout est immobile sauf la caméra, une trentaine de coins de feuilles et l'homme qui respire. Une image sur deux avec reprojection (`--mode fixe`), l'homme et les coins à part si besoin (`tools/zone.py`). Visez 15 s par image en 1600x670, mémoire sous 3,5 Go.
7. Pour le son, dans `plans/n9c_commun.py` (récrivez-le) : `T_SOUFFLE` (seconde où le souffle entre), `T_REGARD` (seconde où la caméra commence à se relever).

**Interdits.** Visage, main en gros plan, bougie, fleur, drapeau, chaise vide mise en valeur, feuille par terre, autre chiffre lisible en grand que 258 et 2026, texte de recommandation inventé, porte toute blanche.
