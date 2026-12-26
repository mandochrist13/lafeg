#!/bin/bash
# 10_reprises.sh : nuit du 25 au 26 décembre, passages recalculés après la revue du film entier. À lancer depuis l'atelier, après les scripts 01 à 08.
# Chaque passage va dans son propre dossier (final/<nom>) ; les images déjà faites sont gardées, le calcul reprend seul s'il est interrompu.
cd "$(dirname "$0")/.."; [ -d plans ] || cd ..; export SANS_FILE=1
calcul() { # <plan> <dossier> <images : a-b, a-b/pas ou a,b,c> <tirages>
  local P=$1 D=$PWD/final/$2 I=$3 S=$4 L O PAS=1; mkdir -p $D; [ "${I#*/}" != "$I" ] && PAS=${I#*/}; I=${I%/*}
  case $I in *,*) L=${I//,/ }; O="--still $I";; *) L=$(seq ${I%-*} $PAS ${I#*-}); O="--frames $I --step $PAS";; esac
  for essai in 1 2 3; do
    local m=0; for i in $L; do [ -f $(printf $D/%04d.exr $i) ] || m=1; done; [ $m = 0 ] && return 0
    while [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 4500 ]; do sleep 5; done
    nice -n 2 blender-5.3.1-linux-x64/blender -b --factory-startup --disable-autoexec --python-exit-code 3 --python plans/$P.py -- $O --res 1600x670 --spp $S --out $D 2>&1 | grep --line-buffered -E 'IMAGE|Error|error|line [0-9]+|Killed|exception' | grep --line-buffered -v CUEW
  done; }
finir() { mkdir -p $4; venv/bin/python tools/suite.py $1 $2 $3 $4 --jobs 2 "${@:5}"; }   # <plan> <images> <images brutes> <sortie> [réglages]

# n4, le rouleau : les 21 images déduites de leurs voisines (un logo déchiré à l'image 36, une corne noire à la 67)
SANS_CAMS=1 BVH_FIN=1 calcul n4 n4b 2-36/2 12; SANS_CAMS=1 BVH_FIN=1 calcul n4 n4b 69-73/2 12
mv -n final/n4b/*.exr final/n4/; finir n4 1-74 final/n4 fini/n4 --mode flux --r 1 --force; venv/bin/python plans/n4_blanc.py fini/n4

# n6, les plaques : les 31 premières images toutes calculées (une bande sombre au bord gauche, une image sur deux) ; ne pas repasser tools/retouche_n6*.py dessus
calcul n6 n6b 1-31 12; finir n6 1-30 final/n6b fini/n6 --mode flux --r 1 --force; venv/bin/python legendes.py n6

# n9c, la salle des 258 feuilles : chaises toutes rangées contre la table, côte de Libreville refaite
calcul n9c n9c_b 32-77 12; finir n9c 32-77 final/n9c_b fini/n9c --mode fixe --force

# n3, le camion : le tissu rouge s'écarte au vent au lieu de traverser la bouteille
calcul n3 n3b 121-138 8; finir n3 121-138 final/n3b fini/n3 --mode fixe --r 0 --force

# n8, la maquette : arbre nu du bord gauche retiré (vue A), puis les rivets des plaques calculés avec plus de tirages et posés dans les images ; les étincelles des petits arbres se calment à la finition (reflets(), n8_fini.py)
SANS_CAMS=1 calcul n8 n8b 1-17/2 12; mv final/n8b/*.exr final/n8/
SANS_CAMS=1 BORD=.19,.78,.64,.91 calcul n8 n8r 15,17,19,21,23,25,27,29,30 200
SANS_CAMS=1 BORD=.61,.81,.73,.91 calcul n8 n8t 31-49 200
pose() { venv/bin/python plans/n8_pose.py final/n8 "$@"; }
pose final/n8r final/n8_pose 15,17,19,21,23,25,27,29,30 rivets
pose final/n8t final/n8_pose 31-49 .61,.81,.73,.91
mv final/n8_pose/*.exr final/n8/; finir n8 1-30 final/n8 fini/n8 --mode flux --r 1 --force; finir n8 31-107 final/n8 fini/n8 --mode fixe --force
