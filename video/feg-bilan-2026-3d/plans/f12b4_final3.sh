#!/bin/bash
# f12b4_final3.sh [numéro du Blender à attendre] : calcul final de f12b4, passe par passe. La finition au fil de l'eau (plans/f12b4_suite.py) se lance à part. Se relance sans refaire ce qui est fait.
# 3 échantillons pour les images où la lumière court (67 à 130), 8 pour les images de référence (repos, nuits, table seule) et 6 pour le glissement :
# à 3, 5, 8 ou 24 échantillons l'image 82 ne se distingue presque pas (page de garde posée à la finition, soleil direct presque sans bruit).
cd "$(dirname "$0")/.." || exit 1
while [ -n "$1" ] && kill -0 $1 2>/dev/null; do sleep 1; done
L=out/f12b4_passes.log; echo "DEBUT 3 $(date -u +%T)" >> $L; export NICE=0 SANS_FILE=1; T=1600x670; MO=2600
mkdir -p final/f12b4 final/f12b4_vide final/f12b4_glisse
for i in 0075 0087 0089 0101 0103; do [ -e final/f12b4/$i.exr ] || : > final/f12b4/$i.exr; done
p() { ./rendu.sh "$@"; echo "$1 $2 pas $3 : $(date -u +%T)" >> $L; }
p f12b4 26-66 8 $T 8 $MO
p f12b4_vide 1-25 12 $T 8 $MO
p f12b4 74-102 14 $T 8 $MO
p f12b4_glisse 4-25 1 $T 6 $MO
p f12b4 104-130 2 $T 3 $MO
p f12b4 131-179 8 $T 8 $MO; p f12b4 184-184 1 $T 8 $MO
p f12b4 68-104 2 $T 3 $MO
p f12b4 103-129 2 $T 3 $MO
p f12b4 67-101 2 $T 3 $MO
echo "TOUT CALCULE $(date -u +%T)" >> $L
