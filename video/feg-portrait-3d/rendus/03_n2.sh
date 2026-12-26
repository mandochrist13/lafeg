set -e
export NICE=0
./rendu.sh n2 1-113 1 1600x670 10 3000
venv/bin/python tools/suite.py n2 1-94 final/n2 fini/n2 --mode fixe --r 0 --jobs 4
venv/bin/python tools/suite.py n2 95-113 final/n2 fini/n2 --mode fixe --r 0 --jobs 4
venv/bin/python out/n2_flash.py fini/n2 || true
[ $(ls fini/n2/fini_*.png | wc -l) = 113 ]
