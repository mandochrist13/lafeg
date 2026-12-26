#!/bin/bash
# rendu_a12.sh : calcul du plan A12 (63 images : une sur 2 jusqu'à 75, une sur 3 ensuite) avec le rangement en même temps ; la finition est ensuite confiée à la file de finition.
cd "$(dirname "$0")"
venv/bin/python plans/bf_a12_film.py range 1-150 > out/bf_a12_range.log 2>&1 & S=$!
NICE=0 ./rendu.sh bf_a12 1-75 2 1600x670 12 && NICE=0 ./rendu.sh bf_a12 78-150 3 1600x670 12; wait $S; n=$(ls final/bf_a12_c/*.npz 2>/dev/null | wc -l); echo "A12 : $n images rangées"
[ "$n" = 63 ] || exit 1
grep -q "^./finir_a12.sh" out/file_fin.txt || echo "./finir_a12.sh" >> out/file_fin.txt
