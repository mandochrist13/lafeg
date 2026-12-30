#!/bin/bash
# première nuit : le passage des phares à toutes les images (122 à 142, une sur deux était interpolée : la lumière oscillait), finition, contrôle, puis encodage du morceau a
cd /tmp/claude-0/s/484716051818/scratchpad/b3d; J=/tmp/claude-0/s/484716051818/scratchpad/feg26/v4/suite_f02.log; export SANS_FILE=1 SANS_CAMS=1; d="$PWD/final/f02_phares"; mkdir -p "$d"
for k in 1 2 3; do nice -n 1 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/f02_nuit.py -- --frames 122-142 --step 2 --res 1600x670 --spp 12 --out "$d" 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed' | grep --line-buffered -v CUEW >> out/f02_phares.log; [ ${PIPESTATUS[0]} = 0 ] && break; sleep 3; done
export OMP_NUM_THREADS=1; nice -n 2 venv/bin/python ../feg26/v4/f02_phares.py 122 124 126 128 130 132 134 136 138 140 142 > out/f02_phares_range.log 2>&1 || { echo "échec du rangement des phares" >> $J; exit 1; }
for k in 0 1; do nice -n 2 venv/bin/python tools/suivi.py f02_nuit 121-143 --pas 4 --refait --dispo --part $k/2 > out/f02_v4_g$k.log 2>&1 & done; wait
echo "phares finis $(date -u +%T)" >> $J
cd ../feg26; nice -n 3 ../b3d/venv/bin/python v4/controle_images.py f02_nuit:100-156 >> $J 2>&1
until grep -q "morceau d encodé" v4/enc_d.log; do sleep 3; done
WA=455 PRESET=medium nice -n 6 ../b3d/venv/bin/python scripts/troncons.py encode a > v4/enc_a.log 2>&1; echo "morceau a : code $? $(date -u +%T)" >> $J; echo "FIN f02" >> $J
