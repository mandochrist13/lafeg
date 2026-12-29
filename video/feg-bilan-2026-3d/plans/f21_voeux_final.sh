#!/bin/bash
# f21_voeux_final.sh <decor|voisins|film|tout> [LxH] [échantillons décor] [échantillons voisins] [dossier] : calcul final de f21_voeux, par couches. Reprend où il s'est arrêté (images déjà faites gardées).
#   decor   : nuit, guirA, guirB, lampe, feu → 4 images clés chacune (1, 126, 251, 376) ; voisins : la fenêtre seule ; film : assemblage et finition → fini/f21_voeux/fini_0001.png … fini_0376.png
#   IMAGES=32,168,345 : n'assemble que ces images ; REFAIT=--refait : refait la finition d'images déjà finies (après un changement d'instant, de texte ou de lumière)
cd "$(dirname "$0")/.." || exit 1
Q=${1:-tout}; RES=${2:-1600x670}; SD=${3:-12}; SV=${4:-8}; D=${5:-final}; LOG=out/f21_voeux_final.log; mkdir -p "$D" out
PV=${PV:-8}; PG=${PG:-1}; PD=${PD:-125}      # pas entre deux images calculées : fenêtre au repos, fenêtre pendant le geste, décor (125 : images 1, 126, 251, 376 ; essais en petit : PV=16 PG=4 PD=188)
export SANS_FILE=1      # comme rendu.sh
# la plage où les voisins bougent vraiment, lue dans f21_voeux_commun.py (PENCHE, HAUSSE, REDRESSE) : toutes les images
read G0 G1 <<< "$(venv/bin/python -c "import sys; sys.path.insert(0, 'plans'); import f21_voeux_commun as K; print(K.PENCHE[0] - 8, max(K.REDRESSE[1], K.HAUSSE + 36) + 6)")"
blend() { # couche images pas échantillons
  local d="$PWD/$D/f21_voeux_$1"; mkdir -p "$d"
  for essai in 1 2 3; do
    while [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 3500 ]; do sleep 3; done
    COUCHE=$1 nice -n ${NICE:-5} blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/f21_voeux.py -- --frames $2 --step $3 --res $RES --spp $4 --out "$d" 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed' | grep --line-buffered -v CUEW | sed -u "s/^/$1 /" >> $LOG
    [ ${PIPESTATUS[0]} = 0 ] && break; sleep 3
  done; }
if [ $Q = voisins ] || [ $Q = tout ]; then export BORD=.005,.13,.25,.78; blend voisins 1-376 $PV $SV; SANS_CAMS=1 blend voisins $G0-$G1 $PG $SV; SANS_CAMS=1 blend voisins 376-376 1 $SV; unset BORD; fi
if [ $Q = decor ] || [ $Q = tout ]; then for c in nuit guirA guirB lampe feu; do SANS_CAMS=1 blend $c 1-376 $PD $SD; [ -f "$D/f21_voeux_$c/0376.exr" ] || SANS_CAMS=1 blend $c 376-376 1 $SD; done; fi
if [ $Q = film ] || [ $Q = tout ]; then
  S=fini/f21_voeux; [ "$D" = final ] || S=$D/fini
  for i in 1 2 3; do nice -n ${NICE:-5} venv/bin/python plans/f21_voeux_film.py ${IMAGES:-1-376} --src "$PWD/$D" --out "$PWD/$S" --part $i/3 $REFAIT >> out/f21_voeux_film_$i.log 2>&1 & done; wait
  echo "IMAGES FINIES $(ls $S/fini_*.png | wc -l)" >> $LOG
fi
echo "TERMINE $Q" >> $LOG
