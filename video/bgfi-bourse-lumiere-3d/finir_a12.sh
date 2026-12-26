#!/bin/bash
# finir_a12.sh : finition du plan A12 (150 images, celles qui n'ont pas été calculées sont refaites à partir de leurs voisines), deux moitiés en même temps.
cd "$(dirname "$0")"; for k in 0 1; do venv/bin/python plans/bf_a12_film.py film 1-150 --part $k/2 > out/bf_a12_film$k.log 2>&1 & done; wait; n=$(ls fini/bf_a12/fini_*.png | wc -l); echo "A12 fini : $n"; [ "$n" = 150 ]
