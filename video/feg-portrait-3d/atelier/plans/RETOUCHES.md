# Retouches sur les images finies

Après le calcul 3D et la finition (`tools/suite.py`), quelques défauts ont été corrigés directement sur les images, sans nouveau calcul.
Chaque outil lit un dossier, écrit dans un autre et s'applique **une seule fois**, dans cet ordre. `E` : images qui sortent de la finition ;
`S` : dossier de sortie, à recopier dans `fini/<plan>/`.

| Plan | Commande (Python du projet) | Images | Ce qui est corrigé |
|---|---|---|---|
| p1, p3, p5 | `tools/contours.py`, puis `tools/retouches.py` | voir `montage.sh` | Points isolés sur les contours, moucheté des lunettes, bord des lettres floues |
| p2, n1 | `plans/greffe_fenetres.py`, puis `plans/greffe.py` | selon `fenetres.json` | Chaîne à crochet et anneaux de fer retirés des murs (petites fenêtres recalculées) |
| p2 | `tools/retouche_p2.py E S` | 56, 58, 60 | Tache noire dans un joint du dallage |
| p3 | `plans/p3_net.py` | 1 à 40 | La chaîne et l'anneau, dans le reflet |
| p3 | `tools/retouche_p3.py S`, puis `tools/retouche_p3b.py E S` | 1 à 9, puis 2 à 45 | Dernier relief de la chaîne ; l'avancée de p2 ne s'arrête plus net à la coupe |
| p5 | `tools/retouche_points.py E S 1-31 7 --fin 29-32` | 1 à 31 | Points clairs et sombres qui grouillaient au bord des lettres encore floues ; les reflets fins du laiton sont protégés |
| p5 | `tools/retouche_p5.py E <caméras> S 36-138` | 36 à 138 (le point : dès 46) | Filet noir au pied d'un K, point près du logo |
| n1 | `tools/retouche_n1.py E S` | 1 à 96 | Intérieur de l'arche, ombre des contreforts, éclat dans un coin |
| n4 | `plans/n4_blanc.py fini/n4` | 75 à 77 | Le passage du blanc vers la brume de n5 |
| n5 | `tools/retouche_n5.py E S`, puis `tools/retouche_n5b.py E S` | 42 à 122 | Sillage, pont, bancs de sable, arrivée des aigrettes |
| n5 | `tools/retouche_n5_brume.py fini/n5 fini/n5` | 1 à 5 | Les cimes sortent de la brume en cinq images, au lieu d'apparaître d'un coup à la coupe |
| n9a | `tools/retouche_n9a.py E <calcul> S` | 1 à 107 | Point clair au col de l'homme |

Ensuite seulement : `legendes.py n5 n6 n10b` (les dates à l'image), puis `./controle_final.sh <plan> 1-N` : images manquantes ou répétées, régularité, éclairs
(méthode ITU-R BT.1702) et filets au ras de l'image (`tools/bords.py`).

Pourquoi ce contrôle des bords : la retouche de n6, abandonnée depuis au profit d'images calculées, avait laissé une ligne blanche d'un pixel sur sept images. Une retouche peut
toujours créer un défaut neuf ; chacune a été relue par un regard extérieur, agrandie, avant et après.
