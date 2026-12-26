#!/bin/bash
# bf_a06_decor.sh [largeur x hauteur] [échantillons] ["couches"] : calcule UNE FOIS le décor immobile de A06 en cinq couches de lumière → lib/bf_a06/decor/. À refaire si le phare, la maison, les rochers ou les lampes changent (la lune : couche « nuit » seulement).
cd "$(dirname "$0")"; R=${1:-2300x950}; S=${2:-32}; L=${3:-nuit feu eclat corniche ligne}; : > out/bf_a06_decor.log
for c in $L; do
  ( . ./place.sh; COUCHE=$c nice -n 0 timeout 900 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/bf_a06.py -- --still 1 --res $R --spp $S --out $PWD/epreuves/bf_a06_decor/$c 2>&1 | grep --line-buffered -E 'IMAGE|INFO|Error|rror:|line [0-9]+' >> out/bf_a06_decor.log
    venv/bin/python plans/bf_a06_decor.py $c epreuves/bf_a06_decor/$c/0001.exr >> out/bf_a06_decor.log 2>&1 )
done; echo TERMINE >> out/bf_a06_decor.log
