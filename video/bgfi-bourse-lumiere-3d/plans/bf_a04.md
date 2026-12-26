A04 sans Blender. Deux étapes :
1. `venv/bin/python tools/pur.py bf_a04 1-156 1920x804 fini/bf_a04 4`
2. `venv/bin/python plans/bf_a04_bord.py 1-156` : adoucit le bord bleu de la Terre dans le sens du bord (les marches d'un pixel disparaissent), une seule fois par image.

Les villes sont lues en 27 points par pixel (`Terre.fin_doux`, réglage `VILLES6`) : avec un seul point, une petite lumière sur trois clignotait. La lumière d'Oyo, collée au mot « Congo », est retirée (`_efface`) : on la lisait comme une virgule.

Épreuve : `venv/bin/python tools/pur.py bf_a04 1,24,60,96,140 960x402 epreuves/bf_a04`.
