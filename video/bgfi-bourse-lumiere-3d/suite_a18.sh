#!/bin/bash
# suite_a18.sh : finition de A18 puis de A19, et rangement dans fini/ (à lancer quand les 38 images calculées de A18 sont là).
cd "$(dirname "$0")"; set -e
venv/bin/python plans/bf_a18_film.py film 1-90 final/bf_a18 final/bf_a18_v --jobs 2; ./ranger.sh final/bf_a18_v bf_a18 1-90
venv/bin/python plans/bf_a18_film.py photos 85-114 final/bf_a18 --jobs 2
venv/bin/python plans/bf_a19.py 1-192 final/bf_a19_v; ./ranger.sh final/bf_a19_v bf_a19 1-192
