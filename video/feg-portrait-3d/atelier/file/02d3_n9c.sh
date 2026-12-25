#!/bin/bash
cd /tmp/claude-0/s/484716051818/scratchpad/b3d
set -e
export NICE=0
# images paires 2 à 26 : recalées depuis leurs voisines, elles dentelaient le bord de la page qui se soulève ; elles sont calculées
./rendu.sh n9c 2-26 2 1600x670 12 4500
venv/bin/python tools/suite.py n9c 1-29 final/n9c fini/n9c --mode fixe --jobs 4 --force
[ $(ls fini/n9c/fini_*.png | wc -l) = 77 ]
