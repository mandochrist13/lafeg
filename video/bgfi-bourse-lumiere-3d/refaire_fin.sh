#!/bin/bash
# refaire_fin.sh : refait la fin de A18 (le toit du phare se fond dans la brume) et le début de A19, qui repart de la même image.
cd "$(dirname "$0")"; set -e
venv/bin/python plans/bf_a18_film.py film 44-90 final/bf_a18 final/bf_a18_v --jobs 2 --force; ./ranger.sh final/bf_a18_v bf_a18 1-90
venv/bin/python plans/bf_a17_brume.py raccord final/bf_a18_v final/bf_a18_brume && ./ranger.sh final/bf_a18_brume bf_a18 1-8      # la brume du plan 17 se lève sur le plan 18
venv/bin/python plans/bf_a18_film.py photos 85-114 final/bf_a18 --jobs 2
venv/bin/python plans/bf_a19.py 1-36 final/bf_a19_v; ./ranger.sh final/bf_a19_v bf_a19 1-240
