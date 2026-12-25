#!/bin/bash
# mvt.sh <plan> <a-b> <pas> <mode> [LxH] [spp] : essai de mouvement avec la vraie chaîne de finition (images sautées recalculées) → epreuves/<plan>_mvt/mvt.mp4, planche.jpg
cd "$(dirname "$0")"; P=$1; D=$PWD/epreuves/${P}_mvt; mkdir -p $D/f; RES=${5:-640x268}; SPP=${6:-8}
timeout 1500 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$P.py -- --frames $2 --step $3 --res $RES --spp $SPP --force --out $D 2>&1 | grep --line-buffered -E 'IMAGE|INFO|Error|error|line [0-9]+' > out/${P}_mvt.log
venv/bin/python tools/suite.py $P $2 $D $D/f --mode $4 --jobs 2 --force >> out/${P}_mvt.log 2>&1
ffmpeg -v error -y -framerate 24 -pattern_type glob -i "$D/f/fini_*.png" -vf "crop=1920:804:0:138,scale=960:402" -pix_fmt yuv420p -c:v libx264 -crf 18 $D/mvt.mp4
ffmpeg -v error -y -pattern_type glob -i "$D/f/fini_*.png" -vf "format=rgb24,select='not(mod(n,6))',crop=1920:804:0:138,scale=480:201,tile=4x6" -fps_mode vfr -frames:v 1 $D/planche.jpg; echo TERMINE >> out/${P}_mvt.log
