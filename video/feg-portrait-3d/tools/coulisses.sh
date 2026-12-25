#!/bin/bash
# coulisses.sh <plan> <image> : même image en fil de fer puis en volumes gris (dans epreuves/coulisses/fil et argile)
cd "$(dirname "$0")/.."; export SANS_FILE=1 SANS_CAMS=1
VUE_MATIERE=fil FIL_PX=${FIL_PX:-1.1} nice -n 12 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$1.py -- --still $2 --res 1600x670 --spp 8 --out $PWD/epreuves/coulisses/fil > out/coulisses_fil.log 2>&1
VUE_MATIERE=argile nice -n 12 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$1.py -- --still $2 --res 1600x670 --spp 12 --out $PWD/epreuves/coulisses/argile > out/coulisses_argile.log 2>&1
echo COULISSES TERMINEES >> out/coulisses_argile.log
