#!/bin/bash
# rendu final du plan 1 (décor, une image sur deux + la dernière), en priorité basse. Attend 5 Go libres, reprend tout seul s'il est interrompu.
cd "$(dirname "$0")"; export SANS_FILE=1 FIN=1 PASSE=decor
manque() { for i in $(seq 1 2 119) 120; do [ -f $(printf final/p1/%04d.exr $i) ] || { echo 1; return; }; done; }
while [ -n "$(manque)" ]; do
  while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 5000 ]; do sleep 10; done
  [ -f final/p1/0120.exr ] || S="120-120"; [ -f final/p1/0120.exr ] && S="1-120"
  nice -n 19 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/p1.py -- --frames $S --step 2 --res 1600x670 --spp 12 --out $PWD/final/p1 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed' >> out/p1_final.log
  sleep 3
done
echo TERMINE >> out/p1_final.log
