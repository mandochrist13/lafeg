set -e
export NICE=0
./rendu.sh n9c 1-27 2 1600x670 12 4500
./rendu.sh n9c 28-77 1 1600x670 12 4500
venv/bin/python tools/suite.py n9c 1-77 final/n9c fini/n9c --mode fixe --jobs 2
[ $(ls fini/n9c/fini_*.png | wc -l) = 77 ]
