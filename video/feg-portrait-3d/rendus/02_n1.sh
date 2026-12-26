set -e
export NICE=0
./rendu.sh n1 1-96 2 1600x670 12 4000
venv/bin/python tools/suite.py n1 1-96 final/n1 fini/n1 --mode fixe --jobs 2
[ $(ls fini/n1/fini_*.png | wc -l) = 96 ]
