#!/bin/bash
# finir_a16.sh : refait les images 25 à 80 du plan A16 (le faisceau du phare tombe sur le nom du navire à chaque passage), les range, puis couvre l'éclat gris entre la main et la hanche du veilleur.
cd "$(dirname "$0")"; set -e
venv/bin/python plans/bf_a14_film.py a16 25-80 final/bf_a16_w --jobs 2; ./ranger.sh final/bf_a16_w bf_a16 25-80; venv/bin/python plans/bf_a16_main.py 1-150
