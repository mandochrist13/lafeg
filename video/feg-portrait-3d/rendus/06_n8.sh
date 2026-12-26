set -e
export NICE=0
export SANS_CAMS=1
./rendu.sh n8 1-30 2 1600x670 12 4500
./rendu.sh n8 31-69 1 1600x670 12 4500
./rendu.sh n8 70-107 1 1600x670 12 4500
unset SANS_CAMS
mkdir -p out/n8_vue_a fini/n8
for f in $(seq -f %04g 1 2 29) 0030; do ln -sf $PWD/final/n8/$f.exr out/n8_vue_a/; done; cp final/n8/cams.json out/n8_vue_a/
venv/bin/python tools/suite.py n8 1-30 out/n8_vue_a fini/n8 --mode flux --r 1 --jobs 4
rm -f fini/n8/brut_*.npy
venv/bin/python tools/suite.py n8 31-107 final/n8 fini/n8 --mode fixe --jobs 4
[ $(ls fini/n8/fini_*.png | wc -l) = 107 ]
