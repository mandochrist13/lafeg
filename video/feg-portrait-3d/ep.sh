#!/bin/bash
# ep.sh <plan> <images 1,60,110> <largeur>x<hauteur> <échantillons> : épreuve puis finition (journal : out/<plan>.log, images : epreuves/<plan>/)
cd "$(dirname "$0")"; P=$1; shift; Q=$P; [ -f fiches/$Q.md ] || Q=${P%%_*}
note() { grep -qs "Mise à jour du 25/12" fiches/$Q.md && echo "IMAGE FINIE. NOTE : la fiche fiches/$Q.md a été mise à jour à $(date -r fiches/$Q.md +%H:%M) (voir « Mise à jour » en tête du fichier)"; }
if grep -qs "plan abandonné" fiches/$Q.md; then note > out/$P.log; echo "Plan abandonné : aucun calcul lancé." >> out/$P.log; echo TERMINE >> out/$P.log; exit 0; fi
. ./place.sh
nice -n -6 timeout 900 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$P.py -- --still $1 --res $2 --spp $3 2>&1 | grep --line-buffered -E 'IMAGE|INFO|Error|error|rror:|line [0-9]+|exit' > out/$P.log
note >> out/$P.log; venv/bin/python tools/fini.py $P $1 >> out/$P.log 2>&1; note >> out/$P.log; echo TERMINE >> out/$P.log
