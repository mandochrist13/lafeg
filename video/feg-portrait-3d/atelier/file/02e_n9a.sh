set -e
export NICE=0
./rendu.sh n9a 1-107 8 1600x670 12 4500
[ $(ls final/n9a/homme/*.exr | wc -l) = 107 ]
[ $(ls final/n9a/anneaux/*.exr | wc -l) = 15 ]
[ $(ls final/n9a/*.exr | wc -l) -ge 15 ]
