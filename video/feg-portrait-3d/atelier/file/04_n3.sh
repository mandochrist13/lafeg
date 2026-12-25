set -e
export NICE=0
export BVH_FIN=1
./rendu.sh n3 1-138 1 1600x670 8 4500
venv/bin/python tools/suite.py n3 1-138 final/n3 fini/n3 --mode fixe --r 0 --jobs 4
[ $(ls fini/n3/fini_*.png | wc -l) = 138 ]
