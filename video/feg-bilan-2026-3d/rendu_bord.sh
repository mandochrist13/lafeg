#!/bin/bash
# rendu_bord.sh <plan> <a-b> <échantillons> <objets (expression)> <marges g,h,d,b> : calcule, image par image, la seule zone où bougent ces objets (final/<plan>_b/), puis complète avec les images entières voisines (tools/bords.py) et refait la finition.
# Les images entières (une sur 4) doivent être déjà calculées. Se relance sans refaire ce qui est fait.
cd "$(dirname "$0")"; P=$1; I=$2; A=${I%-*}; Z=${I#*-}; SPP=$3; export MOBILES="$4" MARGES="$5" SANS_FILE=1 SANS_CAMS=1; D=final/${P}_b; mkdir -p $D out
for essai in 1 2 3; do
  while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt ${6:-3800} ]; do sleep 5; done
  nice -n ${NICE:-5} blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$P.py -- --frames $I --step 1 --res 1600x670 --spp $SPP --out $PWD/$D 2>&1 | grep --line-buffered -E 'IMAGE|ZONE|Error|error|line [0-9]+|Killed|exception' | grep --line-buffered -v CUEW >> out/${P}_bord.log
  [ ${PIPESTATUS[0]} = 0 ] && break; sleep 5
done
nice -n ${NICE:-5} venv/bin/python tools/bords.py $P $I >> out/${P}_bord.log 2>&1 && nice -n ${NICE:-5} venv/bin/python tools/suivi.py $P $I --refait --dispo >> out/${P}_bord.log 2>&1
echo "TERMINE $I" >> out/${P}_bord.log
