# n9a « Porter la voix » : 107 images (4,458 s ; dans le film de 58,708 à 63,167 s)

**Mise à jour du 25/12, 14 h 05 (dernière décision ; elle passe avant tout le reste).** Vos images de 10:39 (1, 107) et l'essai de mouvement montrent une très belle salle. Trois défauts restent, à traiter dans cet ordre, puis c'est fini :
1. **Son crâne lisse et brillant** : c'est ce qui trahit le plus la 3D, et ce n'est pas lui. Cheveux ras, courts, gris argentés sur les côtés et la nuque (duvet dense, relief fin, bord doux sur la nuque et derrière l'oreille), peau mate. Jamais de profil ni de visage.
2. **Les lumières font une veillée aux bougies** : petits points orange réguliers. Il faut de grands disques flous (18 à 40 pixels en 1600 de large), **vert clair laiteux**, tailles et forces inégales, par petits groupes ; le sien, sur le pupitre, doré, s'allume le dernier (image 95). Même flou de la salle du début à la fin.
3. **Le logo lumineux de la FEG au fond de la salle** : absent des images de 10:39. Au-dessus du dernier rang, lisible malgré le flou de l'image 6 à la fin (fichier déjà utilisé ailleurs : voir `plans/n9b_textures.py`). C'est lui qui dit « Fédération des Entreprises du Gabon ».
Le veston : col, couture d'épaule, fente ; pas un pull. Pupitre plus sombre, moins rose.

**Mise à jour du 25/12, 10 h 30 (second jury et votre essai de 10:18 ; elle passe avant tout le reste).** Le plan a trouvé son image : lui, de dos, devant une salle floue. La règle : **garder l'optique de l'image 1 jusqu'au bout.** Vers l'image 97 la salle redevient presque nette et l'on voit des mannequins, tous dans la même pose. Donc :
1. Même flou du début à la fin (ouverture plus grande si la caméra recule) : aucun visage, aucun buste lisible. Les anneaux deviennent de grands disques inégaux, coupés en amande vers les bords.
2. L'onde vient du fond vers lui (10 h 20) : irrégulière, par petits groupes, jamais une grille ; disques **vert clair laiteux**, le sien doré.
3. **Sa tête** : un crâne lisse et brillant fait image de synthèse. Cheveux ras grisonnants (court duvet, relief fin, bord net sur la nuque), peau mate avec un léger grain ; col de chemise et col de veste bien dessinés. Le veston doit se lire comme un veston (couture d'épaule, col, fente), pas comme un pull.
4. Le pupitre : bois plus sombre et moins rose.
5. Pour le rendu final : toutes les images sont à calculer.

**Mise à jour du 25/12, 10 h 20 (elle passe avant tout le reste).** Même décor, même caméra ; **l'ordre de la lumière s'inverse** :
1. « Il porte la voix des entreprises » : la voix vient des entreprises et monte **vers lui**. Les anneaux s'allument du dernier rang vers lui, de l'image 69 (2,85 s) à l'image 93 (3,85 s), en accélérant ; le sien s'allume le dernier, le plus fort, à l'image 95 (3,9 s, pendant « entreprises », 3,60 à 4,27 s), et cerne sa silhouette d'un filet de lumière. Il reçoit et il porte ; il n'allume pas une foule.
   Dans `plans/n9a_commun.py` : `F_VOIX = 69` (le dernier rang), `F_FIN = 93` (le premier rang), `F_MICRO = 95` (le sien).
2. **Le logo de la FEG d'abord** : allumé au fond dès l'image 6, lisible malgré le flou pendant « Fédération des Entreprises du Gabon » (jusqu'à 2,34 s). C'est de lui que l'onde semble partir.
3. **Les anneaux des micros : verts** (vert clair un peu laiteux), grandes bulles inégales dans le flou, tailles et forces irrégulières. En ambre et en petits points réguliers devant des corps sombres, on croit voir une veillée aux bougies. Le sien : doré.
4. La salle reste floue jusqu'au bout ; la netteté reste sur lui. Son dos est celui d'un veston : col, couture d'épaule, fente, plis aux aisselles (sur l'épreuve on dirait un pull).

**Mise à jour du 25/12, 10 h 05 (elle remplace ce qui la contredit plus bas).** Les instants de la voix étaient décalés : ils viennent maintenant du son lui-même.
1. Vos images de 09:58 sont très belles (têtes brunes, vestes sombres, gradins) : gardez. Restent : un flou plus fort sur la salle (les corps se devinent, on ne les détaille pas), des anneaux de micro plus grands (bulles de 14 à 30 pixels, inégales), et au fond, au-dessus du dernier rang, un grand logo de la FEG lumineux, un peu flou au début, net quand l'onde de lumière l'atteint.
2. (Remplacé : voir en tête, l'onde va maintenant du fond de la salle vers lui.)

**Idée.** Une grande salle de conférence, la nuit. Un homme en costume, de dos, au pupitre. Devant lui, dans l'ombre, des centaines de sièges en arc de cercle, chacun derrière une table avec un petit micro de conférence. Au mot « voix », les anneaux lumineux des micros s'allument, rang après rang, **du fond de la salle jusqu'à lui**, et le sien en dernier, le plus fort.
Il porte la voix des entreprises : elle monte vers lui, l'image fait exactement cela. Entrée : coupe franche depuis la ville allumée (p4). Sortie : coupe franche vers le pupitre en gros plan (n9b).

**Voix (secondes du plan).** « À la tête de la Fédération des Entreprises du Gabon (0,19–2,34), il porte la voix (2,85–3,54 ; « voix » 3,35) des entreprises (3,60–4,27) : »
- 0 → 2,9 s : l'homme au pupitre, à contre-jour d'une poursuite ; la caméra glisse derrière son épaule et découvre la salle, déjà pleine, dans la pénombre. Un ou deux micros allumés seulement.
- 2,85 → 3,85 s : l'onde de lumière part du dernier rang, sous le logo, et descend vers lui (elle accélère). 3,9 s : son micro s'allume, plus fort. Fin : toute la salle est allumée derrière sa silhouette.

**À faire.**
1. L'homme : `lib/human/homme.blend`, comme dans `plans/p2.py` (de dos, chauve, lunettes rondes, costume). **Jamais de visage, jamais de profil net** : dos ou trois quarts dos à contre-jour. Vérifier la nuque, le col, les épaules en 1600x670. Souffle et micro-mouvements du buste ; mains hors champ ou cachées par le pupitre.
2. Le pupitre : bois d'okoumé et laiton, bord mouluré, petite lampe de lecture, deux micros col de cygne à bonnette de mousse au premier plan (grain de la mousse, reflet sur le tube), feuilles posées. Aucun logo sur le pupitre côté orateur. L'anneau de son micro s'allume le dernier (image 95).
3. La salle : 12 à 16 rangs de tables courbes sur gradins, 350 à 500 places, un buste derrière chaque micro. Bustes de MakeHuman (variantes de `homme.blend` : carrures, vestes sombres, robes et chemises claires ou colorées, têtes un peu tournées, un tiers de femmes) : on ne voit que des silhouettes floues, éclairées par derrière (portes et lampes du fond) ; jambes cachées par les tables. Quelques places vides.
   Plafond haut à lames de bois, lampes en ligne, balcon au fond, porte entrouverte lumineuse. Salle inventée : aucune ressemblance avec un lieu officiel.
4. Les micros : tige fine et anneau lumineux ambre (ou vert, à choisir selon l'image) de 2 cm, qui éclaire un peu la table et le menton du voisin ; halos ronds dans le flou. Allumage rang par rang, du dernier au premier, de l'image 69 à l'image 93, un léger désordre dans chaque rang (`F_VOIX`, `F_FIN`, `F_MICRO` dans `plans/n9a_commun.py`, lus par le son).
5. Lumière : poursuite chaude venue du haut derrière la salle vers l'orateur : liseré sur le crâne, les épaules et les micros ; air légèrement brumeux (faisceaux en finition). Le reste bleu sombre. Médiane de l'image au-dessus de 0,10.
6. Caméra : 40 à 50 mm, hauteur d'épaule, départ près de l'épaule droite, glissé latéral et léger recul montant ; du poids. Profondeur de champ : l'homme et les micros du pupitre nets, la salle en bulles, puis bascule douce vers la salle quand l'onde part.
7. Rendu : décor fixe, lumières par couches mélangées en finition (chaque rang = une couche peu coûteuse, ou les anneaux ajoutés en finition par position comme les lampes de `plans/p4_fini.py`). Reprojection possible une image sur deux.

8. Au fond, derrière le dernier rang : un grand logo de la FEG lumineux (contours : `plans/p5_logo.py`), sobre, un peu flou mais lisible tout de suite.

**Interdits.** Drapeau d'un autre pays, autre logo que celui de la FEG, texte, écran avec image, uniforme.
