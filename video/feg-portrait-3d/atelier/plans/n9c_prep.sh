#!/bin/bash
# prépare lib/n9c/sol.npz (prend une place dans la file commune)
cd "$(dirname "$0")/.."; . ./place.sh
nice timeout 600 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/n9c_prep.py 2>&1 | grep --line-buffered -E 'INFO|Error|error|line [0-9]+' > out/n9c_prep.log; echo TERMINE >> out/n9c_prep.log
