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
- Horaires (`bf_a07_commun.py`) : plaque lisible de la première image à 38,96 (deux cartons `CARTON_CHAUD` 40, `CARTON_FROID` 17) ; éclat fort à 37,8, un accent ; le rouge s'éteint puis le vert s'allume à 38,30 et le cordon s'ouvre au même instant (`ouverture` : trois quarts à 38,7) ; à 38,96 on lève les yeux et le point s'en va : à la dernière image le rond vert a le centre et la taille du cadran d'émail de A08 (47,0 % de la largeur, 67,3 % de la hauteur, diamètre 50 % de la largeur ; `C_A08`, `D_FIN`).
- Ronds de lumière (`ronds`) : bord adouci, plus vif que le centre, liseré, poussières ; lumière qui s'ajoute, avec une lueur. Une lanterne du cordon sur deux est dessinée, façade et panneau en retrait : on lit les trois feux, puis le passage qui s'ouvre. À la fin les trois ronds verts se rejoignent en un seul.
- `feux_du_port` n'éclaire que la tablette (objet `okoume_appui`, à part).
- Lumière du fanal : la flamme pointue vient de `bf_fanal.py` (partagé avec A02, A12, A17), laissée telle quelle ici. Essai prêt d'une ampoule ronde dépolie, sans rien changer aux fichiers communs : `epreuves/bf_passe_corr/bf_a07_ampoule.py`, image `epreuves/bf_passe_corr/ampoule_avant_apres.jpg`. À adopter dans tout le film ou pas du tout.
- Mesures en 1600x670, 12 échantillons : 57 s de processeur par image, décor compris (90 s d'attente, machine chargée à 15), 1,1 Go au plus. Dehors en 800x335, 8 échantillons : 17 s de processeur par image (36 s d'attente). Finition 6 s de processeur, 10 s d'attente (les ronds adoucis coûtent un peu plus).
