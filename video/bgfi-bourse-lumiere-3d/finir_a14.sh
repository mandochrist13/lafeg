#!/bin/bash
# finir_a14.sh [processus] : assemble les 192 images du plan A14 (celles qui sont à jour sont gardées), puis les range dans fini/bf_a14.
cd "$(dirname "$0")"; venv/bin/python plans/bf_a14_film.py a14 1-192 final/bf_a14_v --jobs ${1:-2} > out/bf_a14_refinir2.log 2>&1 && ./ranger.sh final/bf_a14_v bf_a14 1-192
