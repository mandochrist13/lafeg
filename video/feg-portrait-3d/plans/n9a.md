# Plan n9a « Porter la voix » : mode d'emploi

107 images, 24 i/s (4,458 s ; dans le film 58,708 → 63,167 s). Une grande salle de conférence, la nuit. Un homme de dos, au pupitre, face à la lumière d'une poursuite. La caméra glisse derrière son épaule, recule et monte : la salle est pleine, dans la pénombre. Sur « voix », les anneaux des micros s'allument, rang après rang, du premier au dernier.

## Fichiers
- `n9a.py` : la scène (≈ 217 000 sommets ; construite en 1 à 2 s). Trois passes dans le même calcul :
  - `homme/<n>.exr` : l'orateur et son pupitre, fond transparent, **toutes les images** ;
  - `anneaux/<n>.exr` : la salle éclairée par les seuls anneaux, tous allumés, en demi-définition ;
  - `<n>.exr` : la salle sans les anneaux (contre-jour bleu, porte, marches, projecteur).
- `n9a_commun.py` : mesures de la salle, places, calendrier des micros, caméra, lumière. Lu par la scène, la finition et le son : **ne pas le modifier entre le rendu et la finition**.
- `n9a_pupitre.py` : le pupitre (okoumé, laiton, deux micros, lampe en cloche, document relié vert ouvert) : mêmes objets que dans n9b.
- `n9a_fini.py` : allume les rangs (lueur place par place), met au point, dessine les anneaux en bulles, l'air, la poursuite et l'ombre de l'orateur, la poussière, puis pose l'orateur.
- `n9a_gens.py`, `n9a_gens.sh` : ont servi une fois à fabriquer `lib/n9a/g_00…15.npz` (seize personnes assises, sans visage). Inutiles au rendu.
- `n9a_vue.py`, `n9a_vue_fini.py` : planche de contrôle du public. Inutiles au rendu.

## Commandes
- épreuve : `./ep.sh n9a 1,92 960x402 6` → `epreuves/n9a/`
- mouvement : `./bout.sh n9a 1-107 6` → `epreuves/n9a_mvt/mvt.mp4` et `planche.jpg`
- rendu : `./rendu.sh n9a 1-107 2 1600x670 12` → `final/n9a/` (et ses dossiers `homme/`, `anneaux/`)
- finition : `venv/bin/python tools/suite.py n9a 1-107 final/n9a fini/n9a --mode fixe --jobs 2`

La salle est immobile : une image sur deux suffit, l'autre est recalculée par reprojection (salle **et** lueur des anneaux). L'orateur bouge : il est calculé à toutes les images, il n'est jamais reprojeté. Si `anneaux/` ou `homme/` est incomplet, relancer `rendu.sh` après avoir effacé l'image principale correspondante.

## Repères pour le son (seconde du plan)
| seconde | image | événement |
|---|---|---|
| 0,00 | 1 | coupe franche : salle, souffle de la poursuite |
| 0–2,9 | 1–70 | la caméra recule ; deux micros seulement sont ouverts |
| 3,04 | 74 | premier anneau, première rangée |
| 3,09 / 3,25 / 3,39 / 3,49 | 75–85 | rangées 1 à 4 (instant médian) |
| 3,58 / 3,66 / 3,74 / 3,81 | 87–92 | rangées 5 à 8 |
| 3,88 / 3,96 / 4,03 / 4,08 | 94–99 | rangées 9 à 12 |
| 4,15 | 101 | dernier anneau : toute la salle scintille |
| 4,458 | 107 | coupe franche vers n9b |

Instant exact de chaque micro : `n9a_commun.P_["f"]` (image), angle `P_["a"]` (gauche/droite), rang `P_["rang"]` (distance).
