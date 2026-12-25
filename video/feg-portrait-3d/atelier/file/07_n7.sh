set -e
export NICE=0
./rendu.sh n7 201-207 1 1920x804 16 5000
./rendu.sh n7 517-553 1 1920x804 16 5000
[ $(ls final/n7/*.exr | wc -l) = 44 ]
venv/bin/python plans/n7_film.py 1-153 final/n7 fini/n7 --jobs 4
[ $(ls fini/n7/fini_*.png | wc -l) = 153 ]
