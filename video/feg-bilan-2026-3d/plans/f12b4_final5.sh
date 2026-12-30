#!/bin/bash
# f12b4_final5.sh <numéro du rendu.sh à attendre> : fin du calcul de f12b4 quand d'autres calculs du même plan tournent à côté (images 131 à 179 et 67 à 100 lancées par ailleurs) :
# attend la passe 105 à 129, prend l'image 184, puis les images paires en partant de la fin, sans jamais toucher une image déjà commencée ; à la fin, passe de vérification : tout ce qui manque est refait.
cd "$(dirname "$0")/.." || exit 1
L=out/f12b4_passes.log; echo "DEBUT 5 $(date -u +%T)" >> $L; export NICE=0 SANS_FILE=1; T=1600x670; MO=2600; D=final/f12b4
while [ -n "$1" ] && kill -0 $1 2>/dev/null; do sleep 1; done; echo "f12b4 105-129 pas 2 : $(date -u +%T)" >> $L
libre() { [ ! -e $D/$1.exr ] && [ ! -e $D/$1_part.exr ]; }
libre 0184 && { ./rendu.sh f12b4 184-184 1 $T 8 $MO; echo "f12b4 184 : $(date -u +%T)" >> $L; }
for f in 98 96 94 92 90 86 84 82 80 78 76 72 70; do n=$(printf %04d $f); libre $n && ./rendu.sh f12b4 $f-$f 1 $T 3 $MO; done; echo "f12b4 paires 98 à 70, en descendant : $(date -u +%T)" >> $L
while pgrep -f "rendu.sh f12b4 " > /dev/null; do sleep 2; done
p() { ./rendu.sh "$@"; echo "$1 $2 pas $3 : $(date -u +%T)" >> $L; }
p f12b4 131-179 8 $T 8 $MO; p f12b4 184-184 1 $T 8 $MO; p f12b4 105-129 2 $T 5 $MO; p f12b4 104-130 2 $T 5 $MO; p f12b4 67-99 2 $T 3 $MO; p f12b4 68-100 2 $T 3 $MO
echo "TOUT CALCULE $(date -u +%T)" >> $L
