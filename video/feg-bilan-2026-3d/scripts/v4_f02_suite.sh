#!/bin/bash
# f02_nuit : la fenêtre à TOUTES les images pendant les gestes des voisins (57 à 125) : la silhouette de la voisine ne se dédouble plus entre deux images calculées
cd /tmp/claude-0/s/484716051818/scratchpad/b3d; export SANS_FILE=1 SANS_CAMS=1 BORD=0,.16,.225,.77; d="$PWD/final/f02_fenetre"
until grep -q TERMINE out/f02_fenetre.log; do sleep 3; done
for k in 1 2 3; do nice -n 2 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/f02_nuit.py -- --frames 57-125 --step 1 --res 1600x670 --spp 12 --out "$d" 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed' | grep --line-buffered -v CUEW >> out/f02_suite.log; [ ${PIPESTATUS[0]} = 0 ] && break; sleep 3; done
echo TERMINE >> out/f02_suite.log
