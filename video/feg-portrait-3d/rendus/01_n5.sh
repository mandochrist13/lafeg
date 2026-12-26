set -e
export NICE=0
PASSE=paysage ./rendu.sh n5 26-122 4 1600x670 12 5000
./rendu.sh n5_crete 1-72 1 1600x670 12 5000
venv/bin/python tools/suite.py n5 1-122 final/n5 fini/n5 --mode fixe --jobs 2
[ $(ls fini/n5/fini_*.png | wc -l) = 122 ]
