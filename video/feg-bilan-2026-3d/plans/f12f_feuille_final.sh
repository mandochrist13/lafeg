#!/bin/bash
# f12f_feuille_final.sh [LxH] [échantillons] : tout le calcul final de f12f_feuille (58 images calculées sur 132), finition comprise → fini/f12f_feuille/. Se relance sans rien refaire de ce qui est fait.
# 8 échantillons suffisent (essayé). Pas vérifiés à la relecture : 1 quand les feuilles bougent (au pas de 2 elles se dédoublent), 18 ou 19 quand seule la caméra avance.
cd "$(dirname "$0")/.." || exit 1; R=${1:-1600x670}; S=${2:-8}; P=f12f_feuille
./rendu_suivi.sh $P 20-58 1 $R $S && ./rendu_suivi.sh $P 65-79 1 $R $S && ./rendu_suivi.sh $P 1-20 19 $R $S && ./rendu_suivi.sh $P 58-65 7 $R $S && ./rendu_suivi.sh $P 79-132 18 $R $S
n=0; for i in $(seq 1 132); do [ -s $(printf fini/$P/fini_%04d.png $i) ] && n=$((n + 1)); done; echo "$P : $n images finies sur 132"; [ $n = 132 ]
