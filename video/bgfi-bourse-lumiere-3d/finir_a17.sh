#!/bin/bash
# finir_a17.sh [a-b] : finition du plan A17 (72 images, ou seulement a-b), deux moitiés en même temps.
cd "$(dirname "$0")"; I=${1:-1-72}; for k in 0 1; do venv/bin/python plans/bf_a17_film.py film $I --part $k/2 > out/bf_a17_film$k.log 2>&1 & done; wait; n=$(ls fini/bf_a17/fini_*.png | wc -l); echo "A17 fini : $n"; [ "$n" = 72 ] && [ "$(cat out/bf_a17_film[01].log | grep -c TERMINE)" = 2 ]
