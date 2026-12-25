set -e
export NICE=0
export BVH_FIN=1
./rendu.sh n10b_seuil 1-17 1 1600x670 12 4500
export PASSE=paysage
./rendu.sh n10b 1-105 4 1600x670 12 4500
./rendu.sh n10b 31-71 4 1600x670 12 4500
./rendu.sh n10b 113-153 8 1600x670 12 4500
unset PASSE
venv/bin/python tools/suite.py n10b 1-153 final/n10b fini/n10b --mode fixe --jobs 4
[ $(ls fini/n10b/fini_*.png | wc -l) = 153 ]
