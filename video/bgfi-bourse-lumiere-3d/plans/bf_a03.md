A03, une lampe seule puis toute la rive : une image sur quatre calculée dans Blender, les trois autres reconstruites entre leurs voisines (l'eau à part, avec `milieu_eau.py`).

1. `./rendu.sh bf_a03 1-234 4 1600x670 8 4500`, plus les images 2, 3, 4, 7 et 234 : 64 images calculées.
2. En même temps : `venv/bin/python tools/suivi.py bf_a03 1-234 --pas 4 --part 0/2` et `--part 1/2` ; tout refaire sans recalculer : `./refait_a03.sh`.
3. Le battement de l'eau : une fois les images dans `fini/bf_a03`, copier 85 à 232 dans `final/bf_a03_avant`, puis `venv/bin/python plans/bf_a03_eau.py && ./ranger.sh final/bf_a03_eau bf_a03 93-228`. L'image calculée avait des vagues plus nettes que ses voisines reconstruites : le contraste de l'eau battait six fois par seconde, jusqu'à 18 % sous l'usine ; il reste 2 à 3 %.

Vérifier : `venv/bin/python tools/eau_a03_compare.py` (le battement, avant et après, à gauche et à droite).
