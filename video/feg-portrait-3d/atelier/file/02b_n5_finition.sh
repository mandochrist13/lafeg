set -e
venv/bin/python tools/suite.py n5 1-122 final/n5 fini/n5 --mode fixe --jobs 3 --force
[ $(ls fini/n5/fini_*.png | wc -l) = 122 ]
