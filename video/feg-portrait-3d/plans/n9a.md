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
`FLOU` (23 : flou de la salle), `FLOU_LOGO` (6), `LOGO` (éclat du logo), `ECLAT` (force des bulles), `HALO`, `LUEUR` (lumière des anneaux sur la salle), `FAISCEAU`, `EXPO`.
