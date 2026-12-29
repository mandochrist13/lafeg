#!/bin/bash
# mixe.sh : lance le mixage dès qu'il y a 4 Go libres (il en prend 2 environ depuis que le suréchantillonnage se fait par tranches), avec un plafond de mémoire pour ne jamais gêner les calculs 3D
S=/tmp/claude-0/s/484716051818/scratchpad; cd $S/b3d; . ./place.sh   # le mixage prend une des trois places de calcul : jamais en plus des trois épreuves
cd $S/feg26/montage; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1; ulimit -v 5200000
libre() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
for i in 1 2 3; do
  n=0; while [ $n -lt 12 ]; do if [ "$(libre)" -ge 4500 ]; then n=$((n+1)); else n=0; fi; sleep 2; done      # 24 s de suite : un calcul 3D qui se charge prend encore 2 à 3 Go
  nice -n -2 $S/b3d/venv/bin/python mix.py "$@" > _tr/mix.log 2>&1 && break
  echo "essai $i interrompu : $(tail -n 2 _tr/mix.log | cut -c1-200)"; sleep 5
done
cut -c1-420 _tr/mix.log
