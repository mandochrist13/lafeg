set -e
export NICE=0
venv/bin/python tools/suite.py n9a 1-107 final/n9a fini/n9a --mode fixe --jobs 4
[ $(ls fini/n9a/fini_*.png | wc -l) = 107 ]
