#!/bin/bash
# plans/bf_a10_rendu.sh [LxH] [spp] : rendu final du plan A10 en deux couches (voir bf_a10.md). Reprend où il s'est arrêté si on le relance.
cd "$(dirname "$0")/.."; RES=${1:-1600x670}; SPP=${2:-12}; L=final/bf_a10_lentille; mkdir -p $L
# Images entières : une sur quatre, et une sur deux pendant l'éclat (39 à 47 : la pièce blanchit vite) et pendant les gestes (59 à 99 : les deux personnes bougent). 42 en tout.
ENTIERES="$(seq 1 4 108) 108 $(seq 39 4 47) $(seq 59 4 99)"
for f in $ENTIERES; do q=$(printf $L/%04d.exr $f); [ -f $q ] || : > $q; done      # la couche de l'optique saute ces images-là (fichiers vides)
./rendu.sh bf_a10 1-108 4 $RES $SPP; ./rendu.sh bf_a10 39-47 4 $RES $SPP; ./rendu.sh bf_a10 59-99 4 $RES $SPP
# Aux 66 autres instants : seulement la fenêtre de l'optique, qui tourne.
./rendu.sh bf_a10_lentille 1-108 1 $RES $SPP
for k in 0 1; do venv/bin/python plans/bf_a10_film.py 1-108 --part $k/2 & done; wait
