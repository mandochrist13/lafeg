#!/bin/bash
cd /tmp/claude-0/s/484716051818/scratchpad/b3d
set -e
# l'orateur recalculé (peau, oreilles, plis et couture du veston, sans lunettes) ; la salle et la lumière des anneaux, inchangées, sont reprises de final/n9a
N=final/n9a_v2; mkdir -p $N/homme
for x in anneaux cams.json; do [ -e $N/$x ] || ln -s ../n9a/$x $N/$x; done
for x in final/n9a/0*.exr; do [ -e $N/$(basename $x) ] || ln -s ../n9a/$(basename $x) $N/$(basename $x); done
for essai in 1 2 3 4 5; do
  [ $(ls $N/homme/0*.exr 2>/dev/null | grep -v _part | wc -l) = 107 ] && break
  SEUL_HOMME=1 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/n9a.py -- --frames 1-107 --step 1 --res 1600x670 --spp 12 --out $N 2>&1 | grep --line-buffered -E 'IMAGE|INFO|Error|error|rror:|line [0-9]+|exit' >> out/n9a_final.log || true
done
[ $(ls $N/homme/0*.exr | grep -v _part | wc -l) = 107 ]
venv/bin/python tools/suite.py n9a 1-107 $N out/n9a_v2 --mode fixe --jobs 4
[ $(ls out/n9a_v2/fini_*.png | wc -l) = 107 ]
