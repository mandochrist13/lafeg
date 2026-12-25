#!/bin/bash
# trois preuves au réglage final, en un seul lancement (N8_FLOU=1 : flou de mouvement gardé malgré les vues mélangées ; sans danger loin des coupes)
cd /tmp/claude-0/s/484716051818/scratchpad/b3d; mkdir -p epreuves/n8/preuves; L=${1:-10,57,76}; rm -f out/n8_preuves.log
N8_FLOU=1 ./ep.sh n8 $L 1600x670 12; cp out/n8.log out/n8_preuves.log
for f in ${L//,/ }; do g=$(printf %04d $f); ffmpeg -v error -y -i epreuves/n8/fini_$g.png -vf crop=1920:804:0:138,scale=1600:670 -q:v 2 epreuves/n8/preuves/n8_$g.jpg; done
