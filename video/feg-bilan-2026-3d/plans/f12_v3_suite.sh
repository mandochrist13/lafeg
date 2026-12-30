#!/bin/bash
# f12_v3_suite.sh : suite de f12_v3_calcul.sh, avec seulement les images que le film montre (f12b3 jusqu'à 182, f12a3 jusqu'à 131, f12c3 jusqu'à 98)
cd "$(dirname "$0")/.." || exit 1
L=out/f12_v3.log; echo "SUITE $(date -u +%T)" >> $L
export NICE=5 SANS_FILE=1
finir() { nice -n 8 venv/bin/python tools/suivi.py "$1" "$2" --pas "$3" --attente 3000 >> out/$1_suivi.log 2>&1; }
( finir f12b3 132-184 4 ) & A=$!
( finir f12a3 117-133 4 ) & C=$!
( finir f12c3 75-99 4 ) & D=$!
./rendu.sh f12b3 132-184 4; echo "f12b3 calculé $(date -u +%T)" >> $L
./rendu.sh f12a3 117-133 4; echo "f12a3 calculé $(date -u +%T)" >> $L
./rendu.sh f12c3 75-99 4; echo "f12c3 calculé $(date -u +%T)" >> $L
wait $A $C $D; echo "TERMINE $(date -u +%T) : f12a3 $(ls fini/f12a3 | wc -l), f12b3 $(ls fini/f12b3 | wc -l), f12c3 $(ls fini/f12c3 | wc -l)" >> $L
# l'ombre du montant de la fenêtre traverse la table aux images 114 à 130 de f12b3 : recomposer une image sur deux entre ses voisines la faisait trembler, ces huit-là sont donc calculées aussi
( finir f12b3 115-129 2 ) & E=$!; ./rendu.sh f12b3 115-129 2; wait $E; echo "f12b3, ombre : $(date -u +%T)" >> $L
# pour refaire plus tard la finition de f12b3 : tools/suivi.py f12b3 34-184 --refait --dispo (sans --dispo, ces huit images seraient recomposées et l'ombre tremblerait de nouveau)
