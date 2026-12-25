#!/bin/bash
cd /tmp/claude-0/s/484716051818/scratchpad/b3d
set -e
export NICE=0
# images 52 à 77 : l'appareil se relève de 2,8 degrés de plus (RELEVE), l'arc de la porte entre en entier dans le cadre ; images 41 à 48 : sans la tasse que le flou de vitesse déchirait
mkdir -p final/n9c_avant_arc
for i in $(seq 41 48) $(seq 52 77); do n=$(printf %04d $i); [ -f final/n9c_avant_arc/$n.exr ] || mv final/n9c/$n.exr final/n9c_avant_arc/; done
./rendu.sh n9c 41-48 1 1600x670 12 4000
./rendu.sh n9c 52-77 1 1600x670 12 4000
venv/bin/python tools/suite.py n9c 1-77 final/n9c out/n9c_arc --mode fixe --jobs 4 --force
[ $(ls out/n9c_arc/fini_*.png | wc -l) = 77 ]
