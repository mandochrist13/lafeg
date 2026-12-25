#!/bin/bash
# bout.sh <plan> <a-b> <pas> : essai de mouvement en petit (640x268, 6 échantillons) → epreuves/<plan>_mvt/mvt.mp4 et planche.jpg
cd "$(dirname "$0")"; P=$1; D=epreuves/${P}_mvt; mkdir -p $D; Q=$P; [ -f fiches/$Q.md ] || Q=${P%%_*}
note() { grep -qs "Mise à jour du 25/12" fiches/$Q.md && echo "IMAGE FINIE. NOTE : la fiche fiches/$Q.md a été mise à jour à $(date -r fiches/$Q.md +%H:%M) (voir « Mise à jour » en tête du fichier)"; }
if grep -qs "plan abandonné" fiches/$Q.md; then note > out/${P}_mvt.log; echo "Plan abandonné : aucun calcul lancé." >> out/${P}_mvt.log; echo TERMINE >> out/${P}_mvt.log; exit 0; fi
. ./place.sh
nice -n -3 timeout 1500 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$P.py -- --frames $2 --step $3 --res 640x268 --spp 6 --force --out $PWD/$D 2>&1 | grep --line-buffered -E 'IMAGE|INFO|Error|error|line [0-9]+' > out/${P}_mvt.log
rm -f $D/fini_*.png; venv/bin/python tools/fini.py $P $2:$3 $D >> out/${P}_mvt.log 2>&1
ffmpeg -v error -y -framerate $((24/$3)) -pattern_type glob -i "$D/fini_*.png" -vf "crop=1920:804:0:138,scale=960:402" -pix_fmt yuv420p -c:v libx264 -crf 20 $D/mvt.mp4
ffmpeg -v error -y -pattern_type glob -i "$D/fini_*.png" -vf "crop=1920:804:0:138,scale=480:201,tile=4x6" -frames:v 1 $D/planche.jpg; note >> out/${P}_mvt.log; echo TERMINE >> out/${P}_mvt.log
