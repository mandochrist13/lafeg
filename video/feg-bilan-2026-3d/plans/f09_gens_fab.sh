#!/bin/bash
# f09_gens_fab.sh <nom> … : comme f02_gens_fab.sh, avec les poses de plans/f09_gens_fab.py ; journal out/f09_gens.log ; extension MPFB recopiée dans out/f09_gens_tmp
cd "$(dirname "$0")/.."; mkdir -p out/f09_gens_tmp; [ -d out/f09_gens_tmp/blender_user ] || cp -r out/f02_gens_tmp/blender_user out/f09_gens_tmp/; . ./place.sh
export BLENDER_USER_RESOURCES=$PWD/out/f09_gens_tmp/blender_user
nice -n 5 timeout 1700 blender-5.3.1-linux-x64/blender -b --disable-autoexec --offline-mode --python-exit-code 3 -t 3 --python plans/f09_gens_fab.py -- "$@" 2>&1 | grep --line-buffered -vE 'services\.|mpfb\.init|^OBJ import' > out/f09_gens.log; echo TERMINE >> out/f09_gens.log
