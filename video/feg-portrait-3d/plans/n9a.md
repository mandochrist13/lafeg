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
- `n9a_fini.py` : allume les places, met au point, dessine les bulles, le logo, l'air, la poursuite et l'ombre de l'orateur, la poussière, puis pose l'orateur.
- `n9a_gens.py`, `n9a_gens.sh` : ont servi une fois à fabriquer `lib/n9a/g_00…15.npz` (seize personnes assises, sans visage). `n9a_vue.py`, `n9a_vue_fini.py` : contrôle du public. Inutiles au rendu.

## Réglages de finition (sans recalcul, par variable d'environnement)
`FLOU` (23 : flou de la salle), `FLOU_LOGO` (6), `LOGO` (éclat du logo), `ECLAT` (force des bulles), `HALO`, `LUEUR` (lumière des anneaux sur la salle), `SIEN` (lueur dorée), `CERNE` (filet autour de lui), `FAISCEAU`, `EXPO`.

## Rendu final
La salle est immobile, sans objet proche, et toujours floue : une image sur quatre suffit (28 images), les autres sont recalées par la position de chaque point, pour la salle comme pour la lueur des anneaux. L'orateur et son pupitre bougent : ils sont calculés à toutes les images (107), jamais recalés. Une seule commande calcule les trois passes, puis la finition :
1. `cd /tmp/claude-0/s/484716051818/scratchpad/b3d && ./rendu.sh n9a 1-107 4 1600x670 12 4500` → `final/n9a/` et ses dossiers `homme/`, `anneaux/` (attendre `TERMINE` dans `out/n9a_final.log`)
2. `venv/bin/python tools/suite.py n9a 1-107 final/n9a fini/n9a --mode fixe --jobs 2`

Vérification avant la finition : `ls final/n9a/homme | wc -l` doit donner 107, `ls final/n9a/anneaux | wc -l` et `ls final/n9a/*.exr | wc -l` 28. Si `final/n9a` contient des images d'avant le 25/12 à 15 h (ancienne caméra), les écarter d'abord. Une reprise après coupure garde ce qui est déjà fait.

Épreuves : `./ep.sh n9a 6,80,107 960x402 8` ; mouvement : `./bout.sh n9a 1-107 4`.

## Temps et mémoire (machine partagée, 1600x670, 12 échantillons)
- orateur : 12 à 13 s par image quand la machine est peu chargée, 16 à 30 s sinon (six images mesurées) ; lueur des anneaux : 12 à 19 s ; salle : 20 à 27 s ;
- total : 107 × 13 + 28 × 15 + 28 × 23 s ≈ 41 min de calcul, soit 23 s par image du film ; 60 à 80 min si la machine est très partagée ;
- finition : 4 à 5 s par image ; mémoire de Blender : 2,1 Go.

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

## Points faibles connus
- La fente du veston reste hors cadre : l'image s'arrête au milieu du dos.
- Les bulles vertes, le logo et le filet doré autour de l'orateur sont posés à la finition, pas calculés par la lumière de la scène.
- De près (images 1 à 20), le tombant du col du veston est un peu large ; les plis du dos sont très discrets.
- La texture des cheveux grouille un peu d'une image à l'autre dans le calcul brut (écart 0,023 pour un contraste de 0,027) ; la finition moyenne chaque image avec ses voisines recalées et divise cet écart par deux (0,011). Vérifié sur les images 40 à 42 seulement : à regarder en vitesse réelle sur le rendu final. Pour la couper : `APAISE=0`.
- Le dessus du pupitre garde un reflet clair sous la poursuite.
- Public : à peine deviné, c'est voulu ; ses micro-mouvements sont des déformations d'image.

## Éléments empruntés
| élément | auteur | licence | adresse |
|---|---|---|---|
| okoume_veneer (bois) | Jenelle van Heerden | CC0 | https://polyhaven.com/a/okoume_veneer |
| Corps de l'orateur et du public | MakeHuman (`lib/human/LICENCES.md`) | CC0 | http://www.makehumancommunity.org |
| Logo de la FEG | Fédération des Entreprises du Gabon | marque du client | fichier du dépôt |

Salle, sièges, micros, pupitre, cheveux, projecteur : fabriqués pour ce plan.
