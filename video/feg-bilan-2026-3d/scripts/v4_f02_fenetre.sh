#!/bin/bash
# f02_nuit : la fenêtre seule, aux images déjà calculées du plan
cd /tmp/claude-0/s/484716051818/scratchpad/b3d; export SANS_FILE=1 BORD=0,.16,.225,.77; d="$PWD/final/f02_fenetre"; mkdir -p "$d"
for q in "1-157 4" "115-143 4"; do set -- $q
  for k in 1 2 3; do nice -n 2 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/f02_nuit.py -- --frames $1 --step $2 --res 1600x670 --spp 12 --out "$d" 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed' | grep --line-buffered -v CUEW >> out/f02_fenetre.log; [ ${PIPESTATUS[0]} = 0 ] && break; sleep 3; done; done
echo TERMINE >> out/f02_fenetre.log
