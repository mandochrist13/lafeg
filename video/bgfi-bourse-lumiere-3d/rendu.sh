#!/bin/bash
# rendu.sh <plan> <première-dernière> [pas] [LxH] [spp] [Mo libres exigés] : rendu final protégé d'un plan dans final/<plan>/.
# Calcule d'abord la dernière image, puis une image sur <pas>. Attend la mémoire, garde les images déjà faites, reprend tout seul s'il est interrompu.
cd "$(dirname "$0")"; P=$1; A=${2%-*}; Z=${2#*-}; PAS=${3:-2}; RES=${4:-1600x670}; SPP=${5:-12}; MO=${6:-4500}; D=final/$P; LOG=out/${P}_final.log
export SANS_FILE=1; mkdir -p $D out
manque() { for i in $(seq $A $PAS $Z) $Z; do [ -f $(printf $D/%04d.exr $i) ] || { echo 1; return; }; done; }
while [ -n "$(manque)" ]; do
  while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt $MO ]; do sleep 5; done
  F=$A-$Z; [ -f $(printf $D/%04d.exr $Z) ] || F=$Z-$Z
  nice -n ${NICE:-10} blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python ${SCENES:-plans}/$P.py -- --frames $F --step $PAS --res $RES --spp $SPP --out $PWD/$D 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed|exception' | grep --line-buffered -v CUEW >> $LOG
  sleep 2
done
echo TERMINE >> $LOG
