#!/bin/bash
# f12_v3_calcul.sh : images en plus du passage de juin (version 3). Calcul puis finition au fil de l'eau ; reprend où il s'est arrêté.
cd "$(dirname "$0")/.." || exit 1
L=out/f12_v3.log; echo "DEBUT $(date -u +%T)" >> $L
export NICE=5 SANS_FILE=1
finir() { nice -n 8 venv/bin/python tools/suivi.py "$1" "$2" --pas "$3" --attente 3000 >> out/$1_suivi.log 2>&1; }
( finir f12b3 34-66 4; finir f12b3 66-132 2; finir f12b3 132-192 4 ) & A=$!
( finir f12a3 117-149 4 ) & C=$!
( finir f12c3 75-103 4 ) & D=$!
./rendu.sh f12b3 34-66 4; ./rendu.sh f12b3 66-132 2; ./rendu.sh f12b3 132-192 4; echo "f12b3 calculé $(date -u +%T)" >> $L
./rendu.sh f12a3 117-149 4; echo "f12a3 calculé $(date -u +%T)" >> $L
./rendu.sh f12c3 75-103 4; echo "f12c3 calculé $(date -u +%T)" >> $L
wait $A $C $D; echo "TERMINE $(date -u +%T) : f12a3 $(ls fini/f12a3 | wc -l), f12b3 $(ls fini/f12b3 | wc -l), f12c3 $(ls fini/f12c3 | wc -l)" >> $L
