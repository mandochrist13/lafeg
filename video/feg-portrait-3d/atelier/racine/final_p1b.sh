#!/bin/bash
# suite du rendu final du plan 1, dans un ordre progressif : essai de fidélité (113, 115, 117), une image sur quatre, puis les images restantes si on ne l'arrête pas
cd "$(dirname "$0")"; export SANS_FILE=1 FIN=1 PASSE=decor
la() { [ -f $(printf final/p1/%04d.exr $1) ]; }
passe() { # première dernière pas
  while :; do M=0; for i in $(seq $1 $3 $2); do la $i || M=1; done; [ $M = 0 ] && break
    while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 4000 ]; do sleep 8; done
    nice -n ${NICE:-19} blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/p1.py -- --frames $1-$2 --step $3 --res 1600x670 --spp 12 --out $PWD/final/p1 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed' | grep --line-buffered -v CUEW >> out/p1_final.log
    sleep 2; done; echo "PASSE $1-$2 pas $3 FINIE" >> out/p1_final.log; }
passe 113 117 2; passe 25 117 4; echo QUART_TERMINE >> out/p1_final.log
[ -f final/p1/ARRET ] || { passe 23 119 4; echo TERMINE >> out/p1_final.log; }
