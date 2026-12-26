#!/bin/bash
# bf_gardiens_fab.sh <nom> [<nom> …] : fabrique des personnages (une simulation à la fois) ; journal out/bl_gens_<premier nom>.log
cd "$(dirname "$0")/.."; . ./place.sh
export BLENDER_USER_RESOURCES=$PWD/out/bl_gens_tmp/blender_user
exec 8>out/bl_gens_tmp/simulation.lock; flock 8
nice -n 5 timeout 1700 blender-5.3.1-linux-x64/blender -b --disable-autoexec --offline-mode --python-exit-code 3 -t 3 --python plans/bf_gardiens_fab.py -- "$@" 2>&1 | grep --line-buffered -vE 'services\.|mpfb\.init|^OBJ import' > out/bf_gens_$1.log; echo TERMINE >> out/bf_gens_$1.log
