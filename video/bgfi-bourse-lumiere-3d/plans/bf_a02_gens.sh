#!/bin/bash
# bf_a02_gens.sh [pere,mere,enfant] : fabrique la famille du plan A02 ; journal out/bf_a02_gens.log
cd "$(dirname "$0")/.."; . ./place.sh
[ -d out/bf_a02_tmp/blender_user ] || { mkdir -p out/bf_a02_tmp; cp -r work_human/blender_user out/bf_a02_tmp/blender_user; }
export BLENDER_USER_RESOURCES=$PWD/out/bf_a02_tmp/blender_user
nice -n 5 timeout 1500 blender-5.3.1-linux-x64/blender -b --disable-autoexec --offline-mode --python-exit-code 3 -t 2 --python plans/bf_a02_gens.py ${1:+-- $1} > out/bf_a02_gens.log 2>&1; echo TERMINE >> out/bf_a02_gens.log
