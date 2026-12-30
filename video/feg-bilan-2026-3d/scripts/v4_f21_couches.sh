#!/bin/bash
# les couches de f21_voeux où l'on voit les voisins : la fenêtre, puis la lueur du feu d'artifice et la lampe
cd /tmp/claude-0/s/484716051818/scratchpad/b3d; NICE=0 ./plans/f21_voeux_final.sh voisins
export SANS_FILE=1 SANS_CAMS=1
for c in feu lampe; do d="$PWD/final/f21_voeux_$c"; mkdir -p "$d"
  for k in 1 2 3; do COUCHE=$c blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/f21_voeux.py -- --frames 1-376 --step 125 --res 1600x670 --spp 12 --out "$d" 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed' | grep --line-buffered -v CUEW | sed -u "s/^/$c /" >> out/f21_voeux_final.log; [ ${PIPESTATUS[0]} = 0 ] && break; sleep 3; done; done
echo "TERMINE couches v4" >> out/f21_voeux_final.log
