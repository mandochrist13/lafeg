#!/bin/bash
# bl_gens_essai.sh : vérifie les appels personne / copie / leger / sans lampe et compte les facettes (aucune image) ; journal out/bl_gens_compte.log
cd "$(dirname "$0")/.."; . ./place.sh
COMPTE=1 timeout 300 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 -t 2 --python plans/bl_gens_essai.py > out/bl_gens_compte.log 2>&1; echo "TERMINE $?" >> out/bl_gens_compte.log
