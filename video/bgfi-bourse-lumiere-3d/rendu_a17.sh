#!/bin/bash
# rendu_a17.sh : calcul du plan A17 (72 images) avec le rangement en même temps (chaque image brute est nettoyée, rangée puis vidée) ; la finition est ensuite confiée à la file de finition.
cd "$(dirname "$0")"
venv/bin/python plans/bf_a17_film.py range 1-72 > out/bf_a17_range.log 2>&1 & S=$!
NICE=0 ./rendu.sh bf_a17 1-72 1 1600x670 14; wait $S; n=$(ls final/bf_a17_c/*.npz 2>/dev/null | wc -l); echo "A17 : $n images rangées"
[ "$n" = 72 ] || exit 1
grep -q "^./finir_a17.sh" out/file_fin.txt || echo "./finir_a17.sh" >> out/file_fin.txt
