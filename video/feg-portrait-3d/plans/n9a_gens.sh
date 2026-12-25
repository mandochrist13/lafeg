#!/bin/bash
# n9a_gens.sh [numéros] : fabrique le public du plan n9a (prend une place de Blender comme ep.sh) ; journal out/n9a_gens.log
cd "$(dirname "$0")/.."; . ./place.sh
[ -d out/n9a_tmp/blender_user ] || { mkdir -p out/n9a_tmp; cp -r work_human/blender_user out/n9a_tmp/blender_user; }
export BLENDER_USER_RESOURCES=$PWD/out/n9a_tmp/blender_user
nice -n 5 timeout 1500 blender-5.3.1-linux-x64/blender -b --disable-autoexec --offline-mode --python-exit-code 3 -t 2 --python plans/n9a_gens.py ${1:+-- $1} > out/n9a_gens.log 2>&1; echo TERMINE >> out/n9a_gens.log
