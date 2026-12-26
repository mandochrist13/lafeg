#!/bin/bash
# refinir.sh <plan> <a-b> <pas> [--sautees] : refait la finition d'un plan à partir des copies légères (final/<plan>_c, aucun calcul 3D), deux moitiés en même temps. Échoue si une moitié s'arrête en route.
cd "$(dirname "$0")"; P=$1; I=$2; PAS=$3; shift 3
for k in 0 1; do venv/bin/python tools/suivi.py $P $I --pas $PAS --part $k/2 --refait "$@" > out/${P}_refinir$k.log 2>&1 & done; wait
n=$(cat out/${P}_refinir[01].log | grep -c "^FINI"); f=$(cat out/${P}_refinir[01].log | grep -c "^TERMINE"); echo "$P : $n images refaites"; [ "$f" = 2 ]
