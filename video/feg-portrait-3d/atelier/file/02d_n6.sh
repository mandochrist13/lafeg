set -e
export NICE=0
./rendu.sh n6 1-29 2 1600x670 12 4500
./rendu.sh n6 30-153 1 1600x670 12 4500
venv/bin/python tools/suite.py n6 1-153 final/n6 fini/n6 --mode flux --jobs 2 --r 1
[ $(ls fini/n6/fini_*.png | wc -l) = 153 ]
