#!/bin/bash
# attend (45 s au plus) la fin d'un travail lancé après le repère : n8_att.sh <journal>
L=/tmp/claude-0/s/484716051818/scratchpad/b3d/out/$1; R=/tmp/claude-0/s/484716051818/scratchpad/b3d/out/n8_repere
for i in $(seq 22); do [ $L -nt $R ] && grep -q TERMINE $L && break; sleep 2; done; [ $L -nt $R ] && grep -vE "CUEW|NOTE" $L | tail -${2:-6} || echo "en file"; date +%H:%M:%S
