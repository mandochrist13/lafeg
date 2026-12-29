#!/bin/bash
# f02_gens_fab.sh <nom> … : comme bl_gens_fab.sh, avec les poses de plans/f02_gens_fab.py ; journal out/f02_gens.log
cd "$(dirname "$0")/.."; . ./place.sh
export BLENDER_USER_RESOURCES=$PWD/out/f02_gens_tmp/blender_user   # extension MPFB recopiée de dl/mpfb_src et activée une fois (voir plans/f02_nuit.md)
exec 8>out/f02_gens_tmp/simulation.lock; flock 8
nice -n 5 timeout 1700 blender-5.3.1-linux-x64/blender -b --disable-autoexec --offline-mode --python-exit-code 3 -t 3 --python plans/f02_gens_fab.py -- "$@" 2>&1 | grep --line-buffered -vE 'services\.|mpfb\.init|^OBJ import' > out/f02_gens.log; echo TERMINE >> out/f02_gens.log
