#!/bin/bash
# n7_gens.sh [numéros] : fabrique les personnages du plan n7 (prend une place de Blender comme ep.sh)
cd "$(dirname "$0")/.."; . ./place.sh
export BLENDER_USER_RESOURCES=$PWD/out/n7_tmp/blender_user
nice -n 5 timeout 1500 blender-5.3.1-linux-x64/blender -b --disable-autoexec --offline-mode --python-exit-code 3 -t 2 --python plans/n7_gens.py ${1:+-- $1} > out/n7_gens.log 2>&1; echo TERMINE >> out/n7_gens.log
