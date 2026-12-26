#!/bin/bash
# bf_a14_final.sh [jeux…] : rendu FINAL (1600x670) des couches de A14, A15 et A16 par rendu.sh, puis rangement dans lib/bf_a14/1600/. Ne calcule que ce qui manque : on peut relancer sans crainte.
# À lancer par le réalisateur quand il ouvre les rendus finaux : rendu.sh travaille hors de la file des épreuves. Pour une épreuve : bf_a14_couches.sh, qui passe par la file.
cd "$(dirname "$0")/.."
for J in ${@:-salle navire14 pilote navire16 panier16 a15}; do
  case $J in salle) P=bf_a14_salle;; a15) P=bf_a15;; *) P=bf_a14_rade;; esac
  V=1600x670; [ "$J" = a15 ] && V=1792x750      # A15 : clés 12 % plus larges que le cadre
  for R in $(venv/bin/python plans/bf_a14_ranger.py $J --plages 1600); do JEU=$J ./rendu.sh $P $R 1 $V ${SPP:-14}; venv/bin/python plans/bf_a14_ranger.py $J final/$P; done
done
echo TERMINE
