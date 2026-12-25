# Plan n9a « Porter la voix » : mode d'emploi

107 images, 24 i/s (4,458 s ; dans le film 58,708 → 63,167 s). Une grande salle de conférence, la nuit. Un homme de dos, au pupitre, face à une poursuite. Au fond, le logo lumineux de la FEG. La caméra glisse derrière son épaule, recule et monte ; la salle, pleine, reste floue jusqu'au bout. Sur « voix », les anneaux des micros s'allument du dernier rang vers lui, par petits groupes, vert clair laiteux ; le sien, doré, s'allume le dernier (image 95).

## Fichiers
- `n9a.py` : la scène (≈ 230 000 sommets et 52 000 cheveux ; construite en 2 à 3 s). Trois passes dans le même calcul :
  - `homme/<n>.exr` : l'orateur, son pupitre, son anneau doré ; fond transparent ; **toutes les images** ;
  - `anneaux/<n>.exr` : la salle éclairée par les seuls anneaux, tous allumés, en demi-définition ;
  - `<n>.exr` : la salle sans les anneaux (contre-jour bleu, porte, marches, projecteur).
- `n9a_tete.py` : cheveux ras (fibres posées sur la peau à chaque image) et coutures du veston.
- `n9a_commun.py` : mesures de la salle, places, calendrier, groupes, taille et force des bulles, logo, caméra. Lu par la scène, la finition et le son : **ne pas le modifier entre le rendu et la finition**.
- `n9a_pupitre.py` : le pupitre (okoumé sombre, laiton, deux micros, lampe, document relié).
- `n9a_fini.py` : relève le public et éteint les plateaux des tables (`public`), allume les places, met au point, dessine les bulles, le logo, l'air, la poursuite et l'ombre de l'orateur, la poussière ; reprend le bois du pupitre, la lampe, la mousse des micros, le col et la manche (`reprises`), puis pose l'orateur, son filet et sa lueur dorée.
- `n9a_gens.py`, `n9a_gens.sh` : ont servi une fois à fabriquer `lib/n9a/g_00…15.npz` (seize personnes assises, sans visage). `n9a_vue.py`, `n9a_vue_fini.py` : contrôle du public. Inutiles au rendu.

## Réglages de finition (sans recalcul, par variable d'environnement)
`FLOU` (23 : flou de la salle), `FLOU_LOGO` (6), `LOGO` (éclat du logo), `ECLAT` (force des bulles), `HALO`, `LUEUR` (lumière des anneaux sur la salle), `SIEN` (1,8 : lueur dorée), `CERNE` (2,4 : filet autour de lui), `FAISCEAU`, `EXPO`.
Ajoutés le 25/12 à 16 h : `TABLES` (0,32 : part gardée des plateaux), `GENS` (1,6), `LISERE`, `MASSE` et `TETES` (haut des corps, vestes sombres, têtes), `RONDEUR` (masses arrondies), `PORTE` (0,26), `NAPPE` (lumière de la porte sur les marches), `BOIS` et `VEINE` (plateau du pupitre), `LAMPE` (0,28 : part gardée de la lampe de lecture), `MOUSSE`, `COL` (0,52), `MANCHE`, `ECLAT_SIEN` (pointe aux images 95 à 98).
Ajoutés aux dernières retouches : `ANNEAU` (5 : éclat du croissant au col de la première bonnette), `NOIR_MOUSSE` (0,45), `NOIRS` (0,006 : pied de courbe des noirs, images 66 à 95 puis tenu), `GRAIN_CHEVEUX` (0,24).

## Rendu final
La salle est immobile, sans objet proche, et toujours floue : une image sur huit suffit (15 images : 1, 9, … 105, plus 107), les autres sont recalées par la position de chaque point, pour la salle comme pour la lueur des anneaux (essai du 25/12 à 16 h 20 : écart moyen de 0,7 niveau sur 255 avec une image sur quatre, invisible). L'orateur et son pupitre bougent : ils sont calculés à toutes les images (107), jamais recalés. Une seule commande calcule les trois passes, puis la finition :
1. `cd /tmp/claude-0/s/484716051818/scratchpad/b3d && ./rendu.sh n9a 1-107 8 1600x670 12 4500` → `final/n9a/` et ses dossiers `homme/`, `anneaux/` (attendre `TERMINE` dans `out/n9a_final.log`)
2. `venv/bin/python tools/suite.py n9a 1-107 final/n9a fini/n9a --mode fixe --jobs 2`

Vérification avant la finition : `ls final/n9a/homme | wc -l` doit donner 107, `ls final/n9a/anneaux | wc -l` et `ls final/n9a/*.exr | wc -l` 15. Une image de `homme/` absente donnerait une salle sans orateur. Une reprise après coupure garde ce qui est déjà fait.

Épreuves : `./ep.sh n9a 6,80,107 960x402 8` ; mouvement : `./bout.sh n9a 1-107 4` (long quand la machine est partagée : arrêt automatique à 25 minutes).

## Temps et mémoire (machine partagée, 1600x670, 12 échantillons)
- orateur : 12 à 13 s par image quand la machine est peu chargée, 16 à 30 s sinon ; lueur des anneaux : 12 à 19 s ; salle : 20 à 28 s ;
- total : 107 × 13 + 15 × 15 + 15 × 25 s ≈ 33 min de calcul, soit 19 s par image du film ; 50 à 70 min si la machine est très partagée ;
- finition : 5 à 7 s par image ; mémoire de Blender : 2,1 Go.

## Repères pour le son (seconde du plan)
| seconde | image | événement |
|---|---|---|
| 0,00 | 1 | coupe franche : salle, souffle de la poursuite ; deux micros déjà ouverts |
| 0,04–0,21 | 2–6 | le logo de la FEG s'allume au fond |
| 2,83 | 69 | le logo respire ; dernier rang (12) : premiers anneaux |
| 3,00 / 3,13 / 3,24 / 3,31 | 73–80 | rangs 11, 10, 9, 8 (instant médian) |
| 3,39 / 3,43 / 3,55 / 3,59 | 82–87 | rangs 7, 6, 5, 4 |
| 3,73 / 3,79 / 3,83 | 91–93 | rangs 3, 2, 1 |
| 3,92 | 95 | **le sien**, doré, sur le pupitre : le plus fort |
| 4,458 | 107 | coupe franche |

Instant exact de chaque micro : `n9a_commun.P_["f"]` (image), `P_["a"]` (gauche/droite), `P_["rang"]` (0 = premier rang), `P_["force"]` ; `F_VOIX`, `F_FIN`, `F_MICRO`, `RANGS`.

## Changements du 25/12 après-midi
- Crâne lisse → cheveux ras : 52 000 fibres de 1 à 4 mm, gris argentés sur les côtés et la nuque, plus rares et plus sombres au sommet ; peau mate, sans vernis.
- Points orange → disques vert laiteux de 18 à 40 pixels, forces inégales, par petits groupes, du fond vers lui ; flou de la salle constant.
- Logo de la FEG (fichier officiel blanc, sans sa ligne de texte), lumineux, au mur du fond, visible de l'image 2 à la fin.
- Caméra relevée de 2 à 3 degrés et arrivée 14 cm plus bas, pour que le logo entre dans le cadre sans perdre l'orateur ; trajet et rythme inchangés.
- Veston : coutures (dos, épaule, emmanchure), tête de manche, surpiqûre du col. Pupitre plus sombre.

## Reprise après la critique (25/12, 16 h) : tout à la finition, aucun calcul changé
Les images déjà calculées avec `n9a.py` (3 passes) restent valables.
- Salle pleine dès la première image : plateaux des tables divisés par trois, épaules et têtes relevées place par place, fauteuils vides laissés sombres ; même flou.
- Le sien domine : lampe de lecture baissée des deux tiers, lueur dorée plus large et plus forte, pointe aux images 95 à 98, mousse noire bordée d'or.
- Pupitre : bois brun veiné (138/88/50 environ au lieu de 214/194/192), vernis éteint.
- Col baissé de moitié, ombré, à plis légers ; manche bleu nuit à bord doux, sans taches au coude.
- Filet doré : seulement du côté du micro (joue, cou, épaule droite), largeur variable.
- Bulles : bord doux, cœur plus blanc pour les plus fortes, écart de force plus grand. Porte baissée, marches éclairées dessous.

## Dernières retouches (25/12, 16 h 30) : finition seule, `n9a_fini.py`
Aucun fichier de la scène n'a changé ; les images brutes et les commandes du rendu final restent valables. Copie de l'état précédent : `out/n9a_avant_retouche/`.
- Son micro : l'anneau calculé, que la finition éteignait avec la mousse, est rendu visible : un croissant net et presque blanc au col de la première bonnette. La lueur part de lui. Les deux mousses restent noires (62/42/10 et 45/31/12 à l’image 107, au lieu de 140/100/38 et 154/115/59), avec un bord doré plus fort du côté de l'anneau.
- Noirs : 5e centile de luminance à 0,054 à l'image 107 (il était à 0,079) et 0,048 à l'image 80 (0,061) ; image 6 inchangée (0,040). `LUEUR` passe à 0,75 et `HALO` à 0,80 ; le reste vient de `NOIRS`.
- Contour doré : filet plus doux (1,4 pixel) et moins fort (2,4). La limite entre la manche et le bois, franche au pixel près dans la passe, est lissée (`couches`) : plus de marches.
- Porte du fond : plus sombre, dégradée du linteau vers le sol ; sa nappe sur les marches est gardée. Elle ne s'éclaire plus avec l'onde, son éclat est le même du début à la fin.
- Cheveux : grain fin accroché au crâne, sur la seule bande claire et seulement quand la caméra s'éloigne (rien à l'image 6).
- Contrôle : la finition en suite (`tools/suite.py`) a tourné sur six images d'allumage (94 à 99), imitées à partir de l'image 107, sans erreur. Les images brutes de l'essai de mouvement ayant été effacées après l'essai, le mouvement est à regarder sur le rendu final : cheveux, croissant de l'anneau, bord de la manche.

## L'orateur refait (25/12, 19 h UTC, après relecture indépendante)
La relecture le trouvait trop « mannequin » : nuque blanchie par la poursuite, couture du dos trop noire, veston sans plis, oreilles taillées droit. Repris en 3D, sur la passe « homme » seulement (`SEUL_HOMME=1`, 107 images) :
- **peau** : presque plus de reflet (`LUISANT` .045) et un ton plus brun ; oreilles moins translucides ;
- **oreilles** (`n9a_tete.oreilles`) : lobes arrondis, plus un cheveu sur les pavillons ; les lunettes, dont on ne voyait de dos qu'un éclat et un trait, ne sont pas calculées ici ;
- **veston** (`n9a_tete.carte_plis`, `plis`) : relief de plis dessiné au demi-millimètre (tirage des emmanchures vers le milieu du dos, chute des omoplates, cassure sous le col), posé sur la position au repos ; force `PLIS` 1,5. Couture du milieu fine ;
- **lumière du dos** : lampe bleue un peu plus rasante, et une lampe faible à droite (`DOS_D`) pour que l'emmanchure droite se lise.
Finition : bords des masques du col adoucis, plus de filet doré sur la pointe gauche du col, grain .0096 (au lieu de .012).
Calcul : `SEUL_HOMME=1 blender … plans/n9a.py -- --frames 1-107 --res 1600x670 --spp 12 --out final/n9a_v2` (la salle et la lumière des anneaux y sont des liens vers `final/n9a`), puis `tools/suite.py n9a 1-107 final/n9a_v2 out/n9a_v2 --mode fixe --jobs 4`.
Dernière étape : `venv/bin/python tools/retouche_n9a.py out/n9a_v2 final/n9a_v2 fini/n9a` éteint un point clair de quatre pixels entre la pointe gauche du col et la chemise (une seule fois, dans un dossier neuf). Vérifié le 25/12 à 19 h 45 : images voisines, coupes de temps et têtes agrandies ; l'homme est plus stable qu'avant (écart moyen entre voisines 2,31 au lieu de 2,48).

## Points faibles connus
- La fente du veston reste hors cadre : l'image s'arrête au milieu du dos.
- Les bulles vertes, le logo, la lueur et le filet dorés, le relief du public et la couleur du bois sont posés à la finition, pas calculés par la lumière de la scène.
- La texture des cheveux grouille un peu d'une image à l'autre dans le calcul brut ; la finition la moyenne avec les images voisines recalées (écart divisé par deux). À regarder en vitesse réelle sur le rendu final. Pour la couper : `APAISE=0`.
- Public : des masses arrondies, sans visage, c'est voulu ; ses micro-mouvements sont des déformations d'image.

## Éléments empruntés
| élément | auteur | licence | adresse |
|---|---|---|---|
| okoume_veneer (bois) | Jenelle van Heerden | CC0 | https://polyhaven.com/a/okoume_veneer |
| Corps de l'orateur et du public | MakeHuman (`lib/human/LICENCES.md`) | CC0 | http://www.makehumancommunity.org |
| Logo de la FEG | Fédération des Entreprises du Gabon | marque du client | fichier du dépôt |

Salle, sièges, micros, pupitre, cheveux, projecteur : fabriqués pour ce plan.
À 20 h 43, images 89 et 91 à 94 : quand les anneaux verts s'allument, le point vire au bleu et l'outil le manquait ; il cherche maintenant, sur ces cinq images, ce qui est clair et plus petit que cinq pixels.
