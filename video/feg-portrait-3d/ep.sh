#!/bin/bash
# ep.sh <plan> <images 1,60,110> <largeur>x<hauteur> <échantillons> : épreuve puis finition (journal : out/<plan>.log, images : epreuves/<plan>/)
[ -f "$(dirname "$0")/fiches/$1.avis" ] && cat "$(dirname "$0")/fiches/$1.avis"
cd "$(dirname "$0")"; P=$1; shift; R=; [ -f fiches/$P.avis ] && R="*** CHEF : NOUVELLES CONSIGNES PRIORITAIRES dans fiches/$P.avis : lisez-les MAINTENANT (cat fiches/$P.avis) ***"
. ./place.sh
timeout 900 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$P.py -- --still $1 --res $2 --spp $3 2>&1 | grep --line-buffered -E 'IMAGE|INFO|Error|error|rror:|line [0-9]+|exit' > out/$P.log
[ -n "$R" ] && echo "$R" >> out/$P.log; venv/bin/python tools/fini.py $P $1 >> out/$P.log 2>&1; [ -n "$R" ] && echo "$R" >> out/$P.log; echo TERMINE >> out/$P.log
