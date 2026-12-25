# n9a « Porter la voix » : 107 images (4,458 s ; dans le film de 58,708 à 63,167 s)

**Mise à jour du 25/12, 10 h 05 (elle remplace ce qui la contredit plus bas).** Les instants de la voix étaient décalés : ils viennent maintenant du son lui-même.
1. Vos images de 09:58 sont très belles (têtes brunes, vestes sombres, gradins) : gardez. Restent : un flou plus fort sur la salle (les corps se devinent, on ne les détaille pas), des anneaux de micro plus grands (bulles de 14 à 30 pixels, inégales), et au fond, au-dessus du dernier rang, un grand logo de la FEG lumineux, un peu flou au début, net quand l'onde de lumière l'atteint.
2. L'anneau du micro de l'orateur s'allume d'abord (2,95 s, image 72) ; l'onde part sur « voix » (3,35 s, image 81) et atteint le fond à l'image 101.

**Idée.** Une grande salle de conférence, la nuit. Un homme en costume, de dos, au pupitre. Devant lui, dans l'ombre, des centaines de sièges en arc de cercle, chacun derrière une table avec un petit micro de conférence. Il parle : au mot « voix », les anneaux lumineux des micros s'allument, rang après rang, du premier au dernier, comme une onde qui traverse la salle.
Sa voix porte celle des entreprises : l'image fait exactement cela. Entrée : coupe franche depuis la ville allumée (p4). Sortie : coupe franche vers le pupitre en gros plan (n9b).

**Voix (secondes du plan).** « À la tête de la Fédération des Entreprises du Gabon (0,19–2,34), il porte la voix (2,85–3,54 ; « voix » 3,35) des entreprises (3,60–4,27) : »
- 0 → 2,9 s : l'homme au pupitre, à contre-jour d'une poursuite ; la caméra glisse derrière son épaule et découvre la salle, déjà pleine, dans la pénombre. Un ou deux micros allumés seulement.
- 3,1 → 4,2 s : l'onde de lumière part du premier rang et gagne le fond de la salle (accélère). Fin : toute la salle scintille.

**À faire.**
1. L'homme : `lib/human/homme.blend`, comme dans `plans/p2.py` (de dos, chauve, lunettes rondes, costume). **Jamais de visage, jamais de profil net** : dos ou trois quarts dos à contre-jour. Vérifier la nuque, le col, les épaules en 1600x670. Souffle et micro-mouvements du buste ; mains hors champ ou cachées par le pupitre.
2. Le pupitre : bois d'okoumé et laiton, bord mouluré, petite lampe de lecture, deux micros col de cygne à bonnette de mousse au premier plan (grain de la mousse, reflet sur le tube), feuilles posées. Aucun logo sur le pupitre côté orateur. L'anneau de son micro s'allume le premier (« porte », image 73).
3. La salle : 12 à 16 rangs de tables courbes sur gradins, 350 à 500 places, un buste derrière chaque micro. Bustes de MakeHuman (variantes de `homme.blend` : carrures, vestes sombres, robes et chemises claires ou colorées, têtes un peu tournées, un tiers de femmes) : on ne voit que des silhouettes floues, éclairées par derrière (portes et lampes du fond) ; jambes cachées par les tables. Quelques places vides.
   Plafond haut à lames de bois, lampes en ligne, balcon au fond, porte entrouverte lumineuse. Salle inventée : aucune ressemblance avec un lieu officiel.
4. Les micros : tige fine et anneau lumineux ambre (ou vert, à choisir selon l'image) de 2 cm, qui éclaire un peu la table et le menton du voisin ; halos ronds dans le flou. Allumage rang par rang de l'image 74 à l'image 101, un léger désordre dans chaque rang (`F_VOIX`, `F_FIN` dans `plans/n9a_commun.py`, lus par le son).
5. Lumière : poursuite chaude venue du haut derrière la salle vers l'orateur : liseré sur le crâne, les épaules et les micros ; air légèrement brumeux (faisceaux en finition). Le reste bleu sombre. Médiane de l'image au-dessus de 0,10.
6. Caméra : 40 à 50 mm, hauteur d'épaule, départ près de l'épaule droite, glissé latéral et léger recul montant ; du poids. Profondeur de champ : l'homme et les micros du pupitre nets, la salle en bulles, puis bascule douce vers la salle quand l'onde part.
7. Rendu : décor fixe, lumières par couches mélangées en finition (chaque rang = une couche peu coûteuse, ou les anneaux ajoutés en finition par position comme les lampes de `plans/p4_fini.py`). Reprojection possible une image sur deux.

8. Au fond, derrière le dernier rang : un grand logo de la FEG lumineux (contours : `plans/p5_logo.py`), sobre, un peu flou au début, net quand l'onde de lumière l'atteint.

**Interdits.** Drapeau d'un autre pays, autre logo que celui de la FEG, texte, écran avec image, uniforme.
