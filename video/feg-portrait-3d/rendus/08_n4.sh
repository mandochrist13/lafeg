set -e
export NICE=0
export BVH_FIN=1
./rendu.sh n4 1-37 2 1600x670 12 4000
./rendu.sh n4 38-68 1 1600x670 12 4000
./rendu.sh n4 70-74 2 1600x670 12 4000
