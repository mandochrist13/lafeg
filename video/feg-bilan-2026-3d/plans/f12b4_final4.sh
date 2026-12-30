#!/bin/bash
# f12b4_final4.sh [numéro du Blender à attendre] : calcul final de f12b4, passe par passe (celui qui a servi). La finition au fil de l'eau (plans/f12b4_suite.py) se lance à part :
#   setsid nohup venv/bin/python -u plans/f12b4_suite.py >> out/f12b4_suite.log 2>&1 &
# Se relance sans refaire ce qui est fait (une image calculée puis rangée laisse un EXR vide dans final/). Échantillons : 8 pour les images de référence (repos, nuits, table seule), 6 pour le glissement,
# 5 pour le dernier matin (104 à 130), 3 pour les deux jours qui passent en une seconde (67 à 100). Images 75, 87, 89, 101, 103 : même lumière que 74, 88 et 102, recomposées.
cd "$(dirname "$0")/.." || exit 1
while [ -n "$1" ] && kill -0 $1 2>/dev/null; do sleep 1; done
L=out/f12b4_passes.log; echo "DEBUT 4 $(date -u +%T)" >> $L; export NICE=0 SANS_FILE=1; T=1600x670; MO=2600
mkdir -p final/f12b4 final/f12b4_vide final/f12b4_glisse
for i in 0075 0087 0089 0101 0103; do [ -e final/f12b4/$i.exr ] || : > final/f12b4/$i.exr; done
p() { ./rendu.sh "$@"; echo "$1 $2 pas $3 : $(date -u +%T)" >> $L; }
p f12b4 26-66 8 $T 8 $MO
p f12b4_vide 1-25 12 $T 8 $MO
p f12b4 74-102 14 $T 8 $MO
p f12b4_glisse 4-25 1 $T 6 $MO
p f12b4 104-130 2 $T 5 $MO
p f12b4 105-129 2 $T 5 $MO
p f12b4 131-179 8 $T 8 $MO; p f12b4 184-184 1 $T 8 $MO
p f12b4 68-100 2 $T 3 $MO
p f12b4 67-99 2 $T 3 $MO
echo "TOUT CALCULE $(date -u +%T)" >> $L
