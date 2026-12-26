# A07 « La plaque » (37,00 → 39,50 s, 60 images)
Deux calculs, un seul plan : le bord (`bf_a07.py` : cloison, plaque, fanal, pare-brise, vraie profondeur de champ) et le dehors (`bf_a07_fond.py` : la passe de A05 vue de 90 m, en petit car elle est floue). `bf_a07_fini.py` pose le dehors derrière la vitre, dessine chaque lampe en rond de lumière, puis perd la mise au point.

## Rendu final (dans cet ordre)
1. Le dehors : `./rendu.sh bf_a07_fond 1-60 1 800x335 8 3000`. `suivi.py` est inutile ici : la finition de A07 lit directement `final/bf_a07_fond/` (ou la copie légère, si elle existe).
2. Le bord : `./rendu.sh bf_a07 1-60 1 1600x670 12 3000` ; toutes les images, le fanal se balance.
3. Quand le dehors est fini : `venv/bin/python tools/suivi.py bf_a07 1-60`.

## À savoir
- Cartes gravées (une fois, déjà fait) : `venv/bin/python plans/bf_a07_prep.py` → `lib/bf/a07_*.png`.
- Épreuve : `./ep.sh bf_a07 20,36 960x402 10` ; le dehors est cherché dans le dossier `FOND`, puis `final/bf_a07_fond`, puis `epreuves/bf_a07_fond`, au numéro le plus proche.
- Enlever le numéro d'agrément : `SANS=numero`.
- Horaires (`bf_a07_commun.py`) : éclat fort 37,8 sur la plaque, qui garde un reste de lumière (`reste`) ; le rouge s'éteint puis le vert s'allume à 38,30 ; le cordon s'ouvre dès 38,20 ; à 38,84 on lève les yeux et le point s'en va : à la dernière image le rond vert a le centre et la taille du cadran d'émail de A08 (47,0 % de la largeur, 67,3 % de la hauteur, diamètre 50 % de la largeur ; `C_A08`, `D_FIN`).
- Mesures en 1600x670, 12 échantillons : environ 53 s de processeur par image (136 à 140 s d'attente machine très chargée), 1,1 Go au plus. Dehors en 800x335 : environ 40 s d'attente machine chargée. Finition 5 à 8 s.
