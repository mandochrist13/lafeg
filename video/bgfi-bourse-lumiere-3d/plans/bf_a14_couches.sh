#!/bin/bash
# bf_a14_couches.sh <jeu|tout> [images 1,2,…|toutes] [LxH] [spp] : calcule les couches de A14, A15, A16 puis les range dans lib/bf_a14/<largeur>/<jeu>/ (journal : out/bf_a14_couche_<jeu>.log).
# jeux : navire14 (15 images), pilote (9), salle (8), navire16 (3), panier16 (6), a15 (10). « toutes » : seulement celles qui manquent, donc on peut relancer sans crainte.
# passe toujours par la file commune (place.sh puis le verrou de run()). Trois images au plus par lancement pour une épreuve.
cd "$(dirname "$0")/.."; J=$1; I=${2:-toutes}; R=${3:-1600x670}; S=${4:-16}
if [ "$J" = tout ]; then for j in salle navire14 pilote navire16 panier16 a15; do "$PWD/plans/bf_a14_couches.sh" $j "$I" $R $S; done; exit; fi
case $J in salle) P=bf_a14_salle;; a15) P=bf_a15;; *) P=bf_a14_rade;; esac
[ "$I" = toutes ] && I=$(venv/bin/python plans/bf_a14_ranger.py $J --manque ${R%x*})
[ -z "$I" ] && { echo "rien à faire pour $J"; exit; }
V=$R; [ "$J" = a15 ] && V=$(awk -F x '{printf "%dx%d", $1*1.12+.5, $2*1.12+.5}' <<< $R)      # A15 : clés 12 % plus larges que le cadre
D=$PWD/out/bf_a14_couches/$J-$R; mkdir -p $D; L=out/bf_a14_couche_$J.log; N=${NICE:-5}; unset SANS_FILE
. ./place.sh
JEU=$J nice -n $N timeout 14000 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$P.py -- --still $I --res $V --spp $S --out $D 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|rror:|line [0-9]+|exit' > $L
venv/bin/python plans/bf_a14_ranger.py $J $D >> $L 2>&1; echo TERMINE >> $L
