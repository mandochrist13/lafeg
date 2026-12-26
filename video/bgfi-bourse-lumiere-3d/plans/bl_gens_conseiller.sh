#!/bin/bash
# bl_gens_conseiller.sh : fabrique le conseiller (pas de simulation) ; journal out/bl_gens_conseiller.log
cd "$(dirname "$0")/.."; . ./place.sh
export BLENDER_USER_RESOURCES=$PWD/out/bl_gens_tmp/blender_user
nice -n 5 timeout 300 blender-5.3.1-linux-x64/blender -b --disable-autoexec --offline-mode --python-exit-code 3 -t 2 --python plans/bl_gens_conseiller.py 2>&1 | grep --line-buffered -vE 'services\.|mpfb\.init' > out/bl_gens_conseiller.log; echo TERMINE >> out/bl_gens_conseiller.log
