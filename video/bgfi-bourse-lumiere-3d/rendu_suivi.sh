#!/bin/bash
# rendu_suivi.sh <plan> <a-b> <pas> <LxH> <échantillons> [Mo] : rendu final d'un plan, et finition de chaque image au fil de l'eau (tools/suivi.py ; une image sur <pas> est calculée).
# Se relance sans rien refaire de ce qui est fait. Échoue s'il manque une image finie.
cd "$(dirname "$0")"; P=$1; I=$2; PAS=$3; A=${I%-*}; Z=${I#*-}
venv/bin/python tools/suivi.py $P $I --pas $PAS --part 0/1 --attente 7200 > out/${P}_suivi0.log 2>&1 & S=$!
NICE=0 ./rendu.sh "$@" || { kill $S; exit 1; }
wait $S; n=0; for i in $(seq $A $Z); do [ -s $(printf fini/$P/fini_%04d.png $i) ] && n=$((n + 1)); done
echo "$P : $n images finies"; [ $n = $((Z - A + 1)) ]
