set -e
export NICE=0
venv/bin/python tools/suite.py n4 1-74 final/n4 fini/n4 --mode flux --jobs 4 --r 1
venv/bin/python plans/n4_blanc.py fini/n4
[ $(ls fini/n4/fini_*.png | wc -l) = 77 ]
